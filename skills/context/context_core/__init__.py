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


def append(run, type, body, *, by, phase=None, source=None, about=(), at=None):
    """Append one record to the log of a run folder and return it."""
    spec = types().get(type)
    if spec is None:
        raise Refused("unknown type: %s" % type)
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
        "source": source or "tool:context-record",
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
