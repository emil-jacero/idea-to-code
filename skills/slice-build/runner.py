#!/usr/bin/env python3
"""The command runner of the Idea to Code flow.

`runner.py run <key> [--run <run folder>] [--stage <stage>] [--slice <S>] [--part <a-g>]
[-- <word>...]` runs the command `repo.commands.<key>` of `i2c.yaml` from the root of the repo,
through the shell as written, with each word after `--` added as one quoted argument, and exits
with the exit code of the command. With `--run` it appends one line to the log of the
run folder; without it, it prints the seconds on one line of stderr.

`runner.py list --change <change> --slice <S> --base <branch> [--add <path>]...` prints the test
list of a slice, one line `<path>  <source>` per test, sorted, each path once. The sources are
`tests commit` (a file that matches `repo.commands.test_files` in a tests commit since the base,
unless a refine made it void, and that exists at HEAD), `may affect` (the `May affect` line of
the slice block in `design.md`) and `added` (`--add`).

`runner.py run coverage --base <branch> [--run <run folder>] [--stage <stage>] [-- <word>...]` and
`runner.py run planted_bugs ...` in the same form run `repo.commands.coverage` and
`repo.commands.planted_bugs` through the shell, with each word after `--` and then the full hash of
`git merge-base <branch> HEAD` added, each as one quoted argument; the base is the last word. With
no `--base`, or a base that starts with `-`, they are refused. `runner.py run doc_examples [--run
<run folder>] [--stage <stage>] [-- <word>...]` runs `repo.commands.doc_examples` through the shell
as written, and takes no `--base`.

`runner.py run test_scope --change <change> --slice <S> --base <branch> [--add <path>]...`, or
`runner.py run test_scope --tests <path>...`, runs `repo.commands.test_scope.command` with no
shell and one argument per test (`each: path`, the default) or per folder (`each: folder`). A repo
with no `repo.commands.test_scope` runs `repo.commands.test`, the whole suite, and its line of
the log says `whole_suite: true`.

`runner.py find --base <branch> --test <path>... [--run <run folder>]` walks the commits of
`<branch>..HEAD`, oldest first, and runs the test list command with the given tests that exist
there at each code commit, in a scratch checkout of that commit that it removes after; at a commit
where none exists it runs nothing. With `--run` it appends one line to the log for each run, with
the key `test_scope`. A code commit has no
`Tests-For` trailer and changes a file outside `openspec/`. It prints the first code commit where
the command fails as `<hash>  <title>  <slice>`, the slice being the value of the nearest
`Tests-For` trailer before that commit, and exits 0; with no such commit it exits 1. The output of
the command goes to stderr. A repo with no `repo.commands.test_scope` is refused: find never runs
`repo.commands.test`.

`runner.py numbers --run <run folder> --base <branch>` prints the numbers of the build report as
two Markdown tables: `| Slice | Scenarios | Tests | Seconds of its test list |`, one row per slice,
and `| Stage | Seconds of the whole suite |`, one row per run of the whole suite. The log gives
the seconds: a run of a slice's test list is a line with the key `test_scope` and that slice, a
run of the whole suite a line with the key `test`; every other line counts for neither. The
commits of `<base>..HEAD` with a `Tests-For` trailer give the counts: the distinct `Scenario:`
lines and the `Fails when:` lines that they add, for each slice of the trailer. It exits 0.

The runner's own refusal is exit 125 and one line on stderr that starts with `runner:`; nothing
runs then. Standard library and PyYAML only.
"""

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

REFUSAL = 125
LOG_NAME = "commands.jsonl"
SHELL_KEYS = ("check", "test", "slice_check", "test_check", "doc_examples")
BASE_KEYS = ("coverage", "planted_bugs")
KEYS = SHELL_KEYS + BASE_KEYS + ("test_scope",)
SOURCES = ("tests commit", "may affect", "added")
BUILD_STAGES = ("Intake", "Set-up", "Tests first", "Code", "Whole suite and docs",
                "Report and hand-off")
