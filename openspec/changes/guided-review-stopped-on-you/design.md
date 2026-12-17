# Design

## Context

See `proposal.md` for why. The facts this design rests on were read on 2026-12-14, with `main` at 013faa9 and Plannotator 0.29.30:

- The owner-gate skill sends a guided review with a verdict at both gates. The plan gate at `run` carries the build-or-park question beside it. The plan gate at `step` and the result gate carry no block at all (`skills/owner-gate/SKILL.md`, The plan gate and the autonomy, and step 3 of Apply a gate).
- No requirement asks for a `Stopped:` line at a gate. The spec asks only that the card of the run stands in In review with a "You:" line (`openspec/specs/plannotator-inbox/spec.md`, The owner gates are guided reviews with a verdict).
- The Inbox sorts a thread under "Stopped on you" only for an open question or an open action item with a `Stopped:` line. A review that waits for a verdict gives "New since you looked" at most, and "Quiet" once the owner has opened the thread. See `evidence/01-inbox-section-rule/README.md`.
- A real plan gate of 2026-12-14 carried the build-or-park question with no `Stopped:` line, so its thread stood under "Waiting on you". The same evidence note holds the case.
- The note of a guided review takes an action item. A sample review with one action item and a `Stopped:` line moved its thread from `quiet` to `stopped`, the section "Stopped on you". The owner approved the sample without marking the item, and the session closed the item with `done`. See `evidence/02-marker-in-a-review/README.md`.
- The owner's approval of that sample left the other open question of the thread open, and the reply said so. A question that no longer counts therefore keeps a thread among the waiting ones after a verdict.
- A `Stopped:` line on the build-or-park question alone would not hold: the thread would leave "Stopped on you" when the owner answers that question, also while the review still waits.

The facts were read again on 2026-12-17, with `main` at aee3266 and Plannotator 0.29.30, after the verify change and the Ship change had merged:

- The lines that send the two reviews stand in step 3 of Apply a gate as before. Ship applies the result gate at its stage Final review.
- The result gate sends two more reviews: the review after feedback, and the review of the commits after an approved commit. The same fresh sub-agent writes each, and each asks a verdict, so the rule of the item covers them as it stands (`skills/owner-gate/SKILL.md`, step 3 and Review after feedback).
- Ship sends a review of the unseen commits in place of a review that still waits (`skills/ship/SKILL.md`, the stage Final review). No verdict arrives for the first review, so a rule that closes the item only at the verdict leaves its item open.
- An action item takes a `Replaces:` line that names an open action item of the same thread. The replaced item reads "Replaced" and is no longer open. This was read in the program and the guide of Plannotator and was not sent. See `evidence/03-replaced-action-item/README.md`.

## Goals / Non-Goals

**Goals:**

- The thread of a run stands under "Stopped on you" from the moment a gate review is sent until its verdict arrives.
- A gate costs the owner one act, the verdict. The session closes what the gate left open in the thread.
- One rule for both gates, with its form in the one skill that holds the rules of Plannotator.

**Non-Goals:**

- No marker on any other wait of a run.
- No change to Plannotator, and no check of its version.
- No code that sends or closes the item: a session does it from the skill text.
- No new question at the result gate.

## Decisions

See `decisions.md`.

## Risks / Trade-offs

- [The guide of Plannotator names an action item for work outside the conversation] → The Inbox took the item in the note of a review and sorted the thread as asked. A later version that refuses it shows at the first gate, and the rule sits in one section of one skill.
- [A session that ended before the verdict never closes the item] → The thread stays under "Stopped on you" until the owner presses Done. A later session of the run that reads the thread closes it.
- [The sub-agent of the result gate leaves the item out or does not report the message id] → The session reads the thread after the report of the sub-agent: an open action item shows there with its message. The owner-gate skill says what the brief holds.
- [Between the verdict and the close the item is still open] → The thread stays under "Stopped on you" for the time the session needs to handle the reply.
- [Plannotator later counts a waiting review by itself] → The item is then redundant and still correct. The report for Plannotator's maker asks for that, and a later change can remove the item.
- [The `Replaces:` line of an item in the note of a review was read in the program and never sent] → The first review that takes the place of a waiting review shows it. Should the Inbox refuse the line there, the `supersedes` field of the same call withdraws the old item, as `evidence/03-replaced-action-item/README.md` says, and the rule sits in one section of one skill.
- [Rollback] → The change is text. Reverting the squash commit restores the old gate.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The rule of a waiting gate | Not proven by a test | none | The rule is skill text that a session follows, and the behaviour shows only in a live Inbox. No test of the repo runs a session or an Inbox, and the repo keeps no word test. The live check of 2026-12-14 showed it once, and verify reads the text against the spec. | The Inbox of Plannotator, real, in the one live check of `evidence/02-marker-in-a-review/README.md` |

