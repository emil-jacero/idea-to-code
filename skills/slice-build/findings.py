#!/usr/bin/env python3
"""The verify record tool of the Idea to Code flow: the passes and findings of a verify run.

`findings.py pass --change <name> --base <branch> --rules <openspec/verify.md|none>` starts the
next pass and prints `pass <n> <full|scoped> <from>..<to>`. Pass 1 is full from
`git merge-base <branch> HEAD`; `to` is `HEAD`. A later pass is full, from the same merge base,
when the last full pass holds at least `repo.verify.full_pass_at` records of the kind `finding`
(3 when `i2c.yaml` names no such key); otherwise it is scoped, from the `to` commit of the pass
before. Leads, items outside the change and answered records do not count.

`findings.py add --change <name> --pass <n> --check <check> --kind
<finding|lead|outside|answered> --why <one sentence> [--where <path>:<line>[-<line>]]
[--cites <text>] [--plain <text>|--plain-file <path>] [--introduced-by <commit>] [--type <security|code|test|docs>]
[--thread-id <id>] [--thread-name <name>]` writes one record and prints its id, `F<n>`. A finding
needs `--cites`: the rule, the requirement, the scenario, the CWE id or the answer that it breaks.
A finding also needs a plain explanation, from `--plain <text>` or `--plain-file <path>` (the text
of the file): what is wrong and why it matters, for a reader who has not seen the code. The record
keeps it as the field `plain`. A lead and an outside item get one too, and only a finding needs one. The call is
refused, with exit 2 and nothing written, for a finding with none, and on a record of any kind
for an empty one, one equal to its `--why`, both options at once, and a file that cannot be read (the line names the path). A record
from before this field holds no `plain`; `report` and `set` work on it as before.
Each kind but `answered` needs `--where`, except a finding of the check `host_check` or `merge`,
which needs none. A lead and an outside item need `--where` too, also under those two checks,
because their debt entry holds the place; they need `--type`, and the call also adds a debt entry
with `debt.py add`, at the `to` commit of the pass, with the thread that the call gave, and prints its id, `D<n>`, after the id of
the record. The thread is the thread of the run in the Inbox; it goes to the debt entry only, and
`findings.yaml` holds no thread.

`findings.py done --change <name> --pass <n> --check <check> [--note <line>]` marks a check as run
on the pass; a note is printed at the end of the report.

`findings.py set --change <name> --id <F<n>> [--route <fix|test-first|owner|past-commit|docs|merge>]
[--outcome <fixed|kept|answered|open>] [--type <security|code|test|docs>] [--thread-id <id>]
[--thread-name <name>]` writes the route or the outcome of the record that `--id` names, as given,
and no other field but `debt`. The outcome
`kept` needs `--type` and a record with a place, and adds a debt entry at the place of the record
and the `to` commit of its pass, with the thread that the call gave, as `add` does for a lead; the
record's `debt` holds its id, which the call prints. A route and the other outcomes add no entry.

`findings.py report --change <name> --pass <n>` prints the report of the pass in Markdown: the
three first lines, `## Findings` with one section per check that ran, `## Open from earlier
passes`, `## Leads`, `## Outside the change`, `## Answered`, then the notes. `## Open from earlier
passes` lists each record of the kind `finding` of an earlier pass whose outcome is empty or
`open`, in the line form of a finding with `From pass <n>, to <commit>.` at its end: the pass of
the record and the full `to` commit of that pass. It says `None.` with no such record.

`findings.py explain --change <name> --pass <n>` prints the explained file of the pass in Markdown, from
the records, and writes no file. It opens with the three first lines of the report. Then each finding
of the pass stands under a heading `### <id>: <its check in plain words>`, with its plain explanation
(the one-sentence why of a record from before the field `plain`), the code lines of its place, a
plain sentence on its route or outcome (the route `docs` says that a docs writer corrects it in the
fix round), and the line of the record as `report` prints it. After the findings come one line of the
checks that ran with no finding, `## Open findings of earlier passes` (each with its explanation and
the code lines of its place at the last commit of its own pass), `## Leads`, `## Outside the change`,
`## Answered`, and the notes; a group with no record is left out. The code lines of a place are the
cited lines with three lines before and after, each with its number, read with git from the `to`
commit of the pass of the record, never from the working tree; at most forty, with a note that the
rest is left out; in one fence of backticks longer than any run of backticks in the lines. A place
whose path is absolute, leaves the repo with `..`, names no file of that commit (a folder included)
or names a line that the file does not hold prints one sentence that the lines could not be read and
no line of any file; that is no error, and the exit is 0. An unknown pass is refused with exit 2 and
nothing on standard output.

`findings.py docs --change <name> --base <branch>` runs the docs checks by machine. It reads, writes
no file and takes no lock. It prints one line per hit, `<path>:<line>: retired name <name>` or
`<path>:<line>: link to removed <target>`, and exits 1 with a hit, 0 with none. The retired names
and the removed docs come from the `## Docs` section of the design of the change and from the docs
that the diff from the merge base deletes; the living docs are the tracked text files of the repo
but the archive of changes, the ADR folder (`repo.adr_folder`), `CHANGELOG.md`, the change folder,
each top-level spec that a delta of the change names and each file that matches a pattern of
`repo.commands.test_files` in `i2c.yaml` (matched as `runner.py` matches the test files of a tests
commit; a repo with no such key leaves no file out as a test file).

The checks that `--check` takes are the twenty-three of CHECKS below. `result_gate` is the
check of the owner. The last two, `host_check` (a red check of the host) and `merge` (a conflict
with the default branch), are the checks of Ship, a group of their own: a finding of them needs no
place, and a lead or an item outside the change of them needs one. Which changes that the owner asks for at the result gate become such a record,
and how the session writes it, are in The rounds of `skills/slice-build/FIX-ROUND.md`.

The file is `openspec/changes/<name>/findings.yaml`. The tool runs inside the repo, from any folder
of it. Each command refuses a `--change` that is no plain name of a change (an empty value, `.`,
`..`, a value with a path separator, an absolute path), with exit 2 and nothing written.

Each write of the file holds a lock and reads the file under it, so records written at once are
all kept.

Exit codes: 0 done; 1 a write that failed, or `docs` with a hit; 2 a refusal. Each failure and refusal is one line on
stderr that starts with `findings:`, with nothing written.
"""