VERIFY_STAGES = ("Intake", "Mechanical checks", "Reading checks", "Report and verdict",
                 "Fix round")
SHIP_STAGES = ("Final review", "Push and checks", "Archive", "Ready and merge")
STAGES = tuple(dict.fromkeys(BUILD_STAGES + VERIFY_STAGES + SHIP_STAGES))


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
    run.add_argument("--tests", nargs="+", help="test_scope: the exact list of tests to run")
    add_list_options(run)
    run.add_argument("--run", dest="run_folder", help="the run folder that holds the log")
    run.add_argument("--stage", choices=STAGES)
    run.add_argument("--slice", dest="slice_name")
    run.add_argument("--part", choices=tuple("abcdefg"))
    show = sub.add_parser("list", help="print the test list of a slice")
    show.add_argument("--slice", dest="slice_name", help="the slice, such as S2")
    add_list_options(show)
    find = sub.add_parser("find", help="print the code commit where a test first fails")
    find.add_argument("--base", help="the base branch of the working branch")
    find.add_argument("--test", nargs="+", help="the tests that failed in the whole suite")
    find.add_argument("--run", dest="run_folder", help="the run folder of the build")
    count = sub.add_parser("numbers", help="print the numbers of the build report")
    count.add_argument("--run", dest="run_folder", help="the run folder that holds the log")
    count.add_argument("--base", help="the base branch of the working branch")
    return parser


def add_list_options(parser):
    parser.add_argument("--change", help="the OpenSpec change that holds the slice")
    parser.add_argument("--base", help="the base branch of the working branch")
    parser.add_argument("--add", action="append", default=[], metavar="PATH",
                        help="a test of the test writer to add to the list; repeat per path")


def git(root, *args, check=True):
    """The output of git as text. Names that git prints keep their bytes: they decode with the
    file system's escape, so they encode back to the same bytes."""
    done = subprocess.run(["git", *args], cwd=root, capture_output=True)
    if done.returncode != 0 and check:
        raise Refusal("git %s failed: %s" % (" ".join(args),
                                             os.fsdecode(done.stderr).strip() or "no output"))
    return os.fsdecode(done.stdout) if done.returncode == 0 else None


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


def read_commands(root, key):
    """The block `repo.commands` of i2c.yaml; `key` names the command that is asked for."""
    config = root / "i2c.yaml"
    if not config.is_file():
        raise Refusal("%s holds no i2c.yaml, so it names no repo.commands.%s" % (root, key))
    try:
        data = yaml.safe_load(config.read_text(encoding="utf-8"))
    except yaml.YAMLError as err:
        raise Refusal("i2c.yaml does not parse: %s" % str(err).splitlines()[0])
    repo = data.get("repo") if isinstance(data, dict) else None
    commands = repo.get("commands") if isinstance(repo, dict) else None
    return commands if isinstance(commands, dict) else {}


def read_command(root, key):
    command = read_commands(root, key).get(key)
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


def design_block(root, change, slice_name):
    """The lines of the block `### <slice>:` of the design of the change, up to the next block."""
    design = root / "openspec" / "changes" / change / "design.md"
    lines = design.read_text(encoding="utf-8").splitlines() if design.is_file() else []
    block, inside = [], False
    for line in lines:
        if line.startswith("### " + slice_name + ":"):
            inside = True
        elif inside and re.match(r"##+ ", line):
            break
        elif inside:
            block.append(line)
    if not inside:
        raise Refusal("the design of the change %s holds no block for the slice %s"
                      % (change, slice_name))
    return block


def may_affect(block):
    for line in block:
        found = re.match(r"May affect:\s*(.*)$", line)
        if found:
            paths = [part.strip().strip("`").strip() for part in found.group(1).split(",")]
            return [path for path in paths if path and path.lower() != "none"]
    return []


