# Decisions

The context tool printed this file from the log. Do not edit it: the next print writes it again.

## Least confident

### What does context-send say do when Plannotator refuses its supersedes refs with invalid_supersedes?

> Send again with no supersedes

**Doubt:** A message with several refs loses the withdrawal of the valid ones too; today every caller passes one ref.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| What should this run do, now that 0.29.47 breaks nothing in normal use? | Fix both | owner |
| Which refusal counts as a refused checklist? | validation_error, or invalid_arguments whose message names steps | agent |
| What does the change leave out? | Only the two refusals in context-send and their texts | agent |
| What does context-send say do when Plannotator refuses its supersedes refs with invalid_supersedes? | Send again with no supersedes | agent |

### What should this run do, now that 0.29.47 breaks nothing in normal use?

> Fix both

**Why:** 

**Not chosen:**

- No change: the plan-gate close can fail on 0.29.47
- Fix the plan gate only: leaves the checklist bug

---

### Which refusal counts as a refused checklist?

> validation_error, or invalid_arguments whose message names steps

**Why:** The inbox call CLI checks the size first and answers invalid_arguments with steps: in the message (inbox-cli/tool.ts, sandbox calls); the server answers validation_error for the rest, so both reach the one fallback and other refusals stay not sent again.

**Not chosen:**

- validation_error or any invalid_arguments: sends again for refusals that have nothing to do with the list
- Cap the list at 12 before the send: drops steps of a long build from the thread

---

### What does the change leave out?

> Only the two refusals in context-send and their texts

**Why:** The sandbox run found no other surface that changed.

**Not chosen:**

- Also an install or version check of Plannotator: the owner installs Plannotator; nothing else of 0.29.47 needs a change

---

### What does context-send say do when Plannotator refuses its supersedes refs with invalid_supersedes?

> Send again with no supersedes

**Why:** Plannotator's refusal says to reply without supersedes, and an answer the owner ticked binds; the message itself, the close of a review, must still go.

**Not chosen:**

- Send again with the revision ref that the refusal offers: throws away a pick the owner made
- Fail as now: the close of a review at the plan gate is lost

### Critical behaviours

No behaviour of this change is marked as critical.

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Which parts does the change hold? | One part: the refusal handling of context-send (_send), with its texts in the spec, REFERENCE.md and the inbox skill | agent |
| Test seam of the refusal handling: where do its tests go? | maintainer/test_context_send.py, through the made-up Inbox that CONTEXT_PLANNOTATOR names | agent |

### Which parts does the change hold?

> One part: the refusal handling of context-send (_send), with its texts in the spec, REFERENCE.md and the inbox skill

**Why:** Both refusals reach the one send function that say, ask and the openers share; the texts only describe it.

---

### Test seam of the refusal handling: where do its tests go?

> maintainer/test_context_send.py, through the made-up Inbox that CONTEXT_PLANNOTATOR names

**Why:** The checklist fallback is tested there already (REFUSED stub); the command and its exit codes are the public face of the part.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| What is the interface of the refusal handling? | _send(command, message, run) keeps its signature and its (result, None) or (None, why) return; each fallback runs at most once, the checklist first, then the supersedes refs | agent |
| What does a fallback tell the caller? | One line on standard error per fallback, and the message counts as sent (exit 0) | rule |
| Which libraries does the change add? | None | agent |
| Where does the test of a refused list read its code? | A helper _list_refused(why): validation_error, or invalid_arguments whose message holds steps: | agent |

### What is the interface of the refusal handling?

> _send(command, message, run) keeps its signature and its (result, None) or (None, why) return; each fallback runs at most once, the checklist first, then the supersedes refs

**Why:** say, ask and the openers all call _send, so both fallbacks reach every message with no change at the callers; the CLI checks the list before the server reads the refs, so a message can meet both refusals in that order.

---

### What does a fallback tell the caller?

> One line on standard error per fallback, and the message counts as sent (exit 0)

**Why:** It is the form the checklist fallback has already (spec context-send, A refused checklist never stops a message).

---

### Which libraries does the change add?

> None

**Why:** The fix is a few lines of Python in context-send.py.

---

### Where does the test of a refused list read its code?

> A helper _list_refused(why): validation_error, or invalid_arguments whose message holds steps:

**Why:** One place for the rule, beside _code_of.

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | S1: a list refused with invalid_arguments goes again with no list. S2: refused supersedes refs go again with none, with the plan-gate text of the inbox skill | agent |

### How is the change cut into slices?

> S1: a list refused with invalid_arguments goes again with no list. S2: refused supersedes refs go again with none, with the plan-gate text of the inbox skill

**Why:** Each slice is one refusal with its own test at the test seam of context-send, and S2 builds on the fallback order of S1.
