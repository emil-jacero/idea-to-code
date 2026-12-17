# Proposal

## Why

At an owner gate the flow sends a guided review and waits for the owner's verdict. The run cannot go on before it, but the thread of the run does not stand under "Stopped on you" in the Inbox. The owner then does not see that a run is blocked on them.

The cause is how Plannotator sorts its list. Only an open question or an open action item lifts a thread into "Stopped on you", "Holding up work" or "Waiting on you", and a `Stopped:` line picks the first. A review that waits for a verdict is neither: its thread stands under "New since you looked" at most, and under "Quiet" once the owner has opened it. See `evidence/01-inbox-section-rule/README.md`.

A live check showed the fix. A sample review whose note held one action item with a `Stopped:` line moved its thread to "Stopped on you", and the session closed the item itself when the verdict arrived. See `evidence/02-marker-in-a-review/README.md`.

## What Changes

- Each guided review that asks a verdict at an owner gate carries one action item with a `Stopped:` line in its note. This holds for the plan gate, the plan gate of a refine and the result gate, and at the result gate for each review that Ship sends: the first review, the review after feedback and the review of the commits after an approved commit.
- The session closes the item itself when the verdict arrives, so a gate still costs the owner one act: the verdict.
- When the verdict of the plan gate arrives and the build-or-park question is still open, the session withdraws that question. It counts as approve and build, as today.
- An item that the owner marks Done, Can't do it or Skip is no verdict: the gate keeps waiting.
- When Ship sends a review in place of a review that still waits, the item of the new review replaces the item of that review, so the thread holds one open item of the gate.
- The `inbox` skill holds the rule and the form of the item. The `owner-gate` skill points at it.

Out of scope:

- Every other wait of a run: a hand-over at `step`, a park, a build that stopped. Only a guided review that asks a verdict gets the item.
- Plannotator itself. The owner gets a short report for its maker beside this change; the report is no file of the repo.
- A gate in the chat, with Plannotator off or with no Inbox tool in the session.
- The Board card of a run, which still stands in In review with its "You:" line while a gate waits.
- Any key of `i2c.yaml` and any file that setup writes: the version stays.

## User stories

- As an owner, I want a run that waits for my verdict to stand under "Stopped on you", so that I see first what I block.
- As an owner, I want the to-do of a gate to close by itself when I give my verdict, so that a gate costs me one act.
- As an owner, I want no gate question left open after my verdict, so that the list shows only what still waits for me.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `plannotator-inbox`: five new requirements. A gate that waits carries an action item with a `Stopped:` line, the item of a new review replaces the item of a review that waits, the guide writer of the result gate writes the item, the session closes it when the verdict arrives, and an item that the owner marks is no verdict.

## Impact

- `skills/inbox/SKILL.md`: a new section on a gate that waits.
- `skills/owner-gate/SKILL.md`: pointers to that section where the review is sent and where the verdict is followed.
- `docs/reference/optional-parts.md`: what a waiting gate looks like in the Inbox.
- `docs/reference/ship.md`: the item of a review that takes the place of a review that waits.
- No code, no test and no library changes. The change is text only.
- The rule rests on how Plannotator 0.29.30 sorts a thread and reads an action item. A later version that counts a waiting review by itself makes the item redundant, not wrong.
