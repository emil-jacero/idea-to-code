"""The core library of the context log: the record envelope, the type files, append and read."""
import datetime
import fcntl
import json
import os
import re
import secrets

import yaml

ENVELOPE_VERSION = 1
LOG = "log.jsonl"
LOCK = "log.lock"
CLOCK_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
_TIME_CHARS = 7
_RANDOM_CHARS = 5
TYPES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "types")
_ALPHABET = "234567abcdefghijklmnopqrstuvwxyz"  # in byte order, so ids sort by time


class Refused(Exception):
    """A record that fails its check."""


def types():
    """The loaded type files, by name."""
    found = {}
    for name in sorted(os.listdir(TYPES_DIR)):
        if name.endswith(".yaml"):
            with open(os.path.join(TYPES_DIR, name), encoding="utf-8") as f:
                spec = yaml.safe_load(f)
            found[spec["name"]] = spec
    return found


BY_VALUES = ("owner", "agent", "model", "rule", "tool")
PHASES = ("idea", "build", "verify", "ship", "none")
SOURCE_KINDS = ("chat", "inbox", "hook", "transcript", "tool")


def source_problem(source):
    """Why a `<kind>:<ref>` source is badly formed, or None."""
    kind, colon, ref = source.partition(":")
    if not colon or not ref:
        return "source %r is not <kind>:<ref>" % source
    if kind not in SOURCE_KINDS:
        return "source kind %r is not one of %s" % (kind, ", ".join(SOURCE_KINDS))
    return None


def _now():
    """The time of a write: `CONTEXT_NOW` when set, else the clock, in UTC to the second."""
    fixed = os.environ.get("CONTEXT_NOW")
    if fixed:
        return fixed
    return datetime.datetime.now(datetime.timezone.utc).strftime(CLOCK_FORMAT)


def _new_id(at):
    """`r-`, the time of the write in seconds as 7 base32 characters, then 5 random ones."""
    stamp = datetime.datetime.strptime(at, CLOCK_FORMAT).replace(tzinfo=datetime.timezone.utc)
    seconds = max(int(stamp.timestamp()), 0)
    head = ""
    for _ in range(_TIME_CHARS):
        head = _ALPHABET[seconds % 32] + head
        seconds //= 32
    return "r-" + head + "".join(secrets.choice(_ALPHABET) for _ in range(_RANDOM_CHARS))


def _home_pattern():
    home = os.path.expanduser("~").rstrip("/")
    if not home:
        return None
    return re.compile(r"(?<![\w.\-])" + re.escape(home) + r"(?![\w.\-])")


def _rewrite_home(value, pattern):
    """The value with each home folder path written as `<home>`, in every string, list and group."""
    if pattern is None:
        return value
    if isinstance(value, str):
        return pattern.sub("<home>", value)
    if isinstance(value, list):
        return [_rewrite_home(item, pattern) for item in value]
    if isinstance(value, dict):
        return {_rewrite_home(key, pattern): _rewrite_home(item, pattern) for key, item in value.items()}
    return value


def _project_records(run):
    """Every record of every run folder of the project that holds this run, by id."""
    project = os.path.dirname(os.path.abspath(run))
    found = {}
    for name in sorted(os.listdir(project)):
        folder = os.path.join(project, name)
        if os.path.isdir(folder):
            for record in read(folder)[0]:
                if isinstance(record.get("id"), str):
                    found[record["id"]] = record
    return found


def _newest_started_step(run):
    for record in reversed(read(run)[0]):
        body = record.get("body")
        if record.get("type") == "event" and isinstance(body, dict) and body.get("kind") == "started":
            return body.get("step") or "none"
    return "none"


def _group_problems(name, field, value):
    """The checks of a group field: a list of objects whose first sub-field is its label."""
    subs = field["fields"]
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        return ["%s must be a list of groups" % name]
    problems = []
    for number, item in enumerate(value, 1):
        for sub, spec in subs.items():
            part = item.get(sub)
            if part is None or part == "":
                if spec.get("required"):
                    problems.append("%s %d has no %s" % (name, number, sub))
            elif not isinstance(part, str):
                problems.append("%s %d: %s must be a string" % (name, number, sub))
    return problems


def group_labels(field, value):
    """The labels of a group value that holds them, in order."""
    first = next(iter(field["fields"]))
    return [item.get(first) for item in value if isinstance(item, dict)]


def _value_problems(name, field, value):
    kind = field.get("type", "string")
    if kind == "boolean":
        return [] if isinstance(value, bool) else ["%s must be true or false" % name]
    if kind == "group":
        return _group_problems(name, field, value)
    if kind == "list":
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            return []
        return ["%s must be a list of strings" % name]
    if not isinstance(value, str):
        return ["%s must be a string" % name]
    allowed = field.get("allowed")
    if allowed and value not in [str(item) for item in allowed]:
        return ["%s %r is not one of %s" % (name, value, ", ".join(str(item) for item in allowed))]
    return []


