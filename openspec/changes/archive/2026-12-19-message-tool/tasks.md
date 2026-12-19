## 1. A round of one question, sent by the command

- [x] 1.1 Add a stand-in program for Plannotator under `maintainer/fixtures/context/send/`: it keeps its arguments and its standard input for the test, and answers with the result and the exit code that the test sets, in the form of `evidence/plannotator-script-command/help.md`
- [x] 1.2 Add tests in `maintainer/test_context_send.py`, through the command line of `context-send` with the stand-in program, for the scenarios An unknown word, No run folder, A run with no thread, A round of one question, A second call posts nothing new, The thread and the key of a round, Shell characters in a question, The program is named by the environment, and CI has no plannotator
- [x] 1.3 Add tests in `maintainer/test_context_inbox.py` for the scenarios A card that the send command recorded and A card that no one recorded
- [x] 1.4 Move the forms of the question blocks and the idempotency key of a round out of `skills/context/context-print.py` into a module beside it, and keep the output of `context-print cards` byte for byte
- [x] 1.5 Write `skills/context/context-send.py` with the word `ask` for a file of one question of one pick: the question record, the send through the program of `CONTEXT_PLANNOTATOR` with no shell and the message on standard input, the status `sent` with the card id in `ref`, the printed line, and the exit codes 0, 1 and 2
- [x] 1.6 Change `skills/context/context-inbox.py` so that a status `sent` with the card id in `ref` counts for its card, whoever wrote it
- [x] 1.7 Load the `writing-for-agents` skill, then name `context-send ask` as the way to ask a round in `skills/inbox/SKILL.md` and in `skills/context/SKILL.md`, keep the `thread` event of the first send, and add the section of `context-send` with its word `ask` to `skills/context/REFERENCE.md`

## 2. Every kind of question, and a round that cannot be sent

- [x] 2.1 Add tests in `maintainer/test_context_send.py` for the scenarios A round of three questions, A card of several picks, A text question, The words before the cards, An item that the checks refuse, A round that holds a home path, A file that does not parse, Plannotator refuses the send, The round is sent again, A replayed send is recorded once, A round with Plannotator off, and The shell names no session
- [x] 2.2 Add one test for the scenario A round through the real plannotator: it sends into a scratch Inbox, reads it back with `context-inbox read`, and is skipped where `plannotator` is not installed
- [x] 2.3 Extend `ask`: several items, the kinds `multi` and `text`, `--file -`, `--intro-file`, the checks of every item before a write, the refusal of a home path, and `ask` with no `--file`
- [x] 2.4 Add the paths with no send: a failed send that prints the chat form and exits 1, a replayed send, the chat form with `global.plannotator` off, and the print of the Inbox body with its key where the shell names no session
- [x] 2.5 Load the `writing-for-agents` skill, then name `context-send ask` at each place that asks the owner in `skills/grilling/SKILL.md`, `skills/grilling/LEDGER.md`, `skills/grilling/RUN.md`, `skills/idea/SKILL.md` and `skills/idea/LEVELS.md`, so that no text tells a session to send the output of `context-print cards`
- [x] 2.6 In `skills/inbox/SKILL.md`, say how a round is sent again after a failed send, what a session does with a body that the command printed, and that a card has the form that the send command and the cards print give; extend the section of `ask` in `skills/context/REFERENCE.md`

## 3. A free message, and where a run talks

- [x] 3.1 Add tests in `maintainer/test_context_send.py` for the scenarios A reply, an attachment and a pull request, The print option, A free message, A free message with an action item, A missing file, and A free message with Plannotator off
- [x] 3.2 Add the word `say`, and the options `--reply-to`, `--attach`, `--pull` and `--print` for every word
- [x] 3.3 Load the `writing-for-agents` skill, then write the rule of where a run talks into `skills/inbox/SKILL.md`: a question, a gate or a report goes only to the thread, the chat gets one line with the link and no copy, words typed in the chat are answered in the chat, and a worker session is exempt
- [x] 3.4 In `skills/inbox/SKILL.md`, list the three sends that stay with the session: the first message of a thread, the review of a gate, and the sends of the debt skill
- [x] 3.5 Name `context-send say` for each message of a run that a session writes itself in `skills/inbox/SKILL.md`, `skills/slice-build/SKILL.md`, `skills/owner-gate/SKILL.md`, `skills/worker/SKILL.md` and `skills/grilling/RUN.md`, and add the word `say` to `skills/context/REFERENCE.md`

