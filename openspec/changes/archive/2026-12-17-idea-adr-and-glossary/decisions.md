# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### Where does the new way of asking apply?

> Only in the Idea phase

**Doubt:** Build and verify keep the one-at-a-time question, so the plugin holds two forms of the same offer.

### Does the next level wait for the answer to a card?

> Yes: a card is an open question of its level, so the next level starts after its answer

**Doubt:** A card at the end of a level that needed no other answer is a new stop, which may slow a run at the autonomy run more than the corrected word is worth.

### Which file is the home of the rules of the two cards?

> A new section of the level rules of the Idea phase holds when a card comes and what stands on it; the domain-modeling skill keeps the tests, the formats and the write, and points there

**Doubt:** A session that loads the domain-modeling skill alone in a run may miss the pointer to the level rules and ask one term at a time.

### Does an answer of the owner on a card need a why?

> No: the note of the owner is the why when there is one

**Doubt:** A card answered against the recommendation with no note leaves no reason in the ledger, which the single-pick rule was written to prevent.

### Which entry is the parent of a card?

> The idea: a card names no entry as its parent

**Doubt:** With no parent, the tool marks no card for a second look when a decision on it is replaced, so the rule on a replaced decision rests on the session alone.

### How is a multi-choice card asked again?

> With ask --multi and --replaces, and the command replace refuses a card and names that form

**Doubt:** A card asked again with ask --multi and --replaces needs both predictions only in the Idea phase, and the build may meet a case that needs the command replace after all.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the new way of asking apply? | Only in the Idea phase | agent |
| When does the ADR card come? | Once, at the end of Architecture design, after the seams are settled | agent |
| Which decisions stand on the ADR card at the end of Architecture design? | Every answer you gave at Architecture design | owner |
| When does the glossary card come? | At the end of each design level that brought a new term | owner |
| Does the next level wait for the answer to a card? | Yes: a card is an open question of its level, so the next level starts after its answer | agent |
| What does the session send when a card would hold no box? | No card: a level with no new term sends no glossary card, and Architecture design with no answer of the owner sends no ADR card | agent |
| Which answers count as an answer of the owner on the ADR card? | Each settled answer by the owner at Architecture design that no later answer replaced, the answer on a test seam included, and no answer that an earlier ADR card of the run listed | agent |
| Does a decision that binds more than one repo get a box on the ADR card? | No: it gets no box, and the message of the card names it as an open next step, as today | agent |
| Which questions on a term stay single questions in the grill? | A question on what a word means stays as it is: a clash with the glossary, and a vague word with two meanings; only the offer to write a term moves to the card | agent |
| What does a refine put on its cards? | Only the answers and the terms of the levels that the refine settles again, and nothing that a card of the run listed before | agent |

### Where does the new way of asking apply?

> Only in the Idea phase

**Why:** The owner's words name the Idea phase for both cards.

**Not chosen:**

- Everywhere a term or a decision is offered: build, verify and outside a run too: The owner asked for the Idea phase, and a build or a verify meets a new term too seldom to fill a card

---

### When does the ADR card come?

> Once, at the end of Architecture design, after the seams are settled

**Why:** The owner's words name the Architecture design stage; one card at its end shows all decisions of the level side by side.

**Not chosen:**

- After each answer of the owner at Architecture design, as today: One card per answer is the form that the owner wants replaced, and a decision is judged before the level shows what else binds it

---

### Which decisions stand on the ADR card at the end of Architecture design?

> Every answer you gave at Architecture design

**Why:** recommendation: A choice of the agent with real weight is put to you as a question anyway, so your answers cover what can be an ADR. My judgement, not researched.

**Not chosen:**

- Only decisions that pass the five tests: The agent still filters out of sight: a decision that it judges wrongly never reaches you.
- Every decision of Architecture design, the agent's own choices too: The test seam of each part and each small choice of the agent stand on the card too: 5 to 15 boxes a run.

---

### When does the glossary card come?

> At the end of each design level that brought a new term

**Why:** recommendation: The glossary exists so that the plan uses one word per concept, and a level end is the last cheap point to correct a word. My judgement, not researched.

**Not chosen:**

- With the next round of questions after a term came up: Many small cards of one or two terms, which is close to the form of today.
- Once, at the end of the grill: A term that you rename at the end stands under its old name in every earlier question and decision.

---

### Does the next level wait for the answer to a card?

> Yes: a card is an open question of its level, so the next level starts after its answer

**Why:** The order rule of the levels already holds a lower level back while a question of a level above is open, so a card needs no rule of its own.

