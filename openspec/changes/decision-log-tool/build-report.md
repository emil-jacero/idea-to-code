# Build report

Base: main

The build ran in one session, from the first slice to the last, with no resume. Each slice had a fresh test writer and a fresh code writer. The session wrote no test and no code.

## Slices and commits

- S1, the store, the check and the hash:
  - `673b7d4` test(ledger): cover the store, the check and the hash of the ledger
  - `6b7360f` test(ledger): read the options of an old ledger as text (dispute correction)
  - `beb4414` feat(ledger): add the ledger tool with init, claim add and check
- S2, ask, choice and answer:
  - `51cb1e9` test(ledger): cover ask, choice and answer
  - `f59e568` feat(ledger): add ask, choice and answer to the ledger tool
- S3, replace and drop:
  - `3bdfb6b` test(ledger): cover replace and drop
  - `2dc006b` feat(ledger): add replace and drop to the ledger tool
- S4, the claims check with git:
  - `9abfef4` test(ledger): cover the claims check and claim update
  - `dcaf175` feat(ledger): add the claims check and claim update
- S5, the events of run.yaml:
  - `c24958b` test(ledger): cover the events of run.yaml
  - `88a68ce` feat(ledger): add the event command for run.yaml
- S6, send a question to the Inbox:
  - `e75d840` test(ledger): cover the send of a question to the inbox
  - `d1aaa0c` feat(ledger): send a question to the plannotator inbox
- S7, pull the answers from the Inbox:
  - `aefd065` test(ledger): cover the pull of answers from the inbox
  - `33e30ce` feat(ledger): pull the answers from the plannotator inbox
- S8, the skill text:
  - `d47f932` test(ledger): cover the skill text of the ledger tool
  - `dc997cd` feat(ledger): add the ledger skill and call the tool from the skills
- S10, fix slice, the fields that no command wrote (built after S8, before S9):
  - `0545c88` test(ledger): cover the thoughts, evidence, idea and run name writes
  - `247eda0` feat(ledger): write thoughts, evidence, the idea and the run name
- S9, change files in plain English:
  - `5cb81bf` test(ledger): cover the lint of ledger ids in change files
  - `27434c4` feat(ledger): lint change files for ledger ids in propose

## Commands of the build

- The config names no test command and no check command (`openspec/config.yaml` has no `context:`). The build used `python3 -m unittest` as the test command (named in `tasks.md` and `maintainer/README.md`) and `python3 -I -B maintainer/check_tree.py` as the check command (named by the owner for this build). The test-file patterns were `maintainer/test_*.py` and `maintainer/fixtures/**`.
- Both commands passed before the first slice (258 tests).
- At the end: 448 tests pass. With no `plannotator` on the PATH, the suite passes and the real-Inbox tests skip.
- The tests of the Inbox ran the real `plannotator` only against a scratch Inbox (`PLANNOTATOR_DATA_DIR` and `HOME` under a temp folder, `PLANNOTATOR_INBOX_CONNECT=0`, `PLANNOTATOR_INBOX_TAILSCALE=0`, no session variables) and stopped it at the end. The process list after each Inbox slice held no scratch server.

## Assumptions

Each assumption is a choice that a writer or the session made with no owner answer.

- Which test and check command does the build run? `python3 -m unittest` and the tree check, as above.
- How is the tree check kept green from S1, when the new folder `skills/ledger/` is not in its list of skill folders? S1 added `ledger` to the list of skills in `maintainer/check_tree.py`; S8 changed the count phrase.
- What are the option names of each command? The test writers fixed them in the docstrings of `maintainer/test_ledger.py`, `maintainer/test_ledger_inbox.py` and `maintainer/test_ledger_skill.py`: for example `init --run --idea`, `ask --phase --scope --question --option a=<text> --recommended --reason --predicted-answer --predicted-outcome`, `answer --id --choice --why --by --no-note`, `event --run --step --event --note --name`, `pull --run`, `lint <change folder>`.
- What overrides the clock in a test? The variable `LEDGER_NOW`.
- What does the hash file hold? The hex SHA-256 of the ledger, then a newline.
- Who makes the id of an entry? The tool, as `q<N>`.
- How is the why of a recommended pick with no note marked? With the prefix `recommendation: ` before the reason of the entry, and the flag `--no-note` says that the owner gave no note.
- How is a claim addressed? By its position (`claim update --index N`). S9 added an id `c<N>` that `claim add` writes as the first key, so `lint` can find a claim id; an old claim with no id gives no id.
- Where is a side-step folder of a claim found? Relative to the current folder or to the run folder.
- Does `event` keep the earlier bytes of `run.yaml`? Yes: it appends the new event as text, and refuses a file that cannot take an append.
- What is the idempotency key of a send? `ledger-<16 hex of the SHA-256 of the ledger path>-<entry id>`, so no path goes into the Inbox.
- Which key is stored after a send? The `key` of the first question of the reply, or null; a later pull matches by prompt when it is null.
- What is a skip in a pull? An answer with no label and no words; it stays open. An Other answer with no note stays open and is listed as needing a why. The note of the recommended pick wins over the marked reason.
- What time does a pulled answer get? The `picked_at` of Plannotator, cut to seconds.
- Where does the skill name the script? `ledger.py` in the lines of `skills/ledger/SKILL.md` stands for the file beside it; the step skills name `ledger.py <command>` of the `idea-to-code:ledger` skill. No harness placeholder.
- The count phrase is "thirteen method skills, four step commands and the setup command", also in the two plugin manifests, which the tree check reads.
- `lint` takes the change folder as a plain argument and prints `<file>:<line> <id>`. Its check-step text sits in step 8 of the propose skill.
- `rename` and `idea` are new commands of the fix slice; `--evidence` refuses an absolute path; `rename` adds no event.

