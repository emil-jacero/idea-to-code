#!/usr/bin/env python3
"""The compaction hooks of the plugin, for Claude Code.

Run:  python3 hooks/compaction.py pre|start

  pre    the text that makes the summary of a compaction start with "Session state".
  start  the text for the session that goes on after a compaction, with the session
         title as one more line when the input holds one.

Each mode reads the hook input, one JSON object, from standard input. It prints nothing
and ends with the exit code 0 on every fault, for a subagent, with the switch
`parts.compaction_hooks` set to `off` or `false`, and in a checkout with no i2c.yaml.
It writes nothing to standard error: the exit code 2 of a hook before a compaction
blocks the compaction.
"""

import json
import re
import subprocess
import sys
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
2. In a run of the Idea to Code flow, read run.yaml and the ledger in the run folder that Session state names.
3. Load again each skill whose rules the next action needs. A worker loads idea-to-code:worker and idea-to-code:inbox first.
4. Read your Inbox thread with read_thread, so that each question reaches the owner once.
Then continue with the next action that Session state names."""

MODES = ("pre", "start")
OFF_VALUES = ("off", "false")


def read_input():
    """The hook input as a dict, or None when it is no JSON object."""
    try:
        data = json.loads(sys.stdin.read())
    except (ValueError, OSError):
        return None
    return data if isinstance(data, dict) else None


def checkout_root(cwd):
    """The root of the git checkout that holds `cwd`, or None."""
    try:
        done = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"],
                              capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    if done.returncode != 0 or not done.stdout.strip():
        return None
    return Path(done.stdout.strip())


def hooks_are_on(root):
    """False with no i2c.yaml; else true unless the `parts` block turns the hooks off."""
    try:
        lines = (root / "i2c.yaml").read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError):
        return False
    in_parts = False
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            in_parts = line.split("#")[0].strip() == "parts:"
            continue
        if in_parts:
            match = re.match(r"\s+compaction_hooks:\s*(.*)$", line)
            if match:
                value = match.group(1).split("#")[0].strip().strip("\"'").lower()
                return value not in OFF_VALUES
    return True


def session_line(data):
    """The line that names the session, or None with no title."""
    title = data.get("session_title")
    if isinstance(title, str) and title.strip():
        return "The name of this session is: %s" % title.strip()
    return None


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
    if root is None or not hooks_are_on(root):
        return ""
    if mode == "pre":
        return PRE_TEXT + "\n"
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