def _status_problems(spec, body, named):
    """The checks of a type that sets the state of a record, or notes the state of a part."""
    state = body.get(spec["state_field"])
    if not isinstance(state, str) or not state:
        return []
    part_states = spec.get("part_states", [])
    if body.get(spec["part_field"]):
        if state not in part_states:
            return ["a note on a part sets one of %s, not %r" % (", ".join(part_states), state)]
        return []
    if not named:
        return ["%s names no record and no %s" % (spec["name"], spec["part_field"])]
    problems = []
    known = types()
    for record in named:
        target = known.get(record.get("type"))
        listed = target.get("states", []) if target else []
        if state not in listed:
            problems.append("%s %r is not a state of %s %s; it lists %s" % (
                spec["state_field"], state, record.get("type"), record["id"],
                ", ".join(listed) if listed else "none"))
    return problems


def _check(spec, run, body, by, phase, source, about):
    """Every cause that a record is refused for, one string each."""
    problems = []
    if by not in BY_VALUES:
        problems.append("by %r is not one of %s" % (by, ", ".join(BY_VALUES)))
    if phase not in PHASES:
        problems.append("phase %r is not one of %s" % (phase, ", ".join(PHASES)))
    bad_source = source_problem(source)
    if bad_source:
        problems.append(bad_source)
    fields = spec["fields"]
    if not isinstance(body, dict):
        return problems + ["the body is not an object"]
    # A field the type file does not list is kept as written: the command refuses it as a wrong
    # call, and an old reader keeps the fields of a newer line.
    for name, field in fields.items():
        value = body.get(name)
        absent = value is None or value == "" or value == []
        needed = field.get("required", False)
        for key, wanted in (field.get("required_when") or {}).items():
            if body.get(key) == wanted:
                needed = True
        for key, wanted in (field.get("required_unless") or {}).items():
            if body.get(key) != wanted:
                needed = True
        if absent:
            if needed:
                problems.append("%s is required" % name)
            continue
        found = _value_problems(name, field, value)
        problems.extend(found)
        target = field.get("label_of")
        if target and not found:
            group = body.get(target)
            if isinstance(group, list) and not _value_problems(target, fields[target], group):
                labels = group_labels(fields[target], group)
                if value not in labels:
                    problems.append("%s %r is not a label of %s; it has %s" % (
                        name, value, target, ", ".join(repr(label) for label in labels)))
    named = []
    if about:
        known = _project_records(run)
        for ident in about:
            if ident in known:
                named.append(known[ident])
                allowed = spec.get("about", ["any"])
                if "any" not in allowed and known[ident].get("type") not in allowed:
                    problems.append("about %s names a %s; a %s may name only %s" % (
                        ident, known[ident].get("type"), spec["name"],
                        ", ".join(allowed) if allowed else "no record"))
            else:
                problems.append("about %s names no record of the project" % ident)
    if spec.get("state_field") and not problems:
        problems.extend(_status_problems(spec, body, named))
    return problems


def append(run, type, body, *, by, phase=None, source=None, about=(), at=None):
    """Append one record to the log of a run folder and return it."""
    spec = types().get(type)
    if spec is None:
        raise Refused("unknown type: %s" % type)
    phase = phase or _newest_started_step(run)
    source = source or "tool:context-record"
    about = list(about)
    if isinstance(body, dict):
        for name, field in spec["fields"].items():
            link = body.get(name)
            if field.get("names") == "about" and isinstance(link, str) and link and link not in about:
                about.append(link)
    problems = _check(spec, run, body, by, phase, source, about)
    if problems:
        raise Refused("\n".join(problems))
    now = at or _now()
    record = {
        "v": ENVELOPE_VERSION,
        "id": _new_id(now),
        "at": now,
        "run": os.path.basename(os.path.normpath(run)),
        "phase": phase,
        "type": type,
        "type_v": spec["version"],
        "by": by,
        "source": source,
        "about": list(about),
        "body": body,
    }
    record = _rewrite_home(record, _home_pattern())
    line = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
    with open(os.path.join(run, LOCK), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            fd = os.open(os.path.join(run, LOG), os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o644)
            try:
                size = os.fstat(fd).st_size
                if size and os.pread(fd, 1, size - 1) != b"\n":
                    line = b"\n" + line
                os.write(fd, line)
                os.fsync(fd)
            finally:
                os.close(fd)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    return record


def read(run):
    """Every whole line of the log, and each skipped line with its number and cause."""
    records, problems = [], []
    path = os.path.join(run, LOG)
    if not os.path.exists(path):
        return records, problems
    with open(path, encoding="utf-8") as f:
        for number, text in enumerate(f.read().splitlines(), 1):
            if not text.strip():
                continue
            try:
                value = json.loads(text)
            except ValueError as error:
                problems.append((number, "not JSON: %s" % error))
                continue
            if not isinstance(value, dict):
                problems.append((number, "not a JSON object"))
                continue
            records.append(value)
    return records, problems


def replay(records):
    """The state of a run by the rules of How a record changes (stub: S5 delivers it)."""
    raise NotImplementedError("replay")
