# Proposal

## Why

The owner reads the thread of a run cold, often from another device, and decides from what a message says. Four things stand in the way today.

- A message assumes what the owner has not seen. Only the background of a question is written for a reader who has seen nothing; a report, an opener or a note is not. In this run a card named a hook, a stand-in program and three reports that the thread had never shown, and the owner answered "I don't understand the question".
- A question about a hard choice arrives with one to three sentences of context, and a question about a small choice gets the same. The context does not follow what the question needs.
- Nothing is drawn. No skill asks for a diagram in a message, also where a flow or a before and an after is the whole point.
- The thread drifts from the run. A question that the owner answers in the chat stays open in the Inbox, and the checklist of the second change of a run shows the phases of the first change as done.

This is change 2 of 3 of the run Improve reporting. Change 1, `message-tool`, gave the run one command that sends every message. This change says how the messages are written, and gives a question the context that it needs.

## What Changes

- A new skill, `idea-to-code:writing-for-owner`, is the one home of how an agent writes to the owner. The reader is a junior developer who has seen only the thread of the run. A message is read cold. What has a shape is drawn as a Mermaid diagram. The level of each phase is fixed in the skill: the Idea phase explains as much as verify.
- A question carries context by four tests, each answered with yes or no. Each yes adds one part to the question:

  | Test | The question it asks | A yes adds |
  | --- | --- | --- |
  | `new` | Does the question name something that the thread has not shown? | What the question is about |
  | `shape` | Is it about a flow, a structure, or a before and an after? | One diagram or one snippet |
  | `weight` | Is a wrong pick hard to undo, or does later work rest on it? | What a wrong pick costs |
  | `fork` | Do the choices lead to different work? | What each choice leads to |

- The send command asks the four tests: `context-send ask` refuses an item that does not answer all four, a yes with no part, and a part whose test is no. A question with at least one yes, an explained question, goes out as a section above its card. A question with four no's, a quick question, goes out as a plain card, and the quick questions of a round stand together. A round stays one message.
- The opener of a design level says what the level before settled, in a list that the command builds from the log, and what this level settles.
- The checklist of a run that is cut into several changes follows the change in work, and holds one step for each other change.
- The send command withdraws the card of a question that was answered outside the Inbox, and the card of a question that a new question replaces.
- Three rules in words: a plan of more than eight slices is proposed to the owner as several changes; the question that asks which waiting run to take has one home and goes in the chat; the result gate starts when the report of the last pass is shown where a report goes, which with Plannotator on is the thread.
- The skill folders become twenty-five, and the method skills eighteen.

Out of scope: the messages of a build and of a verify pass (the change `build-verify-reports`), a check of the wording of a message, and a config key that sets how much a phase explains.

## User stories

- As the owner, I want a question to carry the context that it needs and no more, so that I can decide without asking back.
- As the owner, I want a message to assume only what the thread has shown, so that I can read it cold.
- As the owner, I want a diagram where a thing has a shape, so that I see it at a glance.
- As the owner, I want the opener of a design level to say what the last level settled, so that I can follow the design as it grows.
- As the owner, I want a question that I answered in the chat to leave my list of open questions, so that the thread shows what still waits for me.
- As the owner, I want the checklist of a run of several changes to show the change in work, so that I see where the run stands.
- As the owner, I want a large plan proposed as several changes, so that each review stays readable.

## Capabilities

### New Capabilities

- `writing-for-owner`: the skill on how an agent writes to the owner: its reader, the level of each phase, when to draw, the four tests of a question, the form and the length of a message, and the roads that load it.

### Modified Capabilities

- `context-record`: a question takes the four tests and a part for each yes; a question that replaces an open question may keep its first line.
- `context-print`: the cards print gives an explained question as a section and the quick questions together.
- `context-send`: `ask` requires the four tests and sends the sections; the opener of a design level lists what the level before settled; the checklist of a cut run names its parts; the command withdraws the card of a question that was settled outside the Inbox.
- `plannotator-inbox`: the inbox skill points at the new skill for how a message is worded.
- `tree-check`: the list of skill folders holds twenty-five folders.
- `context-log`: the requirement on the context folder names no stale count of folders.
- `idea-phase`: a plan of more than eight slices is proposed as parts; the pick of a waiting run has one home.
- `ship-phase`: the result gate starts when the report of the pass is shown where a report goes.

## Impact

- Code: the type file of the question (a new version with the four tests, their parts and the state `withdrawn`), `skills/context/context_cards.py` (the section of an explained question), `skills/context/context-send.py` (the required tests, the list of an opener, the checklist of a cut run, the withdrawn cards), `skills/context/context-record.py` (the options of `add question`), and `maintainer/check_tree.py` (the list of skill folders).
- Text: the new folder `skills/writing-for-owner` with three files; pointers in the inbox skill, the grilling skill, the four step commands, the worker skill, the chief-of-staff skill and the result gate; the rules in `skills/grilling/CUT.md`, `skills/grilling/RUN.md` and `skills/owner-gate/RESULT-GATE.md`; the reference of the context commands.
- A caller of `context-send ask` must give the four answers in each item from this change on. A question that a log already holds is read as before.
- The change adds no library and no config key, and changes no file that setup writes into a repo.
