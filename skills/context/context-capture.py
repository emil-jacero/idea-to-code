#!/usr/bin/env python3
"""context-capture: the entry of the plugin hooks, called with the event name.

    context-capture prompt | propose | stop | compact | end

The hook's JSON comes on standard input. The run of the session is the run folder of the project whose
newest `event` names `session_id`. A hook never runs text of a message: the owner's text goes to the
proposer on standard input only, in an argument list that code fixes, with no shell. The exit is 0.

The events:
  prompt   runs `context-inbox read` and `context-artifacts scan --no-stamp` on the owner's text (on standard
           input), runs no `gh`, and prints a `hookSpecificOutput` with one `additionalContext` line when it
           recorded something, the reader stopped on a format break or the reader wrote a card fault.
  propose  gives the owner's text to `context-propose message` with the source `hook:propose/<session id>`, then
           runs `context-artifacts stamp`. An Inbox reply (a prompt that starts with `Plannotator Inbox:`) gives
           the owner's words only, with the source `hook:propose/<message id>`. It does nothing when
           `global.capture.proposals` is `off`. A failing proposer becomes one `status` fault, part `capture`.
  stop     runs `context-inbox read` and `context-artifacts stamp`.
  compact  runs `context-inbox read` and prints one line that names `context-print resume`.
  end      runs `context-inbox read` only.
A prompt that starts with `<task-notification>` is skipped by `prompt` and `propose`. Each event keeps a budget
below its hook timeout (`prompt` 1 s, `stop` 8 s, `compact` 8 s, `end` 1.5 s), counted from the start of its
process, hands the rest of it to `context-inbox read --budget` and, in `stop`, to `context-artifacts stamp
--budget`, and starts no call past it; a read cut short goes on at the next event. `propose` has no timeout: the
stamp after its proposer has the budget of `stop`, counted from the end of the proposer. The test setting
`CONTEXT_BUDGET_FACTOR`, a number above 1, multiplies each of these budgets, the one of that stamp included; any
other value leaves the real budgets. The hook config sets no such variable.
"""
import json
import os
import subprocess
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402
import context_key  # noqa: E402

STARTED = time.monotonic()
HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS_PROMPT = "<task-notification>"
WAKE_PREFIX = "Plannotator Inbox:"
WAKE_ID = re.compile(r"\((msg_[A-Za-z0-9]+)\)\s*$")
WAKE_THREAD = re.compile(r"^\[thread [^\]\n]*\]$")
def _budget_factor():
    """The number in `CONTEXT_BUDGET_FACTOR` when it is above 1, else 1: a test setting that widens each budget."""
    try:
        factor = float(os.environ.get("CONTEXT_BUDGET_FACTOR", ""))
    except ValueError:
        return 1.0
    return factor if factor > 1 and factor != float("inf") else 1.0


# The budget of each event in seconds, below its timeout in `.claude-plugin/hooks.json`, times the factor of the
# test setting `CONTEXT_BUDGET_FACTOR` (1 when it is unset, empty, no number or not above 1).
BUDGETS = {name: seconds * _budget_factor()
           for name, seconds in {"prompt": 1.0, "stop": 8.0, "compact": 8.0, "end": 1.5}.items()}
# What is kept back from the budget for the start of the reader and the end of a scan that has begun.
RESERVE = 0.3
# The time limit in seconds of the proposer call of the event `propose`, which runs a model command.
PROPOSER_LIMIT = 120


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


def session_run(data):
    """(cwd, run folder) of the session of the hook's input; the run is None when no run names the session."""
    given = data.get("cwd")
    cwd = given if isinstance(given, str) and os.path.isdir(given) else os.getcwd()
    session = data.get("session_id")
    if not isinstance(session, str):
        return cwd, None
    return cwd, run_of(cwd, session)


def is_owner_prompt(data):
    text = data.get("prompt")
    return isinstance(text, str) and bool(text.strip()) and not text.startswith(HARNESS_PROMPT)


class Budget:
    """The time that an event may still spend: a call starts only while `left()` is above 0. It counts from
    `start`, by default the start of the process, so the git calls of `session_run` spend it too."""

    def __init__(self, seconds, start=None):
        self.end = (STARTED if start is None else start) + seconds

    def left(self):
        return self.end - time.monotonic()


def call(name, args, cwd, text=None, limit=None):
    """Run one sibling command with a fixed argument list and no shell; the text goes on standard input."""
    command = [sys.executable, os.path.join(HERE, name), *args]
    return subprocess.run(command, input=text if text is not None else "", capture_output=True, text=True, cwd=cwd,
                          timeout=limit)


