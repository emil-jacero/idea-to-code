# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### What happens to a build-or-park question that is still open when the verdict of the plan gate arrives?

> The session withdraws it in the message that closes the to-do, and it counts as approve and build, as today

**Doubt:** The owner's idea names only the review, so withdrawing the open build-or-park question may be more than was asked.

### Who writes the to-do at the result gate, where a fresh sub-agent sends the review?

> The sub-agent puts the to-do into the note of its review, with the words that the session gives in its brief, and reports the id of the message; the session closes the to-do

**Doubt:** A sub-agent may leave the to-do out or not report the message id, and the session then has to read the thread to find and close it.

### What does the to-do of a waiting gate hold?

> An action item in the note of the review: an order to give the verdict on the plan or the result of the change by name, one or two sentences on what waits and that the session closes the item, a Stopped: line that names the gate, and a Watching: line that names the verdict

**Doubt:** Plannotator's guide names an action item for work outside the conversation, so a later version may refuse or restyle one used for a review.

### How does the session close the to-do when the verdict arrives?

> With done in its next message to the thread, by the id of the message of the review, which closes each open action item of that message; a session that does not hold the id reads the thread first

**Doubt:** A session that ended before the verdict never closes the item, and the thread then stays under Stopped on you until the owner presses Done.

### How does the to-do of a new review take the place of the to-do of the review it replaces?

> A Replaces: line in the to-do of the new review, with the id of the open to-do of the review that waits

**Doubt:** The Replaces: line of an action item was read in the program text of Plannotator and never sent in the note of a guided review; if the Inbox refuses it there, the send of the new review fails and the rule needs the supersedes field instead.

## Changed in the build

### Where does the rule stand in the inbox skill and in the owner-gate skill?

- **Before:** A new section A gate that waits in skills/inbox/SKILL.md, after The question block; in skills/owner-gate/SKILL.md, pointers to it in step 3 (the review and the brief of the guide writer) and in step 4 (the verdict)
- **Now:** A new section A gate that waits in skills/inbox/SKILL.md, after The question block; in skills/owner-gate/SKILL.md, pointers to it in step 3 (the review and the brief of the guide writer) and in step 4 (the verdict)
- **Decided by:** agent

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the thread of a run stand in the Inbox list while a gate waits for the owner's verdict? | Under Stopped on you, from the moment the review is sent until the verdict arrives | owner |
| Where is the missing Stopped on you of a waiting review fixed? | In the flow, and a short report for Plannotator's maker that the owner can send | owner |
| Which messages of a run carry the to-do with a Stopped: line? | Each guided review that asks a verdict at a gate: the plan gate, the plan gate of a refine and the result gate | agent |
| What does the session do when the owner marks the to-do Done, Can't do it or Skip and gives no verdict? | It reads no verdict from it: the gate keeps waiting, the session says so once in the thread and sends no new to-do | agent |
| What happens to a build-or-park question that is still open when the verdict of the plan gate arrives? | The session withdraws it in the message that closes the to-do, and it counts as approve and build, as today | agent |
| What happens to the to-do of a review that another review replaces before its verdict? | The to-do of the new review takes the place of the old one, which then reads Replaced and no longer counts | agent |

### Where does the thread of a run stand in the Inbox list while a gate waits for the owner's verdict?

> Under Stopped on you, from the moment the review is sent until the verdict arrives

**Why:** When the agent requests a guided review it does not trigger the inbox "Stopped on you", despite it is technically blocked by me having to do the review

**Not chosen:**

- As today: only the Board card of the run says that a gate waits: A run that waits for a verdict looks like a thread with nothing to do

---

### Where is the missing Stopped on you of a waiting review fixed?

> In the flow, and a short report for Plannotator's maker that the owner can send

**Why:** recommendation: The sample shows that the flow can fix it today (evidence/02-marker-in-a-review). The rule that causes it is Plannotator's (evidence/01-inbox-section-rule), and a report costs one paste.

**Not chosen:**

- In the flow: each gate review carries the to-do with a Stopped: line, and the session closes it when the verdict arrives: One more card on each gate, and the cause stays in Plannotator
- Only the report for Plannotator's maker, and no change in the flow: Nothing changes until Plannotator does, and it may never