## 4. The stage of a run, and the opener of a design level

- [x] 4.1 Add tests in `maintainer/test_context_record.py` and `maintainer/test_context_core.py` for the scenarios A stage record is written, A name that the phase does not hold is refused, The newest stage is the stage of the run, and A stage record after a started event
- [x] 4.2 Add a test in `maintainer/test_reference_docs.py` for the scenario The stage names are those of the reference docs
- [x] 4.3 Add tests in `maintainer/test_context_print.py` for the scenarios The stage of the run and A run with no stage
- [x] 4.4 Add tests in `maintainer/test_context_send.py` for the scenarios A design level opens, A stage with no opener, A name that the phase does not hold, Words after the diagram, and An opener with Plannotator off
- [x] 4.5 Add the type file `skills/context/context_core/types/stage.yaml` with the fields `name`, `slice` and `session` and the stage names of each phase; where the loader needs a rule that ties a value to the phase of the envelope, add it as a rule of a general kind, with no name of a type in the core
- [x] 4.6 Print the stage of the run in `context-print resume`, and no line of a stage for a run with no `stage` record
- [x] 4.7 Add the word `stage`: the record, the refusal of a name that the phase does not hold, and the opener with its Mermaid diagram at the four design levels of the Idea phase, with the text of `--file` after it
- [x] 4.8 Load the `writing-for-agents` skill, then name `context-send stage` as the first act of each of the eight stages in `skills/idea/SKILL.md`, `skills/idea/LEVELS.md` and `skills/idea/WRITE.md`, and say that an opener stops nothing
- [x] 4.9 Add the rule of the start of a stage to `skills/context/SKILL.md`, which then holds nine rules, name the three words in `skills/inbox/SKILL.md`, and add the type `stage` and the word `stage` to `skills/context/REFERENCE.md`

## 5. The checklist from the recorded stage

- [x] 5.1 Add tests in `maintainer/test_context_send.py` for the scenarios A stage of a slice, A slice in another form, Before the build, The first stage of a build, A build of four slices, A build of eleven slices, A build of ten slices with none done, A build of fourteen slices with none done, and No change folder
- [x] 5.2 Add the option `--slice S<n>` of `stage`, written into the `stage` record
- [x] 5.3 Build the checklist at every send: the steps of the phases from the events of the log, one step for each slice from `design.md` and `tasks.md` of the change folder, the fold of a checklist that would pass twelve steps (`Verify and ship`, then the done slices in one step with the progress line, then the open slices furthest ahead in one step), and the steps of the phases alone with no change folder
- [x] 5.4 Load the `writing-for-agents` skill, then rewrite the rule of the checklist in `skills/inbox/SKILL.md` and `skills/slice-build/SKILL.md`: the command builds it, a step of a slice follows the recorded stage and the ticked boxes, and no session types the steps of the thread of a run
- [x] 5.5 Add the checklist and the option `--slice` to `skills/context/REFERENCE.md`

## 6. The openers of build, verify and ship

- [x] 6.1 Add tests in `maintainer/test_context_send.py` for the scenarios The build opens, A pass of verify opens, and Ship opens
- [x] 6.2 Send the opener at Intake of the build, at Mechanical checks of verify and at Final review of Ship
- [x] 6.3 Load the `writing-for-agents` skill, then name `context-send stage` at each of the six stages in `skills/slice-build/SKILL.md`, with `--slice` at Tests first and Code
- [x] 6.4 Name `context-send stage` at each of the five stages in `skills/verify/SKILL.md`, in every pass, and at each of the four stages in `skills/ship/SKILL.md`, with the opener of Ship before the guided review
- [x] 6.5 Complete the section of `context-send` in `skills/context/REFERENCE.md`: each option, each exit code with its cause, the stages that have an opener, and the count of nine commands

## 7. The slice-build skill sets no step of the checklist

- [x] 7.1 Load the `writing-for-agents` skill, then rewrite the sentence of part (g) of `skills/slice-build/SKILL.md` and the sentence of the section A slice of text only of `skills/slice-build/NO-SPECS.md` that tell a session to set the step `Build: S<n>`: the send command builds the step from the recorded stage and the ticked boxes, a step holds no commit hash, and the message of a closed slice names its commit
