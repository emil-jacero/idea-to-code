# The levels of the design

The design of a change is settled in four levels, from the most abstract to the most concrete: Product design, Architecture design, Program design, and Slices and tests. They are the stages 3 to 6 of the Idea phase that `SKILL.md` names. Each level builds on the settled levels above it. `SKILL.md` runs the grill through these levels in step 4.

| Level | Scope of its records | What it settles |
| --- | --- | --- |
| Product design | `product` | What the change does for its user, and what it leaves out |
| Architecture design | `architecture` | The parts, their boundaries and the technology that the change rests on, and the seam of each part |
| Program design | `program-design` | The interface of each part, its libraries and errors, and the files, types and names inside it |
| Slices and tests | `slices` | The slices of the build, each with a seam from the seam map |

## The order

- Each level starts with `context-send stage "<level>" --run <run folder>` as its first act: `context-send stage "Product design"`, then `"Architecture design"`, `"Program design"` and `"Slices and tests"`, also on a refine and on a resume, for the level that the session goes on with. The call writes the `stage` record and sends the stage opener to the thread of the run. The opener stops nothing: ask the first question of the level with no wait for an answer to it.
- Ask the open decisions of a level only when no decision of a level above it is open. Among the questions that the frontier of the grill allows, the level that stands highest in the table goes first.
- A level with no decision that needs the owner makes no stop. Settle its own choices yourself, each a `decision` written with `context-record add decision`, and go on to the next level with no question and no request for approval. The session stops for the owner at an open decision and at the plan gate, and nowhere else between two levels.
- Ask a point of Program design (the file or package that holds a part, a type and its fields, a function signature, the call path) only as The topics of Program design below says.
- In Slices and tests, read the `CUT.md` of the `idea-to-code:grilling` skill, cut the change into slices as it says, and record the cut as one record of the scope `slices`, with `--opened-by` (`opened_by` of an item) the record whose answer opened it. Each slice takes its seam from the seam map, as The seam map below says.

## The records of a level

- Each `question` and each `decision` names the record whose answer opened it: give an item of the file of `context-send ask` the field `opened_by`, and run `context-record add decision` with `--opened-by`, each with the id of that record. A record that no answer opened names the `want` of the idea, by its id.
- Each record takes the scope of its level, the level that it is asked at: `product`, `architecture`, `program-design` or `slices`, as `scope` of an item of `context-send ask` or as `--scope` of `context-record add decision`.
- A choice of the agent is a `decision` with its reason, and every decision of the agent can hold a doubt (The doubts below).

## A wrong decision of a level above

- A level that finds a decision of a level above it wrong replaces that decision at its own level, never at the level where the flaw showed: write a `decision` (`--replaces <id>`) or a `question` (an item with `replaces`) naming the settled record, and ask the owner only when the replaced decision was an owner decision.
- The replacing record takes the scope of the replaced decision, so a wrong decision of Architecture design that Program design finds gets a replacing record with the scope `architecture`.
- The replacing record takes the parent of the replaced record, and `opened_by` (`--opened-by`) changes it only when another record opened the new decision.
- The grill goes on at the level of the replaced decision: settle that level again, and ask no question of a level above it.

## The second look

- Each decision that the replaced record opened gets a second look: when the replacement is settled with another answer, `context-record check --settled` lists each decision that the replaced record opened, through each earlier replacement of it, as `decision waits for a second look`.
- The second look comes before another choice or question of the lower level: run `context-record check --settled --run <run folder>`, and give each listed decision its look first.
- Keep a marked decision with `context-record add status --about <decision id> --state kept --why "<one sentence>"`, or replace it with a `decision` that has `--replaces`: keep it when it still stands on the new answer, and replace it when it does not.
- A kept decision asks the owner nothing.
- A marked decision by a rule or a delegated one is kept in the same way: with a `status` `kept`, or replaced.
- A marked answer of the owner is asked again as a `question` (an item with `replaces`), with the same options and the earlier answer as the recommendation.
- The session never keeps an answer of the owner by itself.
- The write stage starts only when the owner has answered each marked answer of the owner.
- When the owner gives the same answer again, the replacement marks nothing and no decision waits for a second look.
- Keep or replace each marked decision before the write stage starts.