---

### Which messages of a run carry the to-do with a Stopped: line?

> Each guided review that asks a verdict at a gate: the plan gate, the plan gate of a refine and the result gate

**Why:** The owner's idea names the guided review, and a gate is the one wait of a run that has no question block of its own.

**Not chosen:**

- Every message at which the run waits for the owner, a hand-over at step and a park included: At step and at a park the owner sets the pace and nothing is blocked; the idea names the guided review

---

### What does the session do when the owner marks the to-do Done, Can't do it or Skip and gives no verdict?

> It reads no verdict from it: the gate keeps waiting, the session says so once in the thread and sends no new to-do

**Why:** The owner-gate skill says that the session never approves for the owner, so a Done is no verdict. The guide of Plannotator says of a skipped item: don't ask for it again (evidence/01-inbox-section-rule).

**Not chosen:**

- It sends the to-do again, so that the thread goes back under Stopped on you: The owner closed the item on purpose, and Plannotator's guide says not to ask again for an item that the person skipped

---

### What happens to a build-or-park question that is still open when the verdict of the plan gate arrives?

> The session withdraws it in the message that closes the to-do, and it counts as approve and build, as today

**Why:** An unanswered question counts as approve and build (skills/owner-gate/SKILL.md, Park). The owner's approval of the sample left the other question of its thread open, and the reply said so, so an open question keeps a thread among the waiting ones after a verdict.

**Not chosen:**

- It stays open, as today: The thread then stands under Waiting on you for a question that no longer counts

---

### What happens to the to-do of a review that another review replaces before its verdict?

> The to-do of the new review takes the place of the old one, which then reads Replaced and no longer counts

**Why:** One open to-do for the one review that waits keeps the list true, and the owner still does one thing: give the verdict.

**Not chosen:**

- The old to-do stays open until the owner presses Done: The thread stays under Stopped on you after the approval, which is the fault this change removes, and a gate costs the owner a second act
- The session marks the old to-do done when it sends the new review: Plannotator's guide says never to mark done what the agent did not see happen, and no verdict on the first review happened

---

### Critical behaviours

No behaviour of this change is marked as critical.

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Which skill holds the rule of the to-do of a waiting gate? | The inbox skill holds the rule and the form; the owner-gate skill points at it and holds no form of its own | rule |
| Who writes the to-do at the result gate, where a fresh sub-agent sends the review? | The sub-agent puts the to-do into the note of its review, with the words that the session gives in its brief, and reports the id of the message; the session closes the to-do | agent |
| Where do the tests of the rule of a waiting gate go? | Nowhere: the rule is skill text that a session follows, and it is not proven by a test | agent |
| The owner's answer that a waiting gate stands under Stopped on you: does a seam catch it? | No: the behaviour is not proven by a test, because it shows only in a live Inbox with a session that follows the skill text | agent |

### Which skill holds the rule of the to-do of a waiting gate?

> The inbox skill holds the rule and the form; the owner-gate skill points at it and holds no form of its own

**Why:** The requirement One skill holds the rules of Plannotator: every other skill points at the inbox skill and holds no rule of its own on Plannotator.

---

### Who writes the to-do at the result gate, where a fresh sub-agent sends the review?

> The sub-agent puts the to-do into the note of its review, with the words that the session gives in its brief, and reports the id of the message; the session closes the to-do

**Why:** The live check sent the to-do in the note of a review, and the result of the send named its key (evidence/02-marker-in-a-review). The sub-agent that writes the guide of the result gate is the one sub-agent that may send to the owner (openspec/specs/plannotator-inbox/spec.md, Only the session writes to the owner).

**Not chosen:**

- The session sends the to-do in a message of its own, after the review of the sub-agent: The owner's answer says that the review carries the to-do, and a second message splits the gate over two messages

---

### Where do the tests of the rule of a waiting gate go?

> Nowhere: the rule is skill text that a session follows, and it is not proven by a test

**Why:** The behaviour is what a session sends and what Plannotator's list then shows. No test of the repo runs a session or an Inbox. The live check of 2026-12-14 showed it once (evidence/02-marker-in-a-review), and verify reads the text against the spec.