## Interface sheet

Settled at Program design.

No row of the seam map is an interface, so the sheet holds no block. What the skill texts say, for the writer:

- `skills/inbox/SKILL.md`, a new section `## A gate that waits`, after `## The question block`:
  - Each guided review that asks a verdict at a gate carries one action item in its note, the `body` of `submit_guide`.
  - The first line of the item is the order: give the verdict on the plan, or on the result, of the change, by its name.
  - The why of the item says in one or two sentences what the review shows and what the run does when the verdict arrives, and that the session closes the item.
  - The item holds a `Stopped:` line that names the gate, and a `Watching:` line that names the verdict.
  - When the verdict arrives, the session closes the item with `done` in its next message to the thread, by the id of the message of the review. A session that does not hold that id reads the thread first.
  - In that message the session also withdraws, with `supersedes`, a build-or-park question that is still open.
  - A new review after Send feedback carries a new item.
  - A review that takes the place of a review that still waits carries its item with a `Replaces:` line after the `Watching:` line: the id of the open item of the review that waits, as `<message id>/<key>`, which the session reads from the thread. With no open item of that review in the thread, the item has no such line.
  - A Done, a Can't do it or a Skip on the item is no verdict: the gate has no outcome, the session says once in the thread that the verdict is still owed, and sends no new item.
  - At the result gate the sub-agent that writes the guide writes the item, and reports the id of the message.
  - A gate in the chat has no item.
- `skills/owner-gate/SKILL.md`, step 3 of Apply a gate: the review of each gate carries the item of A gate that waits of the `inbox` skill; the brief of the sub-agent that writes the guide of the result gate holds the words of the item, with the id of the open item of a review that the new review replaces, and asks for the id of the message in its report. This holds for each review of the result gate. Step 4: when the verdict arrives, the session closes what the gate left open in the thread, as that section says. The skill holds no form of the item and no `Stopped:` line of its own.

The form of the item, as the live check sent it:

```text
:::action
Give your verdict on the plan of <change>
<What the review shows, and what the run does when the verdict arrives.> I close this item when your verdict arrives.

Stopped: the run waits at the plan gate
Watching: your verdict on the review; I close this item when it arrives
:::
```

The item of a review that takes the place of a review that waits holds one more line, after the `Watching:` line:

```text
Replaces: <id of the message of the review that waits>/<key of its open item>
```

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- What a gate looks like in the Inbox while it waits: the review carries a to-do with a `Stopped:` line, the thread stands under "Stopped on you", and the agent closes the to-do when the verdict arrives. In `docs/reference/optional-parts.md`, where it describes the owner gates with Plannotator on.

### Changed

- The gate with Plannotator on: search for `guided review` and `the agent waits`.
- The build-or-park question after a verdict: search for `unanswered` and `counts as build now`.
- The review that Ship sends in place of a review that waits: search for `in place of the review that waits` in `docs/reference/ship.md`.

### Retired

none

### Removed

none

## Slices

### S1: A waiting gate stands under Stopped on you

Delivers: plannotator-inbox "A gate that waits stands under Stopped on you", "The item of a new review replaces the item of a review that waits", "The guide writer of the result gate writes the item", "The session closes the item of a gate when the verdict arrives", "A marked item of a gate is no verdict".
Seam: The rule of a waiting gate
May affect: none
Depends on: none
Done when: `skills/inbox/SKILL.md` holds the section A gate that waits with the form of the item and its close at the verdict, `skills/owner-gate/SKILL.md` points at that section in step 3 and in step 4 and holds no `Stopped:` line of its own, and the check command passes.
Evidence: evidence/01-inbox-section-rule/README.md, how the Inbox sorts a thread and why a waiting review does not stand under Stopped on you (outside tool); evidence/02-marker-in-a-review/README.md, the live check of the item in the note of a review and of its close (outside tool); evidence/03-replaced-action-item/README.md, how the item of a new review replaces the item of a review that waits (outside tool)
