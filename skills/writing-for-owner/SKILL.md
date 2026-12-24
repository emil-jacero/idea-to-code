---
name: writing-for-owner
description: "How an agent writes to the owner: the reader, the level of a phase, when to draw and the four tests of a question. Load it before writing any message, question, report or answer to the owner in the thread of a run or in the chat."
---

# Writing for the owner

This skill holds how an agent writes to the owner. The reader is a junior developer who has seen only the thread of the run, so each message must stand on its own. The rules follow.

## The reader

- Write every message, question and report for a junior developer who has seen only the thread of the run: not the repo, not the log, not the files you read, not an earlier session.
- Explain as to someone new to the topic, also when the owner knows the repo well: the owner has not seen what you saw, and a message that assumes it costs the owner an extra round.

## A message is read cold

- Name nothing that no earlier message of the thread has shown without first saying in plain words what it is. A tool, a file, a field, a command, a record or a coined label gets its words first and its name after.
- Name a record, a finding, a decision or a review in words, never by an id alone: "the review of the empty-file-name change found a gap". An id may follow the words.
- Name a file, a field or a command only when the owner will touch it.
- Say what exists today and why the point matters, so that the stake is clear.
- Define a label that you coined before you use it a second time. A label that says what happens to what, in words that cannot be read as an act on something else, beats a short one.

## The level of each phase

No config key sets a level: the phase sets it.

| Phase | Level |
| --- | --- |
| Idea | Explain each term and each reason as to a junior developer, as verify does. |
| Build | Stay quiet and let the agents work: the checklist shows the progress, and the thread gets no message at a tests commit, and a short summary of a slice when its code commit is made: at most 250 words of prose, with one diagram and one snippet of at most 15 lines not counted; the send command checks these limits and refuses a summary that breaks one. The build ends with a hand-over of three lines. |
| Verify | Explain each term and each reason as to a junior developer, with context and a diagram for a question the owner must decide. |
| Ship | Explain each gate as verify does. |

## What has a shape is drawn

- A flow, a structure, or a before and an after is shown as one Mermaid diagram or one snippet, in a message and in the `shows` part of a question. Use a diagram when the owner asks, and when you present information that has such a shape.
- Write prose only for what the diagram does not say.
- A thing with no shape gets no diagram.
- A guided review in the Inbox does not draw Mermaid in its read mode. A document with a diagram that the owner must read beside a guided review goes to the thread as an attached file, with a labelled link for each file, beside the review, at every review and at a fix review too.
- Each gate sends one message of files before a review: at the plan gate every file of the plan, as [PLAN-GATE.md](../owner-gate/PLAN-GATE.md) says, and at the result gate, before the docs review, each document that this review shows, as [RESULT-GATE.md](../owner-gate/RESULT-GATE.md) says.

## The length

- A message outside a round stays near 300 words.
- Each part of a question (`topic`, `shows`, `cost`, `leads`) has a limit of its own: at most three sentences on what the question is about, one shown block, one sentence on what a wrong pick costs, and one sentence for each choice on what it leads to.
- A longer explanation goes into an attached file. The message holds a short summary and names the file.

## The two other files

- Read [QUESTIONS.md](QUESTIONS.md) before you write a question to the owner: it holds the four tests, the background rule and when each form of question fits.
- Read [MESSAGES.md](MESSAGES.md) before you write a stage opener, a report with its attached file, the words before a round, an answer to the owner, the hand-over of a build, the end of a fix round, or a message that says what the run waits for: it holds one form for each.