## Critical behaviours

At Product design, the session marks each behaviour of the change that is critical. A behaviour is critical by one of four criteria: money, lost data, security or a public contract, or by a criterion of the project. The session marks a behaviour for no other reason.

- Money: the behaviour moves, charges, refunds or computes an amount of money.
- Lost data: a fault in the behaviour destroys or corrupts stored data, or loses a write.
- Security: the behaviour decides who may see or do something, handles a secret, or passes input from outside to a command, a query or a file path.
- Public contract: code or people outside the repo rely on the form of the behaviour, such as a public API, a command with its options and exit codes, a file format or a config key.

A repo adds criteria of the project in its test strategy document, as lines under its section `Criteria of a critical behaviour`; a mark may take its criterion from that section.

A mark names one requirement of the change, one criterion and one sentence why. Write it with `context-record add critical --behaviour "<name of the requirement>" --criterion <money|lost-data|security|public-contract> --why "<one sentence>"`, where `--criterion` also takes a criterion of the project, spelled as the test strategy document spells it. The session asks the owner nothing for a mark. When no behaviour of the change meets a criterion, the session writes no mark, and `decisions.md` says that no behaviour of the change is marked as critical.

## The seam map

The session settles the seams at Architecture design, after the parts of the change are settled and before a choice of Program design. Read the `SEAM.md` of the `idea-to-code:grilling` skill when the parts are settled, and settle the seam of each part as it says.

- Each seam record has the scope `architecture`.
- Where `repo.test_strategy` names a test strategy document, read it when Architecture design starts: the seam map and the critical marks take their kinds of test, their stand-ins and their criteria of the project from it. A repo with no `repo.test_strategy` has no such document, and the session works as it does without one.
- A seam row takes the kinds of test and the stand-ins of the document where they fit its part. A row that differs from the document says why in its record.
- After the seams are settled, run the gap check of `SEAM.md`.
- The stage Slices and tests asks no seam.
- A run that resumes keeps a settled seam record of the scope `slices`, and settles that seam no second time.

## The gaps of the test strategy document

At Architecture design, after the seams are settled and the critical marks are placed, the session holds the seam rows and the marks against the test strategy document that `repo.test_strategy` names. A gap is what the document does not hold and the change needs: a new outside system (a part that sends to a message queue that `## Outside systems` does not name), a new kind of test (a seam row that needs one that `## Kinds of test` does not list), or a new criterion (a critical mark whose criterion is a criterion of the project that `## Criteria of a critical behaviour` does not list).

- The four criteria of the kit (`money`, `lost-data`, `security`, `public-contract`) are never a gap: a mark by one of them asks no question, and the document need not list it.

- Ask the owner one question per gap, each with the edit that the session proposes: the row or the line that would fill the gap, written out in the question.
- Put the questions on all the gaps of the change in one `context-send ask` round: one Inbox message with Plannotator on, the chat form on standard output with it off. This is one of the two exceptions to the one question per message of the `idea-to-code:grilling` skill, the other being the two cards of one level. Send the questions on the gaps together, and keep each gap its own question inside that message.
- Write and send each question with `context-send ask`, as every question to the owner.
- Keep an accepted edit as a capture in `captures/` of the run folder, with `Target: <path of the document>` as its first line, and under it the row or the line as the owner accepted it. A declined edit leaves no capture.
- The write stage writes the capture into the document, and the plan commit holds it: the session edits the document of the checkout at no point during the grill.
- A critical mark whose criterion comes from an accepted edit waits too, because `context-record add critical` takes a criterion of the project only from the document in the checkout. The write stage adds that mark after it has written the capture of the criterion, as step 8 of `WRITE.md` says.

A repo with no `repo.test_strategy` has no document, so the session asks no question on a document and offers none to start.

## The topics of Program design

Program design works through four topics: interfaces, libraries, errors, and layout and names. Each topic leaves its result in the plan. The form of the interface sheet stands in `SECTIONS.md`, which you read when Program design starts.

- Interfaces: the result is the interface sheet, one block for each seam of the seam map that is an interface.
- Libraries: the result is the Libraries section of the design, and the library check of Side work below runs for each library that the change adds or whose version it changes, except where the `idea-to-code:library-check` skill says that the check does not run.
- Errors: the result is the errors on the interface sheet, in the block of the part that can fail.
- Layout and names: the result is decisions in the log.
- The session loads the `idea-to-code:codebase-design` skill before it settles the first block of the interface sheet.

The config file switches each topic: `repo.program_design.interfaces`, `repo.program_design.libraries`, `repo.program_design.errors` and `repo.program_design.layout_and_names`, each `on` or `off`, and `on` when the key is absent. A topic that is `on` runs as above.

When a topic is `off`:

- The session decides the topic alone, on its own authority.
- The session records each point of the topic, with two real options or not, as a `decision` of its own, and asks the owner nothing on it.
- The result of the topic still stands in the plan, where the list above puts it.
- A point of the five kinds of decision of the owner (scope, a public contract, a breaking change, a security trade-off, a new dependency) still goes to the owner as a question.
- A library new to the repo stays a question to the owner with its library sheet, as it is with the topic `on`.

A point of a topic is a question to the owner only when it has two real options and no written rule settles it. The files of the written standards of the repo count as written rules: the guide of the repo, a decision record, the glossary, a spec, and each file of the list of written standards. A point that one of them settles is a choice by that rule: write the `decision` with `--by rule --rule <file>`, naming the file of the standard that settles it, and ask the owner nothing. One option is then enough. Otherwise, with only one sensible option, record a `decision` of your own and ask the owner nothing.

### The topic libraries

Where no rule of the repo says otherwise, prefer in this order:

- What the language gives.
- What the repo already has.
- The best new library that passes the checks.
- Own code, where the need is small.

A library that is new to the repo is a question to the owner, with its sheet, one alternative, and own code with its rough size among the options. A name that the registry does not know is never proposed: put no question to the owner that proposes it. A library that the owner names and that the public registry does not know stands in the plan with the words that it was not checked.

## Keep an answer

After an answer of the owner on a point of a topic of Program design, read `KEEP.md` of the `idea-to-code:grilling` skill: it says when to offer to keep the answer as a rule of the repo, and how the rule waits as a capture.

## The doubts

- At the end of Program design, mark the decisions of your own that you are least sure of with a doubt: at least one and at most five. Write a `decision` that `--replaces` the decision, with the same options and pick and `--doubt "<one sentence>"`.
- Each doubt is one sentence on what could make the choice wrong.
- Every decision of the agent can take a doubt, a replacing decision included.
- With no decision of the agent, because every decision was the owner's, the session marks nothing and writes no doubt.

## The cards

A card is one multi-choice question that ends a level: the ADR card for decision records and the glossary card for terms. The Idea phase offers the write of a term or of a decision record only on a card, and never as a single question. This section is the one home of the rules of the cards; the `idea-to-code:domain-modeling` skill keeps the tests, the formats and the write, and the single capture question that holds in build, in verify and outside a run.

### The ADR card

- It comes once, at the end of Architecture design, after the seam map and its gap check and before any point of Program design.
- It holds one box for each answer of the owner at Architecture design in this run, the answer on a test seam included, that no later answer replaced and that no earlier ADR card of the run listed. A choice of the agent and a delegated answer get no box.
- The label of a box is a short name of the decision. Its detail says which of the five tests of Put ADRs to the owner sparingly in the `idea-to-code:domain-modeling` skill the decision passes or fails.
- The card recommends each box that passes the five tests and is none of What is never an ADR, and only those. An answer that fails a test keeps its box. When no box passes, the card recommends `None of these`.
- A decision that binds more than one repo gets no box. The message of the card names it as an open next step, as the `Cross-repo decisions:` rule of the domain-modeling skill says.
- With no answer of the owner at the level, or with no box left, send no card.
- Send it only in a repo that names `repo.adr_folder` or the rule `repo.rules.decision_records.decision_home`.

### The glossary card

- It comes at the end of each of the four levels, when the level brought a new term. A new term is a term of the project that the level settled or coined, that the glossary of the repo does not hold, and that no earlier card of the run listed, a declined term included.
- Each box has the term as its label and its definition as its detail, in the form of `GLOSSARY-FORMAT.md`, with the words to avoid. The card recommends the terms that fit the rules of that file.
- A level with no new term sends no card. A repo whose `i2c.yaml` holds no `repo.glossary` gets no glossary card.
- A question on what a word means stays a single question that you ask when it comes up: a clash with the glossary, and a word with two meanings. It waits for no card.

### Both cards

- Write each card as an item of the file of one `context-send ask --run <run folder> --file <JSON file>` call, which writes, sends and records the round: `"kind": "multi"`, the phase `idea` (the phase of the newest `started` event of the run), the scope of its level, `"opened_by"` the id of the `want` of the idea, one `choice` and one `detail` for each box, `tests` (the object with the four answers `new`, `shape`, `weight` and `fork`, each `yes` or `no`, and the parts of a yes as `QUESTIONS.md` of the `idea-to-code:writing-for-owner` skill gives them), and `recommended_picks` with each recommended label, or `None of these` alone. The record has the kind `multi` and stays open until the owner answers. The section A card of `skills/grilling/LEDGER.md` holds the rules.
- A card is an open decision of its level. Start no later level and no write stage while a card is open.
- When a level ends with both cards, the two blocks go in one message. With `global.plannotator` on, send them together with `context-send ask`, as The question block of the `idea-to-code:inbox` skill says. With it off, put each card as one question in the chat, in the chat form that `context-send ask` prints: a letter for each box, and an answer of letters or of none.
- After the owner answers, settle the card. `context-inbox read` settles a card that went to the Inbox. `context-record answer --pick` settles a card that the owner answered in the chat. The picks name the ticked boxes, and the captures hold what each tick led to, so the answer takes no `--leads-to`. The owner's note from the Inbox is kept in `note`, and a card needs no why.
- Write one capture in `captures/` of the run folder for each ticked box, in the form that After a write in the domain-modeling skill gives: the entry of a term for the glossary, or a decision record in the template of the repo. An unticked box leaves no capture, and the checkout stays as it is.
- In a repo that names a decision home and no `repo.adr_folder`, the capture of a ticked decision names the decision home as its target, in the form of that place.
- A note of the owner that changes a word or a definition changes the capture. Use the changed word in each later question of the run.
- When a later answer replaces an answer that an ADR card listed, delete the capture of the replaced decision when it has one, and send a new ADR card that lists only the replacing answer. Write it as a card of its own, an item of `context-send ask` with `"kind": "multi"` and no `replaces`, so the earlier card stays settled and keeps its ticks in the decisions file. Use `replaces` only to ask the same card again as a whole, with the same boxes.
- On a refine, a card lists only the answers and the terms of the levels that the refine settles again, and nothing that a card of the run listed before.

## Side work

A prototype, a research run and a diagnosis of a bug are side work, and so is a record of a term or of a decision outside the cards. Side work is a branch from the level that needs it, and it is no stage. Run it as the `idea-to-code:grilling` skill says, and go on at that level with the finding.

- A research run or a runnable check gets its own folder before it starts, as The folder of a side step in the `RUN.md` of the `idea-to-code:grilling` skill says.
- While the research runs in the background, its question stays open, and you ask the other open points of the level meanwhile.
- When the finding is back, it settles the point at its level: name the folder of the finding in the `evidence` of the record of the point, in the level where the point was opened, and go on.
- A logic demo or a UI prototype pauses the grill until its finding is back.
- The library check of the `idea-to-code:library-check` skill is side work of Program design. It runs in a folder of the evidence of the run that you name before the check starts, and it runs before the question on the library.
- When `repo.side_steps` is `off` in `i2c.yaml`, run no side work: put each open assumption to the owner as one question at its level.