**Not chosen:**

- No: the card rides along and only the write stage waits for it: A word that the owner renames on the card would already stand in the questions of the next level, which is what the owner's answer on the moment of the card avoids

---

### What does the session send when a card would hold no box?

> No card: a level with no new term sends no glossary card, and Architecture design with no answer of the owner sends no ADR card

**Why:** The levels make no stop without an open decision.

**Not chosen:**

- An empty card that says that nothing came up: A card with nothing to tick is a stop that asks the owner nothing

---

### Which answers count as an answer of the owner on the ADR card?

> Each settled answer by the owner at Architecture design that no later answer replaced, the answer on a test seam included, and no answer that an earlier ADR card of the run listed

**Why:** The owner's answer names every answer that the owner gave.

**Not chosen:**

- Delegated answers too: On a delegated answer the owner chose nothing, and the tests of a decision record ask for a choice of the owner

---

### Does a decision that binds more than one repo get a box on the ADR card?

> No: it gets no box, and the message of the card names it as an open next step, as today

**Why:** The owner's answer turned the five tests into a recommendation, and the rule on a decision of several repos is none of the five.

**Not chosen:**

- Yes, as an unrecommended box: The rule on such a decision says where it is written, not whether it passes a test, and a tick would write it into one repo only

---

### Which questions on a term stay single questions in the grill?

> A question on what a word means stays as it is: a clash with the glossary, and a vague word with two meanings; only the offer to write a term moves to the card

**Why:** The card asks what to write down, and a clash of meanings is a decision that the next question rests on.

**Not chosen:**

- Every question on a term waits for the card: A word with two meanings would stand unsettled in each later question of the level

---

### What does a refine put on its cards?

> Only the answers and the terms of the levels that the refine settles again, and nothing that a card of the run listed before

**Why:** A box that the owner declined is a decision that the ledger holds.

**Not chosen:**

- Every answer and term of the change again: The owner would tick or decline the same boxes twice

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| A multi-choice card is an entry of the ledger | public-contract | Sessions in every repo that uses the plugin call the ledger tool by its options and exit codes and keep its ledger files, so a wrong form of the new entry breaks their runs. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| How does a run record a multi-choice card and its picks? | The ledger tool learns the multi-choice card | owner |
| Which parts does the change have? | Two parts: the rules of the two cards in the skill texts, and the multi-choice entry of the ledger tool | agent |
| Which file is the home of the rules of the two cards? | A new section of the level rules of the Idea phase holds when a card comes and what stands on it; the domain-modeling skill keeps the tests, the formats and the write, and points there | agent |
| What form does a card take with Plannotator off? | One chat question that lists each box with a letter, and the owner answers with the letters or with none | agent |
| How does verify's ADR review know that the owner picked a decision record? | The record of decisions of the change shows the ADR card with its picks, and the review passes its first question for a picked record | agent |
| What happens to the ADR card when a decision on it is replaced later? | The session deletes the waiting record of the replaced decision and sends the ADR card again for the replacing answer only | agent |
| Test seam of the ledger tool: where do the tests of the multi-choice entry go? | The command line of the ledger tool, called as a process on a run folder of the test, with the fake plannotator of the fixtures in place of the Inbox | agent |
| Test seam of the rules of the two cards: where do their tests go? | Not proven by a test | agent |
| Gap: which seam catches when a card comes and what stands on it? | None: the behaviour is not proven by a test | agent |
| Which of your Architecture design answers become a decision record (ADR)? | Ledger tool learns the card | owner |
| Which new terms go into the glossary? | Both boxes ticked: ADR card and Glossary card | owner |

### How does a run record a multi-choice card and its picks?

> The ledger tool learns the multi-choice card

**Why:** recommendation: A declined box is a decision too, and only the ledger carries it to a later session. My judgement, not researched.

**Not chosen:**

- The cards get no ledger entry: The first questions of a run with no ledger entry: no prediction, no record of what you declined, so a resumed run can offer the same term twice.

---

### Which parts does the change have?

> Two parts: the rules of the two cards in the skill texts, and the multi-choice entry of the ledger tool

**Why:** The owner's answers give one part of text that a session follows and one part of code that a session calls.

**Not chosen:**

- Three parts, with verify's ADR review as a part of its own: The change to verify's ADR review is one sentence of the same kind of text, read through the same record of decisions, so a part of its own adds a row and no boundary

---

### Which file is the home of the rules of the two cards?

