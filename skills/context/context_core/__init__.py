"""The core library of the context log: the record envelope, the type files, append and read."""
import datetime
import json
import os
import secrets

import yaml

ENVELOPE_VERSION = 1
LOG = "log.jsonl"
TYPES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "types")
_ALPHABET = "abcdefghijklmnopqrstuvwxyz234567"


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


def _new_id():
    return "r-" + "".join(secrets.choice(_ALPHABET) for _ in range(12))


def append(run, type, body, *, by, phase=None, source=None, about=(), at=None):
    """Append one record to the log of a run folder and return it."""
    spec = types().get(type)
    if spec is None:
        raise Refused("unknown type: %s" % type)
    now = at or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    record = {
        "v": ENVELOPE_VERSION,
        "id": _new_id(),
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
    line = json.dumps(record, ensure_ascii=False) + "\n"
    with open(os.path.join(run, LOG), "a", encoding="utf-8") as f:
        f.write(line)
        f.flush()
        os.fsync(f.fileno())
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
