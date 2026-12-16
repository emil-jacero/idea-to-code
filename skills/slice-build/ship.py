#!/usr/bin/env python3
"""The ship tool of the Idea to Code flow: the questions of Ship that rest on git and on the host.

`ship.py verified --change <name>` says whether verify passed on what the working branch holds.
It exits 0 and prints `verified: pass <n>` when the change holds a pass, no record of the kind
`finding` is open, and no commit after the last pass changes a file outside the change folder.
It exits 1 and prints one line that starts with `not verified:` when the change holds no pass,
when findings are open (named by their ids), or when a commit after the last pass changes a file
outside the change folder (named with the commit and the file). A record is open when its outcome
is empty or `open`; a lead, an item outside the change and an answered record never stop the
change.

The change folder is `openspec/changes/<name>/`, and the tool reads it from the root of the repo,
so it runs from any folder of the repo. It changes no file, nothing of the index and no branch.

Exit 2 is a refusal or a failure of git, with one line on standard error that starts with `ship:`
and nothing on standard output. The tool refuses, before it runs git, a change name that is no
plain name (an empty value, `.`, `..`, a path separator, an absolute path).
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

import yaml

FILE_NAME = "findings.yaml"


class Refusal(Exception):
    """A request that the tool refuses, or a failure of git: exit 2, nothing on standard output."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal(message)


def build_parser():
    parser = Parser(prog="ship.py", description="The questions of Ship that rest on git.")
    sub = parser.add_subparsers(dest="command", parser_class=Parser)
    sub.required = True
    verified = sub.add_parser("verified", help="whether verify passed on the working branch")
    verified.add_argument("--change", required=True, help="the name of the change")
    return parser


def plain_change(change):
    """Refuse a `--change` that names more than a folder of `openspec/changes/`."""
    if (not change or change in (".", "..") or Path(change).name != change
            or "/" in change or "\\" in change or os.sep in change):
        raise Refusal("--change %r is no plain name of a change" % change)


def git(root, *args):
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=root,
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise Refusal("git %s failed: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout


def repo_root():
    return Path(git(os.getcwd(), "rev-parse", "--show-toplevel").strip())


def read_records(root, change):
    folder = root / "openspec" / "changes" / change
    if not folder.is_dir():
        raise Refusal("no change folder openspec/changes/%s" % change)
    path = folder / FILE_NAME
    if not path.is_file():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as err:
        raise Refusal("cannot read %s: %s" % (FILE_NAME, err))
    if not isinstance(data, dict):
        raise Refusal("%s holds no mapping" % FILE_NAME)
    return data


def code_commit_after(root, change, last):
    """The first commit of `<to of the last pass>..HEAD` that changes a file outside the change
    folder, and that file; None when there is none."""
    folder = "openspec/changes/%s/" % change
    out = git(root, "log", "--reverse", "--no-renames", "--name-only", "--format=commit %H",
              "%s..HEAD" % last)
    commit = None
    for line in out.splitlines():
        if line.startswith("commit "):
            commit = line[len("commit "):]
        elif line.strip() and not line.startswith(folder):
            return commit, line
    return None


def verified(change):
    plain_change(change)
    root = repo_root()
    data = read_records(root, change)
    passes = data.get("passes") or []
    if not passes:
        print("not verified: the change %s has no pass" % change)
        return 1
    last = passes[-1]
    open_ids = [str(r.get("id")) for r in data.get("findings") or []
                if r.get("kind") == "finding" and r.get("outcome") in (None, "open")]
    if open_ids:
        print("not verified: findings are open: %s" % ", ".join(open_ids))
        return 1
    if not last.get("to"):
        raise Refusal("the last pass holds no `to` commit")
    hit = code_commit_after(root, change, str(last["to"]))
    if hit:
        print("not verified: commit %s changed %s after pass %s"
              % (hit[0], hit[1], last.get("number", len(passes))))
        return 1
    print("verified: pass %s" % last.get("number", len(passes)))
    return 0


def cli(argv=None):
    try:
        args = build_parser().parse_args(sys.argv[1:] if argv is None else argv)
        return verified(args.change)
    except Refusal as err:
        print("ship: %s" % err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(cli())