> A new section of the level rules of the Idea phase holds when a card comes and what stands on it; the domain-modeling skill keeps the tests, the formats and the write, and points there

**Why:** The cards are tied to the end of a level, and the level rules are read once when the grill starts.

**Not chosen:**

- A new file of the Idea phase for the cards alone: One more file to load at the end of each level, for rules that are part of the order of the levels
- The domain-modeling skill holds everything: The domain-modeling skill also serves build, verify and sessions outside a run, where no card comes, so the moments of the levels would stand in a file that does not know the levels

---

### What form does a card take with Plannotator off?

> One chat question that lists each box with a letter, and the owner answers with the letters or with none

**Why:** The tidy question of the debt skill already has this chat form for several picks.

**Not chosen:**

- One lettered question per box, as today: It is the one-at-a-time form that the owner wants replaced

---

### How does verify's ADR review know that the owner picked a decision record?

> The record of decisions of the change shows the ADR card with its picks, and the review passes its first question for a picked record

**Why:** The ledger holds the card after the owner's answer on the ledger tool, and the record of decisions is printed from it.

**Not chosen:**

- The decision record itself carries a line that names the owner's pick: A line about how the record came to be is no part of the decision, and the folder's own template may have no place for it

---

### What happens to the ADR card when a decision on it is replaced later?

> The session deletes the waiting record of the replaced decision and sends the ADR card again for the replacing answer only

**Why:** The owner's tick belongs to one decision.

**Not chosen:**

- The session rewrites the waiting record for the new answer and asks nothing: The owner picked the old decision, and the new one may be no decision record at all

---

### Test seam of the ledger tool: where do the tests of the multi-choice entry go?

> The command line of the ledger tool, called as a process on a run folder of the test, with the fake plannotator of the fixtures in place of the Inbox

**Why:** The repo tests the ledger tool at this seam only. It catches the entry written, the printed block, each refusal with its exit code, the answer read back and the print of the record of decisions. It misses whether the real Inbox shows the block as a multi-choice card and returns the picks in the shape of the fake.

---

### Test seam of the rules of the two cards: where do their tests go?

> Not proven by a test

**Why:** The rules are text that a session follows, and no code runs them; the repo builds a slice of text only with no word tests.

---

### Gap: which seam catches when a card comes and what stands on it?

> None: the behaviour is not proven by a test

**Why:** The owner's answers on the content of the ADR card and on the moment of the glossary card are rules for a session in skill text, and no seam of code reaches a session.

---

### Which of your Architecture design answers become a decision record (ADR)?

> Ledger tool learns the card

**Why:** Create the ADR record. I need the tool to learn this behavior

**Not chosen:**

- No decision record: The reason stands only in the archived change.

---

### Which new terms go into the glossary?

> Both boxes ticked: ADR card and Glossary card

**Why:** The owner ticked both recommended boxes and wrote no note. The why is taken from the recommendation, because the tool holds one recommended letter: both terms name a thing that the plan writes many times.

**Not chosen:**

- ADR card: One more entry in a glossary of 28 terms.
- Glossary card: One more entry in a glossary of 28 terms.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Which command of the ledger tool writes a multi-choice card? | The command ask with the flag --multi | agent |
| Does an answer of the owner on a card need a why? | No: the note of the owner is the why when there is one | agent |
| Which entry is the parent of a card? | The idea: a card names no entry as its parent | agent |
| Where do the tests of the card go? | A new test file for the card, maintainer/test_ledger_card.py, with new reply modes of the fake plannotator | agent |
| Which libraries does the change add? | None | agent |
| How do you say that no box of a multi-choice card applies? | A last box None of these on every card | owner |
| Does each box of a card carry a mark of my recommendation? | Plain labels and the Recommended line only | owner |
| Who adds the box for none? | The tool prints it as the last box of every multi-choice card, and no option of the entry holds it | agent |
| How does a session pass several letters to the tool? | The options that exist take a list: --recommended, --predicted-answer and --choice take letters with commas between them, or the word none | agent |
| How is a multi-choice card asked again? | With ask --multi and --replaces, and the command replace refuses a card and names that form | agent |
| How does the ledger file hold a multi-choice card? | An entry of the kind multi, the word that the Inbox uses for such a question, with the boxes as its options, a list of recommended letters, a list of picked letters as the choice of its answer, and an optional detail per box | agent |

### Which command of the ledger tool writes a multi-choice card?

> The command ask with the flag --multi

**Why:** A card is a question to the owner, and a session already writes each question with ask.

**Not chosen:**

