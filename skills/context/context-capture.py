#!/usr/bin/env python3
"""context-capture: the entry of the plugin hooks, called with the event name.

    context-capture prompt | propose | stop | compact | end

The hook's JSON comes on standard input. The run of the session is the run folder of the project whose
newest `event` names `session_id`. A hook never runs text of a message: the owner's text goes to the
proposer on standard input only, in an argument list that code fixes, with no shell. The exit is 0.

Built so far: `propose`, which gives the text of an owner prompt to `context-propose message` with the source
`hook:propose/<session id>`, and does nothing when `global.capture.proposals` is `off`. The events `prompt`, `stop`, `compact` and `end` are registered and do nothing yet.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402
import context_key  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS_PROMPT = "<task-notification>"


def _git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    done = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ""


def primary_checkout(cwd):
    """The root of the primary checkout of the repo that holds `cwd` (skills/grilling/RUN.md), or None."""
    common = _git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common:
        return None
    worktree = _git(cwd, "config", "--file", os.path.join(common, "config"), "core.worktree")
    if worktree:
        return os.path.normpath(os.path.join(common, worktree))
    if common.endswith("/.git"):
        return common[:-len("/.git")]
    return _git(cwd, "rev-parse", "--show-toplevel") or None


def run_of(cwd, session):
    """The run folder of the project of `cwd` whose newest `event` names the session, or None."""
    root = primary_checkout(cwd)
    if not root or not session:
        return None
    project = os.path.join(os.path.expanduser("~"), ".i2c", "runs", root.replace("/", "-"))
    if not os.path.isdir(project):
        return None
    runs = [os.path.join(project, n) for n in sorted(os.listdir(project))
            if os.path.isdir(os.path.join(project, n))]
    return context_core.run_of_session(runs, session)


def propose(data):
    """Give the owner's prompt to the proposer."""
    text = data.get("prompt")
    session = data.get("session_id")
    if not isinstance(text, str) or not text.strip() or text.startswith(HARNESS_PROMPT):
        return
    cwd = data.get("cwd") if isinstance(data.get("cwd"), str) and os.path.isdir(data.get("cwd") or "") else os.getcwd()
    if context_key.capture_proposals(cwd) == "off":
        return
    run = run_of(cwd, session)
    if run is None:
        return
    command = [sys.executable, os.path.join(HERE, "context-propose.py"), "message", "--run", run,
               "--source", "hook:propose/%s" % session]
    subprocess.run(command, input=text, capture_output=True, text=True, cwd=cwd, timeout=120)


EVENTS = {"propose": propose}


def run_hook(argv):
    """Run one event. Every fault is swallowed: a hook that exits 2 blocks the prompt."""
    try:
        handler = EVENTS.get(argv[0]) if argv else None
        data = json.loads(sys.stdin.read())
        if handler is not None and isinstance(data, dict):
            handler(data)
    except Exception:  # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    sys.exit(run_hook(sys.argv[1:]))
