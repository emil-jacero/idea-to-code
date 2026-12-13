#!/usr/bin/env python3
"""context-artifacts: find the artifacts that a text names and write each one to the log of a run.

    context-artifacts scan --run <run folder> --source <kind>:<ref> --author owner|agent|tool
                           [--repo <folder>]

`scan` reads the text on standard input, finds each path that names a place in the checkout (a word with a
slash that ends in a known extension or starts with a top folder of the checkout), and appends one
`artifact` record of kind `path` through the core for each place and source. The record holds the place as
written (`location`), its form relative to the checkout (`normalized`), the `author`, and the stamps taken
at the scan: `exists`, `is_dir` and `mtime`. It holds no text of the message. It prints one line
`<id> artifact <kind> <normalized>` for each record it writes; a text with no mention prints nothing.

`--repo` is the checkout in which the paths are resolved; default the current folder's checkout.
Exit 0 done, 2 a wrong call: no run folder, or no git checkout at `--repo`.
"""
import argparse
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

KNOWN_EXTENSIONS = ("md", "py", "yaml", "yml", "json", "jsonl", "txt", "sh", "toml", "html", "css", "js", "ts")
_WORD = re.compile(r"[A-Za-z0-9_./~-]+")
_TRAILING = ".,;:!?)-"


def git_lines(repo, *args):
    """The output lines of a git call in `repo`, or None when git fails; no GIT_* variable reaches it."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    done = subprocess.run(["git", *args], cwd=repo, env=env, capture_output=True, text=True)
    return done.stdout.splitlines() if done.returncode == 0 else None


def checkout_of(folder):
    """The top folder of the git checkout that holds `folder`, or None."""
    if not os.path.isdir(folder):
        return None
    lines = git_lines(folder, "rev-parse", "--show-toplevel")
    return os.path.realpath(lines[0]) if lines else None


def path_mentions(text, tops):
    """The paths of `text` in order of first mention, each as written; none repeats."""
    found = []
    for word in _WORD.findall(text):
        word = word.rstrip(_TRAILING)
        if word.startswith("./"):
            word = word[2:]
        if "/" not in word or word.startswith(("/", "~")) or "//" in word or word.endswith("/"):
            continue
        stem, _, extension = word.rpartition(".")
        if (stem and extension in KNOWN_EXTENSIONS) or word.split("/")[0] in tops:
            if word not in found:
                found.append(word)
    return found


def stamps(top, path):
    """The `exists`, `is_dir` and `mtime` of a repo-relative path, taken now."""
    full = os.path.join(top, path)
    exists = os.path.exists(full)
    body = {"exists": exists, "is_dir": os.path.isdir(full)}
    if exists:
        body["mtime"] = time.strftime(context_core.CLOCK_FORMAT, time.gmtime(os.stat(full).st_mtime))
    return body


def scan(args):
    if not os.path.isdir(args.run):
        return context_core.wrong("no run folder: %s" % args.run)
    top = checkout_of(args.repo or os.getcwd())
    if top is None:
        return context_core.wrong("no git checkout at %s" % (args.repo or os.getcwd()))
    tracked = git_lines(top, "ls-files") or []
    tops = {name.split("/")[0] for name in tracked if "/" in name}
    for location in path_mentions(sys.stdin.read(), tops):
        normalized = os.path.normpath(location)
        body = {"kind": "path", "location": location, "normalized": normalized, "author": args.author}
        body.update(stamps(top, normalized))
        made = context_core.append(args.run, "artifact", body, by="tool", source=args.source)
        print("%s artifact path %s" % (made["id"], normalized))
    return 0


def run_cli(argv):
    parser = argparse.ArgumentParser(prog="context-artifacts")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("scan")
    one.add_argument("--run", required=True)
    one.add_argument("--source", required=True)
    one.add_argument("--author", required=True, choices=["owner", "agent", "tool"])
    one.add_argument("--repo")
    args = parser.parse_args(argv)
    try:
        return scan(args)
    except context_core.Refused as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(run_cli(sys.argv[1:]))