import argparse
import contextlib
import os
import posixpath
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

import debt
import runner

try:
    import fcntl
except ImportError:  # no lock on a system without fcntl
    fcntl = None

ROUTES = ("fix", "test-first", "owner", "past-commit", "docs", "merge")
OUTCOMES = ("fixed", "kept", "answered", "open")
KINDS = ("finding", "lead", "outside", "answered")
MECHANICAL = ("test", "check", "slice_check", "test_lock", "doc_examples", "retired_name",
              "removed_link", "scenario_line", "fails_when_line", "libraries", "past_commits")
READING = ("code_review", "smell", "unasked", "docs", "adr", "decisions", "verify_rules",
           "openspec", "leads")
OWNER = ("result_gate",)
SHIP = ("host_check", "merge")
CHECKS = MECHANICAL + READING + OWNER + SHIP
NO_PLACE = SHIP  # a finding of these checks needs no place; a lead or an outside item still does
RULES = ("openspec/verify.md", "none")
PLACE = re.compile(r"^[^:\s][^:]*:\d+(-\d+)?$")
FILE_NAME = "findings.yaml"
LOCK_NAME = "i2c-findings.lock"
DEFAULT_FULL_PASS_AT = 3


class Refusal(Exception):
    """A request that the tool refuses: exit 2, nothing written."""


