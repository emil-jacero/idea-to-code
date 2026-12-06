"""The ledger tool: the one writer of the question ledger (questions.yaml) of a run.

Run it by its path: python3 skills/ledger/ledger.py <command> --run <run folder> ...
Exit codes: 0 done, 1 a refusal or a failed check, 2 a wrong call or a missing file.
Needs python3 and PyYAML.
"""

import argparse
import fcntl
import hashlib
import os
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

import yaml

LEDGER_NAME = "questions.yaml"
HASH_NAME = "questions.yaml.sha256"
LOCK_NAME = ".ledger.lock"

PHASES = ("explore", "propose", "build", "verify")
SCOPES = ("product", "architecture", "program-design", "flow")
KINDS = ("question", "choice")
STATUSES = ("open", "settled", "dropped", "replaced")
TYPES = ("decision",)
LEADS_TO = ("adr", "glossary", "guide", "idea", "none")
BYS = ("owner", "delegated", "agent", "rule")

# The key order of the form (skills/grilling/LEDGER.md), with `type` after `id` and `why`
# in the answer. A key that the form does not know goes last, in its own order.
TOP_ORDER = ("idea", "idea_history", "claims", "entries")
CLAIM_ORDER = ("claim", "mark", "source", "read_at")
ENTRY_ORDER = (
    "id", "type", "phase", "scope", "kind", "status", "opened_by", "replaces", "asked",
    "question", "options", "recommended", "reason", "predicted_answer", "predicted_outcome",
    "answer", "thoughts", "evidence", "leads_to", "observed",
)
ASKED_IN_ORDER = ("via", "message", "key")
ANSWER_ORDER = ("choice", "text", "why", "by", "rule", "at")


class Refusal(Exception):
    """The command is refused or the ledger failed: exit 1."""


class Missing(Exception):
    """A file the command needs is missing: exit 2."""


# ---------------------------------------------------------------------------
# The clock

def now():
    """The time as YYYY-MM-DDTHH:MM:SSZ. The variable LEDGER_NOW overrides the clock."""
    override = os.environ.get("LEDGER_NOW")
    if override:
        return override
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# The strict dump

class Quoted(str):
    """A text value: dumped in double quotes."""


class StrictDumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


StrictDumper.add_representer(
    Quoted, lambda dumper, data: dumper.represent_scalar("tag:yaml.org,2002:str", str(data), style='"')
)


