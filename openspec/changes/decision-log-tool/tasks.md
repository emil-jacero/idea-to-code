# Tasks

Each task that edits a file under `skills/` names the `writing-for-agents` skill in its own line, because the task list of the build drops this line. Tests run with `python3 -m unittest`, and the tree check with `python3 -I -B maintainer/check_tree.py`.

## 1. The store, the check and the hash

- [x] 1.1 Add `maintainer/test_ledger.py` with its fixture ledgers (a strict one, one in the old form, a duplicate id, a replaced entry with no successor, an archive path): tests that run `skills/ledger/ledger.py` by its path on a temp run folder and read the exit code, the output and the file, for the scenarios The tool runs by its path, A wrong call, No run folder, A value with a colon and a quote, A write that fails, A new ledger, A ledger exists, A new entry, Another type, The ledger is as the tool left it, The ledger was edited by hand, The hash file is missing, A duplicate id, A replaced entry with no successor, An old entry with no prediction, An open ledger in the old form and An archived ledger
- [x] 1.2 Write `skills/ledger/ledger.py`: the clock (with a test override), the strict dump with double quotes, the atomic write with a lock, the hash file, the rewrite of an old open ledger, the refusal of an archive path, `init`, `claim add`, and `check` with its failures and its warnings
- [x] 1.3 Verify `python3 -m unittest` passes

## 2. Ask, choice and answer

- [x] 2.1 In `maintainer/test_ledger.py`, add tests for the scenarios A question with both predictions, A question with no prediction, The outcome is none, A replacing entry in build, A choice of the agent, A choice by a rule with no rule file, An owner answer with a why, The recommendation with no note, Another option with no why, A second answer and The owner answers in words
- [x] 2.2 In `skills/ledger/ledger.py`, add `ask` (with `--format chat|inbox`), `choice` and `answer`, with the refusals of the spec and the grilling form of the printed question
- [x] 2.3 Verify `python3 -m unittest` passes

## 3. Replace and drop

- [x] 3.1 In `maintainer/test_ledger.py`, add tests for the scenarios An answer is replaced, A question is dropped and A drop of a settled entry
- [x] 3.2 In `skills/ledger/ledger.py`, add `replace` and `drop`
- [x] 3.3 Verify `python3 -m unittest` passes

## 4. The claims check with git

- [x] 4.1 In `maintainer/test_ledger.py`, add tests on a temp git repo for the scenarios A tracked file is unchanged, A tracked file changed, An untracked source, A commit that the repo does not hold and The mark changes
- [x] 4.2 In `skills/ledger/ledger.py`, add `claims check` (the two git commands of the grilling skill) and `claim update`
- [x] 4.3 Verify `python3 -m unittest` passes

## 5. The events of run.yaml

- [x] 5.1 In `maintainer/test_ledger.py`, add tests for the scenarios A step starts, A step stops without a note and The events stay
- [x] 5.2 In `skills/ledger/ledger.py`, add `event`
- [x] 5.3 Verify `python3 -m unittest` passes

## 6. Send a question to the Inbox

- [x] 6.1 Add a fake `plannotator` script under `maintainer/fixtures/` that records each call and returns hand-written JSON, and a test helper that puts it first on the PATH. Never use the saved Inbox output in the folder of the Plannotator answers, which holds Inbox text of a person
- [x] 6.2 In `maintainer/test_ledger.py`, add tests with the fake for the scenarios A question goes to the Inbox, Plannotator is missing and A question asked in the chat, and the same send against the real `plannotator` with a scratch Inbox (`PLANNOTATOR_DATA_DIR`, a scratch `HOME`, no session variables of the Inbox), skipped when `plannotator` is not installed, with `plannotator inbox stop` at the end
- [x] 6.3 In `skills/ledger/ledger.py`, add `--via inbox` to `ask`: the block built from the entry, the call of `plannotator inbox call send_message` with the idempotency key, and `asked_in`
- [x] 6.4 Verify `python3 -m unittest` passes with and without `plannotator` on the PATH

