#!/usr/bin/env python3
"""The verify record tool of the Idea to Code flow: the passes and findings of a verify run.

`findings.py pass --change <name> --base <branch> --rules <openspec/verify.md|none>` starts the
next pass and prints `pass <n> <full|scoped> <from>..<to>`. Pass 1 is full from
`git merge-base <branch> HEAD`; `to` is `HEAD`.

`findings.py add --change <name> --pass <n> --check <check> --kind <finding|lead> --why <one
sentence> --where <path>:<line>[-<line>] [--cites <text>] [--introduced-by <commit>]
[--type <security|code|test|docs>]` writes one record and prints its id, `F<n>`. A finding needs
`--cites`: the rule, the requirement, the scenario, the CWE id or the answer that it breaks. A
lead needs `--type`, and the call also adds a debt entry with `debt.py add`, at the `to` commit of
the pass, and prints its id, `D<n>`, after the id of the record.

`findings.py report --change <name> --pass <n>` prints the report of the pass in Markdown.

The file is `openspec/changes/<name>/findings.yaml`. Every command takes `--root <folder>` for a
repo other than the one of the current folder.

Exit codes: 0 done; 1 a write that failed; 2 a refusal. Each failure and refusal is one line on
stderr that starts with `findings:`, with nothing written.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

import debt

KINDS = ("finding", "lead")
RULES = ("openspec/verify.md", "none")
PLACE = re.compile(r"^[^:\s][^:]*:\d+(-\d+)?$")
FILE_NAME = "findings.yaml"


class Refusal(Exception):
    """A request that the tool refuses: exit 2, nothing written."""


class Failure(Exception):
    """A read or a write that failed: exit 1."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal(message)


def build_parser():
    parser = Parser(prog="findings.py", description="Record the passes and findings of verify.")
    parser.add_argument("--root", help="the repo, when not the repo of the current folder")
    sub = parser.add_subparsers(dest="command", parser_class=Parser)
    start = sub.add_parser("pass", help="start the next pass and print its line")
    start.add_argument("--change", required=True)
    start.add_argument("--base", required=True, help="the default branch")
    start.add_argument("--rules", required=True, help="|".join(RULES))
    add = sub.add_parser("add", help="write one record and print its id")
    add.add_argument("--change", required=True)
    add.add_argument("--pass", dest="pass_number", required=True, type=int)
    add.add_argument("--check", required=True)
    add.add_argument("--kind", required=True, help="|".join(KINDS))
    add.add_argument("--why", required=True, help="one sentence")
    add.add_argument("--where", help="<path>:<line>[-<line>]")
    add.add_argument("--cites", help="what the finding breaks")
    add.add_argument("--introduced-by", dest="introduced_by", help="the commit that brought it in")
    add.add_argument("--type", dest="debt_type", help="|".join(debt.TYPES))
    report = sub.add_parser("report", help="print the report of a pass")
    report.add_argument("--change", required=True)
    report.add_argument("--pass", dest="pass_number", required=True, type=int)
    return parser


def git(root, *args):
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if done.returncode != 0:
        raise Refusal("git %s failed: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout.strip()


def repo_root(given):
    return Path(git(given or os.getcwd(), "rev-parse", "--show-toplevel"))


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


def find_pass(data, number):
    for entry in data["passes"]:
        if entry.get("number") == number:
            return entry
    raise Refusal("the change holds no pass %d" % number)


def start_pass(root, change, base, rules):
    if rules not in RULES:
        raise Refusal("--rules is one of %s" % ", ".join(RULES))
    path = file_of(root, change)
    data = load(path)
    merge_base = git(root, "merge-base", base, "HEAD")
    head = git(root, "rev-parse", "HEAD")
    number = len(data["passes"]) + 1
    # Each pass is full from the merge base until the count rule of a later slice scopes it.
    data["passes"].append({
        "number": number, "kind": "full", "base": base, "rules": rules, "from": merge_base,
        "to": head, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ran": [], "notes": [],
    })
    save(path, data)
    print("pass %d full %s..%s" % (number, merge_base, head))


def add_record(root, args):
    if args.kind not in KINDS:
        raise Refusal("--kind is one of %s" % ", ".join(KINDS))
    if not args.why.strip():
        raise Refusal("a record needs a why")
    if args.kind == "finding" and not (args.cites or "").strip():
        raise Refusal("a finding needs --cites: the rule or requirement that it breaks")
    if not args.where or not PLACE.match(args.where):
        raise Refusal("a record needs --where <path>:<line>[-<line>]")
    if args.kind == "lead" and args.debt_type not in debt.TYPES:
        raise Refusal("a lead needs --type, one of %s" % ", ".join(debt.TYPES))
    if args.debt_type is not None and args.debt_type not in debt.TYPES:
        raise Refusal("--type is one of %s" % ", ".join(debt.TYPES))
    path = file_of(root, args.change)
    data = load(path)
    current = find_pass(data, args.pass_number)
    numbers = [int(m.group(1)) for r in data["findings"]
               for m in [re.fullmatch(r"F(\d+)", str(r.get("id", "")))] if m]
    record_id = "F%d" % (max(numbers + [0]) + 1)
    debt_id = None
    if args.kind == "lead":
        try:
            debt_id = debt.add_entry(root, args.debt_type, args.why, args.where, args.why,
                                     current["to"], args.change, args.pass_number, args.check,
                                     record_id)
        except debt.Refusal as err:
            raise Refusal(str(err))
        except debt.Failure as err:
            raise Failure(str(err))
    data["findings"].append({
        "id": record_id, "pass": args.pass_number, "check": args.check, "kind": args.kind,
        "cites": args.cites, "why": args.why, "where": args.where,
        "introduced_by": args.introduced_by, "type": args.debt_type, "route": None,
        "outcome": None, "debt": debt_id,
    })
    save(path, data)
    print(record_id + (" " + debt_id if debt_id else ""))


def line_of(record):
    text = "- %s: %s" % (record["id"], record["why"])
    if record.get("cites"):
        text += " Cites: %s." % record["cites"]
    text += " At `%s`" % record["where"]
    if record.get("introduced_by"):
        text += " (brought in by %s)" % record["introduced_by"]
    text += "."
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
    checks = list(dict.fromkeys(r["check"] for r in records if r["kind"] == "finding"))
    for check in checks:
        print()
        print("### %s" % check)
        print()
        for record in records:
            if record["kind"] == "finding" and record["check"] == check:
                print(line_of(record))
    print()
    print("## Leads")
    print()
    for record in records:
        if record["kind"] == "lead":
            print(line_of(record))


def run(argv):
    args = build_parser().parse_args(argv)
    if not args.command:
        raise Refusal("no command: pass, add or report")
    root = repo_root(args.root)
    if args.command == "pass":
        start_pass(root, args.change, args.base, args.rules)
    elif args.command == "add":
        add_record(root, args)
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
