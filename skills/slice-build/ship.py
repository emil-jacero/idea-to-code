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

`ship.py unseen --base <branch> (--change <name> | --since <commit>) [--patch]` says what the
owner has not seen since a commit. With `--change` the commit is the `commit` of the result record
in `gates.json` of the change, and that `gates.json` is left out; with `--since` the commit is as
given. It looks at the local branch `--base` and at its remote-tracking branch, so a local branch
that is behind its remote changes no answer. What the default branch brought in a merge is never
unseen. Exit 0 and no output: nothing is unseen. Exit 1: the path of each file that holds something
unseen, one on a line, or with `--patch` the patch in the form of `git diff`. A result record that
holds an outcome and no commit gives exit 0, no output and one line on standard error that says so.
A change with no outcome of the result gate, and a call with neither `--change` nor `--since`, are
refused.

The change folder is `openspec/changes/<name>/`, and the tool reads it from the root of the repo,
so it runs from any folder of the repo. It changes no file, nothing of the index and no branch.

Exit 2 is a refusal or a failure of git, with one line on standard error that starts with `ship:`
and nothing on standard output. The tool refuses, before it runs git, a change name that is no
plain name (an empty value, `.`, `..`, a path separator, an absolute path) and a value of `--base`
or `--since` that starts with a dash.
"""

import argparse
import json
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
    unseen = sub.add_parser("unseen", help="what the owner has not seen since a commit")
    unseen.add_argument("--base", required=True, help="the default branch")
    unseen.add_argument("--change", help="the name of the change; its result record names the commit")
    unseen.add_argument("--since", help="the commit that the owner has seen")
    unseen.add_argument("--patch", action="store_true", help="print the patch in place of the paths")
    return parser


def no_dash(option, value):
    """Refuse a value that git could read as an option."""
    if value.startswith("-"):
        raise Refusal("%s %r starts with a dash" % (option, value))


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


def result_commit(root, change):
    """The `commit` of the result record of the change; None when the record names none."""
    path = root / "openspec" / "changes" / change / "gates.json"
    if not path.is_file():
        raise Refusal("the change %s holds no gates.json, so the result gate has no outcome" % change)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise Refusal("cannot read gates.json: %s" % err)
    record = data.get("result") if isinstance(data, dict) else None
    if not isinstance(record, dict) or not record.get("outcome"):
        raise Refusal("the result gate of the change %s has no outcome" % change)
    commit = record.get("commit")
    return str(commit) if commit else None


def is_ancestor(root, old, new):
    done = subprocess.run(["git", "merge-base", "--is-ancestor", old, new], cwd=root,
                          capture_output=True, text=True)
    return done.returncode == 0


def base_commit_held(root, base):
    """The newest commit of the default branch that the head holds, looking at the local branch
    and at its remote-tracking branch."""
    found = []
    for ref in (base, "origin/%s" % base):
        done = subprocess.run(["git", "merge-base", "HEAD", "--end-of-options", ref], cwd=root,
                              capture_output=True, text=True)
        if done.returncode == 0 and done.stdout.split():
            found.append(done.stdout.split()[0])
    if not found:
        raise Refusal("neither the repo nor its remote holds the branch %s" % base)
    best = found[0]
    for other in found[1:]:
        if is_ancestor(root, best, other):
            best = other
    return best


def commit_of(root, name):
    return git(root, "rev-parse", "--verify", "--end-of-options", "%s^{commit}" % name).strip()


def unseen(base, change, since, patch):
    if bool(change) == bool(since):
        raise Refusal("unseen takes one of --change and --since")
    no_dash("--base", base)
    if since is not None:
        no_dash("--since", since)
    if change:
        plain_change(change)
    root = repo_root()
    left = []
    if change:
        since = result_commit(root, change)
        if since is None:
            print("ship: the result record of %s names no commit, so nothing is counted unseen"
                  % change, file=sys.stderr)
            return 0
        left = [":(exclude)openspec/changes/%s/gates.json" % change]
    approved = commit_of(root, since)
    held = base_commit_held(root, base)
    # The automatic merge of what the owner saw with what the head holds of the default branch:
    # the exit 1 of a conflict still prints its tree.
    done = subprocess.run(["git", "merge-tree", "--write-tree", approved, held], cwd=root,
                          capture_output=True, text=True)
    out = done.stdout.split()
    if done.returncode not in (0, 1) or not out:
        raise Refusal("git merge-tree failed: %s" % done.stderr.strip())
    command = ["diff", "--no-color", "--no-ext-diff", "--no-renames"]
    if not patch:
        command.append("--name-only")
    text = git(root, *command, out[0], "HEAD", "--", ".", *left)
    if not text.strip():
        return 0
    sys.stdout.write(text if text.endswith("\n") else text + "\n")
    return 1


def cli(argv=None):
    try:
        args = build_parser().parse_args(sys.argv[1:] if argv is None else argv)
        if args.command == "unseen":
            return unseen(args.base, args.change, args.since, args.patch)
        return verified(args.change)
    except Refusal as err:
        print("ship: %s" % err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(cli())
