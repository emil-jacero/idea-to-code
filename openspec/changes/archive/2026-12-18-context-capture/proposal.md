## Why

The context system keeps what a run must not lose. Change 1 to 3 build the core, the record command, the Inbox reader and the artifact extractor, but a person or an agent must still call each of them. Nothing yet records what the owner says in the chat, nothing finds the want, the like or the choice that no one wrote down, and nothing asks the owner to confirm it.

This change adds the capture hooks that run on their own, the proposer and the transcript net that sort what no one recorded, and the phase-end batch of cards where the owner decides what counts. It also adds the config key that sets what a proposal does. The design of the whole system is `docs/design/context-system.md`; this is its change 4 of 6.

## What changes

- A command `context-capture` with five events (`prompt`, `propose`, `stop`, `compact`, `end`), registered in the plugin hook config `.claude-plugin/hooks.json` beside the compaction hooks that stay as they are.
- A command `context-propose` with two subcommands: `message` for one owner message and `transcript` for the stretch of a phase. Both call a model through the command in `CONTEXT_MODEL`, a stub in tests, and are off when no model command exists.
- The type files of `proposal` and `confirm`.
- The print `context-print batch`: one card per waiting proposal of a phase, in the Inbox form or the chat form; and the waiting proposals in `context-print resume`.
- The Inbox reader maps an answered batch card to a `confirm` on its proposal.
- Each hook entry holds a `timeout` (`prompt` 5, `stop` 10, `compact` 10, `end` 2 seconds), and a hook appends whole records or none. The state of a pull request or issue is stamped in the `async` hook and at `stop`, never in the waiting `prompt` hook.
- The proposer and the hooks read the key `global.capture.proposals` (`confirm`, `direct` or `off`, default `confirm`), the workspace file first. The check script, its docs and the example file take the key in change 6, with the next free config version.

## Out of scope

- The core, the record command, the Inbox reader and the artifact extractor: changes 1 to 3. This change only adds requirements to their capabilities.
- The search and its "may repeat" line on a card, the leads print and the outputs: change 5.
- Moving any skill to the new commands, the key in the check script with its config version step, `hooks/compaction.py` and the old ledger: change 6. Until then no skill calls these commands, and the hooks find no run that names the session, so they write nothing in a real run.
- A hook for agy. agy has no tested hook path.
- The quality of the model. It is an evaluation run by hand, not a test.

## User stories

- As an owner, I want what I say in the chat checked for a lasting want, like or correction, so that a rule I give once is not lost.
- As an owner, I want the choices that an agent made proposed to me at the end of a phase, so that I decide which ones count.
- As an owner, I want one batch of cards per phase, so that I confirm or drop each proposal in one place.
- As an owner, I want to turn the proposer off or let it write directly, so that the cost and the noise are mine to set.
- As a maintainer, I want a hook that never runs message text and never blocks a prompt, so that capture cannot harm a session.

## Capabilities

### New Capabilities
- `context-capture`: the hooks that run on each prompt, turn end, compaction and session end.
- `context-propose`: the proposer of owner messages, the transcript net, and the type files of `proposal` and `confirm`.

### Modified Capabilities
- `context-print`: ADDED the batch print, and the waiting proposals in the resume print.
- `context-artifacts`: ADDED the budget of the stamp (fix round 1).
- `harness-support`: MODIFIED the scenario of the hooks before a compaction, which now names the hook of the compaction script, beside the capture hook (fix round 1).

## Impact

- New files: `skills/context/context-capture.py`, `skills/context/context-propose.py`, `skills/context/context_core/types/proposal.yaml`, `skills/context/context_core/types/confirm.yaml`, the batch part of `skills/context/context-print.py`.
- Changed files: `skills/context/context-inbox.py` (the batch card match), `.claude-plugin/hooks.json`.
- New tests: `maintainer/test_context_capture.py`, `maintainer/test_context_propose.py`, `maintainer/test_context_print_batch.py`.
