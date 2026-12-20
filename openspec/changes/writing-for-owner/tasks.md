# Tasks

## 1. An explained question in a round

- [x] 1.1 Add tests in `maintainer/test_context_record.py` for the scenarios A yes with its part is written, A yes with no part is refused, Fewer than four answers are refused, A question from before the change passes the check, A question with a group of choices, and A text question needs no choices
- [x] 1.2 Add tests in `maintainer/test_context_send.py` for the scenarios An item with no answers is refused, and A question with one yes goes out as a section
- [x] 1.3 Add the four tests to the type file of the question as a new version: the answers `tests`, the part `topic`, and the refusals of a question with fewer than four answers and of a yes for `new` with no `topic`; a question that a log already holds stays valid
- [x] 1.4 Add the options `--test <key>=<yes|no>` and `--topic` to `context-record add question`, and the fields `tests` and `topic` to an item of `context-send ask`, which names the item of a refusal as `item <n>:`
- [x] 1.5 Build the section of a question with a yes for `new` in the module of the cards print: the heading with the first line of the question and the paragraph on what the question is about, above the block
- [x] 1.6 Give the four answers in each existing test and fixture that writes a question through one of the two commands
- [x] 1.7 Load the `writing-for-agents` skill, then say in `skills/grilling/LEDGER.md` and in the section of the question block of `skills/inbox/SKILL.md` that a question holds the answers of the four tests, with the keys and the parts that this slice builds; describe them in the sections of `add` and of `ask` in `skills/context/REFERENCE.md`

## 2. Every part of a question

- [x] 2.1 Add tests in `maintainer/test_context_record.py` for the scenarios A test or an answer that does not exist is refused, A part whose test is no is refused, A shows file with no fenced block is refused, A shows file that does not exist, A yes for fork on a card is refused, and The options of add question take the four tests
- [x] 2.2 Add tests in `maintainer/test_context_print.py` for the scenarios The cards print gives the section of an explained question, Quick questions stand together under one heading, A round of quick questions alone has no heading, and The chat form of an explained question
- [x] 2.3 Add tests in `maintainer/test_context_send.py` for the scenarios An item names its shows file, An item whose shows file does not exist, Each yes adds its part to the section, and The sections come first and the quick questions together
- [x] 2.4 Add the parts `shows`, `cost` and `leads` to the type file with their refusals, the options `--shows-file`, `--cost` and `--leads` to `context-record add question`, and the fields `shows_file`, `cost` and `leads` to an item of `context-send ask`
- [x] 2.5 Build the whole section in the module of the cards print: the shown block, the paragraph on what a wrong pick costs and the list of what each choice leads to, in the order of the tests; the heading `Quick questions` above the plain cards of a round that holds a section; and the same parts in the chat form
- [x] 2.6 Extend the sections of `add` and of `ask` in `skills/context/REFERENCE.md` with every option, every field of an item and every refusal, and with the form of a section

## 3. The new skill in the list of skills

- [x] 3.1 Add tests in `maintainer/test_tree_check_ship.py` for the scenarios The repo tree as it stands, and A tree without the folder of the new skill
- [x] 3.2 Add `writing-for-owner` to the list of skill folders of `maintainer/check_tree.py`, so that the check holds twenty-five folders
- [x] 3.3 Load the `writing-for-agents` skill, then add `skills/writing-for-owner/SKILL.md` with its frontmatter and an opening that says what the skill is for
- [x] 3.4 Set the counts right in `README.md`, `skills/CREDITS.md`, `docs/reference/setup.md`, `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json`: eighteen method skills, with the new skill in the table of the method skills and in the list of the local skills

## 4. The text of the skill on writing for the owner

- [x] 4.1 Load the `writing-for-agents` skill, then write `skills/writing-for-owner/SKILL.md`: the reader of every message, a message that is read cold, the level of each phase with the Idea phase and verify at the same level, when a thing is drawn, and the length of a message
- [x] 4.2 Write `skills/writing-for-owner/QUESTIONS.md`: the four tests with the question that each asks and the part that a yes adds, the rule of the background, a case of a plain card that named things the thread had not shown, and when a question of one pick, of several picks and a text question fit
- [x] 4.3 Write `skills/writing-for-owner/MESSAGES.md`: one form for the words of a stage opener, for a report with its attached file, for the words before a round, for an answer to a question of the owner and for a message that says what the run waits for, each with a first line that says what the message is and whether it asks something
- [x] 4.4 Order the load of the skill in `skills/inbox/SKILL.md` before the first message of a run, and move the rules of that skill on the wording of a message (the reader of a background, the length) into the new skill, with a pointer in their place
- [x] 4.5 Point the background rule of `skills/grilling/SKILL.md` at `QUESTIONS.md` of the new skill, which becomes its one home
- [x] 4.6 Name the skill where the inbox skill is named at the start of `skills/idea/SKILL.md`, `skills/build/SKILL.md`, `skills/verify/SKILL.md` and `skills/ship/SKILL.md`, and in `skills/worker/SKILL.md` and `skills/chief-of-staff/SKILL.md`
- [x] 4.7 Say in `skills/owner-gate/RESULT-GATE.md` that the brief of the sub-agent that writes the guide of the result gate orders the load of the skill
- [x] 4.8 Describe the skill in `docs/reference/README.md`, with what it holds and who loads it, and rewrite the section How the agent asks a question there for the explained question and the quick question