def to_text(value):
    """A time that the parser made into a date or a datetime goes back to its text."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(value, date):
        return value.isoformat()
    return value


def ordered(mapping, order):
    first = {k: mapping[k] for k in order if k in mapping}
    rest = {k: v for k, v in mapping.items() if k not in first}
    return {**first, **rest}


def normalize(data):
    """The ledger in the strict form: same entries and values, `type` and `why` added."""
    data = {k: v for k, v in data.items()}
    data.setdefault("idea_history", [])
    data["idea_history"] = [to_text(v) for v in (data["idea_history"] or [])]
    data["claims"] = [ordered(c, CLAIM_ORDER) for c in (data.get("claims") or [])]
    entries = []
    for entry in data.get("entries") or []:
        entry = dict(entry)
        entry.setdefault("type", "decision")
        if isinstance(entry.get("options"), dict):
            # The old form let `b: No` parse as a boolean: an option is always text.
            entry["options"] = {
                str(k): ("Yes" if v is True else "No" if v is False else v)
                for k, v in entry["options"].items()
            }
        if isinstance(entry.get("answer"), dict):
            entry["answer"] = ordered({**entry["answer"]}, ANSWER_ORDER)
            entry["answer"].setdefault("why", None)
            entry["answer"] = ordered(entry["answer"], ANSWER_ORDER)
        if isinstance(entry.get("asked_in"), dict):
            entry["asked_in"] = ordered(entry["asked_in"], ASKED_IN_ORDER)
        entries.append(ordered(entry, ENTRY_ORDER))
    data["entries"] = entries
    return ordered(data, TOP_ORDER)


def quote_values(value):
    value = to_text(value)
    if isinstance(value, dict):
        return {k: quote_values(v) for k, v in value.items()}
    if isinstance(value, list):
        return [quote_values(v) for v in value]
    if isinstance(value, str):
        return Quoted(value)
    return value


def dump(data):
    return yaml.dump(
        quote_values(normalize(data)),
        Dumper=StrictDumper,
        sort_keys=False,
        default_flow_style=False,
        allow_unicode=True,
        width=10**9,
    )


# ---------------------------------------------------------------------------
# The store

def is_archive(path):
    parts = Path(os.path.abspath(path)).resolve().parts
    return any(parts[i:i + 3] == ("openspec", "changes", "archive") for i in range(len(parts) - 2))


def paths(run):
    run = Path(run)
    return run / LEDGER_NAME, run / HASH_NAME


def load(run):
    ledger, _ = paths(run)
    if not ledger.is_file():
        raise Missing("no ledger: %s" % ledger)
    try:
        data = yaml.safe_load(ledger.read_text(encoding="utf-8"))
    except yaml.YAMLError as err:
        raise Refusal("%s does not parse: %s" % (ledger, err))
    if not isinstance(data, dict):
        raise Refusal("%s is not a ledger: its top level is not a mapping" % ledger)
    return data


class Locked:
    """The lock of a run folder: a lock file and fcntl keep two writers apart."""

    def __init__(self, run):
        self.run = Path(run)

    def __enter__(self):
        if not self.run.is_dir():
            raise Missing("no run folder: %s" % self.run)
        self.handle = open(self.run / LOCK_NAME, "a")
        fcntl.flock(self.handle, fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        fcntl.flock(self.handle, fcntl.LOCK_UN)
        self.handle.close()


def write_ledger(run, data):
    """Dump, write a temp file, rename it over the ledger, parse it again, write the hash."""
    ledger, hash_file = paths(run)
    text = dump(data)
    if yaml.safe_load(text) is None:
        raise Refusal("the dump of the ledger does not parse; nothing written")
    fd, temp = tempfile.mkstemp(prefix=".questions-", suffix=".tmp", dir=str(ledger.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        yaml.safe_load(Path(temp).read_text(encoding="utf-8"))
        os.replace(temp, ledger)
    except BaseException:
        if os.path.exists(temp):
            os.unlink(temp)
        raise
    yaml.safe_load(ledger.read_text(encoding="utf-8"))
    digest = hashlib.sha256(ledger.read_bytes()).hexdigest()
    hash_file.write_text(digest + "\n", encoding="utf-8")


def refuse_archive(run):
    if is_archive(run):
        raise Refusal("%s is under openspec/changes/archive/: an archived ledger is never changed" % run)


# ---------------------------------------------------------------------------
# The commands

def cmd_init(args):
    refuse_archive(args.run)
    ledger, _ = paths(args.run)
    Path(args.run).mkdir(parents=True, exist_ok=True)
    with Locked(args.run):
        if ledger.exists():
            raise Refusal("%s exists: init does not replace a ledger" % ledger)
        write_ledger(args.run, {"idea": args.idea, "idea_history": [], "claims": [], "entries": []})
    print("created %s" % ledger)
    return 0


def git_head():
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        raise Refusal("claim add needs a git checkout with a commit: git rev-parse --short HEAD failed")
    return result.stdout.strip()


def cmd_claim_add(args):
    refuse_archive(args.run)
    mark = {"true": True, "false": False, "open": "open"}[args.mark]
    with Locked(args.run):
        data = load(args.run)
        read_at = git_head()
        data.setdefault("claims", [])
        data["claims"] = list(data["claims"] or []) + [
            {"claim": args.claim, "mark": mark, "source": args.source, "read_at": read_at}
        ]
        write_ledger(args.run, data)
    print("added claim: %s" % args.claim)
    return 0


def cmd_check(args):
    ledger, hash_file = paths(args.run)
    data = load(args.run)
    failures, warnings = [], []

    if not hash_file.is_file():
        failures.append("the hash file %s is missing" % HASH_NAME)
    else:
        words = hash_file.read_text(encoding="utf-8").split()
        digest = hashlib.sha256(ledger.read_bytes()).hexdigest()
        if not words or words[0].lower() != digest:
            failures.append("%s changed outside the tool: it does not match %s" % (LEDGER_NAME, HASH_NAME))

    entries = data.get("entries") or []
    ids = [e.get("id") for e in entries if isinstance(e, dict)]
    seen = set()
    for entry_id in ids:
        if entry_id in seen:
            failures.append("dup: the id %s stands more than once" % entry_id)
        seen.add(entry_id)
    replaced_by = {e.get("replaces") for e in entries if isinstance(e, dict)}

    def enum(entry, key, allowed):
        if entry.get(key) not in allowed:
            failures.append(
                "entry %s: %s %r is not one of %s" % (entry.get("id"), key, entry.get(key), ", ".join(allowed))
            )

    for entry in entries:
        if not isinstance(entry, dict):
            failures.append("an entry is not a mapping")
            continue
        eid = entry.get("id")
        enum(entry, "phase", PHASES)
        enum(entry, "scope", SCOPES)
        enum(entry, "kind", KINDS)
        enum(entry, "status", STATUSES)
        if entry.get("type") not in TYPES:
            failures.append(
                "entry %s: type %r is not accepted; the accepted type is decision" % (eid, entry.get("type"))
            )
        enum(entry, "leads_to", LEADS_TO)
        for key in ("opened_by", "replaces"):
            if entry.get(key) is not None and entry[key] not in seen:
                failures.append("entry %s: %s names %s, which is no entry" % (eid, key, entry[key]))
        status, answer = entry.get("status"), entry.get("answer")
        if status == "replaced" and eid not in replaced_by:
            failures.append("orphan: entry %s is replaced and no entry replaces it" % eid)
        if status == "open" and answer is not None:
            failures.append("entry %s: status open holds an answer" % eid)
        if status == "settled" and not isinstance(answer, dict):
            failures.append("entry %s: status settled holds no answer" % eid)
        if status == "dropped" and answer is not None:
            failures.append("entry %s: status dropped holds an answer; only an open entry is dropped" % eid)
        if isinstance(answer, dict):
            at, asked = to_text(answer.get("at")), to_text(entry.get("asked"))
            if at and asked and str(at) < str(asked):
                failures.append("entry %s: the answer time %s is earlier than the time asked %s" % (eid, at, asked))
            if answer.get("by") not in BYS:
                failures.append("entry %s: answer by %r is not one of %s" % (eid, answer.get("by"), ", ".join(BYS)))
            if answer.get("by") == "rule" and not answer.get("rule"):
                failures.append("entry %s: answer by rule holds no rule" % eid)
            if answer.get("by") == "owner" and not answer.get("why"):
                warnings.append("entry %s: the owner answer holds no why" % eid)
        if entry.get("kind") == "question":
            replacing_late = entry.get("phase") in ("build", "verify") and entry.get("replaces") is not None
            if not replacing_late and (entry.get("predicted_answer") is None or entry.get("predicted_outcome") is None):
                warnings.append("entry %s: a prediction is missing" % eid)
        if "evidence" not in entry:
            warnings.append("entry %s: the evidence key is missing" % eid)

    for warning in warnings:
        print("warning: %s" % warning)
    if failures:
        for failure in failures:
            print("fail: %s" % failure)
        return 1
    print("The ledger is sound (%d warning%s)." % (len(warnings), "" if len(warnings) == 1 else "s"))
    return 0


# ---------------------------------------------------------------------------
# The command line

class Parser(argparse.ArgumentParser):
    """argparse with exit 2 on a wrong call, which is its default; it writes no file."""


def build_parser():
    parser = Parser(prog="ledger.py", description="The writer of the question ledger of a run.")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)

    def run_option(sub):
        sub.add_argument("--run", required=True, help="the run folder that holds %s" % LEDGER_NAME)

    sub = commands.add_parser("init", help="create a new ledger")
    run_option(sub)
    sub.add_argument("--idea", required=True, help="the idea, in its current wording")
    sub.set_defaults(func=cmd_init)

    claim = commands.add_parser("claim", help="write the claims of the ledger")
    claim_commands = claim.add_subparsers(dest="claim_command", required=True, parser_class=Parser)
    sub = claim_commands.add_parser("add", help="add a claim with the commit of the checkout")
    run_option(sub)
    sub.add_argument("--claim", required=True, help="the text of the claim")
    sub.add_argument("--mark", required=True, choices=("true", "false", "open"), help="the mark of the lookup")
    sub.add_argument("--source", required=True, help="a file and a line, or the folder of a side step")
    sub.set_defaults(func=cmd_claim_add)

    sub = commands.add_parser("check", help="check the ledger, its hash and its history")
    run_option(sub)
    sub.set_defaults(func=cmd_check)
    return parser


def run_cli(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except Missing as err:
        print("error: %s" % err, file=sys.stderr)
        return 2
    except Refusal as err:
        print("refused: %s" % err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(run_cli())
