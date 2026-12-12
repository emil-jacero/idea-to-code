#!/usr/bin/env python3
"""The command runner of the Idea to Code flow.

`runner.py run <key> [--run <run folder>] [--stage <stage>] [--slice <S>] [--part <a-g>]
[-- <word>...]` runs the command `repo.commands.<key>` of `i2c.yaml` from the root of the repo,
through the shell as written, with each word after `--` added as one quoted argument, and exits
with the exit code of the command. With `--run` it appends one line to the log of the
run folder; without it, it prints the seconds on one line of stderr.

The runner's own refusal is exit 125 and one line on stderr that starts with `runner:`; nothing
runs then. Standard library and PyYAML only.
"""

import argparse
import json
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

REFUSAL = 125
LOG_NAME = "commands.jsonl"
KEYS = ("check", "test", "slice_check", "test_check")
STAGES = ("Intake", "Set-up", "Tests first", "Code", "Whole suite and docs",
          "Report and hand-off")


class Refusal(Exception):
    """The runner cannot run what it is asked: exit 125, nothing runs."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal(message)


def build_parser():
    parser = Parser(prog="runner.py", description="Run a command of i2c.yaml and log it.")
    parser.add_argument("--root", help="the root of the repo, when not the repo of the folder")
    sub = parser.add_subparsers(dest="command", parser_class=Parser)
    run = sub.add_parser("run", help="run repo.commands.<key>; words after -- are added")
    run.add_argument("key", help="one of: " + ", ".join(KEYS))
    run.add_argument("--run", dest="run_folder", help="the run folder that holds the log")
    run.add_argument("--stage", choices=STAGES)
    run.add_argument("--slice", dest="slice_name")
    run.add_argument("--part", choices=tuple("abcdefg"))
    return parser


def git(root, *args):
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if done.returncode != 0:
        raise Refusal("git %s failed: %s" % (" ".join(args), done.stderr.strip() or "no output"))
    return done.stdout


def repo_root(given):
    if given:
        return Path(given).resolve()
    try:
        done = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                              text=True)
    except OSError:
        done = None
    if done is None or done.returncode != 0:
        raise Refusal("the folder is in no git repo: run from inside the repo or give --root")
    return Path(done.stdout.strip())


def read_command(root, key):
    config = root / "i2c.yaml"
    if not config.is_file():
        raise Refusal("%s holds no i2c.yaml, so it names no repo.commands.%s" % (root, key))
    try:
        data = yaml.safe_load(config.read_text(encoding="utf-8"))
    except yaml.YAMLError as err:
        raise Refusal("i2c.yaml does not parse: %s" % str(err).splitlines()[0])
    repo = data.get("repo") if isinstance(data, dict) else None
    commands = repo.get("commands") if isinstance(repo, dict) else None
    command = commands.get(key) if isinstance(commands, dict) else None
    if not isinstance(command, str) or not command.strip():
        raise Refusal("i2c.yaml names no repo.commands.%s" % key)
    return command


def commit_mark(root):
    head = git(root, "rev-parse", "--short", "HEAD").strip()
    return head + ("-dirty" if git(root, "status", "--porcelain").strip() else "")


def split_words(argv):
    """The arguments before `--` and the words after it."""
    if "--" in argv:
        at = argv.index("--")
        return argv[:at], argv[at + 1:]
    return argv, []


def cmd_run(args, root, words):
    if args.key not in KEYS:
        raise Refusal("%s is no key that run takes: use one of %s" % (args.key, ", ".join(KEYS)))
    command = read_command(root, args.key)
    if words:
        command += " " + " ".join(shlex.quote(word) for word in words)
    log = None
    if args.run_folder:
        folder = Path(args.run_folder)
        if not folder.is_dir():
            raise Refusal("the run folder %s does not exist" % folder)
        log = folder / LOG_NAME
    at = datetime.now(timezone.utc)
    started = time.monotonic()
    done = subprocess.run(command, shell=True, cwd=root)
    seconds = round(time.monotonic() - started, 1)
    code = done.returncode if done.returncode >= 0 else 128 - done.returncode
    if log is None:
        print("runner: %ss" % seconds, file=sys.stderr)
        return code
    line = {
        "at": at.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "key": args.key,
        "command": command,
        "stage": args.stage,
        "slice": args.slice_name,
        "part": args.part,
        "commit": commit_mark(root),
        "exit": code,
        "seconds": seconds,
        "tests": None,
        "whole_suite": args.key == "test",
    }
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(line) + "\n")
    return code


def run_cli(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    head, words = split_words(argv)
    try:
        parser = build_parser()
        args = parser.parse_args(head)
        if args.command != "run":
            raise Refusal("give a command: run")
        return cmd_run(args, repo_root(args.root), words)
    except Refusal as refusal:
        print("runner: %s" % refusal, file=sys.stderr)
        return REFUSAL


if __name__ == "__main__":
    sys.exit(run_cli())
