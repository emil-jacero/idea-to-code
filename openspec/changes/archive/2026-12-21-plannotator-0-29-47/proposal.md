# Proposal

## Why

Plannotator 0.29.47 was checked against the tools that ask the owner and read the answers back. Both 0.29.30 and 0.29.47 ran in sandboxes, on a copy of this project's Inbox store. `inbox call`, its answer, the store files and the record form hold as before, and `context-inbox read` gives the same records from both stores. Two refusals of a send still stop a message that should go:

- Since Plannotator 0.29.38, a `supersedes` ref that names a question the owner ticked and did not send is refused with `invalid_supersedes`, and nothing is sent. At the plan gate, the message that closes the review withdraws the build-or-park question with such a ref. If the owner ticked a choice there without pressing Send, the close of the review is lost, and `context-send say` exits 1.
- `context-send` sends a message again with no checklist only on `validation_error`. The `inbox call` command of both versions refuses a list of more than 12 steps with `invalid_arguments` and `steps:` in its message, so the fallback never fires for a list that is too long.

The findings and the runs are in `evidence/01-sandbox/`.

## What Changes

- A message that Plannotator refuses for its checklist, with `validation_error` or with `invalid_arguments` whose message names `steps`, goes again with no checklist.
- A message that Plannotator refuses for its `supersedes` refs, with `invalid_supersedes`, goes again with no `supersedes`. One line on standard error names the refs that were not withdrawn, and the message counts as sent. A card that the owner ticked stays as the owner left it.
- The plan gate of the inbox skill says what the session does when the build-or-park question was not withdrawn.

Out of scope: an install or version check of Plannotator, and a cap of the checklist at 12 steps.

## User stories

- As the owner who answers in the Inbox, I want the close of a review to reach me even when I ticked a choice without pressing Send, so that the review does not stay open.
- As the owner, I want a message to arrive when its checklist is refused, so that a long build still reports to me.
- As a session that sends with context-send, I want a refused `supersedes` or checklist to be handled and named on standard error, so that I know what was not withdrawn.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `context-send`: a refused checklist also covers `invalid_arguments` that names `steps`, and refused `supersedes` refs no longer stop a message.
- `plannotator-inbox`: a new requirement: the close of a review at the plan gate goes also when the build-or-park question cannot be withdrawn, and that question gets no second message.

## Impact

- `skills/context/context-send.py` (the send function shared by `ask`, `say` and the openers) and `maintainer/test_context_send.py`.
- `skills/context/REFERENCE.md`, `skills/inbox/SKILL.md`.
- No new library, no change of `i2c.yaml` and no file that setup writes.