- A new command named card: The tool already has a command cards that prints the unsent questions, and two commands one letter apart invite a wrong call

---

### Does an answer of the owner on a card need a why?

> No: the note of the owner is the why when there is one

**Why:** A tick is a small yes or no on one box, and the owner writes a note when there is something to say.

**Not chosen:**

- Yes, whenever the picks differ from the recommended boxes, as on a single-pick question: A card is asked at the end of a level, and a why for each tick that departs would hold the next level back for a second message

---

### Which entry is the parent of a card?

> The idea: a card names no entry as its parent

**Why:** The rule on a replaced decision says what the session does, and it holds for each box.

**Not chosen:**

- The answer that the card lists, or the last one of them: A card lists several answers and has room for one parent, so a replaced answer would mark the whole card for a second look, or none of it

---

### Where do the tests of the card go?

> A new test file for the card, maintainer/test_ledger_card.py, with new reply modes of the fake plannotator

**Why:** The test command takes files by the pattern maintainer/test_*.py, so a new file runs with no change of the config.

**Not chosen:**

- The two test files of the ledger tool that exist: The larger of them has more than 5000 lines, and the test list of a slice names whole files

---

### Which libraries does the change add?

> None

**Why:** The ledger tool needs Python and PyYAML, which it has.

---

### How do you say that no box of a multi-choice card applies?

> A last box None of these on every card

**Why:** recommendation: It is the only form that the tool can read for certain, whatever the Inbox does with an empty card. Source: the fake Inbox of the tests, which gives a skip as an empty list of picks.

**Not chosen:**

- You write none as the Other answer: Free text that the session must read, since the tool cannot: one wrong reading away from a wrong record.
- A card sent with no tick means none: An open assumption: I could not check that the Inbox lets you send a card with no tick. If it does, the tool still cannot tell it from a card that you skipped.

---

### Does each box of a card carry a mark of my recommendation?

> Plain labels and the Recommended line only

**Why:** recommendation: The native tag does the whole job, and labels with a comma or the word and are matched too. Source: the scratch Inbox check of this run.

**Not chosen:**

- Both: a mark on each label and the Recommended line: It repeats the native tag, breaks the rule of the Inbox guide, and the mark comes back as part of each picked label.

---

### Who adds the box for none?

> The tool prints it as the last box of every multi-choice card, and no option of the entry holds it

**Why:** The owner asked for the box on every card, and only the tool can hold that for every session.

**Not chosen:**

- The session passes it as an option of its own: A session could leave it out or word it in another way, and the tool could then not tell none from a skip

---

### How does a session pass several letters to the tool?

> The options that exist take a list: --recommended, --predicted-answer and --choice take letters with commas between them, or the word none

**Why:** A small interface: one flag turns a question into a card, and every other option keeps its name.

**Not chosen:**

- New options that repeat, one letter each: Three more options to learn for what the three that exist already say

---

### How is a multi-choice card asked again?

> With ask --multi and --replaces, and the command replace refuses a card and names that form

**Why:** The fewest commands that know the card.

**Not chosen:**

- The command replace learns the card too: A second command with the same new options, for a case that the rules of the cards do not use: a replaced decision gets a new card of its own

---

### How does the ledger file hold a multi-choice card?

> An entry of the kind multi, the word that the Inbox uses for such a question, with the boxes as its options, a list of recommended letters, a list of picked letters as the choice of its answer, and an optional detail per box

**Why:** One card is one question, so it is one entry, and the Inbox returns such a question with the kind multi.

**Not chosen:**

- An entry of the kind card: The tool already calls every question block of a round a card, and its command cards prints them all, so the kind card would name two things
- One entry per box, tied together by a shared id: One question to the owner would be several entries, so the count of questions, the predictions and the record of decisions would each need a rule to join them again

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Four slices: a card is written, printed and answered by hand; a card goes through the Inbox round; a card stands in the record of decisions and is asked again; the rules of the two cards in the skill texts | agent |

### How is the change cut into slices?

> Four slices: a card is written, printed and answered by hand; a card goes through the Inbox round; a card stands in the record of decisions and is asked again; the rules of the two cards in the skill texts

**Why:** The first slice crosses every layer of the tool that the change touches, from the command line to the ledger file and the printed block and back to a settled entry; each later slice adds one capability; the text comes last, because it names commands that then exist.

**Not chosen:**

- Two slices: the tool, then the texts: One slice of the tool would hold the entry, both print forms, the answer, the Inbox round, the check and the record of decisions, with about thirty scenarios in one test list
