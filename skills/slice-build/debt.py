#!/usr/bin/env python3
"""The debt tool of the Idea to Code flow: one log of open debt entries for each project.

`debt.py [--root <folder>] path` prints the path of the log of the project.

`debt.py [--root <folder>] add --type <security|code|test|docs> --text <one line>
--where <path>:<line>[-<line>] --why <one sentence> --commit <hash> [--change <name>]
[--pass <n>] [--check <check>] [--finding <id>]` writes one open entry and prints its id, `D<n>`.

The log is `<home>/.i2c/debt/<project>/debt.yaml`, where `<project>` is the path of the primary
checkout of the repo with each `/` turned into `-`, so every worktree of a repo writes one log.
The tool writes nothing inside the repo.

Exit codes: 0 done; 1 a write that failed, with one line on stderr that starts with `debt:`;
2 a refusal, with one line on stderr that starts with `debt:` and nothing written.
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

TYPES = ("security", "code", "test", "docs")
PLACE = re.compile(r"^[^:\s][^:]*:\d+(-\d+)?$")
ARCHIVE_NAME = "debt.archive.yaml"
LOG_NAME = "debt.yaml"


class Refusal(Exception):
    """A request that the tool refuses: exit 2, nothing written."""


class Failure(Exception):
    """A write or a read that failed: exit 1."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal(message)


def build_parser():
    parser = Parser(prog="debt.py", description="Write the debt log of the project.")
    parser.add_argument("--root", help="the repo, when not the repo of the current folder")
    sub = parser.add_subparsers(dest="command", parser_class=Parser)
    sub.add_parser("path", help="print the path of the log")
    add = sub.add_parser("add", help="write one open entry and print its id")
    add.add_argument("--type", dest="kind", required=True, help="|".join(TYPES))
    add.add_argument("--text", required=True, help="one line")
    add.add_argument("--where", required=True, help="<path>:<line>[-<line>]")
    add.add_argument("--why", required=True, help="one sentence")
    add.add_argument("--commit", required=True, help="the commit where it was found")
    add.add_argument("--change")
    add.add_argument("--pass", dest="pass_number")
    add.add_argument("--check")
    add.add_argument("--finding")
    return parser


def git(root, *args):
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failure("git %s failed: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout.strip()


def main_checkout(root):
    """The root of the primary checkout: the folder above the git common dir."""
    common = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    worktree = subprocess.run(["git", "config", "--file", str(Path(common) / "config"),
                               "core.worktree"], capture_output=True, text=True).stdout.strip()
    if worktree:
        primary = Path(common) / worktree
    elif Path(common).name == ".git":
        primary = Path(common).parent
    else:
        primary = Path(git(root, "rev-parse", "--show-toplevel"))
    return os.path.realpath(primary)


def log_folder(root):
    home = os.environ.get("HOME") or str(Path.home())
    project = main_checkout(root).replace("/", "-")
    return Path(home) / ".i2c" / "debt" / project


def read_entries(path):
    if not path.is_file():
        return []
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as err:
        raise Failure("cannot read %s: %s" % (path, err))
    if data is None:
        return []
    if not isinstance(data, list):
        raise Failure("%s holds no list of entries" % path)
    return data


def write_whole(path, entries):
    """Write the whole file or nothing: a temporary file, then a rename."""
    handle, temp = None, None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, temp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp",
                                        dir=str(path.parent))
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            yaml.safe_dump(entries, out, sort_keys=False, allow_unicode=True)
        os.replace(temp, path)
    except OSError as err:
        if temp:
            try:
                os.unlink(temp)
            except OSError:
                pass
        raise Failure("cannot write %s: %s" % (path, err))


def next_id(*lists):
    numbers = [0]
    for entries in lists:
        for entry in entries:
            match = re.fullmatch(r"D(\d+)", str(entry.get("id", ""))) \
                if isinstance(entry, dict) else None
            if match:
                numbers.append(int(match.group(1)))
    return "D%d" % (max(numbers) + 1)


def add_entry(root, kind, text, where, why, commit, change=None, pass_number=None, check=None,
              finding=None):
    """Write one open entry into the log of the project and return its id."""
    if kind not in TYPES:
        raise Refusal("an unknown type %r, one of %s" % (kind, ", ".join(TYPES)))
    if not text.strip():
        raise Refusal("an empty text")
    if not why.strip():
        raise Refusal("an empty why")
    if not PLACE.match(where):
        raise Refusal("a place needs a line: <path>:<line>[-<line>], not %r" % where)
    if not commit.strip():
        raise Refusal("no commit")
    folder = log_folder(root)
    log = folder / LOG_NAME
    entries = read_entries(log)
    archive = read_entries(folder / ARCHIVE_NAME)
    for entry in entries:
        if isinstance(entry, dict) and entry.get("state") == "open" \
                and entry.get("where") == where and entry.get("text") == text:
            raise Refusal("an open entry %s holds this place and text" % entry.get("id"))
    entry_id = next_id(entries, archive)
    entries.append({
        "id": entry_id, "type": kind, "state": "open", "text": text, "where": where, "why": why,
        "found": {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "commit": commit, "change": change, "pass": pass_number, "check": check,
                  "finding": finding},
        "closed": {},
    })
    write_whole(log, entries)
    return entry_id


def run(argv):
    args = build_parser().parse_args(argv)
    if not args.command:
        raise Refusal("no command: path or add")
    root = args.root or os.getcwd()
    if args.command == "path":
        print(log_folder(root) / LOG_NAME)
        return 0
    print(add_entry(root, args.kind, args.text, args.where, args.why, args.commit, args.change,
                    args.pass_number, args.check, args.finding))
    return 0


def cli(argv=None):
    try:
        return run(sys.argv[1:] if argv is None else argv)
    except Refusal as err:
        print("debt: %s" % err, file=sys.stderr)
        return 2
    except Failure as err:
        print("debt: %s" % err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(cli())