## 7. Pull the answers from the Inbox

- [x] 7.1 In `maintainer/test_ledger.py`, add tests for the scenarios A selected option with a note, The recommendation with no note, Another option with no note, An Other answer, A question that is skipped, The schema of the Inbox changed, CI has no plannotator and A local run with plannotator, with the fake and with the real tool; the real test records the answer through the endpoint of the scratch server, and its helper says in a comment that the endpoint is not documented
- [x] 7.2 In `skills/ledger/ledger.py`, add `pull`: `read_thread` with the format `full`, the match by message id and key (by prompt on the first pull when the send returned no key), the mapping of the answer, and the failure that names a missing field
- [x] 7.3 Verify `python3 -m unittest` passes with and without `plannotator` on the PATH

## 8. The skill text


- [x] 8.1 In `maintainer/test_ledger.py` (or `maintainer/test_ledger_skill.py`), add a test that runs each example command line of `skills/ledger/SKILL.md` in order on a temp run folder and a temp git repo, and a test that no skill holds the retired lines that wrote the ledger and `run.yaml` by hand
- [x] 8.2 With the `writing-for-agents` skill loaded, write `skills/ledger/SKILL.md`: when to call each command, the path of the script, the exit codes, the rule that no one edits the ledger by hand, the why rule, and the Inbox send and pull as optional
- [x] 8.3 With the `writing-for-agents` skill loaded, change `skills/grilling/LEDGER.md` and `skills/grilling/RUN.md`: the form stays as a reference, and the writing prose and the parse line become the commands of the tool
- [x] 8.4 With the `writing-for-agents` skill loaded, change `skills/grilling/SKILL.md`, `skills/explore/SKILL.md`, `skills/propose/SKILL.md`, `skills/build/SKILL.md` and `skills/verify/SKILL.md`: each calls the tool where it wrote the ledger or `run.yaml`, and propose moves `questions.yaml.sha256` with the ledger
- [x] 8.5 In `skills/CREDITS.md`, `README.md`, `docs/reference/setup.md` and `maintainer/check_tree.py`, change the count phrase to count the ledger skill, and add one link to `skills/ledger/SKILL.md` in the reference document that names the ledger; verify the reference documents stay under the cap of 19,166 words
- [x] 8.6 Verify `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass

## 9. Change files in plain English

- [x] 9.1 In `maintainer/test_ledger.py`, add tests that run `skills/ledger/ledger.py lint` on a temp change folder that holds a ledger and the change files, and read the exit code and the output, for the scenarios A clean change folder, An id in a change file, A claim id in a change file and A change folder with no ledger; one test reads `skills/propose/SKILL.md` and expects the command `ledger lint` in its check step
- [x] 9.2 In `skills/ledger/ledger.py`, add `lint`: read the ids of the entries and the claims of the ledger of the change folder, search `proposal.md`, `design.md`, `tasks.md` and each spec for each id as a whole word, and list each hit with its file and line
- [x] 9.3 With the `writing-for-agents` skill loaded, change `skills/propose/SKILL.md`: the check step runs `ledger lint` after `openspec validate`, and states the rule for change files (no ids, option letters or step numbers, and each decision under a title with a plain explanation); change `skills/explore/SKILL.md`: the record step states that the record for the owner names no ids; link the reference documents to nothing new, or by one link only, and keep them under the cap of 19,166 words
- [x] 9.4 Verify `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass

## 10. The fields that no command wrote

- [x] 10.1 Fix slice: in `skills/ledger/ledger.py`, write `thoughts`, `evidence` and `leads_to` from `answer`, `choice` and `replace`, add a command that changes the idea and keeps the old wording in `idea_history`, and a command that sets the name of `run.yaml`; with the `writing-for-agents` skill loaded, name them in `skills/grilling/LEDGER.md`, `skills/grilling/RUN.md` and `skills/ledger/SKILL.md`; verify `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass
