"""The core library of the context log: the record envelope, the type files, append and read."""
import datetime
import fcntl
import importlib.util
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys

import yaml

ENVELOPE_VERSION = 1
DEFAULT_MODEL = "claude -p --model haiku --output-format json"
LOG = "log.jsonl"
LOCK = "log.lock"
CLOCK_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
_TIME_CHARS = 7
_RANDOM_CHARS = 5
TYPES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "types")
_ALPHABET = "234567abcdefghijklmnopqrstuvwxyz"  # in byte order, so ids sort by time


class Refused(Exception):
    """A record that fails its check."""


RULE_KINDS = ("open", "lacks", "second_look", "chain")


class TypeFileError(ValueError):
    """A type file that the core cannot load."""


def wrong(message):
    """Say a wrong call on standard error and give its exit code, 2."""
    print(message, file=sys.stderr)
    return 2


def body_of(record):
    """The body of a record when it is an object, else an empty one."""
    body = record.get("body")
    return body if isinstance(body, dict) else {}


def _rule_problem(rule):
    """Why a replay rule cannot be used, or None."""
    kind = rule.get("rule") if isinstance(rule, dict) else None
    if kind not in RULE_KINDS:
        return "its replay rule is of the kind %r, which the core does not know; the kinds are %s" % (
            kind, ", ".join(RULE_KINDS))
    key = "map" if kind == "chain" else "list"
    if not isinstance(rule.get(key), str) or not rule[key]:
        return "its replay rule of the kind %s names no %s" % (kind, key)
    return None


def types():
    """The loaded type files, by name. A replay rule of an unknown kind refuses the load."""
    found = {}
    for name in sorted(os.listdir(TYPES_DIR)):
        if name.endswith(".yaml"):
            with open(os.path.join(TYPES_DIR, name), encoding="utf-8") as f:
                spec = yaml.safe_load(f)
            for rule in spec.get("replay") or []:
                problem = _rule_problem(rule)
                if problem:
                    raise TypeFileError("%s: %s" % (name, problem))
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


_CLOCK_SHAPE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")


def _clock_problem(name, value):
    """Why a time is not in the clock form `YYYY-MM-DDTHH:MM:SSZ`, or None."""
    if isinstance(value, str) and _CLOCK_SHAPE.fullmatch(value):
        try:
            datetime.datetime.strptime(value, CLOCK_FORMAT)
            return None
        except ValueError:
            pass
    return "%s %r is not in the form YYYY-MM-DDTHH:MM:SSZ" % (name, value)


def _now():
    """The time of a write: `CONTEXT_NOW` when set, else the clock, in UTC to the second."""
    fixed = os.environ.get("CONTEXT_NOW")
    if fixed:
        problem = _clock_problem("CONTEXT_NOW", fixed)
        if problem:
            raise Refused(problem)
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
    """The pattern of the home folder as written and of its resolved form (a symlinked home)."""
    written = os.path.expanduser("~").rstrip("/")
    if not written:
        return None
    forms = {written, os.path.realpath(written).rstrip("/")}
    forms.discard("")
    alternatives = "|".join(re.escape(form) for form in sorted(forms, key=len, reverse=True))
    return re.compile(r"(?<![\w.\-])(?:" + alternatives + r")(?![\w.\-])")


def holds_home_path(value):
    """True when a string, list or group holds an absolute path under the home folder."""
    pattern = _home_pattern()
    if pattern is None:
        return False
    if isinstance(value, str):
        return bool(pattern.search(value))
    if isinstance(value, list):
        return any(holds_home_path(item) for item in value)
    if isinstance(value, dict):
        return any(holds_home_path(key) or holds_home_path(item) for key, item in value.items())
    return False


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


def project_records(run):
    """Every record of every run folder of the project that holds this run, the one reader of them all.

    The records are ordered by when they were written: the time of each record, then the name of its run
    folder, then its place in its log. A record with no `run` field gets the name of its folder."""
    project = os.path.dirname(os.path.abspath(run))
    found = []
    for name in sorted(os.listdir(project)):
        folder = os.path.join(project, name)
        if os.path.isdir(folder):
            for number, record in enumerate(read(folder)[0]):
                found.append((str(record.get("at", "")), name, number,
                              record if record.get("run") else dict(record, run=name)))
    found.sort(key=lambda item: item[:3])
    return [record for _at, _name, _number, record in found]


def _project_records(run):
    """Every record of every run folder of the project that holds this run, by id."""
    return {record["id"]: record for record in project_records(run) if isinstance(record.get("id"), str)}


_COMMANDS = {}


def load_command(name):
    """The module of the command file `context-<name>.py` beside this package, loaded once."""
    if name not in _COMMANDS:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "context-%s.py" % name)
        spec = importlib.util.spec_from_file_location("context_%s" % name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _COMMANDS[name] = module
    return _COMMANDS[name]


def _newest_started_step(run):
    """The step of the newest record that starts a step (a `run.phase` rule of a type file), else `none`."""
    known = types()
    for record in reversed(read(run)[0]):
        rule = (known.get(record.get("type")) or {}).get("run", {}).get("phase")
        body = body_of(record)
        if rule and all(body.get(key) == value for key, value in rule["when"].items()):
            return body.get(rule["field"]) or "none"
    return "none"


def record_problems(run, record):
    """Every cause that a stored record does not fit its type file, one string each.

    An `about` id that names no record is left to the caller, which reports it with the id."""
    spec = types().get(record.get("type"))
    if spec is None:
        return ["unknown type: %s" % record.get("type")]
    about = record.get("about") or []
    if not isinstance(about, list) or not all(isinstance(x, str) for x in about):
        return ["about is not a list of ids"]
    written = record.get("type_v")
    problems = _check(spec, run, record.get("body"), record.get("by"), record.get("phase"),
                      record.get("source") if isinstance(record.get("source"), str) else "",
                      about, version=written if isinstance(written, int) and not isinstance(written, bool) else 0)
    return [p for p in problems if not re.match(r"about \S+ names no record of the project$", p)]


def _holds(body, wanted):
    """True when every field of `wanted` (a map of body field to value) has its value in the body."""
    return all(body.get(key) == value for key, value in wanted.items())


def _when_problem(name, spec, body):
    """The refusal of a field that is set where its `only_when` or `not_when` says it may not be, or None."""
    only, never = spec.get("only_when"), spec.get("not_when")
    if only and not _holds(body, only):
        return "%s is set only when %s" % (name, " and ".join("%s is %s" % item for item in only.items()))
    if never and any(body.get(key) == value for key, value in never.items()):
        return "%s is not allowed when %s" % (
            name, " or ".join("%s is %s" % (key, value) for key, value in never.items() if body.get(key) == value))
    return None


def _label_rule_problems(name, field, labels, body):
    """The checks of the labels of a group that has `label_rules`, when the rules apply to the body.

    `reserved` is a label that no item may take, in any case; `distinct` bars two items with one label;
    `avoid` lists strings that no label may hold."""
    rules = field.get("label_rules")
    if not rules or not _holds(body, rules.get("when") or {}):
        return []
    problems, seen = [], set()
    for label in labels:
        if not isinstance(label, str):
            continue
        if rules.get("reserved") and label.strip().lower() == rules["reserved"].lower():
            problems.append("%s: the label %r is taken: the prints add the box %s themselves" % (
                name, label, rules["reserved"]))
        for text in rules.get("avoid") or []:
            if text in label:
                problems.append("%s: the label %r holds %r, which the Inbox reads as the start of the detail"
                                % (name, label, text))
        if rules.get("distinct") and label in seen:
            problems.append("%s: two items hold the label %r" % (name, label))
        seen.add(label)
    return problems


def _group_problems(name, field, value, body):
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
            else:
                refusal = _when_problem(sub, spec, body)
                if refusal:
                    problems.append("%s %d: %s" % (name, number, refusal))
    if not problems:
        problems += _label_rule_problems(name, field, group_labels(field, value), body)
    return problems


def group_labels(field, value):
    """The labels of a group value that holds them, in order."""
    if not isinstance(value, list):
        return []
    first = next(iter(field["fields"]))
    return [item.get(first) for item in value if isinstance(item, dict)]


def _answers_problems(name, field, value):
    """The checks of an `answers` field: an object with one answer for each of its `keys`, each one of
    `allowed`. A key that the field does not list, an answer that is not allowed, and each key with no
    answer are named."""
    keys, allowed = field["keys"], field["allowed"]
    if not isinstance(value, dict):
        return ["%s must be an object with the keys %s" % (name, ", ".join(keys))]
    problems = []
    for key, answer in value.items():
        if key not in keys:
            problems.append("%s has the key %r, which is no test; the tests are %s" % (name, key, ", ".join(keys)))
        elif answer not in allowed:
            problems.append("%s: the answer %r of the test %s is not one of %s" % (
                name, answer, key, ", ".join(allowed)))
    if not problems:
        missing = [key for key in keys if key not in value]
        if missing:
            problems.append("%s has no answer for the %s %s" % (
                name, "test" if len(missing) == 1 else "tests", ", ".join(missing)))
    return problems


def _parts_problems(field, body):
    """The checks of the part of each answer of an `answers` field that names its `parts` (a map of a key to
    the part that a `yes` needs): a `yes` with no part, and a part whose test is not `yes`.

    The part `leads` of the test `fork` stands on each choice of the group `choice`; `fork` is `yes` only on
    a question of one pick."""
    problems = []
    group = body.get("choice")
    for key, part in field["parts"].items():
        answer = body["tests"].get(key)
        if part == "leads":
            items = [i for i in group if isinstance(i, dict)] if isinstance(group, list) else []
            given = [i for i in items if i.get(part)]
            held = bool(given)
            whole = held and len(given) == len(items)
        else:
            held = bool(body.get(part))
            whole = held
        if answer == "yes" and part == "leads" and body.get("kind") in ("multi", "text"):
            problems.append("the test %s is yes only on a question of one pick: the kind %s has no choice that "
                            "leads to different work" % (key, body["kind"]))
        elif answer == "yes" and not whole:
            problems.append("the test %s is yes and needs its part %s%s" % (
                key, part, " on each choice" if part == "leads" else ""))
        elif answer != "yes" and held:
            problems.append("the part %s is set and the test %s is not yes" % (part, key))
    return problems


def _value_problems(name, field, value, body=None):
    kind = field.get("type", "string")
    if kind == "boolean":
        return [] if isinstance(value, bool) else ["%s must be true or false" % name]
    if kind == "integer":
        return [] if isinstance(value, int) and not isinstance(value, bool) else ["%s must be a whole number" % name]
    if kind == "group":
        return _group_problems(name, field, value, body or {})
    if kind == "answers":
        return _answers_problems(name, field, value)
    if kind == "list":
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            return []
        return ["%s must be a list of strings" % name]
    if not isinstance(value, str):
        return ["%s must be a string" % name]
    allowed = field.get("allowed")
    if allowed and value not in [str(item) for item in allowed]:
        return ["%s %r is not one of %s" % (name, value, ", ".join(str(item) for item in allowed))]
    if field.get("one_fenced_block") and len(fenced_blocks(value)) != 1:
        return ["%s must hold one fenced block" % name]
    return []


def fenced_blocks(text):
    """The fenced blocks of a text, each as its lines from the opening fence to the closing fence, with the
    fence. A fence is a line of three or more backticks or tildes (up to three spaces before it); it closes at
    a line of the same character, at least as long, and with nothing after it. A block that never closes runs
    to the end of the text."""
    blocks, current, mark = [], None, None
    for line in str(text).split("\n"):
        stripped = line.strip()
        if current is None:
            opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
            if opening:
                current, mark = [line.rstrip()], opening.group(1)
        else:
            current.append(line.rstrip())
            if stripped and set(stripped) == {mark[0]} and len(stripped) >= len(mark):
                blocks.append("\n".join(current))
                current = None
    if current is not None:
        blocks.append("\n".join(current))
    return blocks


def shows_from_file(path):
    """The part `shows` that a file gives: `(block, None)` for a file of exactly one fenced block, with the
    fence, `(None, problem)` for a file with no block or with more than one. Raises OSError for a file that
    cannot be read (the callers exit 2)."""
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    blocks = fenced_blocks(text)
    if len(blocks) != 1:
        return None, "the shows file %s must hold one fenced block; it holds %d" % (os.path.basename(path), len(blocks))
    return blocks[0], None


def _document_names(config_key, section):
    """The names that the document named by `config_key` of `i2c.yaml` lists under the heading `section`
    (each line `- <name>: <text>`), with the path as the config writes it; none when the repo, the file,
    the key or the document is missing. The repo is the git repo of the current folder, else that folder."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                             env=env).stdout.strip() or os.getcwd()
        with open(os.path.join(top, "i2c.yaml"), encoding="utf-8") as handle:
            value = yaml.safe_load(handle)
        for key in config_key.split("."):
            value = value[key]
        with open(os.path.join(top, value), encoding="utf-8") as handle:
            text = handle.read()
    except (OSError, subprocess.SubprocessError, yaml.YAMLError, KeyError, TypeError, ValueError):
        return [], None
    names, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.rstrip() == section
        elif inside and line.startswith("- ") and ":" in line:
            name = line[2:].split(":", 1)[0].strip()
            if name and name not in names:
                names.append(name)
    return names, str(value)


def widen_allowed(spec, body):
    """Settle the field of a type file that has `allowed_also` before a record is written.

    A value outside the field's `allowed` list is accepted when the document that `allowed_also` names
    lists it; the body then gets the path of the document in the field `note`. Any other value is refused
    with the values that the field accepts. Returns the refusal text, or None."""
    for name, field in spec["fields"].items():
        extra = field.get("allowed_also")
        value = body.get(name)
        allowed = [str(item) for item in field.get("allowed") or []]
        if not extra or not isinstance(value, str) or value in allowed:
            continue
        value = " ".join(value.split())
        listed, source = _document_names(extra["config"], extra["section"])
        if value not in listed:
            return "%s %r is not one of %s" % (name, value, ", ".join(allowed + listed))
        body[name] = value
        body[extra["note"]] = source
    return None


def _phase_problems(name, field, value, phase):
    """The check of a field with `allowed_by_phase`: a map of phase to the values that the phase holds. The
    value must stand in the list of the phase of the envelope."""
    listed = field["allowed_by_phase"].get(phase)
    if not listed:
        return ["%s %r is set in the phase %s, which holds no value for it" % (name, value, phase)]
    if value not in [str(item) for item in listed]:
        return ["%s %r is not one of the %s values of the phase %s: %s" % (
            name, value, name, phase, ", ".join(str(item) for item in listed))]
    return []


def _range_problems(name, field, value, body):
    """The checks of a whole number against `min` and `at_most` (the name of another field)."""
    problems = []
    if field.get("min") is not None and value < field["min"]:
        problems.append("%s is %d, below %d" % (name, value, field["min"]))
    other = field.get("at_most")
    limit = body.get(other) if other else None
    if isinstance(limit, int) and not isinstance(limit, bool) and value > limit:
        problems.append("%s is %d, above %s (%d)" % (name, value, other, limit))
    return problems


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


def _picks_problems(name, target, fields, value, body):
    """The checks of a list field with `labels_of`: each item is a label of the group `target`, or the
    reserved label of that group alone (`label_rules.reserved`); no label stands twice."""
    group = body.get(target)
    if not isinstance(group, list) or _value_problems(target, fields[target], group, body):
        return []  # the group has its own refusal
    labels = group_labels(fields[target], group)
    reserved = (fields[target].get("label_rules") or {}).get("reserved")
    problems = []
    for item in value:
        if item != reserved and item not in labels:
            problems.append("%s %r is not a label of %s; it has %s" % (
                name, item, target, ", ".join(repr(label) for label in labels)))
    if reserved in value and len(value) > 1:
        problems.append("%s holds %r beside another label: %r stands alone" % (name, reserved, reserved))
    for item in dict.fromkeys(value):
        if value.count(item) > 1:
            problems.append("%s holds the label %r twice" % (name, item))
    return problems


def _is_absent(field, value):
    """A field is absent when it is missing, null, an empty string or an empty list; an empty object counts
    as absent only for an `answers` field, whose check then names the four tests."""
    return value is None or value == "" or value == [] or (value == {} and field.get("type") == "answers")


def _check(spec, run, body, by, phase, source, about, version=None):
    """Every cause that a record is refused for, one string each.

    `version` is the version of the type file that the record follows, by default the newest. A field with
    `required_from` is needed from that version on, so that a record of an older version stays valid."""
    if version is None:
        version = spec["version"]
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
        absent = _is_absent(field, value)
        needed = field.get("required", False)
        if field.get("required_from") and version >= field["required_from"]:
            needed = True
        for key, wanted in (field.get("required_when") or {}).items():
            if body.get(key) == wanted:
                needed = True
        for key, wanted in (field.get("required_unless") or {}).items():
            if body.get(key) != wanted:
                needed = True
        for key, floor in (field.get("required_when_above") or {}).items():
            other = body.get(key)
            if isinstance(other, int) and not isinstance(other, bool) and other > floor:
                needed = True
        why = None
        for key, pattern in (field.get("required_when_matches") or {}).items():
            other = body.get(key)
            if isinstance(other, str) and re.search(pattern, other):
                needed = True
                why = field.get("required_reason") or "a %s matches the pattern that needs it" % key
        if absent:
            if needed:
                if field.get("type") == "answers" and not why:
                    why = "no answer for the tests %s" % ", ".join(field["keys"])
                problems.append("%s is required" % name + (": %s" % why if why else ""))
            continue
        found = _when_problem(name, field, body)
        found = [found] if found else _value_problems(name, field, value, body)
        if not found and field.get("allowed_by_phase"):
            found = _phase_problems(name, field, value, phase)
        if not found and field.get("parts"):
            found = _parts_problems(field, dict(body, tests=value))
        if found and field.get("allowed_also") and body.get(field["allowed_also"]["note"]):
            # A value that the project's own list allowed when it was written, with the list's path noted.
            found = [p for p in found if " is not one of " not in p]
        if not found and field.get("type") == "integer":
            found = _range_problems(name, field, value, body)
        problems.extend(found)
        if field.get("labels_of") and not found:
            problems.extend(_picks_problems(name, field["labels_of"], fields, value, body))
        target = field.get("label_of")
        if target and not found:
            group = body.get(target)
            if isinstance(group, list) and not _value_problems(target, fields[target], group, body):
                labels = group_labels(fields[target], group)
                if value not in labels:
                    problems.append("%s %r is not a label of %s; it has %s" % (
                        name, value, target, ", ".join(repr(label) for label in labels)))
    named = []
    if spec.get("about_required") and not about:
        problems.append("%s names no record; it must name one" % spec["name"])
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


def _form_of(spec, body):
    """The newest version of the type file that the body fills: the version before the first `required_from`
    of a field that the body lacks, else the version of the file."""
    version = spec["version"]
    if not isinstance(body, dict):
        return version
    for name, field in spec["fields"].items():
        floor = field.get("required_from")
        if floor and _is_absent(field, body.get(name)):
            version = min(version, floor - 1)
    return version


def append(run, type, body, *, by, phase=None, source=None, about=(), at=None,
           guard=None, version=None):
    """Append one record to the log of a run folder and return it.

    `guard`, when given, is called under the append lock with the records the log holds then; a
    problem text it returns refuses the append, so the check reads the log the append extends."""
    spec = types().get(type)
    if spec is None:
        raise Refused("unknown type: %s" % type)
    if at is None:
        now = _now()
    else:
        now = at
        problem = _clock_problem("at", at)
        if problem:
            raise Refused(problem)
    phase = phase or _newest_started_step(run)
    source = source or "tool:context-record"
    about = list(about)
    if isinstance(body, dict):
        for name, field in spec["fields"].items():
            link = body.get(name)
            if field.get("names") == "about" and isinstance(link, str) and link and link not in about:
                about.append(link)
    if version is None:
        version = _form_of(spec, body)
    problems = _check(spec, run, body, by, phase, source, about, version)
    if problems:
        raise Refused("\n".join(problems))
    record = {
        "v": ENVELOPE_VERSION,
        "id": _new_id(now),
        "at": now,
        "run": os.path.basename(os.path.normpath(run)),
        "phase": phase,
        "type": type,
        "type_v": version,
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
            if guard is not None:
                problem = guard(read(run)[0])
                if problem:
                    raise Refused(problem)
            fd = os.open(os.path.join(run, LOG), os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o644)
            try:
                size = os.fstat(fd).st_size
                if size and os.pread(fd, 1, size - 1) != b"\n":
                    line = b"\n" + line
                view = memoryview(line)
                while view:
                    view = view[os.write(fd, view):]
                os.fsync(fd)
            finally:
                os.close(fd)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    return record


def scan(run):
    """The lines of the log that are not blank, and whether the log ends in a newline.

    The file is read as bytes and split at the newline byte, and each line is decoded by itself. Each line
    is `(number, record, why)`: the record is None, and `why` says so, when the line is not UTF-8 or not a
    JSON object."""
    path = os.path.join(run, LOG)
    if not os.path.exists(path):
        return [], True
    with open(path, "rb") as f:
        data = f.read()
    lines = []
    for number, raw in enumerate(data.split(b"\n"), 1):
        if not raw.strip():
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as error:
            lines.append((number, None, "not UTF-8: %s" % error))
            continue
        try:
            value = json.loads(text)
        except ValueError as error:
            lines.append((number, None, "not JSON: %s" % error))
            continue
        if isinstance(value, dict):
            lines.append((number, value, None))
        else:
            lines.append((number, None, "not a JSON object"))
    return lines, data.endswith(b"\n")


def read(run):
    """Every whole line of the log, and each skipped line or newer type version with its number and cause."""
    records, problems = [], []
    known = types()
    for number, value, why in scan(run)[0]:
        if value is None:
            problems.append((number, why))
            continue
        spec = known.get(value.get("type"))
        version = value.get("type_v")
        if spec and isinstance(version, int) and not isinstance(version, bool) \
                and version > spec["version"]:
            problems.append((number, "type_v %d of %s is newer than the type file, version %d; "
                                     "read with the fields this reader knows"
                             % (version, value["type"], spec["version"])))
        records.append(value)
    return records, problems


def first_line_key(ask):
    """The normalized first line of a question: case, emphasis marks, spacing and closing punctuation
    set aside."""
    lines = str(ask).strip().splitlines()
    text = re.sub(r"[*_`]", "", lines[0] if lines else "")
    return " ".join(text.lower().split()).rstrip(" ?!.:;,")


def same_first_line(records, body):
    """The id of the open question of `records` whose first line equals that of the question `body`, unless
    `body` replaces that question (its field `replaces` names it); else None."""
    if not isinstance(body.get("ask"), str):
        return None
    key = first_line_key(body["ask"])
    open_ids = set(replay(records).open_questions)
    for record in records:
        if (record.get("id") in open_ids and record.get("id") != body.get("replaces")
                and first_line_key(body_of(record).get("ask", "")) == key):
            return record["id"]
    return None


# The six choices of a batch card, in the order of the spec (A batch card holds the six choices), each with the
# `output` that a keep of it gives on the `confirm`; `drop` gives none. `context-print batch` prints the card and
# `context-inbox` reads its answer, so both take the card from here.
BATCH_PICKS = {"keep as it is": "none", "keep, and make it a rule": "rule",
               "keep, and make it a check": "check", "keep, and make it a decision record": "decision-record",
               "keep, and make it a glossary term": "glossary-term", "drop": None}
BATCH_CHOICES = tuple(BATCH_PICKS)
# The line of the card of an `unsure` proposal: none of the six choices names a type.
BATCH_UNSURE_LINE = "The type is not set: your own words set the type, such as `a decision`."


def batch_first_line(kind, summary):
    """The first line of the batch card of a proposal of type `kind`, which the reader of the answer matches."""
    return "Keep this as a %s: %s?" % (kind, " ".join(str(summary or "").split()))


class State:
    """What a replay of a log gives. Each list holds record ids in log order, each map a newest value by id.

    Besides `states`, `waiting`, `named` and `replaced_by`, it holds each list and each map that a replay
    rule of a loaded type file names."""

    def __init__(self, known):
        self.states = {}       # record id -> the newest state word a status set on it
        self.waiting = []      # ids of the records that wait for a record of the type their type file names
        self.named = {}        # record id -> {type name -> the records of that type that name it, in log order}
        self.replaced_by = {}  # record id -> the id of the newest record that replaces it
        for spec in known.values():
            for rule in spec.get("replay") or []:
                setattr(self, rule["map"] if rule["rule"] == "chain" else rule["list"],
                        {} if rule["rule"] == "chain" else [])


def _label(record, fields):
    """The first of the fields that the body of a record sets; a list of strings counts as the set of its items."""
    body = body_of(record)
    for name in fields:
        if body.get(name):
            value = body[name]
            return frozenset(value) if isinstance(value, list) and all(isinstance(x, str) for x in value) else value
    return None


def _rule_open(state, record, rule, by_id, root):
    """Open until a record of a type in `until` names it, a status in `states` sets, or (`replaced`) a later
    record of its type replaces it."""
    ident = record.get("id")
    named = state.named.get(ident, {})
    if any(kind in named for kind in rule.get("until") or []):
        return
    if state.states.get(ident) in (rule.get("states") or []):
        return
    if rule.get("replaced") and ident in state.replaced_by:
        return
    getattr(state, rule["list"]).append(ident)


def _rule_lacks(state, record, rule, by_id, root):
    """The newest record of type `of` that names it is `by` that party, differs in `field` from this
    record's `differs_from` and leaves `lacks` empty: one field, or a list of fields of which any one
    set meets the need."""
    named = state.named.get(record.get("id"), {}).get(rule["of"], [])
    if not named:
        return
    newest = named[-1]
    body = body_of(newest)
    wanted = body_of(record).get(rule["differs_from"])
    picked = body.get(rule["field"])
    meets = rule["lacks"] if isinstance(rule["lacks"], list) else [rule["lacks"]]
    if newest.get("by") == rule["by"] and wanted and picked and picked != wanted \
            and not any(body.get(name) for name in meets):
        getattr(state, rule["list"]).append(record.get("id"))


def _rule_second_look(state, record, rule, by_id, root):
    """The record its `link` names was replaced, and the newest replacement was settled by a record of
    type `settled_by` with another label than the replaced one had."""
    ident = record.get("id")
    if state.states.get(ident) in (rule.get("states") or []):
        return
    if rule.get("replaced") and ident in state.replaced_by:
        return
    opened = body_of(record).get(rule["link"])
    if not isinstance(opened, str) or opened not in by_id or opened not in state.replaced_by:
        return
    latest, seen = opened, set()
    while latest in state.replaced_by and latest not in seen:
        seen.add(latest)
        latest = state.replaced_by[latest]
    settled = state.named.get(latest, {}).get(rule["settled_by"], [])
    if latest == opened or not settled:
        return
    before = [_label(r, rule["label"]) for r in state.named.get(opened, {}).get(rule["settled_by"], [])]
    if not before or _label(settled[-1], rule["label"]) != before[-1]:
        getattr(state, rule["list"]).append(ident)


def _rule_chain(state, record, rule, by_id, root):
    """The map at the first record of its chain takes the value of `field`."""
    body = body_of(record)
    if rule["field"] in body:
        ident = record.get("id")
        getattr(state, rule["map"])[root.get(ident, ident)] = body[rule["field"]]


RULES = {"open": _rule_open, "lacks": _rule_lacks, "second_look": _rule_second_look,
         "chain": _rule_chain}


def replay(records):
    """The state of a run by the rules of How a record changes, from its lines in order.

    The rules come from the type files: the state words of a status, the types a record waits for, the
    field that replaces a record, and the replay rules that fill each list and map. Nothing is stored:
    the second look and every list come from the links of the records."""
    known = types()
    by_id = {}
    for record in records:
        if isinstance(record.get("id"), str):
            by_id[record["id"]] = record
    state = State(known)
    root = {}  # id -> the first record of the chain of records of its type that name each other
    for record in records:
        ident, type_name = record.get("id"), record.get("type")
        about = [a for a in (record.get("about") or []) if isinstance(a, str)]
        body = body_of(record)
        spec = known.get(type_name) or {}
        for target in dict.fromkeys(about):
            state.named.setdefault(target, {}).setdefault(type_name, []).append(record)
        if spec.get("state_field") and not body.get(spec.get("part_field", "")):
            word = body.get(spec["state_field"])
            for target in about:
                listed = known.get(by_id.get(target, {}).get("type"), {}).get("states", [])
                if isinstance(word, str) and word in listed:
                    state.states[target] = word
        replaces = body.get(spec["replace_field"]) if spec.get("replace_field") else None
        # A record replaces a record of any type that can be replaced: a question replaces a decision
        # when a choice of the agent turns out to be the owner's, and a decision replaces a question.
        if (isinstance(replaces, str) and replaces in by_id
                and (known.get(by_id[replaces].get("type")) or {}).get("replace_field")):
            state.replaced_by[replaces] = ident
        for target in about:
            if target in by_id and by_id[target].get("type") == type_name:
                root[ident] = root.get(target, target)
                break
    for record in records:
        spec = known.get(record.get("type"))
        if not spec:
            continue
        ident = record.get("id")
        if spec.get("waits_for") and spec["waits_for"] not in state.named.get(ident, ()):
            state.waiting.append(ident)
        for rule in spec.get("replay") or []:
            RULES[rule["rule"]](state, record, rule, by_id, root)
    return state


class ModelOff(Exception):
    """No model command to run."""


def _newest_run_record(run):
    """The newest record of a type that holds the events of a run (a `run` key of its type file), by `at`
    and then by place in the log, with the field that holds its session id, or None."""
    known = types()
    newest, field = None, None
    for record in read(run)[0]:
        rule = (known.get(record.get("type")) or {}).get("run")
        if rule and (newest is None or str(record.get("at", "")) >= str(newest.get("at", ""))):
            newest, field = record, rule.get("session")
    return newest, field


def run_of_session(project_runs, session):
    """The run folder whose newest event names the session, or None. When several do, the one whose
    event has the newest `at`; of equal times, the first given."""
    found, found_at = None, None
    for run in project_runs:
        newest, field = _newest_run_record(run)
        if newest is not None and field and body_of(newest).get(field) == session:
            at = str(newest.get("at", ""))
            if found is None or at > found_at:
                found, found_at = run, at
    return found


def model(prompt, text):
    """One call of the model command: the prompt and the text go on standard input, with no shell."""
    command = os.environ.get("CONTEXT_MODEL")
    default = not command
    if default:
        if shutil.which("claude") is None:
            raise ModelOff("no CONTEXT_MODEL and no claude on the PATH")
        command = DEFAULT_MODEL
    words = shlex.split(command)
    if not words:
        raise ModelOff("CONTEXT_MODEL holds no command")
    try:
        done = subprocess.run(words, input="%s\n\n%s" % (prompt, text), capture_output=True,
                              text=True, encoding="utf-8", check=True)
    except FileNotFoundError as error:
        raise ModelOff("model command not found: %s" % words[0]) from error
    out = done.stdout
    if default:
        try:
            value = json.loads(out)
        except ValueError:
            return out
        if isinstance(value, dict) and isinstance(value.get("result"), str):
            return value["result"]
    return out
