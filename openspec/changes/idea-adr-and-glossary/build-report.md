# Build report: idea-adr-and-glossary

The build of the ADR card and the glossary card of the Idea phase: the four slices of the plan, built on 2026-12-17 in the session that ran the Idea phase. Every commit is on the working branch `idea-adr-and-glossary`. The build added no fix slice.

Base: origin/main

## Slices and commits

Before the first slice: `fde7c87` chore(git): merge main into the ADR and glossary cards branch. The merge brought the Ship change (emil-jacero/idea-to-code#72) into the branch, with no conflict.

### S1: A card is written, printed and answered

- `9805960` test(ledger): cover a multi-choice card written, printed and answered (tests commit, `Tests-For: S1`; it also carries `questions.yaml` and its hash file, with the new lookups of the claims)
- `5172e95` feat(ledger): write, print and answer a multi-choice card (code commit; closes S1; tasks 6/19)

### S2: A card goes through the Inbox round

- `f0f7656` test(ledger): cover a multi-choice card in the Inbox round (tests commit, `Tests-For: S2`)
- `a5c1085` feat(ledger): settle a multi-choice card from its Inbox picks (code commit; closes S2; tasks 10/19)

### S3: A card in the decisions file, checked and asked again

- `cc3a185` test(ledger): cover a card in the decisions file, checked and re-asked (tests commit, `Tests-For: S3`)
- `b10d062` feat(ledger): print a multi-choice card in the decisions file (code commit; closes S3; tasks 13/19)

### S4: The rules of the two cards (text only)

- `a80bdaf` feat(idea): ask for ADRs and glossary terms on cards at a level end (the one commit of a slice of text only, `Text-Only: S4`; closes S4; tasks 19/19)

## Assumptions

Each assumption stands with the question that it answered.

### S1, test writer

- What form does the Inbox choice line take? `- [ ] <label> — <detail>`, and `- [ ] <label>` for a box with no detail, as the interface sheet shows.
- How do the tests read the `Recommended:` line? By the labels that it names, not by how it joins them.
- What does the chat form look like? A line `**<LETTER>. <label>` for each box, with `(recommended)` on the line of a recommended box; `None of these` with no letter before the last line; a last line with the words letter and none.
- How is a refusal told apart from the error of the stub? Exit 1, no traceback, and both ledger files unchanged.
- What does "names the letter d" mean? A `d` that stands alone in the output.
- What do "no why" and "no detail" look like in the entry? The key is null or absent.
- What does "no warning on that entry" mean? No line of the check output that starts with `warning` names the entry id.
- Is a refused answer on a card left open? Yes: the status is open, there is no answer, and both files are unchanged.

### S1, code writer

- Which letters does a card accept? Letters with commas, or `none` alone. `none` with a letter, an empty letter and an unknown letter are refused. A repeated letter is dropped.
- Is a detail one line? Yes, and its letter must name a box. A box with no detail holds null.
- Does `--by rule` on a card fail on the card or on the rule? The check for a missing `--rule` runs first, so the message can name the rule. Exit 1 and the open card hold either way.
- Is `--detail` allowed with no `--multi`? No, it is refused.
- Do the decisions file and the second look need a branch for a card in S1? Only a guard against a crash on a list of letters. The rows of a card in `decisions.md` belong to S3.

### S2, test writers (rounds 1 and 2)

- How does the Inbox return words in place of ticks on a card? In `answer.other`, as on a single-pick question. The evidence holds no such case.
- What exit code has a pull that leaves a skipped or unsent card open? 0, as for a skipped question.
- How do the tests read "lists it as a pick that contradicts itself"? The output names the entry id and holds the stem `contradict`.
- Does a box ticked beside an unknown label refuse the whole pull? Yes: exit 1, the label is named, and the ledger files are unchanged.
- Whose pick is a settled card? The owner's: `answer.by` is owner, and `answer.at` is the `picked_at` of the question.
- May a break be more than one line? Yes, where one line cannot give the wrong behaviour without a crash.

### S2, code writer

- How is a card answered in words read? With no tick, the words give `other`, by the path of a single-pick question.
- What does the line for a contradicting card hold? The words "contradicts itself" and the entry id.
- What does a label ticked twice give? One letter.

### S3, test writer

- How does the Why line say that the owner gave no note? It holds the words `no note`, and not the reason of the entry.
- What form has the list of the unticked boxes? A line `**Not picked:**` with one line for each box. A card's block holds no `**Not chosen:**` line.
- How is a ledger made that holds a letter the tool refuses? By a hand edit of the file with a new hash file, as `maintainer/test_ledger.py` does.
- What does "change no file" cover for `replace` on a card? The ledger, its hash file and `decisions.md`.
- Does `replace` refuse a card whatever its options? Yes.
- Where does a card of the scope architecture stand? Under Architecture design, with one row and one block.
- What does "the ledger holds both cards" mean? Two entries of the kind `multi`; the new one names the old one in `replaces`, and the old answer is unchanged.

### S3, code writer

- What does the Why line hold when a card has no note? "The owner gave no note."
- What does a card answered in words list under Not picked? Every box. Its row and its quoted line hold the words of the owner.

### S4, code writers (text only, rounds 1 and 2)

- Which command takes `--leads-to`? `answer`, `choice` and `replace`; not `ask` and not `pull`.
- How do the two cards of a level reach the owner? Each is written with `ask --multi`, and both go in one message by the Inbox round of the ledger skill, which the text points to.
- Does a delegated answer or a choice of the agent get a box on the ADR card? No: `decisions.md` settles it.
- How is a card asked again? With `ask --multi --replaces`, never with `replace`.
- How does the text keep a capture apart from a write into the ADR folder? A sentence of its own says that a ticked box in the Idea phase is a capture, and no write into the ADR folder.

## Bugs, fix slices and leads

No writer listed a bug under Bugs fixed or Bugs left, and the build added no fix slice.

- Lead: a card that `pull` settles keeps `leads_to: none`. A ledger entry has the field `leads_to`, the document that its answer led to. The interface sheet says that the entry of a card takes `--leads-to adr` or `--leads-to glossary` when a box was ticked. Only `answer` takes that option, so it holds for a card answered in the chat and not for a card answered in the Inbox. A single question that `pull` settles has the same gap, from before this change. The text of S4 says what the tool does. A follow-up can teach `pull`; this change adds no option.
- Lead: the cut between S1 and the slices S2 and S3 was not clean. The code of S1 made shared paths of `ledger.py` read a card, so part of the behaviour of S2 and S3 existed before their tests (Failed checks, below).

## Disputed tests

None.

## Guard tests

No test of the build is a guard test by the rule: no scenario of the change says that a behaviour of the code before the change stays as it is.

Fourteen new tests passed before the code of their slice, because the code of S1 already held their behaviour. The session took the break check of a guard test as the proof that each can fail (Failed checks, below). Each failed on an assertion on its scenario under a break of `skills/ledger/ledger.py`, and the file was restored from a copy and compared after each break. All are in `maintainer/test_ledger_card.py`.

S2:

- `test_a_round_of_a_question_and_a_card_gives_a_question_block_and_a_question_multi_block` and `test_a_card_that_is_sent_to_the_inbox_has_no_block`: The cards of a round hold a multi-choice card.
- `test_the_send_holds_one_question_multi_block_with_the_boxes_and_the_box_for_none`, `test_the_card_is_in_the_ledger_when_the_send_happens` and `test_the_sent_card_holds_asked_in_with_via_inbox_the_message_and_the_key`: A card goes to the Inbox.
- `test_a_box_that_the_card_does_not_recommend_ticked_with_no_note_is_settled_with_no_why`: Picks with no note.
- `test_a_card_answered_in_words_holds_the_choice_other_and_the_words`: A card answered in words.
- `test_a_pick_on_a_card_saved_and_not_sent_leaves_the_card_open`: A pick on a card saved and not sent.
- `test_a_card_that_is_skipped_stays_open`: A card that is skipped.
- `test_a_ticked_label_that_names_no_box_exits_1_names_the_label_and_changes_no_entry`: A ticked label that names no box.

S3:

- `test_a_card_asked_again_keeps_both_cards_and_the_decisions_file_shows_only_the_new_one`: A card is asked again.
- `test_a_picked_letter_outside_the_boxes_fails_the_check_and_names_the_entry_and_the_letter`, `test_picked_letters_that_are_each_a_box_pass_the_check` and `test_a_card_answered_in_words_passes_the_check`: A picked letter outside the boxes fails the check.

## Base failures and checkout failures

None.

## Failed checks

- Red check, S2, round 1: failed. Of 16 new tests, 6 were red for the right reason and 10 passed before the code. None of the ten is a guard test, because each scenario of S2 says new behaviour. The cause is the cut of the plan between S1 and S2, and no fault of the tests. Retried by the default of a failed red check: one fresh test writer with the evidence. It read each of the ten against its scenario, found no part of a scenario without an assertion, changed no test, and ran the break check of a guard test for each. Round 2 passed by a choice of the session, which no rule of the build skill states: a test of behaviour that exists cannot be made red, so the break shows that the test can fail.
- Red check, S3, round 1: 5 of 9 new tests were red for the right reason, and 4 passed before the code. The test writer ran the same break check in that round, on the session's word. Passed by the same choice.
- The session's read of the text of S4, before its commit: three faults. The settle bullet of The cards told the session to pass `--leads-to` to `ledger.py pull`, which has no such option. A sentence of Put ADRs to the owner sparingly read as if a ticked box writes the record into the ADR folder in the Idea phase. The ADRs reader said "its first question" with no clear owner. One fresh code writer corrected the three.
- Break check, S1: each of the four tests of the critical requirement A multi-choice card is an entry of the ledger failed on its assertion under its break. The code writer kept no output line for the fourth.
- The code writer of S1 did not run the refusal of a missing prediction. The session ran it by hand on a scratch ledger: a card with no predicted answer, and one with no predicted outcome, exit 1 and write nothing.

The test lock passed at each of S1, S2 and S3, and the test list and the check command passed at each code commit.

## Stops

- 2026-12-17, before the first slice: the claims check listed 13 claims after the merge of `main`. Eleven hold with the same mark, and the six requirement texts that the plan modifies are unchanged on `main`. Two read false: that `docs/adr` holds no record (the plan commit of this change wrote one), and that `phases-review-ship` is unmerged (it merged as emil-jacero/idea-to-code#72). The rule sends a plan with a changed claim to a refine. The session asked the owner, because no decision rests on either claim. Answer of the owner: go on with the build. Both claims stand in the ledger with the mark false.
- The build then ran to its end with no stop and no resume.

## Added to the test list

- S1: `maintainer/test_ledger_inbox.py`, `maintainer/test_departures.py`.
- S2: `maintainer/test_ledger_skill.py`.
- S3: `maintainer/test_departures.py`, `maintainer/test_ledger_skill.py`.

The repo has no command for a part of the suite, so each run of a test list ran the whole suite, which holds them.

## Departures

None: each writer of S1 to S4 reported no departure from a choice of the agent in `decisions.md`.

One line of the interface sheet does not hold in full, and it is no choice of `decisions.md`: the `--leads-to` of a card (Bugs, fix slices and leads).

## Project rules

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

## Check command

Check command: `python3 -I -B maintainer/check_tree.py`, through the runner, before each commit that is no tests commit; exit 0 at each of them.

## Docs

- Whole suite after the last slice (stage Whole suite and docs), before the docs writer: 50 files passed, 0 failed, 0 errored. It ran on the tree of the commit of S4.
- One docs writer (size medium) started after it, with the four lists of the Docs section of the design.
- It reported each item of the lists New and Changed done: the section Glossary and decision records of `docs/reference/idea.md` is written anew for the two cards, its stage Architecture design and its section The grill name the cards, The ledger of `docs/reference/README.md` has a bullet on cards, its section on how the agent asks names the two cards among the exceptions, and the step on the ADRs of `docs/reference/verify.md` says that a ticked record passes the first question.
- Beyond the lists, it corrected the row of the domain-modeling skill in `README.md` and in `docs/reference/setup.md`, and one sentence of `docs/reference/build.md`.
- Its assumptions: the reference doc points to The cards in `skills/idea/LEVELS.md` and repeats no rule in full; the offer to keep an answer as a rule stays as it is; `docs/reference/idea.md` links the review of a ticked record to the stage Reading checks of `docs/reference/verify.md`.
- Docs commit: `fb2c86a` docs(reference): describe the ADR card and the glossary card. It holds `README.md` and five documents under `docs/reference/`.
- After the docs commit, in the stage Whole suite and docs: the test command passed (50 files passed, 0 failed, 0 errored) and the check command passed (10 checks, 0 failures).

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 18 | 34 | 148.2, 165.8 |
| S2 | 10 | 16 | 235.6, 159.7 |
| S3 | 5 | 9 | 219.4, 155.5 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 154.7 |
| Whole suite and docs | 154.5 |
| Whole suite and docs | 153.2 |

## Fix round

Base: origin/main. The merge base of the branch is `9099c47`.

### Round 1, after pass 1

Pass 1, full, `9099c47..ec2c1f9`: 15 findings of the change, 12 leads (debt entries D161 to D168 and D170 to D173) and 1 item outside the change (F10, debt entry D169). The tests, the check command and the test lock passed.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F9: the proposal names the reader of verify a reviewer | fix | fixed | `e98b922`: "As a reader in verify" in `proposal.md` |
| F11: a replaced decision asked its new ADR card with `--replaces`, which hid the ticks of the old card | fix | fixed | `e98b922`: the bullet of Both cards in `skills/idea/LEVELS.md` sends a card of its own with no `--replaces` |
| F12: the chat form of a card marks a recommended box | owner, then test first | fixed | The owner answered plain labels in the chat too. `27c1cd7` holds the requirement The chat form of a multi-choice card as it reads now, and one red test; `e98b922`: `render_card_chat` prints plain labels and one recommendation line |
| F14: a card that `pull` settles keeps `leads_to: none` | owner, then test first | fixed | The owner answered teach `pull`. `27c1cd7` holds the requirement A pull writes what an answer led to and seven tests (six red, one guard); `e98b922`: `pull --leads-to <id>=<value>` |
| F15: `ask` refuses a malformed `--detail` | owner | answered | The owner kept the refusals. `27c1cd7` holds the requirement A malformed detail or list of letters is refused and six tests of it |
| F16: `ask --multi` is strict on a list of letters, and a letter given twice counts once | owner | answered | The owner kept all three. `27c1cd7` holds the same requirement and six tests of it |
| F18, F19, F20: `docs/reference/idea.md` leaves the glossary card out of the stops of two levels, and Side work names a record of a term | docs | fixed | `7a3aa4b` |
| F21: a comment of `skills/grilling/LEDGER.md` says a predicted answer is only for a question | docs | fixed | `7a3aa4b` |
| F22, F23: `skills/setup/CONFIG.md` names one reader of `repo.glossary` and of the decision records | docs | fixed | `7a3aa4b`: the idea command stands beside the domain-modeling skill |
| F24, F25: `skills/CREDITS.md` does not record the change of the grilling and domain-modeling skills | docs | fixed | `7a3aa4b` |
| F26: a scenario of the main spec `run-folder` starts with a capture question in the grill | owner | answered | The owner answered correct it in this change. `27c1cd7` holds a new delta spec `specs/run-folder/spec.md`: the scenario A term is captured in the grill starts with a tick on a glossary card |

The owner's answers, 2026-12-17, in the thread of the run:

- F12: plain labels in the chat too. The session had recommended to keep the mark, which a single question carries in the chat. The owner's note: "minimized rendering issues for the harness". A single question keeps its mark.
- F14: teach `pull` in this change. The session had recommended to correct the design line. The owner's note: "It is probably better in the longterm".
- F15, F16 and F26: the recommended option each.

A choice of the session in this round: the form of the new option. `pull --leads-to <id>=<value>`, once for each entry, for a card and a question alike. An id that names no entry and a value that `check` refuses exit 1 and change no entry. An entry that the pull does not settle keeps its `leads_to`, and the output names it. The session told the owner the form after the answer.

Commits of the round, in the order of its writers:

- `27c1cd7` test(ledger): cover plain chat labels, pull leads-to and refusals (tests commit, `Tests-For: verify`). It carries the spec edits of the answers: the delta spec of ledger-tool, the new delta spec of run-folder, the interface sheet of the design and the proposal.
- `e98b922` fix(ledger): plain chat labels, pull leads-to and the replaced card (fix commit).
- `7a3aa4b` docs(reference): name the cards at each level and pull leads-to (docs commit).

The test writer of the round (size large): 20 new or changed tests in `maintainer/test_ledger_card.py`, 79 in the file. Red check, by hand: 7 tests red for the right reason. One guard test, `test_a_pull_with_no_leads_to_settles_a_card_with_leads_to_none`, guards the scenario A pull with no leads-to. Thirteen tests pass before the code, twelve on the behaviour that the owner kept and one on the recommendation line of the chat form. The guard test and each of the thirteen failed on its assertion under a break of `skills/ledger/ledger.py`, and the file was restored from a copy and compared after each break.

Its assumptions: a pull that settles a named entry exits 0; the output names an entry that the pull did not settle on a line with its id and the words not settled; a refused `pull --leads-to` leaves the ledger files unchanged; a detail given twice is named by the letter of its box.

The code writer of the round (size medium): its assumptions are that a `--leads-to` with no `=` and two for one id are refused with exit 1 before any write, that a named entry which is settled already gets the same line as one left open, and that `pull` exits 0 when a named entry is only left open. The spec names none of the three. Its first run of the whole suite failed five tests on the size limit of `skills/ledger/SKILL.md` (24,014 bytes of body against 24,000); it shortened its own bullet, and the suite passed. It also corrected "the reviewer" on a line of `skills/domain-modeling/SKILL.md`, the item F10 outside the change. No disputed test, no departure, no bug left.

The docs writer of the round (size medium): F18 to F25, the leads F27 and F28 of the same reader, the row of Architecture design in `docs/reference/idea.md`, and the bullet on cards of `docs/reference/README.md` for the three things that the fix commit changed. The session read its text and found one false sentence: it gave the chat form a `Recommended:` line, where the tool prints a `Recommendation:` line that names letters. A second docs writer corrected that sentence before the docs commit.

Checks of the round: the test lock against `27c1cd7` passed, by hand. The whole suite passed before the fix commit and after the docs commit (50 files passed, 0 failed, 0 errored), and the check command passed before each commit that is no tests commit (10 checks, 0 failures).

Leads that stay with the owner, each with a debt entry: F1 and F2 (the wording of the decision record), F3 to F8 (smells of code and of tests), F13 (`ask --multi` takes an entry as its parent) and F17 (a replacing card in build or verify is refused with no predicted answer; the flow asks a card only in the Idea phase).

### Round 2, after pass 2

Pass 2, full, `9099c47..c373339`: 5 findings of the change, 6 leads (F30 to F33, F35 and F40, debt entries D174 to D178 and D180) and 1 item outside the change (F37, debt entry D179). This round corrected the leads F35 and F40 and the item F37. The tests, the check command and the test lock passed. Every finding of pass 1 stayed closed.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F29: the decision record says the ledger file gains a second kind of entry, and `multi` is the third | fix | fixed | `57c000d`: "a third kind of entry, beside `question` and `choice`" in `docs/adr/001-ledger-records-multi-choice-cards.md` |
| F34: `pull` refuses a `--leads-to` item with no `=` and two items for one id, which no requirement asked for | owner | answered | The owner kept both refusals. `c0153e1` holds the requirement A malformed leads-to of a pull is refused, one sentence of the interface sheet, and three tests of it |
| F36: the title of commit `e98b922` is a noun phrase, and the commit rule asks for the imperative mood | past commit | answered | The owner kept the commit as it is. The record line stands under Answers below |
| F38: `skills/ledger/SKILL.md` says `--replaces` asks a settled card again with new boxes | docs | fixed | `30bdcfc`: the bullet says that it asks a whole card again, that the new card takes the place of the old one in the decisions file, and that it is not for one decision of a card |
| F39: the row of the grilling skill in `skills/CREDITS.md` leaves out most of what the change did to that skill | docs | fixed | `30bdcfc`: the row records the entry of the kind `multi`, the `**Not picked:**` list, the form of `--leads-to` for `pull`, and the rule of the Idea phase |

Two of the findings are slips of the session in round 1. For F34, the session told the code writer of round 1 to refuse the two inputs and did not write them into the spec. For F36, the session wrote the title.

The owner's answers, 2026-12-17, in the thread of the run, each the recommended option:

- F34: keep them and write them into the spec.
- F36: keep it as it is.

Commits of the round, in the order of its writers:

- `c0153e1` test(ledger): cover the malformed leads-to that pull refuses (tests commit, `Tests-For: verify`). It carries the spec edit of the answer on F34.
- `57c000d` fix(idea): count the kinds of entry and name the batch of two cards (fix commit).
- `30bdcfc` docs(ledger): say what replaces asks and credit the grilling changes (docs commit).

The test writer of the round (size large): three tests in the new class `TestAMalformedLeadsToOfAPullIsRefused` of `maintainer/test_ledger_card.py`, 82 tests in the file. All three are guard tests of the requirement A malformed leads-to of a pull is refused: they pass before any code, because the code of round 1 holds the behaviour. Each failed on its assertion of the exit code under a break of `skills/ledger/ledger.py`, and all three failed on the assertion that no thread is read under a fourth break. The file was restored from a copy and compared after each break. Its assumptions: the output names the item as it was given (`q1`, `q1=`); a refused pull shows as a ledger and a hash file that are the same byte for byte, with the answered card still open.

The first text of the new requirement also refused an empty id. No scenario covers it, and no test can single it out, because the tool refuses such an item as an id that names no entry all the same. The session brought the text in line with its two scenarios before the tests commit.

The code writer of the round (size small): F29, and the lead F40. For F40, `skills/grilling/SKILL.md` and `skills/idea/LEVELS.md` now name the two cards of one level as the second batch that the rule of one question per message allows, beside the gap questions. Its assumption: the count in the decision record names the two kinds that stood before. No disputed test, no departure, no bug left.

The docs writer of the round (size small): F38, F39 and the item F37, the word reviewer in the row of the domain-modeling skill in `skills/CREDITS.md`, which now reads the readers of verify. To keep `skills/ledger/SKILL.md` under its size limit it shortened the wording of its own bullet. The session read the text and found that one cut took out the words that say what a card is, which no other line of that file says. A second writer put them back before the docs commit; the body of the file is 23,986 bytes against a limit of 24,000.

Checks of the round: the test lock against `c0153e1` passed, by hand. The whole suite passed before the fix commit and after the docs commit (50 files passed, 0 failed, 0 errored), and the check command passed before each commit that is no tests commit (10 checks, 0 failures).

Leads that stay with the owner, each with a debt entry: those of round 1, and F30 to F33 (the `<key>=<value>` parse and the set of known ids repeated in `skills/ledger/ledger.py`, and two repeats in the test file). The lead F35 names the same text as F38, and the docs commit closed it. The debt entries D178, D179 and D180 still stand in the debt log, and the owner closes them there.

### Answers

- Answer: past | e98b92223bca92e93f8751ea4f71538032ab562b | keep | the title is a noun phrase and not in the imperative mood | 2026-12-17T15:16Z

Round 1 holds no answer on an offending commit, on a past commit or on a base failure.
