#!/usr/bin/env python3
"""The compaction hooks of the plugin, for Claude Code.

Run:  python3 hooks/compaction.py pre|start|post

  pre    the text that makes the summary of a compaction start with "Session state".
  start  the text for the session that goes on after a compaction, with the session
         title as one more line when the input holds one.
  post   saves the summary of the compaction as a new file in the folder `compactions` of
         the run folder of the run whose log (`log.jsonl`) holds the newest `event` record that names the session, with rights for
         the person only. It prints nothing; with no such run it writes nothing.

Each mode reads the hook input, one JSON object, from standard input. It prints nothing
and ends with the exit code 0 on every fault, for a subagent, with the switch
`global.compaction_hooks` set to `off` or `false` in the workspace file (the i2c.yaml with the block
`workspace` in the folder above the main checkout) or, with no value there, in the i2c.yaml of the
checkout, and in a checkout with no i2c.yaml. A file with no `version` is read at
`parts.compaction_hooks`. The files are read by a line pattern, with no parser.
Its calls of `git` share a time budget of 6 seconds, below the 10 seconds of the hook config; a call
that the budget has no room for counts as a failed `git`.
It writes nothing to standard error: the exit code 2 of a hook before a compaction
blocks the compaction.
"""

import json
import os
import re
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PRE_TEXT = """\
Start the summary with a section headed "Session state". Copy each item below into it exactly as the conversation gives it. Write "none" for an item that the conversation does not hold.
- The name of this session, its role (worker, chief of staff, or none) and the name of the session that started it.
- The Inbox thread id and name, and the Board card id.
- The working directory, the worktree path and the branch.
- The run folder path and the name of the OpenSpec change.
- The step command in progress, the slice or task in progress, and what is finished.
- Each question that waits for the owner, with its message id.
- Each instruction that the owner typed in this conversation and that still applies.
- The next action."""

START_TEXT = """\
This session was just compacted. The summary is a lossy copy; the files are the record.
1. Read "Session state" in the summary.
2. In a run of the Idea to Code flow, run context-print resume with the run folder that Session state names, and read what it prints.
3. Load again each skill whose rules the next action needs. A worker loads idea-to-code:worker and idea-to-code:inbox first.
4. Read your Inbox thread with read_thread, so that each question reaches the owner once.
Then continue with the next action that Session state names."""

MODES = ("pre", "start", "post")
TRIGGERS = ("manual", "auto")
OFF_VALUES = ("off", "false")

# The calls of `git` of one run share this many seconds, counted from the start of the script.
# The hook config gives a hook 10 seconds; the rest is room for the start of the interpreter,
# for the write of the file and for the stop of a `git` that ran out of time.
GIT_BUDGET = 6.0
STARTED = time.monotonic()


def git_output(cwd, *args):
    """The standard output of `git -C cwd args`, stripped, or None on a failed `git`.

    A call that the time budget has no room for, or that the budget ends, counts as a failed
    `git`; the process of such a call, and its children, are stopped.
    """
    left = GIT_BUDGET - (time.monotonic() - STARTED)
    if left <= 0:
        return None
    try:
        proc = subprocess.Popen(["git", "-C", cwd, *args], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, start_new_session=True)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    try:
        out, _ = proc.communicate(timeout=left)
    except BaseException:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            proc.kill()
        proc.wait()
        return None
    return out.strip() if proc.returncode == 0 else None


def read_input():
    """The hook input as a dict, or None when it is no JSON object."""
    try:
        data = json.loads(sys.stdin.read())
    except (ValueError, OSError):
        return None
    return data if isinstance(data, dict) else None


def checkout_root(cwd):
    """The root of the git checkout that holds `cwd`, or None."""
    top = git_output(cwd, "rev-parse", "--show-toplevel")
    return Path(top) if top else None


def read_file_lines(path):
    """The lines of a file, or None when it cannot be read."""
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError):
        return None


def top_level_keys(lines):
    """The names of the keys at the top level of a file, by a line pattern."""
    names = set()
    for line in lines:
        match = re.match(r"([A-Za-z_][\w-]*)\s*:", line)
        if match:
            names.add(match.group(1))
    return names


def switch_in_block(lines, block, key):
    """The value of `key` that stands directly in the top-level `block`, lowercase, or None.

    The keys of a block stand at the indent of its first line; a deeper line, a comment line and
    a key of the same name in another block do not count.
    """
    in_block = False
    indent = None
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            in_block = line.split("#")[0].strip() == block + ":"
            indent = None
            continue
        if not in_block:
            continue
        if indent is None:
            indent = len(line) - len(line.lstrip())
        match = re.match(r" {%d}%s: *(.*)$" % (indent, re.escape(key)), line)
        if match:
            value = match.group(1).split("#")[0].strip().strip("\"'").lower()
            if value:
                return value
    return None


