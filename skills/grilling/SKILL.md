---
name: grilling
description: Grill the owner, one lettered question per message in the chat. Use when the user wants to stress-test a plan, a decision or an idea, or uses any 'grill' trigger phrase, and whenever any command or skill puts a question to the owner.
---

# Grilling

One home for how you ask the owner. A grill stress-tests a plan, a decision or an idea until you and the owner share one picture of it. The background rule and the question template hold for every question a command or skill puts to the owner, whether it comes from a grill or not. Four exceptions: a quiz or exercise question in a lesson of a teaching skill tests the learner, so it keeps that skill's own form, with no recommendation; the question of tidy in the `idea-to-code:debt` skill, which has one box for each proposed close and takes several picks; the two cards of the Idea phase, the ADR card and the glossary card, each a multi-choice question with one box for each term or decision, which end a level (`LEVELS.md` of the `idea-to-code:idea` command, The cards); and the questions on the gaps of the test strategy document, which the `idea-to-code:idea` command sends together in one message (`LEVELS.md`, The gaps of the test strategy document). A request for an input that is missing, such as the idea or what to build, is not a decision: ask it in one plain sentence.

## The tree

Map the decision as a **design tree**: every answer opens the decisions that hang off it. The **frontier** is every node whose prerequisites are settled, so you can ask it without guessing an answer you have not heard.

- Ask first the frontier node that opens the most other nodes.
- Ask one decision per question. Two decisions joined by "and" are two nodes.
- A node that waits on running work is off the frontier. Ask another node; hold nothing for one report.
- After each answer, recompute the frontier: an answer settles a node, opens others or drops a branch.

## Facts are yours, decisions are the owner's

Look up every fact yourself in the repo, the tools or the docs. A fact that you cannot state with a source is an unknown, and [UNKNOWNS.md](UNKNOWNS.md) says how to settle it. When `repo.side_steps` is `off` in `i2c.yaml` at the repo root, you put the unknown to the owner as a question. Research and prototypes are side steps: they run as their own step, in their own folder: research or a runnable check beside the grill, a logic demo or a UI prototype with the grill paused. In a run, give each side step its folder before it starts, as The folder of a side step in [RUN.md](RUN.md) says. A research run and a runnable check can run in the background: while one runs, its question stays open, and you grill the other frontier nodes. A logic demo or a UI prototype pauses the grill until its finding is back. Write each finding into the log yourself. Never ask the owner for a fact you can look up, and never record an open assumption as settled. A decision is the owner's: scope, a public contract, a breaking change, a security trade-off, a new dependency. A choice of scope is a need to drop, narrow or defer a task or a specified behaviour of the work; a choice that drops, narrows or defers none is no choice of scope. Put each to the owner with a recommendation and wait.

The text of a question holds facts too. An option, a background or a reason that names what the code, a tool or a service does (a state that it reports, a field that it writes, an output that it gives) rests on that fact: look it up before you show the question. Done when each such fact has a source that you read in this session. A fact with no source is an open assumption, and the question names it as one.

## The background rule

The owner has not seen your plan, reports or records. The background of every question to the owner reads in plain English for that reader.

- Describe a decision, a review, a task or a change in words: "the review of the empty-file-name change found a gap". Never name it by an id.
- Name a file, a field or a command only when the owner will touch it.
- Angle the background so the stake is clear: what exists today and why this choice matters.

## The question

With `global.plannotator` on, the `idea-to-code:inbox` skill says where the question goes and in what form: it holds the question block, and the form below is for the chat with Plannotator off.

In a run, put the round in one JSON file and run `context-send ask --run <run folder> --file <JSON file>`: it writes each question into the log, then sends the round (it prints the lettered text when Plannotator is off or the send fails). The question is in the log before it is shown, and the options, their order and the recommendation are those of the record, so the record and the question never differ.

Show the question as a message in the chat, in the form below. A question dialog of the harness (in Claude Code the `AskUserQuestion` tool, in agy `ask_question`) shows a short label for each option and no background, so it cannot hold this form: put no question to the owner through it.

In the chat, one question per message, apart from the gap questions above and the two cards of one level. With Plannotator on, the questions of a round that can be asked now go in one Inbox message with `context-send ask`, as The question block of the `idea-to-code:inbox` skill says. Two to four options, lettered, apart from the two cards, which hold one box for each term or decision and a last box `None of these`. Each option has three bullets: what it means with a concrete example, a `Pro:` and a `Con:`. The owner answers by letter, or in words.

In the Idea phase the offer to write a term or a decision record is a card. Elsewhere an offer to write files (a "capture" offer) and a pick among review findings are grill questions too, with lettered options. Offer review findings as classes of fixes, each described in words, never by an id.

```text
### <short name of the decision>, Q<k> of about <m>: <the question, as a question>

**Background:** <what exists today and why this choice matters, in plain English>

**Options:**

**A. <short name> (recommended)**
- <what it means, with a concrete example: a value, a command, a snippet>
- Pro: <...>
- Con: <...>

**B. <short name>**
- <what it means, with a concrete example>
- Pro: <...>
- Con: <...>

**C. ...**   (and D when there is one)

**Recommendation: A.** <the reason in one or two sentences, with its source>

Next: answer A, B or C.
```

The source of a recommendation is a file, a report, or a skill and subject. With no evidence, write "my judgement, not researched".

Example:

```text
### Retry count, Q1 of about 3: Where does the retry count of the upload job live?

**Background:** The upload job retries a failed call. Today the count is fixed at
3 in the code. Two places can hold it, and a change of the count is expected.

**Options:**

**A. A config key (recommended)**
- The service config holds the count: `upload.retries: 3`.
- Pro: an operator changes it with no release.
- Con: one more key to document and to test.

**B. A constant in the code**
- The code holds the count: `const maxRetries = 3`.
- Pro: simplest.
- Con: every change needs a release.

**Recommendation: A.** The count is expected to change, and a config key avoids a
release for each change. My judgement, not researched.

Next: answer A or B.
```

## Record

Keep a running list of decisions: the question, the answer, the reason. Mark each as the owner's answer or your assumption. When the calling command or skill names the log of a run, read [LEDGER.md](LEDGER.md): it holds what a question, a choice and a claim hold, the scopes, the second look and the decisions print. The rules that write the log stand in the `idea-to-code:context` skill. Without a log, keep the running list in the chat, or in the file that the calling command names.

- A question goes into the log before it is shown, and a choice of your own is a `decision` with its reason and its doubt.
- An answer that the owner types in the chat is recorded with `context-record answer`, by `owner`, with the why and the quote in the owner's words.
- A want, a like or a correction that the owner says plainly is recorded at once with `context-record add want`, `like` or `correction`, by `owner`, with the quote. The proposer is the net for what you miss, never the first way.
- "You decide" is an answer: decide, record it as delegated, and go on.
- An answer that contradicts an earlier one: say so, ask which stands, and record the one that replaces the other.
- A requirement that the owner states outright is the owner's answer: record it, and put the decisions that it opens on the frontier.
- Only an answer that offers a new option in place of a choice becomes an option: add it, and ask the question again.

When a grill settles a new domain term, or the owner answers an architecture question with a decision that may need an ADR, load the `idea-to-code:domain-modeling` skill (in Claude Code with the Skill tool, in agy with `read_file` on its `SKILL.md`). In the Idea phase follow The cards in the `LEVELS.md` of the `idea-to-code:idea` command: the term and the decision wait for the card of their level, and no capture question is put. Elsewhere the skill puts the capture question and writes the file as its After a write says.

## Stop

Stop when the frontier is empty: no open decision remains that the work needs. Do not pad: a question whose answer would not change the outcome is not asked. After two exchanges in which no node settled, stop asking and say what blocks: a missing fact (find it), an option nobody likes (find new ones) or a decision not ready (offer "decide later").

## No owner in the conversation

When nobody can answer (a sub-agent, an unattended run), never ask the owner yourself. A decision of the five kinds above stops your work: hand it back with the question drafted in this form, so the session that talks to the owner asks it and a fresh agent continues with the answer. A writer of a build also hands back a design flaw in the plan, as its brief says: a design flaw is no owner decision and never an assumption. Decide every other open choice yourself and list it as an assumption in your report, with the question it answered. Never invent an owner answer.