class Failure(Exception):
    """A read or a write that failed: exit 1."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal(message)


def build_parser():
    parser = Parser(prog="findings.py", description="Record the passes and findings of verify.")
    sub = parser.add_subparsers(dest="command", parser_class=Parser)
    start = sub.add_parser("pass", help="start the next pass and print its line")
    start.add_argument("--change", required=True)
    start.add_argument("--base", required=True, help="the default branch")
    start.add_argument("--rules", required=True, help="|".join(RULES))
    add = sub.add_parser("add", help="write one record and print its id")
    add.add_argument("--change", required=True)
    add.add_argument("--pass", dest="pass_number", required=True, type=int)
    add.add_argument("--check", required=True, help="one of the twenty-three checks")
    add.add_argument("--kind", required=True, help="|".join(KINDS))
    add.add_argument("--why", required=True, help="one sentence")
    add.add_argument("--where", help="<path>:<line>[-<line>]")
    add.add_argument("--cites", help="what the finding breaks")
    add.add_argument("--plain", help="what is wrong and why it matters, for a reader who has not "
                                     "seen the code")
    add.add_argument("--plain-file", dest="plain_file", help="a text file that holds the plain "
                                                             "explanation")
    add.add_argument("--introduced-by", dest="introduced_by", help="the commit that brought it in")
    add.add_argument("--type", dest="debt_type", help="|".join(debt.TYPES))
    add.add_argument("--thread-id", dest="thread_id", help="the id of the thread of the run")
    add.add_argument("--thread-name", dest="thread_name", help="the name of the thread of the run")
    done = sub.add_parser("done", help="mark a check as run on a pass")
    done.add_argument("--change", required=True)
    done.add_argument("--pass", dest="pass_number", required=True, type=int)
    done.add_argument("--check", required=True, help="one of the twenty-three checks")
    done.add_argument("--note", help="a line for the end of the report")
    setter = sub.add_parser("set", help="write the route or the outcome of a record")
    setter.add_argument("--change", required=True)
    setter.add_argument("--id", dest="record_id", required=True, help="F<n>")
    setter.add_argument("--route", help="|".join(ROUTES))
    setter.add_argument("--outcome", help="|".join(OUTCOMES))
    setter.add_argument("--type", dest="debt_type", help="|".join(debt.TYPES))
    setter.add_argument("--thread-id", dest="thread_id", help="the id of the thread of the run")
    setter.add_argument("--thread-name", dest="thread_name",
                        help="the name of the thread of the run")
    report = sub.add_parser("report", help="print the report of a pass")
    report.add_argument("--change", required=True)
    report.add_argument("--pass", dest="pass_number", required=True, type=int)
    explain = sub.add_parser("explain", help="print the explained file of a pass")
    explain.add_argument("--change", required=True)
    explain.add_argument("--pass", dest="pass_number", required=True, type=int)
    docs = sub.add_parser("docs", help="the docs checks by machine: print each hit")
    docs.add_argument("--change", required=True)
    docs.add_argument("--base", required=True, help="the default branch")
    return parser


def git(root, *args):
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if done.returncode != 0:
        raise Refusal("git %s failed: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout.strip()


def repo_root():
    return Path(git(os.getcwd(), "rev-parse", "--show-toplevel"))


def plain_change(change):
    """Refuse a `--change` that names more than a folder of `openspec/changes/`."""
    if (not change or change in (".", "..") or Path(change).name != change
            or "/" in change or "\\" in change or os.sep in change):
        raise Refusal("--change %r is no plain name of a change" % change)


def file_of(root, change):
    folder = root / "openspec" / "changes" / change
    if not folder.is_dir():
        raise Refusal("no change folder %s" % folder.relative_to(root))
    return folder / FILE_NAME


def load(path):
    if not path.is_file():
        return {"passes": [], "findings": []}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as err:
        raise Failure("cannot read %s: %s" % (path.name, err))
    if not isinstance(data, dict):
        raise Failure("%s holds no mapping" % path.name)
    data.setdefault("passes", [])
    data.setdefault("findings", [])
    return data


def save(path, data):
    """Write the whole file or nothing: a temporary file, then a rename."""
    temp = None
    try:
        handle, temp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp",
                                        dir=str(path.parent))
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            yaml.safe_dump(data, out, sort_keys=False, allow_unicode=True)
        os.replace(temp, path)
    except OSError as err:
        if temp:
            try:
                os.unlink(temp)
            except OSError:
                pass
        raise Failure("cannot write %s: %s" % (path.name, err))


@contextlib.contextmanager
def locked(root):
    """Hold the lock of the records: a lock file in the git folder, so `git status` shows
    nothing. Each write reads the file under the lock."""
    handle = None
    try:
        lock = Path(git(root, "rev-parse", "--git-path", LOCK_NAME))
        lock = lock if lock.is_absolute() else root / lock
        handle = os.open(str(lock), os.O_RDWR | os.O_CREAT, 0o644)
        if fcntl:
            fcntl.flock(handle, fcntl.LOCK_EX)
    except OSError as err:
        if handle is not None:
            os.close(handle)
        raise Failure("cannot lock the records: %s" % err)
    try:
        yield
    finally:
        os.close(handle)


def full_pass_at(root):
    """`repo.verify.full_pass_at` of i2c.yaml at the root of the repo; 3 when it is absent. The
    value is not validated here: the config check does that."""
    try:
        data = yaml.safe_load((root / "i2c.yaml").read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return DEFAULT_FULL_PASS_AT
    for key in ("repo", "verify", "full_pass_at"):
        data = data.get(key) if isinstance(data, dict) else None
    if isinstance(data, int) and not isinstance(data, bool):
        return data
    return DEFAULT_FULL_PASS_AT


def check_name(check):
    if check not in CHECKS:
        raise Refusal("--check %r is not one of: %s" % (check, ", ".join(CHECKS)))


def find_pass(data, number):
    for entry in data["passes"]:
        if entry.get("number") == number:
            return entry
    raise Refusal("the change holds no pass %d" % number)


def start_pass(root, change, base, rules):
    if rules not in RULES:
        raise Refusal("--rules is one of %s" % ", ".join(RULES))
    path = file_of(root, change)
    with locked(root):
        data = load(path)
        merge_base = git(root, "merge-base", base, "HEAD")
        head = git(root, "rev-parse", "HEAD")
        number = len(data["passes"]) + 1
        kind, first = "full", merge_base
        if data["passes"]:
            fulls = [p for p in data["passes"] if p.get("kind") == "full"]
            counted = [r for r in data["findings"]
                       if fulls and r.get("pass") == fulls[-1].get("number")
                       and r.get("kind") == "finding"]
            if len(counted) < full_pass_at(root):
                kind, first = "scoped", data["passes"][-1]["to"]
        data["passes"].append({
            "number": number, "kind": kind, "base": base, "rules": rules, "from": first,
            "to": head, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "ran": [], "notes": [],
        })
        save(path, data)
    print("pass %d %s %s..%s" % (number, kind, first, head))


def plain_text(args):
    """The plain explanation of `add`, from `--plain` or `--plain-file`; None when neither is
    given. Refuses both at once, a file that cannot be read, an empty text and a text equal to
    the why."""
    if args.plain is not None and args.plain_file is not None:
        raise Refusal("give --plain or --plain-file, not both")
    text = args.plain
    if args.plain_file is not None:
        try:
            text = Path(args.plain_file).read_text(encoding="utf-8")
        except (OSError, ValueError) as err:  # a missing file, a folder, a text that is no UTF-8
            raise Refusal("--plain-file %s cannot be read: %s" % (args.plain_file, err))
    if text is None:
        return None
    text = text.strip()
    if not text:
        raise Refusal("the plain explanation is empty")
    if text == args.why.strip():
        raise Refusal("the plain explanation repeats the why: say what is wrong and why it "
                      "matters, for a reader who has not seen the code")
    return text


def add_record(root, args):
    check_name(args.check)
    if args.kind not in KINDS:
        raise Refusal("--kind is one of %s" % ", ".join(KINDS))
    if not args.why.strip():
        raise Refusal("a record needs a why")
    if args.kind == "finding" and not (args.cites or "").strip():
        raise Refusal("a finding needs --cites: the rule or requirement that it breaks")
    plain = plain_text(args)
    if args.kind == "finding" and plain is None:
        raise Refusal("a finding needs a plain explanation: --plain <text> or --plain-file <path>")
    if args.kind != "answered" and not args.where and args.check not in NO_PLACE:
        raise Refusal("a record needs --where <path>:<line>[-<line>]")
    if args.where is not None and not PLACE.match(args.where):
        raise Refusal("a place needs a line: --where <path>:<line>[-<line>]")
    makes_debt = args.kind in ("lead", "outside")
    if makes_debt and not args.where:
        raise Refusal("a %s needs --where <path>:<line>[-<line>]: its debt entry holds the place"
                      % args.kind)
    if makes_debt and args.debt_type not in debt.TYPES:
        raise Refusal("a %s needs --type, one of %s" % (args.kind, ", ".join(debt.TYPES)))
    if args.debt_type is not None and args.debt_type not in debt.TYPES:
        raise Refusal("--type is one of %s" % ", ".join(debt.TYPES))
    path = file_of(root, args.change)
    # The lock is held across the debt call, so a record and its entry name each other.
    with locked(root):
        data = load(path)
        current = find_pass(data, args.pass_number)
        numbers = [int(m.group(1)) for r in data["findings"]
                   for m in [re.fullmatch(r"F(\d+)", str(r.get("id", "")))] if m]
        record_id = "F%d" % (max(numbers + [0]) + 1)
        debt_id = None
        if makes_debt:
            try:
                debt_id = debt.add_entry(root, args.debt_type, args.why, args.where, args.why,
                                         current["to"], args.change, args.pass_number,
                                         args.check, record_id, args.thread_id, args.thread_name)
            except debt.Refusal as err:
                raise Refusal(str(err))
            except debt.Failure as err:
                raise Failure(str(err))
        record = {
            "id": record_id, "pass": args.pass_number, "check": args.check, "kind": args.kind,
            "cites": args.cites, "why": args.why, "where": args.where,
            "introduced_by": args.introduced_by, "type": args.debt_type, "route": None,
            "outcome": None, "debt": debt_id,
        }
        if plain is not None:
            record["plain"] = plain
        data["findings"].append(record)
        save(path, data)
    print(record_id + (" " + debt_id if debt_id else ""))


def set_record(root, args):
    if args.route is None and args.outcome is None:
        raise Refusal("set needs --route or --outcome")
    if args.route is not None and args.route not in ROUTES:
        raise Refusal("--route is one of %s" % ", ".join(ROUTES))
    if args.outcome is not None and args.outcome not in OUTCOMES:
        raise Refusal("--outcome is one of %s" % ", ".join(OUTCOMES))
    keeps = args.outcome == "kept"
    if (keeps or args.debt_type is not None) and args.debt_type not in debt.TYPES:
        raise Refusal("%s needs --type, one of %s"
                      % ("the outcome kept" if keeps else "--type", ", ".join(debt.TYPES)))
    path = file_of(root, args.change)
    with locked(root):
        data = load(path)
        matches = [r for r in data["findings"] if r.get("id") == args.record_id]
        if not matches:
            raise Refusal("the change holds no record %s" % args.record_id)
        record = matches[0]
        debt_id = None
        if keeps and not record.get("where"):
            raise Refusal("%s has no place, so it cannot be kept as debt" % args.record_id)
        if keeps and not record.get("debt"):
            current = find_pass(data, record.get("pass"))
            try:
                debt_id = debt.add_entry(root, args.debt_type, record["why"], record["where"],
                                         record["why"], current["to"], args.change,
                                         record["pass"], record["check"], record["id"],
                                         args.thread_id, args.thread_name)
            except debt.Refusal as err:
                raise Refusal(str(err))
            except debt.Failure as err:
                raise Failure(str(err))
        if args.route is not None:
            record["route"] = args.route
        if args.outcome is not None:
            record["outcome"] = args.outcome
        if debt_id:
            record["debt"] = debt_id
        save(path, data)
    if debt_id:
        print(debt_id)


def mark_done(root, args):
    check_name(args.check)
    path = file_of(root, args.change)
    with locked(root):
        data = load(path)
        current = find_pass(data, args.pass_number)
        ran = current.setdefault("ran", [])
        if args.check not in ran:
            ran.append(args.check)
        if args.note is not None and args.note.strip():
            current.setdefault("notes", []).append(args.note.strip())
        save(path, data)


def line_of(record):
    text = "- %s: %s" % (record["id"], record["why"])
    if record.get("cites"):
        text += " Cites: %s." % record["cites"]
    if record.get("where"):
        text += " At `%s`" % record["where"]
        if record.get("introduced_by"):
            text += " (brought in by %s)" % record["introduced_by"]
        text += "."
    elif record.get("introduced_by"):
        text += " Brought in by %s." % record["introduced_by"]
    if record.get("debt"):
        text += " Debt entry: %s." % record["debt"]
    return text


def report(root, change, number):
    data = load(file_of(root, change))
    current = find_pass(data, number)
    records = [r for r in data["findings"] if r.get("pass") == number]
    print("Verify rules: %s" % current["rules"])
    print("Base: %s" % current["base"])
    print("Pass: %d, %s, %s..%s" % (number, current["kind"], current["from"], current["to"]))
    print()
    print("## Findings")
    shown = set(current.get("ran") or []) | {r["check"] for r in records
                                              if r["kind"] == "finding"}
    for check in [c for c in CHECKS if c in shown] + sorted(shown - set(CHECKS)):
        print()
        print("### %s" % check)
        print()
        own = [r for r in records if r["kind"] == "finding" and r["check"] == check]
        if not own:
            print("No finding.")
        for record in own:
            print(line_of(record))
    print()
    print("## Open from earlier passes")
    print()
    earlier = [r for r in data["findings"]
               if r.get("kind") == "finding" and isinstance(r.get("pass"), int)
               and r["pass"] < number and r.get("outcome") in (None, "open")]
    if not earlier:
        print("None.")
    tos = {p.get("number"): p.get("to") for p in data["passes"]}
    for record in earlier:
        print("%s From pass %d, to %s."
              % (line_of(record), record["pass"], tos.get(record["pass"])))
    for kind, heading in (("lead", "Leads"), ("outside", "Outside the change"),
                          ("answered", "Answered")):
        print()
        print("## %s" % heading)
        print()
        own = [r for r in records if r["kind"] == kind]
        if not own:
            print("None.")
        for record in own:
            print(line_of(record))
    notes = current.get("notes") or []
    if notes:
        print()
        for note in notes:
            print("- %s" % note)


CHECK_WORDS = {
    "test": "the test run", "check": "the check command", "slice_check": "the slice check",
    "test_lock": "the lock on the tests", "doc_examples": "the examples of the docs",
    "retired_name": "the retired names", "removed_link": "the links to removed files",
    "scenario_line": "the Scenario line of a test", "fails_when_line": "the Fails when line of a test",
    "libraries": "the libraries", "past_commits": "the commits before the change",
    "code_review": "the code review", "smell": "the smell check", "unasked": "the unasked changes",
    "docs": "the docs check", "adr": "the ADR check", "decisions": "the decisions check",
    "verify_rules": "the rules of verify", "openspec": "the OpenSpec check",
    "leads": "the check of the leads", "result_gate": "the comment of the owner at the result gate",
    "host_check": "the check of the host", "merge": "the merge with the default branch",
}
ROUTE_SENTENCES = {
    "fix": "A code writer corrects it in the fix round.",
    "test-first": "A test writer writes a failing test for it first, then a code writer corrects "
                  "it in the fix round.",
    "owner": "The owner decides what happens to it.",
    "past-commit": "A commit from before the change brought it in, so it goes to the debt log and "
                   "not to the fix round.",
    "docs": "A docs writer corrects it in the fix round.",
    "merge": "The session settles the conflict with the default branch in the fix round.",
}
OUTCOME_SENTENCES = {
    "fixed": "It is fixed.",
    "kept": "It is kept as it is, and its debt entry holds it.",
    "answered": "The owner answered it.",
    "open": "It is still open.",
}
MAX_SHOWN = 40
AROUND = 3
UNREADABLE_SENTENCE = "The lines of this place could not be read."
HEX = re.compile(r"^[0-9a-f]{7,64}$")


def check_words(check):
    return CHECK_WORDS.get(check, "the check %s" % check)


def place_range(where):
    """The first and the last line of a place `<path>:<line>[-<line>]`, with its path; None when
    the text is no place."""
    match = re.match(r"^(.+):(\d+)(?:-(\d+))?$", str(where or ""))
    if not match:
        return None
    first = int(match.group(2))
    last = int(match.group(3)) if match.group(3) else first
    return match.group(1), first, last


def blob_lines(root, commit, path):
    """The lines of a file as the commit holds it; None when the path is absolute or leaves the
    repo, or the commit holds no file of that path. Nothing is read from the working tree."""
    if not isinstance(commit, str) or not HEX.match(commit):
        return None
    if path.startswith(("/", "\\")) or os.path.isabs(path) or "\0" in path:
        return None
    clean = posixpath.normpath(path)
    if clean == ".." or clean.startswith("../") or clean == ".":
        return None
    done = subprocess.run(["git", "cat-file", "blob", "%s:%s" % (commit, clean)], cwd=root,
                          capture_output=True)
    if done.returncode != 0:
        return None
    text = done.stdout.decode("utf-8", errors="replace")
    lines = text.replace("\r\n", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def code_lines(root, commit, where):
    """The lines that the explained file shows for a place, as Markdown lines: the cited lines
    with three lines around them, numbered, at most forty, in a fence longer than any fence in
    them; or one sentence when the lines cannot be read."""
    cited = place_range(where)
    lines = blob_lines(root, commit, cited[0]) if cited else None
    if lines is None or cited[1] < 1 or cited[2] < cited[1] or cited[2] > len(lines):
        return [UNREADABLE_SENTENCE]
    _, first, last = cited
    low, high = max(1, first - AROUND), min(len(lines), last + AROUND)
    left_out = max(0, high - low + 1 - MAX_SHOWN)
    high -= left_out
    shown = ["%4d  %s" % (n, lines[n - 1]) for n in range(low, high + 1)]
    longest = max([len(m) for line in shown for m in re.findall(r"`+", line)] or [0])
    fence = "`" * max(3, longest + 1)
    out = [fence] + shown + [fence]
    if left_out:
        out += ["", "The rest of this place, %d more lines, is left out." % left_out]
    return out


def explained_record(root, record, commit, heading, with_code):
    """The lines of one record of the explained file: the explanation, the code lines of its
    place, the sentence on its route or outcome, and the line of the record."""
    out = [heading, "", record.get("plain") or record["why"], ""]
    if with_code and record.get("where"):
        out += code_lines(root, commit, record["where"]) + [""]
    if record.get("kind") == "finding":
        sentence = (OUTCOME_SENTENCES.get(record.get("outcome"))
                    or ROUTE_SENTENCES.get(record.get("route")))
        if sentence:
            out += [sentence, ""]
    return out


def explain(root, change, number):
    data = load(file_of(root, change))
    current = find_pass(data, number)
    records = [r for r in data["findings"] if r.get("pass") == number]
    out = ["Verify rules: %s" % current["rules"], "Base: %s" % current["base"],
           "Pass: %d, %s, %s..%s" % (number, current["kind"], current["from"], current["to"]),
           "", "## Findings", ""]
    own = [r for r in records if r["kind"] == "finding"]
    for record in own:
        heading = "### %s: %s" % (record["id"], check_words(record["check"]))
        out += explained_record(root, record, current["to"], heading, True)
        out += [line_of(record), ""]
    ran = set(current.get("ran") or []) | {r["check"] for r in records}
    quiet = [c for c in [c for c in CHECKS if c in ran] + sorted(ran - set(CHECKS))
             if not any(r["check"] == c for r in own)]
    if quiet:
        out += ["The checks with no finding: %s." % ", ".join(check_words(c) for c in quiet), ""]
    tos = {p.get("number"): p.get("to") for p in data["passes"]}
    earlier = [r for r in data["findings"]
               if r.get("kind") == "finding" and isinstance(r.get("pass"), int)
               and r["pass"] < number and r.get("outcome") in (None, "open")]
    if earlier:
        out += ["## Open findings of earlier passes", ""]
        for record in earlier:
            out += explained_record(root, record, tos.get(record["pass"]),
                                    "**%s**, from pass %d:" % (record["id"], record["pass"]), True)
            out += ["%s From pass %d, to %s." % (line_of(record), record["pass"],
                                                  tos.get(record["pass"])), ""]
    for kind, heading in (("lead", "Leads"), ("outside", "Outside the change"),
                          ("answered", "Answered")):
        group = [r for r in records if r["kind"] == kind]
        if group:
            out += ["## %s" % heading, ""]
        for record in group:
            out += explained_record(root, record, current["to"], "**%s**:" % record["id"], False)
            out += [line_of(record), ""]
    notes = current.get("notes") or []
    if notes:
        out += ["## Notes", ""] + ["- %s" % note for note in notes]
    while out and out[-1] == "":
        out.pop()
    print("\n".join(out))


LINK = re.compile(r"\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]*)[^)]*\)")
FENCE = re.compile(r"^\s*(```|~~~)")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
CODE_SPAN = re.compile(r"`([^`]+)`")
ITEM = re.compile(r"^\s*[-*+]\s+(.*\S)\s*$")


def docs_lists(root, change):
    """The items of `### Retired` and `### Removed` under `## Docs` of the design."""
    design = root / "openspec" / "changes" / change / "design.md"
    if not design.is_file():
        raise Refusal("the change %s holds no design" % change)
    try:
        lines = design.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as err:
        raise Refusal("cannot read the design: %s" % err)
    lists, in_docs, current, found = {}, False, None, False
    for line in lines:
        if line.startswith("## "):
            in_docs = line.rstrip() == "## Docs"
            found = found or in_docs
            current = None
        elif in_docs and line.startswith("### "):
            title = line[4:].strip()
            current = title if title in ("Retired", "Removed") else None
        elif in_docs and current:
            item = ITEM.match(line)
            if item:
                lists.setdefault(current, []).append(item.group(1))
    if not found:
        raise Refusal("the design of %s holds no ## Docs section" % change)
    return lists.get("Retired", []), lists.get("Removed", [])


def item_texts(item):
    """The text of each code span of an item; with no span, its whole text. `none` gives none."""
    spans = [s.strip() for s in CODE_SPAN.findall(item) if s.strip()]
    return [t for t in (spans or [item.strip()]) if t and t != "none"]


def adr_folder(root):
    """`repo.adr_folder` of i2c.yaml, without a slash at either end; None when it is absent."""
    try:
        data = yaml.safe_load((root / "i2c.yaml").read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return None
    for key in ("repo", "adr_folder"):
        data = data.get(key) if isinstance(data, dict) else None
    return data.strip("/") if isinstance(data, str) and data.strip("/") else None


def split_paths(out):
    return [p.decode("utf-8", "surrogateescape") for p in out.split(b"\0") if p]


def tracked(root):
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True)
    if out.returncode != 0:
        raise Refusal("git ls-files failed: %s" % out.stderr.decode(errors="replace").strip())
    return split_paths(out.stdout)


def test_file_patterns(root):
    """The patterns of `repo.commands.test_files`; none when `i2c.yaml` names no such key."""
    try:
        return runner.test_file_patterns(root)
    except runner.Refusal:
        return []


def deleted_docs(root, base):
    """The files that the diff from the merge base to HEAD deletes; a rename counts as a delete
    of the old path."""
    merge_base = git(root, "merge-base", base, "HEAD")
    out = subprocess.run(["git", "diff", "--diff-filter=D", "--no-renames", "--name-only", "-z",
                          "%s..HEAD" % merge_base], cwd=root, capture_output=True)
    if out.returncode != 0:
        raise Refusal("git diff failed: %s" % out.stderr.decode(errors="replace").strip())
    return set(split_paths(out.stdout))


def read_text_file(path):
    """The lines of a file that reads as UTF-8 and holds no NUL byte; None for any other."""
    try:
        if path.is_symlink() or not path.is_file():
            return None
        data = path.read_bytes()
        if b"\0" in data:
            return None
        return data.decode("utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None


def resolve(source, target):
    """The path and the fragment that a link target reaches from its file; None for a link to
    another site or outside the repo."""
    target = target.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    if not target or SCHEME.match(target) or target.startswith("//"):
        return None
    path, _, fragment = target.partition("#")
    if not path:
        return source, fragment
    path = path.partition("?")[0]
    if path.startswith("/"):
        joined = path.lstrip("/")
    else:
        joined = os.path.join(os.path.dirname(source), path)
    joined = os.path.normpath(joined).replace(os.sep, "/")
    if joined == ".." or joined.startswith("../"):
        return None
    return joined, fragment


def docs_checks(root, change, base):
    """The hits of the docs checks by machine, one line each. Reads only."""
    retired_items, removed_items = docs_lists(root, change)
    names = [t for item in retired_items for t in item_texts(item)]
    removed_docs, removed_sections = set(), set()
    for item in removed_items:
        for text in item_texts(item):
            path, mark, heading = text.partition("#")
            if mark and heading:
                removed_sections.add((path, heading))
            else:
                removed_docs.add(path)
    removed_docs |= deleted_docs(root, base)
    skipped = ["openspec/changes/archive/", "openspec/changes/%s/" % change]
    adr = adr_folder(root)
    if adr:
        skipped.append(adr + "/")
    deltas = root / "openspec" / "changes" / change / "specs"
    named = set()
    if deltas.is_dir():
        named = {"openspec/specs/%s/spec.md" % d.name for d in deltas.iterdir()
                 if (d / "spec.md").is_file()}
    test_patterns = test_file_patterns(root)
    patterns = [re.compile(r"(?<![^\W_])%s(?![^\W_])" % re.escape(n)) for n in names]
    hits = []
    for rel in tracked(root):
        if rel == "CHANGELOG.md" or rel in named or any(rel.startswith(s) for s in skipped):
            continue
        if test_patterns and runner.matches(test_patterns, rel):
            continue
        lines = read_text_file(root / rel)
        if lines is None:
            continue
        fenced = False
        for number, line in enumerate(lines, 1):
            for name, pattern in zip(names, patterns):
                hit = "%s:%d: retired name %s" % (rel, number, name)
                if pattern.search(line) and hit not in hits:
                    hits.append(hit)
            if FENCE.match(line):
                fenced = not fenced
                continue
            if fenced:
                continue
            for match in LINK.finditer(line):
                reached = resolve(rel, match.group(1))
                if not reached:
                    continue
                path, fragment = reached
                if path in removed_docs:
                    target = path
                elif (path, fragment) in removed_sections:
                    target = "%s#%s" % (path, fragment)
                else:
                    continue
                hit = "%s:%d: link to removed %s" % (rel, number, target)
                if hit not in hits:
                    hits.append(hit)
    return hits


def run(argv):
    args = build_parser().parse_args(argv)
    if not args.command:
        raise Refusal("no command: pass, add, done, set, report or docs")
    plain_change(args.change)
    root = repo_root()
    if args.command == "pass":
        start_pass(root, args.change, args.base, args.rules)
    elif args.command == "add":
        add_record(root, args)
    elif args.command == "done":
        mark_done(root, args)
    elif args.command == "set":
        set_record(root, args)
    elif args.command == "docs":
        hits = docs_checks(root, args.change, args.base)
        for hit in hits:
            print(hit)
        return 1 if hits else 0
    elif args.command == "explain":
        explain(root, args.change, args.pass_number)
    else:
        report(root, args.change, args.pass_number)
    return 0


def cli(argv=None):
    try:
        return run(sys.argv[1:] if argv is None else argv)
    except Refusal as err:
        print("findings: %s" % err, file=sys.stderr)
        return 2
    except Failure as err:
        print("findings: %s" % err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(cli())