## 5. What the level before settled, in the opener

- [x] 5.1 Add tests in `maintainer/test_context_send.py` for the scenarios The opener of Architecture design lists what Product design settled, What a line of the list holds, A level before that settled nothing new, A list past twelve lines goes into an attached file, and An opener with Plannotator off prints the list and the words
- [x] 5.2 Build the list of what the level before settled in `context-send stage`: one line for each decision and each answered question of the scope of that level since the newest `stage` record `Intake` of the Idea phase, or the sentence that nothing new was settled, then the fixed sentence of the level, between the diagram and the text of `--file`
- [x] 5.3 Write a list past twelve lines to a file under the run folder and attach it, with the count in the body
- [x] 5.4 Print the list, the fixed sentence and the text of `--file` under the line of the stage names when `global.plannotator` is off
- [x] 5.5 Describe the list in the section of `stage` in `skills/context/REFERENCE.md`, and in the section The stage opener of `docs/reference/README.md` and the entry Stage opener of `GLOSSARY.md`

## 6. The checklist of a run cut into parts

- [x] 6.1 Add tests in `maintainer/test_context_send.py` for the scenarios A later part of a cut run, A run with no part event keeps its list, and A cut run past twelve steps folds its parts
- [x] 6.2 Build the checklist of a cut run in `context-send`: one step for each part that ended, the steps of the part in work from the events and the `stage` records after the newest `ended` event of the step `ship`, and one step for each part to come
- [x] 6.3 Fold the parts that ended and the parts to come before the folds of the slices when the list passes twelve steps
- [x] 6.4 Describe the checklist of a cut run in `skills/context/REFERENCE.md`

## 7. The cards that the command withdraws

- [x] 7.1 Add tests in `maintainer/test_context_send.py` for the scenarios A question answered in the chat, A dropped question, The ids of the caller go with the list, A printed message withdraws nothing, A card is withdrawn only once, An answer that came from the Inbox withdraws nothing, Plannotator refuses the list of withdrawn cards, and The block of a replacing question
- [x] 7.2 Add a test in `maintainer/test_context_record.py` for the scenario A question that replaces an open one keeps its first line
- [x] 7.3 Add the state `withdrawn` to the type file of the question, and let the first-line check pass a question that replaces the open question with that first line
- [x] 7.4 Name in the list `supersedes` of each message the card of each question that was settled outside the Inbox or dropped and holds no `withdrawn` status, and write that status after a send that Plannotator took
- [x] 7.5 Write the line `Replaces: <message id>/<key>` into the block of a question that replaces a question with a card, and write the `withdrawn` status of the replaced question after the send
- [x] 7.6 Send a message again with no list when Plannotator refuses it with `invalid_supersedes`, with one line on standard error and a `withdrawn` status that says the withdrawal was refused
- [x] 7.7 Load the `writing-for-agents` skill, then say in `skills/inbox/SKILL.md` that the send command withdraws the card of a question that was answered in the chat and of a replaced question, so that a session sends no message for it; describe the state and the list in `skills/context/REFERENCE.md`

## 8. Three rules in words

- [x] 8.1 Load the `writing-for-agents` skill, then add to `skills/grilling/CUT.md` the rule for a cut of more than eight slices: one question to the owner before the write stage that proposes parts with the slices of each, and no question for a cut of eight slices or fewer
- [x] 8.2 Move the rule on the question which run from `skills/idea/SKILL.md` into `skills/grilling/RUN.md`, with the sentence that the question goes in the chat and gets no record, and leave a pointer in the idea skill
- [x] 8.3 Rewrite the sentence of step 2 of `skills/owner-gate/RESULT-GATE.md` on the verify report: the gate starts when the report of the pass that passed is shown where a report goes, which with Plannotator on is the thread of the run
- [x] 8.4 Add the rule for a plan of more than eight slices to `docs/reference/idea.md`