def read_inbox(run, cwd, budget):
    """Run `context-inbox read` with the rest of the budget; the result, or None when the budget is spent."""
    seconds = budget.left() - RESERVE
    if seconds <= 0:
        return None
    return call("context-inbox.py", ["read", "--run", run, "--budget", "%.3f" % seconds], cwd)


def stamp(run, cwd, budget):
    """Run `context-artifacts stamp` with the rest of the budget, which it keeps to for each `gh` call."""
    seconds = budget.left() - RESERVE
    if seconds > 0:
        call("context-artifacts.py", ["stamp", "--run", run, "--budget", "%.3f" % seconds], cwd)


def written_lines(done):
    """The record lines that a command printed: `<id> <type> ...`; its `cursor` line is not one."""
    if done is None:
        return []
    return [line.strip() for line in done.stdout.splitlines()
            if line.strip() and not line.startswith("cursor ") and len(line.split()) >= 2]


def one_line(text):
    return " ".join(text.split())


def prompt(data):
    """Record what the owner did and said, and say so in one line of context."""
    if not is_owner_prompt(data):
        return
    cwd, run = session_run(data)
    if run is None:
        return
    budget = Budget(BUDGETS["prompt"])
    reader = read_inbox(run, cwd, budget)
    text = data["prompt"]
    scanned = None
    if not text.startswith(WAKE_PREFIX) and budget.left() > 0:
        scanned = call("context-artifacts.py", ["scan", "--run", run, "--source", "hook:prompt/%s" % data["session_id"],
                                                "--author", "owner", "--no-stamp"], cwd, text)
    parts = []
    lines = written_lines(reader) + written_lines(scanned)
    if lines:
        parts.append("recorded " + ", ".join("%s %s" % tuple(line.split()[:2]) for line in lines))
    if reader is not None and reader.returncode == 1:
        for found in reader.stderr.splitlines():
            if found.strip():
                parts.append(one_line(found))
    if not parts:
        return
    line = "context-capture: " + "; ".join(parts)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": line}}))


def owner_words(text):
    """(words, message id) of an Inbox reply: the lines between the first line and the thread line."""
    first, _, rest = text.partition("\n")
    found = WAKE_ID.search(first)
    lines = rest.rstrip().split("\n")
    if lines and WAKE_THREAD.match(lines[-1].strip()):
        lines = lines[:-1]
    return "\n".join(lines).strip(), found.group(1) if found else None


def note_fault(run, why):
    context_core.append(run, "status", {"state": "fault", "part": "capture", "why": one_line(why)[:500]},
                        by="tool", source="tool:context-capture")


def propose(data):
    """Give the owner's prompt to the proposer."""
    if not is_owner_prompt(data):
        return
    text = data["prompt"]
    session = data["session_id"] if isinstance(data.get("session_id"), str) else None
    cwd, run = session_run(data)
    if run is None or context_key.capture_proposals(cwd) == "off":
        return
    ref = session
    if text.startswith(WAKE_PREFIX):
        text, reply = owner_words(text)
        if not text:
            return
        ref = reply or session
    try:
        done = call("context-propose.py", ["message", "--run", run, "--source", "hook:propose/%s" % ref], cwd, text,
                    limit=PROPOSER_LIMIT)
        if done.returncode != 0:
            note_fault(run, "the proposer exited %d: %s" % (done.returncode, done.stderr.strip()[:300]))
    except subprocess.TimeoutExpired:
        note_fault(run, "the proposer did not finish within %d s" % PROPOSER_LIMIT)
    except Exception as error:  # noqa: BLE001
        note_fault(run, "the proposer did not run: %s" % error)
    # The proposer ran for as long as it took: the stamp has the budget of `stop`, counted from here.
    stamp(run, cwd, Budget(BUDGETS["stop"], start=time.monotonic()))


def stop(data):
    """Run the reader, then stamp the mentions that wait."""
    cwd, run = session_run(data)
    if run is None:
        return
    budget = Budget(BUDGETS["stop"])
    read_inbox(run, cwd, budget)
    stamp(run, cwd, budget)


def compact(data):
    """Run the reader and name the resume print for the session after the compaction."""
    cwd, run = session_run(data)
    if run is None:
        return
    read_inbox(run, cwd, Budget(BUDGETS["compact"]))
    print("After the compaction, run `python3 %s resume --run %s` (context-print resume) to read the run again."
          % (os.path.join(HERE, "context-print.py"), run))


def end(data):
    """Run the reader only: the cheapest read."""
    cwd, run = session_run(data)
    if run is None:
        return
    read_inbox(run, cwd, Budget(BUDGETS["end"]))


EVENTS = {"prompt": prompt, "propose": propose, "stop": stop, "compact": compact, "end": end}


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