def open_slices(root, change):
    """The numbers of the sections of tasks.md at HEAD that hold a `- [ ]` line."""
    text = git(root, "show", "HEAD:openspec/changes/%s/tasks.md" % change, check=False) or ""
    found, number = set(), None
    for line in text.splitlines():
        heading = re.match(r"## (\d+)\.", line)
        if heading:
            number = int(heading.group(1))
        elif line.startswith("## "):
            number = None
        elif number is not None and re.match(r"\s*- \[ \]", line):
            found.add(number)
    return found


def pattern_regex(pattern):
    """A glob of `repo.commands.test_files`: `*` stops at a slash, `**` does not."""
    out, at = [], 0
    while at < len(pattern):
        if pattern.startswith("**/", at):
            out.append("(?:.*/)?")
            at += 3
        elif pattern.startswith("**", at):
            out.append(".*")
            at += 2
        elif pattern[at] == "*":
            out.append("[^/]*")
            at += 1
        elif pattern[at] == "?":
            out.append("[^/]")
            at += 1
        else:
            out.append(re.escape(pattern[at]))
            at += 1
    return re.compile("".join(out), re.DOTALL)


def matches(patterns, path):
    """A glob with no slash matches the name of the file at any depth."""
    for pattern in patterns:
        target = path if "/" in pattern else path.rsplit("/", 1)[-1]
        if pattern_regex(pattern).fullmatch(target):
            return True
    return False


def test_file_patterns(root):
    value = read_commands(root, "test_files").get("test_files")
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise Refusal("i2c.yaml names no repo.commands.test_files, so no file of a tests commit "
                      "is a test")
    return value


def tests_of_commits(root, change, base):
    """The files of the tests commits since the base that match `repo.commands.test_files`,
    that no refine made void, and that HEAD holds."""
    form = ("%H%x1f%(trailers:key=Tests-For,valueonly,separator=%x2C)"
            "%x1f%(trailers:key=Refine-Of,valueonly,separator=%x2C)")
    records = [record.split("\x1f") for record in
               git(root, "log", "-z", "--format=" + form, base + "..HEAD", "--").split("\0")
               if record.strip()]
    newest_refine = next((at for at, record in enumerate(records) if record[2].strip()), None)
    open_numbers = open_slices(root, change)
    kept = []
    for at, record in enumerate(records):
        values = [value.strip() for value in record[1].split(",") if value.strip()]
        if not values:
            continue
        numbers = [int(value[1:]) for value in values if re.fullmatch(r"S\d+", value)]
        void = newest_refine is not None and at > newest_refine and any(
            number in open_numbers for number in numbers)
        if not void:
            kept.append(record[0].strip())
    if not kept:
        return []
    patterns = test_file_patterns(root)
    at_head = set(git(root, "ls-tree", "-r", "-z", "--name-only", "HEAD").split("\0"))
    files = set()
    for commit in kept:
        names = git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", "-z",
                    "--diff-filter=d", commit).split("\0")
        files.update(name for name in names if name in at_head and matches(patterns, name))
    return sorted(files)


def check_list_options(args):
    """Refuse a missing option, a change name that is a path and a base that starts with `-`."""
    missing = [option for option, value in (("--change", args.change),
                                            ("--slice", args.slice_name),
                                            ("--base", args.base)) if not value]
    if missing:
        raise Refusal("the test list of a slice needs %s" % ", ".join(missing))
    if Path(args.change).name != args.change or args.change in (".", ".."):
        raise Refusal("%s is no name of a change" % args.change)
    if args.base.startswith("-"):
        raise Refusal("%s is no name of a branch" % args.base)


def test_list(root, args):
    """The test list of a slice as a dict `path -> source`."""
    check_list_options(args)
    block = design_block(root, args.change, args.slice_name)
    found = {}
    for source, paths in (("added", args.add), ("may affect", may_affect(block)),
                          ("tests commit", tests_of_commits(root, args.change, args.base))):
        for path in paths:
            found[path] = source
    return found


def cmd_list(args, root):
    found = test_list(root, args)
    for path in sorted(found):
        sys.stdout.buffer.write(os.fsencode("%s  %s\n" % (path, found[path])))
    sys.stdout.buffer.flush()
    return 0