def hooks_are_on(root, workspace_dir):
    """False with no i2c.yaml; else the switch `global.compaction_hooks` decides: the workspace file
    first, then the repo file; a file with no `version` is read at `parts.compaction_hooks`.
    With no value the hooks run."""
    lines = read_file_lines(root / "i2c.yaml")
    if lines is None:
        return False
    if workspace_dir is not None:
        above = read_file_lines(workspace_dir / "i2c.yaml")
        if above is not None and "workspace" in top_level_keys(above):
            value = switch_in_block(above, "global", "compaction_hooks")
            if value is not None:
                return value not in OFF_VALUES
    if "version" in top_level_keys(lines):
        value = switch_in_block(lines, "global", "compaction_hooks")
    else:
        value = switch_in_block(lines, "parts", "compaction_hooks")
    return value not in OFF_VALUES


def session_line(data):
    """The line that names the session, or None with no title."""
    title = data.get("session_title")
    if isinstance(title, str) and title.strip():
        return "The name of this session is: %s" % title.strip()
    return None


def primary_checkout(cwd):
    """The root of the primary checkout, by the rule of Find the run folder in RUN.md."""
    def git(*args):
        return git_output(cwd, *args)

    common = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common:
        return None
    worktree = git("config", "--file", str(Path(common) / "config"), "core.worktree")
    if worktree:
        return Path(os.path.realpath(os.path.join(common, worktree)))
    if common.endswith("/.git"):
        return Path(common[:-len("/.git")])
    return checkout_root(cwd)


def runs_folder(cwd):
    """`<home>/.i2c/runs/<project>/` of the project, or None."""
    primary = primary_checkout(cwd)
    if primary is None:
        return None
    project = str(primary).replace("/", "-")
    return Path(os.path.expanduser("~")) / ".i2c" / "runs" / project


def newest_event_of(log_file, session):
    """The `at` of the newest `event` record of `log_file` that names `session`, or None.

    Each line is read as JSON on its own; a line that is no JSON object, or no event record, is
    skipped.
    """
    newest = None
    try:
        with open(log_file, encoding="utf-8") as lines:
            for line in lines:
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                body = record.get("body") if isinstance(record, dict) else None
                if (not isinstance(body, dict) or record.get("type") != "event"
                        or body.get("session") != session):
                    continue
                at = record.get("at")
                if isinstance(at, str) and (newest is None or at > newest):
                    newest = at
    except (OSError, ValueError):
        return None
    return newest


def run_of_session(runs, session):
    """The run folder whose log holds the newest `event` naming `session`, or None."""
    best = None
    try:
        folders = sorted(p for p in runs.iterdir() if p.is_dir())
    except OSError:
        return None
    for folder in folders:
        at = newest_event_of(folder / "log.jsonl", session)
        if at is not None and (best is None or at >= best[0]):
            best = (at, folder)
    return best[1] if best else None


def save_summary(run_folder, trigger, summary):
    """Write `summary` as a new file of `compactions/`, rights for the person only."""
    target = run_folder / "compactions"
    try:
        target.mkdir(mode=0o700)
        target.chmod(0o700)
    except FileExistsError:
        pass
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    count = 1
    while True:
        suffix = "" if count == 1 else "-%d" % count
        path = target / ("%s-%s%s.md" % (stamp, trigger, suffix))
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            count += 1
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            os.fchmod(out.fileno(), 0o600)
            out.write(summary if summary.endswith("\n") else summary + "\n")
        return


def run(mode):
    """The text to print for a mode, empty on silence or fault."""
    if mode not in MODES:
        return ""
    data = read_input()
    if data is None or data.get("agent_id"):
        return ""
    cwd = data.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        return ""
    root = checkout_root(cwd)
    if root is None:
        return ""
    primary = primary_checkout(cwd)
    if not hooks_are_on(root, primary.parent if primary else None):
        return ""
    if mode == "pre":
        return PRE_TEXT + "\n"
    if mode == "post":
        summary, trigger = data.get("compact_summary"), data.get("trigger")
        session = data.get("session_id")
        if (isinstance(summary, str) and summary.strip() and trigger in TRIGGERS
                and isinstance(session, str) and session):
            runs = runs_folder(cwd)
            folder = run_of_session(runs, session) if runs else None
            if folder is not None:
                save_summary(folder, trigger, summary)
        return ""
    line = session_line(data)
    return START_TEXT + "\n" + (line + "\n" if line else "")


def main(argv):
    try:
        output = run(argv[0] if argv else "")
        if output:
            sys.stdout.write(output)
            sys.stdout.flush()
    except BaseException:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
