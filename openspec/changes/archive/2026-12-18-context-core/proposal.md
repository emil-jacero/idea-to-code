## Why

The question ledger keeps only the Idea phase well. It holds a form that is larger than what any reader reads, it moves between folders over the life of a run, and it loses the choices of agents in Build and Verify. The owner wants a log that loses nothing, so that a session resumed after a week finds everything important recorded. The records are also the ground for a later skill that analyses them and learns from them, so that future runs improve: the owner names recording everything a prerequisite for that skill. The skill itself is not part of the six changes.

This is change 1 of 6 of the context system, whose design is `docs/design/context-system.md`. It builds the base that the other five changes use: the core library, the first ten record types, the command that writes records and the prints that read them back. It lives beside the old ledger and changes nothing it does.

## What Changes

- Add the core library `skills/context/context_core/`: the record envelope, the types as data files, append with a lock, replay, the home-folder rewrite, ids, the clock, the run of a session and the model call.
- Add ten type files: `question`, `answer`, `decision`, `claim`, `want`, `like`, `correction`, `critical`, `event` and `status`.
- Add the command `context-record` with `add`, `answer` and `check`.
- Add the command `context-print` with `resume`, `decisions`, `cards` and `autonomy`.
- Leave `skills/ledger/` and every skill untouched. No skill calls a new command before change 6.

Out of scope: the types `interaction`, `artifact`, `lead`, `proposal` and `confirm`; the commands `context-inbox`, `context-capture`, `context-propose`, `context-artifacts`, `context-search`, `context-output` and `context-convert`; the prints `batch` and `leads`; the skill text; the config key. Later changes add them.

## Capabilities

### New Capabilities

- `context-log`: the record envelope, the types as data, append and replay, locking, ids and the home-folder rewrite.
- `context-record`: the command that adds records, answers questions and checks the log and a change folder.
- `context-print`: the resume, decisions, cards and autonomy prints.

### Modified Capabilities

None.

## Impact

New files under `skills/context/` and `maintainer/`. Three existing files change: `README.md`, `maintainer/check_tree.py` (the new folder counts in check 9) and `docs/design/context-system.md`. The change adds no library: the standard library and PyYAML, which the repo has.