**Not chosen:**

- A word test that searches the skill texts for the rule: The repo builds a slice of text only with no word test (skills/slice-build/NO-SPECS.md), and a word test proves only that words stand in a file

---

### The owner's answer that a waiting gate stands under Stopped on you: does a seam catch it?

> No: the behaviour is not proven by a test, because it shows only in a live Inbox with a session that follows the skill text

**Why:** The one row of the seam map is the skill text. evidence/02-marker-in-a-review holds the one live check, and the plan gate of the first run after the release shows it again.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| What does the to-do of a waiting gate hold? | An action item in the note of the review: an order to give the verdict on the plan or the result of the change by name, one or two sentences on what waits and that the session closes the item, a Stopped: line that names the gate, and a Watching: line that names the verdict | agent |
| How does the session close the to-do when the verdict arrives? | With done in its next message to the thread, by the id of the message of the review, which closes each open action item of that message; a session that does not hold the id reads the thread first | agent |
| How does the to-do of a new review take the place of the to-do of the review it replaces? | A Replaces: line in the to-do of the new review, with the id of the open to-do of the review that waits | agent |
| Where does the rule stand in the inbox skill and in the owner-gate skill? | A new section A gate that waits in skills/inbox/SKILL.md, after The question block; in skills/owner-gate/SKILL.md, pointers to it in step 3 (the review and the brief of the guide writer) and in step 4 (the verdict) | agent |

### What does the to-do of a waiting gate hold?

> An action item in the note of the review: an order to give the verdict on the plan or the result of the change by name, one or two sentences on what waits and that the session closes the item, a Stopped: line that names the gate, and a Watching: line that names the verdict

**Why:** The sample held these four parts, and the Inbox took it (evidence/02-marker-in-a-review). The guide of Plannotator gives Watching: for an item that the agent closes with done (evidence/01-inbox-section-rule).

**Not chosen:**

- The same item with no Watching: line: Without the line the card does not say that the session closes the item, and the owner may think that Done is owed

---

### How does the session close the to-do when the verdict arrives?

> With done in its next message to the thread, by the id of the message of the review, which closes each open action item of that message; a session that does not hold the id reads the thread first

**Why:** The guide of Plannotator: done takes a message id for every open action item of that message, and read_thread gives the ids (evidence/01-inbox-section-rule). The live check closed its item this way by message id and key (evidence/02-marker-in-a-review).

**Not chosen:**

- By the key of the item, which the send of the review returned: The key lives only in the result of the send, so a sub-agent would have to hand over two ids, and a later session holds neither

---

### How does the to-do of a new review take the place of the to-do of the review it replaces?

> A Replaces: line in the to-do of the new review, with the id of the open to-do of the review that waits

**Why:** The sub-agent of the result gate already writes the to-do from the words in its brief, so a line in those words needs no second instruction.

**Not chosen:**

- The supersedes field of the call that sends the new review: It is one more field for the sub-agent to set beside the note, and a send through the command line would have to carry it too

---

### Where does the rule stand in the inbox skill and in the owner-gate skill?

> A new section A gate that waits in skills/inbox/SKILL.md, after The question block; in skills/owner-gate/SKILL.md, pointers to it in step 3 (the review and the brief of the guide writer) and in step 4 (the verdict)

**Why:** The inbox skill has one section per form (skills/inbox/SKILL.md). The owner-gate skill already pointed at it where a gate waits (skills/owner-gate/SKILL.md:45 at commit 013faa9).

**Not chosen:**

- Bullets under The Board in skills/inbox/SKILL.md: The Board section is about cards, and the to-do is a block of a message

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | One slice of text only: the rule in the inbox skill, the pointers in the owner-gate skill, and the spec delta | agent |

### How is the change cut into slices?

> One slice of text only: the rule in the inbox skill, the pointers in the owner-gate skill, and the spec delta

**Why:** A change of one slice is not cut (skills/grilling/CUT.md). Its one row of the seam map says Not proven by a test, so it builds as a slice of text only (skills/slice-build/NO-SPECS.md).

**Not chosen:**

- Two slices: the plan gate first, then the result gate: One rule covers both gates, and half of it would leave the two skills at odds between the slices