def as_argument(path):
    """A path as one word of a command; a path that starts with `-` is no option."""
    return "./" + path if path.startswith("-") else path


def scope_argv(command, each, tests):
    if each == "folder":
        words = sorted({os.path.dirname(path).rstrip("/") or "." for path in tests})
    else:
        words = list(tests)
    return command + [as_argument(word) for word in words]


def read_scope(root):
    """`repo.commands.test_scope` as (the words of the command, each), or None when absent."""
    block = read_commands(root, "test_scope").get("test_scope")
    if block is None:
        return None
    command = block.get("command") if isinstance(block, dict) else None
    each = block.get("each", "path") if isinstance(block, dict) else None
    if (not isinstance(command, list) or not command
            or not all(isinstance(word, str) and word for word in command)):
        raise Refusal("repo.commands.test_scope.command is no list of words")
    if each not in ("path", "folder"):
        raise Refusal("repo.commands.test_scope.each is path or folder, not %r" % (each,))
    return command, each


def execute(args, root, key, command, shell, tests, whole_suite):
    """Run the command from the root, then log one line or print the seconds. Returns its exit
    code. `command` is text for the shell, else the list of words."""
    log = None
    if args.run_folder:
        folder = Path(args.run_folder)
        if not folder.is_dir():
            raise Refusal("the run folder %s does not exist" % folder)
        log = folder / LOG_NAME
    at = datetime.now(timezone.utc)
    started = time.monotonic()
    try:
        done = subprocess.run(command, shell=shell, cwd=root)
    except OSError as err:
        raise Refusal("cannot run the command of repo.commands.%s: %s" % (key, err))
    seconds = round(time.monotonic() - started, 1)
    code = done.returncode if done.returncode >= 0 else 128 - done.returncode
    if log is None:
        print("runner: %ss" % seconds, file=sys.stderr)
        return code
    append_log(log, at, key, command if shell else shlex.join(command), args, commit_mark(root),
               code, seconds, tests, whole_suite)
    return code


def append_log(log, at, key, command, args, commit, code, seconds, tests, whole_suite):
    """Append the line of one run of a command to the log of the run folder."""
    line = {
        "at": at.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "key": key,
        "command": command,
        "stage": getattr(args, "stage", None),
        "slice": getattr(args, "slice_name", None),
        "part": getattr(args, "part", None),
        "commit": commit,
        "exit": code,
        "seconds": seconds,
        "tests": tests,
        "whole_suite": whole_suite,
    }
    with log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(line) + "\n")


def cmd_run(args, root, words):
    if args.key not in KEYS:
        raise Refusal("%s is no key that run takes: use one of %s" % (args.key, ", ".join(KEYS)))
    if args.key == "test_scope":
        return cmd_run_scope(args, root, words)
    if args.tests or args.add or args.change or (args.base and args.key not in BASE_KEYS):
        raise Refusal("--tests, --add and --change belong to run test_scope, and --base to "
                      "run test_scope, coverage and planted_bugs")
    base = None
    if args.key in BASE_KEYS:
        if not args.base:
            raise Refusal("run %s needs --base" % args.key)
        if args.base.startswith("-"):
            raise Refusal("%s is no name of a branch" % args.base)
    command = read_command(root, args.key)
    if args.key in BASE_KEYS:
        base = git(root, "merge-base", args.base, "HEAD").strip()
    if words:
        command += " " + " ".join(shlex.quote(word) for word in words)
    if base:
        command += " " + shlex.quote(base)
    return execute(args, root, args.key, command, True, None, args.key == "test")


def cmd_run_scope(args, root, words):
    if words:
        raise Refusal("run test_scope takes no word after --")
    if args.tests and args.add:
        raise Refusal("--tests is the exact list: it takes no --add")
    scope = read_scope(root)
    if args.tests:
        tests = list(dict.fromkeys(args.tests))
    elif scope is None:
        check_list_options(args)
        tests = []
    else:
        tests = sorted(test_list(root, args))
    if scope is None:
        return execute(args, root, "test_scope", read_command(root, "test"), True, None, True)
    if not tests:
        raise Refusal("the test list is empty, and the command would run the whole suite")
    command, each = scope
    return execute(args, root, "test_scope", scope_argv(command, each, tests), False,
                   len(tests), False)