## Bugs fixed, fix slices and leads

- Fix slice S10. The writer of S8 reported that no command wrote the fields `thoughts`, `evidence` and `leads_to`, changed the idea, or set the name of `run.yaml` for the rename at propose, so the skill text told agents to leave the fields empty or to put an evidence folder in the reason. This gap sat in code of S2 and S5. S10 added the options and the two commands and corrected the text.
- In S4, the session sent the code writer one correction before the commit: a side-step folder in the source of a claim is relative to the folder that holds the ledger, not to the current folder. The writer fixed it; no test covers that case.
- In S6, the code writer fixed a hang: a send with an open stdin waited on the fake. The tool now calls `plannotator` with no stdin.
- No lead in code from before the change.

## Disputed tests

- S1, `TestOldForm.test_rewrite_keeps_every_value_and_adds_type`. The fixture of an old ledger holds the plain option `b: No`, which YAML reads as a boolean, while the sibling test wants every option in double quotes. Ruling by the spec (an option is a text value, and the rewrite keeps each value and quotes each text value): the spec backs the code writer. A fresh test writer read the options of the old ledger as text. Correction commit `6b7360f`.

## Guard tests

- S6: `ask` with no `--via` records `via: chat` and calls no `plannotator` (A question asked in the chat); `--format inbox` alone sends nothing.
- S7: the CI workflow installs no `plannotator` and uses no secret (CI has no plannotator); the real tests skip with no `plannotator`.
- S10: `answer`, `choice` and `replace` with none of the new options keep `thoughts: null`, `evidence: null` and `leads_to: none`.

## Failed checks and stops

- No red check, test lock, test command or check command failed at a commit.
- The red check accepted tests that fail on an exit code 2 of argparse for a command or option that did not exist yet, with an assertion on the scenario's output beside it. S1 used a stub that exits 70.
- No base failure and no checkout failure. No stop of the build, and no owner question.

## Rules

- Project rules: defaults (the repo has no `AGENTS.md` and no `CLAUDE.md`).
- Check command: `python3 -I -B maintainer/check_tree.py`, passed before each code commit (17 checks, 0 failed).

## Fix round

Base: main

The first verify run found four findings. The calling session added a fifth from a lead of that run. Each finding with its route and outcome:

- The credits table did not record the edits of the grilling skill (`skills/CREDITS.md`, Local changes). Route: Fix. The grilling row now records the edits of `SKILL.md`, `LEDGER.md` and `RUN.md`.
- The propose reference did not name the new lint check (`README.md`, Edit this repo). Route: Fix. Stage 5 of `docs/reference/propose.md` names the ledger lint in its Checks row and in a new step.
- The commands `idea` and `rename` and the options `--thoughts`, `--evidence` and `--leads-to` had no requirement in the spec, and the command lists of the proposal and the design left them out. Route: Owner. The owner kept them. The ledger-tool spec now has a requirement and scenarios for each, and the proposal and the design list them. The answer is in the ledger of the change.
- No test covered a side-step folder that is relative to the run folder. Route: Test first. A guard test covers it; its break check failed on the exit code, as it should.
- A claim id could match the id of an old hand-written entry, such as `c1`, so the lint named one id for two things. Route: Test first. `claim add` now takes the first `c<N>` that no entry and no claim holds.

Commits of the round:

- `6fc4be1` test(ledger): cover side-step claims and clashing claim ids (with the spec, proposal, design and ledger edits)
- `2220962` fix(ledger): give a claim an id that no entry or claim holds
- `63d19ea` docs(ledger): record the grilling edits in the credits table
- `1908014` docs(workflow-docs): name the ledger lint in the checks of propose

Questions to the owner: one, whether the commands and options of the fix slice stay. Answer: keep them and add them to the spec.

Leads (no cited rule): the no-hand-edit rule stands in three skill files; the explore rule on ids and the why rule have no text in `docs/reference/` beyond its one link to the ledger skill; in `ledger.py`, two lock paths and two atomic-write paths, the mark map written twice, the repeated test for a late replacing entry, the unused `replace --format`, the argument stand-in that `pull` builds, a mark that is a boolean or a string, and the nested function name `enum`.

Tests: 451 pass. The tree check passes (17 checks). The test lock holds against `6fc4be1`.

- Project rules: defaults (the repo has no `AGENTS.md` and no `CLAUDE.md`).
- Check command: `python3 -I -B maintainer/check_tree.py`, passed before each commit of the round.

### Answers

The second verify pass of the fix round found two flow rules that only the skills held: the rule for change files (no ledger id, option letter, step number or decision number, and each decision under a title with a plain explanation) and the rule that the record of explore names no ledger id. The owner chose to add one sentence for each to the reference documents (answer in the Inbox, 2026-12-06). Commit `e8e73a0` adds them to `docs/reference/propose.md` and `docs/reference/explore.md`. The tree check passes, and the reference documents stay under their word cap.
