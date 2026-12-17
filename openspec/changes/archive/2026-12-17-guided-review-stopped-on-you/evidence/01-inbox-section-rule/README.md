# How the Inbox list sorts a thread that holds a guided review

Read on 2026-12-14 from Plannotator 0.29.30, the program at `<home>/.local/bin/plannotator`, and from its guide, `plannotator inbox --help`. Nothing was run against the Inbox: this is a read of the program text and of one real thread.

## The finding

- The list of the Inbox has seven sections, in this order: "Stopped on you", "Holding up work", "Waiting on you", "Tagged you", "New since you looked", "Sent", "Quiet" (`INBOX_SECTIONS` in the program).
- The function `inboxSectionOf` (`packages/core/inbox-list.ts`, copied word for word into `inboxSectionOf.txt`) picks the section of a thread. Only a thread with an open question or an open action item reaches the first three sections.
- `inboxUrgencyOf` picks among the three: a `Stopped:` line gives "Stopped on you", a `Holds up:` line gives "Holding up work", and neither gives "Waiting on you".
- A guided review that waits for a verdict sets only `guide_unanswered`. It is read in the last line of the function: the thread goes to "New since you looked", never higher.
- `guide_unanswered` holds only while the review is newer than the person's last message and newer than the person's last read of the thread (`guideSeq > lastPersonSeq && guideSeq > (root.person_read_seq ?? 0)`). So a thread whose review the person opened and did not answer falls to "Quiet", although the agent still waits for the verdict.
- A plan to start (a `:::plan` block) gives "Waiting on you" (`plan_waiting`).

## What the guide says

- `Stopped: <why>`: "The person's list shows the thread first, under "Stopped on you"." (section Only in the Inbox).
- An action item "counts like an open question in the person's list (`Stopped:` puts the thread under "Stopped on you")" (section Action items only the person can do). The same section says: "Never use it for a decision or a question", and names it for something the person does "outside this conversation".
- An action item takes a `Watching: <what you watch>` line, and the agent closes it with `done` of `send_message` when it saw the thing done.
- `submit_guide` takes a `body`, the note above the review, and the routing fields `subject`, `thread`, `reply_to`, `supersedes`, `done` and `idempotency_key`. The guide says nothing on the section of a thread that holds a review with no verdict.
- A file sent with `approval`: "The thread waits on the person like an open question."

## A real case

Thread "Phases review: Verify" of this project, message `msg_01M9SJK9PYJQPB8F3XGPSQNGTW` of 2026-12-14 06:07Z: the plan gate of a refine, sent as a guided review with a verdict. Its body held one question block, approve and build or approve and park, with a `Recommended:` and a `Why:` line and no `Stopped:`, `Holds up:` or `Stakes:` line. The Inbox read the block as question Q1 of that message, so the body of a guided review takes a question block. By the function above that thread stood under "Waiting on you" while the question was open, and not under "Stopped on you". The owner approved at 07:09Z, in two replies: one for the verdict and one for the question.

The result gate sends a guided review with no question block, so its thread stands under "New since you looked" at most.

## Not tried

- That a `Stopped:` line in a question block of the body of `submit_guide` puts the thread under "Stopped on you". The body of a review and the body of a message are read by the same question parser, as the real case shows for the block itself; the `Stopped:` line in a review body was not sent.
- An action item in the body of `submit_guide`.

## How to read the program again

`python3 -I find_ctx.py <home>/.local/bin/plannotator "function inboxSectionOf" 0 1100 1` prints the function; `find_ctx.py` stands beside this file. Other names to search: `function inboxUrgencyOf`, `const guideUnanswered`, `INBOX_SECTIONS`.