def code_commits(root, base):
    """The commits of `base..HEAD`, oldest first, as (hash, title, slice, is a code commit). The
    slice is the value of the nearest `Tests-For` trailer at or before the commit, or `-`."""
    form = "%H%x1f%s%x1f%(trailers:key=Tests-For,valueonly,separator=%x2C)"
    out, current = [], "-"
    for record in git(root, "log", "-z", "--reverse", "--format=" + form, base + "..HEAD",
                      "--").split("\0"):
        if not record.strip():
            continue
        commit, title, trailer = (record.strip("\n") + "\x1f\x1f").split("\x1f")[:3]
        values = [value.strip() for value in trailer.split(",") if value.strip()]
        if values:
            current = values[-1]
            out.append((commit, title, current, False))
            continue
        names = [name for name in git(root, "diff-tree", "--root", "--no-commit-id",
                                      "--name-only", "-r", "-z", commit).split("\0") if name]
        out.append((commit, title, current,
                    any(not name.startswith("openspec/") for name in names)))
    return out


def exists_at(root, commit, path):
    """Whether the path exists at the commit."""
    return subprocess.run(["git", "cat-file", "-e", "%s:%s" % (commit, path)], cwd=root,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def fails_at(root, commit, command, each, tests, log=None):
    """Whether the test list command fails at the commit, run from a scratch checkout of it with
    the tests that exist at the commit; at a commit where none exists it runs nothing and does not
    fail. With a log, one line for each run. The checkout, its folder and its worktree entry are
    gone after, also on an error."""
    tests = [path for path in tests if exists_at(root, commit, path)]
    if not tests:
        return False
    argv = scope_argv(command, each, tests)
    scratch = Path(tempfile.mkdtemp(prefix="runner-find-"))
    checkout = scratch / "checkout"
    try:
        git(root, "worktree", "add", "--detach", str(checkout), commit)
        at = datetime.now(timezone.utc)
        started = time.monotonic()
        try:
            done = subprocess.run(argv, cwd=checkout, stdout=sys.stderr)
        except OSError as err:
            raise Refusal("cannot run the command of repo.commands.test_scope: %s" % err)
        if log is not None:
            code = done.returncode if done.returncode >= 0 else 128 - done.returncode
            append_log(log, at, "test_scope", shlex.join(argv), None,
                       commit_mark(checkout), code, round(time.monotonic() - started, 1),
                       len(tests), False)
        return done.returncode != 0
    finally:
        git(root, "worktree", "remove", "--force", str(checkout), check=False)
        shutil.rmtree(scratch, ignore_errors=True)
        git(root, "worktree", "prune", check=False)


def cmd_find(args, root):
    for option, value in (("--base", args.base), ("--test", args.test)):
        if not value:
            raise Refusal("find needs %s" % option)
    if args.base.startswith("-"):
        raise Refusal("%s is no name of a branch" % args.base)
    scope = read_scope(root)
    if scope is None:
        raise Refusal("find needs repo.commands.test_scope: the repo names none, and find never "
                      "runs the whole suite")
    log = None
    if args.run_folder:
        if not Path(args.run_folder).is_dir():
            raise Refusal("the run folder %s does not exist" % args.run_folder)
        log = Path(args.run_folder) / LOG_NAME
    command, each = scope
    tests = list(dict.fromkeys(args.test))
    for commit, title, slice_name, is_code in code_commits(root, args.base):
        if is_code and fails_at(root, commit, command, each, tests, log):
            sys.stdout.buffer.write(os.fsencode("%s  %s  %s\n" % (commit, title, slice_name)))
            sys.stdout.buffer.flush()
            return 0
    return 1


SCENARIO_LINE = re.compile(r"^\+\s*(?:(?:#|//)\s*|\"\"\"\s*)?Scenario:\s*(.*?)\s*$")
FAILS_WHEN_LINE = re.compile(r"^\+\s*(?:(?:#|//)\s*|\"\"\"\s*)?Fails when:\s*(.*?)\s*$")


def tests_added(root, base):
    """For each slice of a `Tests-For` trailer in `base..HEAD`: (the set of the scenario lines,
    the number of the fails-when lines) that its tests commits add."""
    form = "%H%x1f%(trailers:key=Tests-For,valueonly,separator=%x2C)"
    found = {}
    for record in git(root, "log", "-z", "--format=" + form, base + "..HEAD", "--").split("\0"):
        if not record.strip():
            continue
        commit, trailer = (record.strip("\n") + "\x1f").split("\x1f")[:2]
        names = [value.strip() for value in trailer.split(",") if value.strip()]
        if not names:
            continue
        patch = git(root, "diff-tree", "-p", "--root", "--no-commit-id", "-U0", "-r",
                    commit.strip()).splitlines()
        scenarios = {m.group(1) for m in map(SCENARIO_LINE.match, patch) if m and m.group(1)}
        fails = sum(1 for line in patch if FAILS_WHEN_LINE.match(line))
        for name in names:
            seen, count = found.setdefault(name, (set(), 0))
            found[name] = (seen | scenarios, count + fails)
    return found


def read_log(folder):
    log = folder / LOG_NAME
    lines = []
    for text in log.read_text(encoding="utf-8").splitlines() if log.is_file() else []:
        try:
            line = json.loads(text)
        except ValueError:
            continue
        if isinstance(line, dict):
            lines.append(line)
    return lines


def seconds_text(value):
    return ("%.1f" % value).rstrip("0").rstrip(".") if isinstance(value, (int, float)) else "?"


def cmd_numbers(args, root):
    for option, value in (("--run", args.run_folder), ("--base", args.base)):
        if not value:
            raise Refusal("numbers needs %s" % option)
    if args.base.startswith("-"):
        raise Refusal("%s is no name of a branch" % args.base)
    folder = Path(args.run_folder)
    if not folder.is_dir():
        raise Refusal("the run folder %s does not exist" % folder)
    added = tests_added(root, args.base)
    runs, whole = {}, []
    for line in read_log(folder):
        if line.get("key") == "test_scope" and line.get("slice"):
            runs.setdefault(line["slice"], []).append(line.get("seconds"))
        elif line.get("key") == "test":
            whole.append((line.get("stage") or "-", line.get("seconds")))
    slices = sorted(set(added) | set(runs),
                    key=lambda name: (0, int(name[1:])) if re.fullmatch(r"S\d+", name)
                    else (1, name))
    print("| Slice | Scenarios | Tests | Seconds of its test list |")
    print("| --- | --- | --- | --- |")
    for name in slices:
        scenarios, tests = added.get(name, (set(), 0))
        print("| %s | %d | %d | %s |" % (name, len(scenarios), tests,
                                         ", ".join(seconds_text(s) for s in runs.get(name, []))
                                         or "-"))
    print()
    print("| Stage | Seconds of the whole suite |")
    print("| --- | --- |")
    for stage, seconds in whole:
        print("| %s | %s |" % (stage, seconds_text(seconds)))
    return 0


def run_cli(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    head, words = split_words(argv)
    try:
        parser = build_parser()
        args = parser.parse_args(head)
        if args.command == "list":
            return cmd_list(args, repo_root(args.root))
        if args.command == "find":
            return cmd_find(args, repo_root(args.root))
        if args.command == "numbers":
            return cmd_numbers(args, repo_root(args.root))
        if args.command != "run":
            raise Refusal("give a command: run, list, find or numbers")
        return cmd_run(args, repo_root(args.root), words)
    except Refusal as refusal:
        print("runner: %s" % refusal, file=sys.stderr)
        return REFUSAL


if __name__ == "__main__":
    sys.exit(run_cli())
