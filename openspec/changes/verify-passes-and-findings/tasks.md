# Tasks

## 1. A pass records a failed test run and a lead, and the lead lands in the debt log

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 1.1 Add tests at the command lines of `findings.py`, `debt.py` and `runner.py`, on a temporary repo with a change folder and a temporary home, for the scenarios A pass is recorded, A finding of the change, The report of a pass, A lead of the change, The first entry of a project, An entry from verify, No file in the repo and A stage of verify.
- [x] 1.2 Write `skills/slice-build/debt.py` with `add` and `path`, as its block of the interface sheet says; the tests of 1.1 on the debt log pass.
- [x] 1.3 Write `skills/slice-build/findings.py` with `pass`, `add` and `report`, where `add` of a lead calls `debt.py add`; the tests of 1.1 on the records pass.
- [x] 1.4 Add the six stages of verify to the stages that `runner.py --stage` takes; the test of A stage of verify passes.
- [x] 1.5 In `skills/verify/SKILL.md`, start each pass with `findings.py pass`, record each finding of the test command with `findings.py add`, and show the report of `findings.py report`; a text test finds the three commands in the skill.

## 2. The debt log in full

- [x] 2.1 Add tests at the command line of `debt.py` for the scenarios Two worktrees of one repo, The path of the log, An entry with no commit, An entry with no why, An unknown type, The same debt twice, An entry is fixed, An id that is not open, The next id after a close, A write that fails, Two writes at once, A close stopped between the two files, The open entries of one type, The entries of one change and The closed entries.
- [x] 2.2 Add `list` and `close` to `debt.py`, the refusals with exit 2, the lock, the whole-file write and the move to `debt.archive.yaml`; the tests of 2.1 pass.

## 3. The finding records in full and the count rule

- [ ] 3.1 Add tests at the command line of `findings.py` for the scenarios A finding with no why, A finding with no citation, An unknown check, A lead with no type, A place with no line, A check with no finding, A note of a check, An answered offence, An item outside the change, Two readers record at once, Leads do not count and Findings of the change count.
- [ ] 3.2 Add `done`, the kinds `outside` and `answered`, the refusals with exit 2, the lock, and the count rule of `pass` with `repo.verify.full_pass_at`; the tests of 3.1 pass.

## 4. The docs checks by machine

- [ ] 4.1 Add tests at the command line of `findings.py docs`, on a temporary repo with a change folder, for the scenarios A retired name in a living doc, A link to a removed doc, A retired name in a record, A retired name in a main spec with a delta, A design with no Docs section and A file that is no text.
- [ ] 4.2 Add `docs` to `findings.py`, as its block of the interface sheet says; the tests of 4.1 pass.

## 5. The keys of verify, version 7 and setup's three questions

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 5.1 Add tests at the command lines of `check_config.py` and `migrate_config.py`, and text tests of `skills/setup/SKILL.md` and `skills/setup/MIGRATE.md`, for the scenarios A repo with the three commands, A count of zero, A command that is no text, The keys of verify are listed, A file of version 6, A workspace file of version 6, A file of version 6 before its migration, The section of version 7, The step to version 7, A repo that shows a coverage script, No tool for planted bugs, A repo that shows no command, A repo migrated from version 6 and A fresh repo, and update the tests of the scenarios whose current version becomes 7.
- [ ] 5.2 Add the four keys to `check_config.py` with `--keys`, raise `CURRENT_VERSION` to 7, and add the step to version 7 to `migrate_config.py`; the tests of the check script and the program pass.
- [ ] 5.3 Add `## Version 7` to `skills/setup/MIGRATE.md`, the three questions to `skills/setup/SKILL.md`, `version: 7` with the four keys as comments to `examples/i2c.yaml`, and the record `maintainer/fixtures/setup-version/7/`; the tests of 5.1 pass.

## 6. The runner runs the three commands, with the base for two

- [ ] 6.1 Add tests at the command line of `runner.py`, with stand-in commands in a temporary `i2c.yaml`, for the scenarios The base reaches the planted-bug command, A lead tool with no base and The examples of the docs.
- [ ] 6.2 Add the keys `coverage`, `planted_bugs` and `doc_examples` to the runner, with `--base` for the first two and the merge base as the last word; the tests of 6.1 pass.

## 7. The stages, the mechanical sub-agent and the readers of verify

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 7.1 Add text tests of `skills/verify/SKILL.md`, `skills/slice-build/READERS.md`, `skills/grilling/MODELS.md` and `docs/reference/verify.md`, and a case of `maintainer/check_tree.py`, for the scenarios The verify skill names the six stages, A pass starts its sub-agents, The checks of each kind, The first pass, A pass after a full pass with three findings, A pass after a full pass with two findings, A repo that sets its own count, A scoped pass runs the test command, The build ends at run, A worker starts verify, Verify in a session that did not build, Each phase document holds its stages in order, The sub-agents of a pass of verify, The docs writer and the verify sub-agent, A doc still names a removed flag, The docs are true and Verify runs the test command.
- [ ] 7.2 Write `skills/slice-build/READERS.md` with the sections of the interface sheet, and rewrite the steps of `skills/verify/SKILL.md` into the six stages, with the mechanical sub-agent, one reader per reading check, the full and scoped passes, and the report of `findings.py report` shown word for word; the text tests of 7.1 on the skills pass.
- [ ] 7.3 Add the mechanical sub-agent and the readers of verify to `skills/grilling/MODELS.md`; its test passes.
- [ ] 7.4 Put the six stages of verify into the stage table of `maintainer/check_tree.py`, rename the stage sections of `docs/reference/verify.md` and the labels of `diagrams/verify-stages.svg` to match, and correct each stage name in `workflow.html` and `docs/reference/README.md`; `python3 maintainer/check_tree.py` exits 0 and the tests of 7.1 pass.

## 8. The smell reader

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 8.1 Add text tests of `skills/code-review/SKILL.md` and `skills/slice-build/READERS.md` for the scenarios The smell brief names its lists, A long function in the change, A command built from input, Debt next to the change, A test file and the code it calls, Verify starts the two briefs as two readers and A review of a branch.
- [ ] 8.2 Split the brief of `skills/code-review/SKILL.md` into the standards brief and the smell brief, with Fowler's 24 smells, the test smells and the CWE Top 25, the lead and the security finding, the files read in full and the items outside the change; have verify start each brief as a reader of its own; the tests of 8.1 pass.

## 9. The lead tools and the examples of the docs

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 9.1 Add text tests of `skills/verify/SKILL.md` and `skills/slice-build/READERS.md` for the scenarios The first pass of a repo with a coverage command, A later pass runs no lead tool, A repo with no lead tool, A lead tool that exits non-zero, A failing example of the docs, No command for the examples, A file with none of the keys and A pass with only leads.
- [ ] 9.2 Write the section `## Leads` of `READERS.md` and the run of the examples of the docs in the brief of the mechanical sub-agent, each skipped where its key is absent; the tests of 9.1 pass.

## 10. Up to three fix rounds, with a docs writer

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 10.1 Add tests at the command line of `findings.py set`, and text tests of `skills/slice-build/FIX-ROUND.md` and `skills/verify/SKILL.md`, for the scenarios A finding fixed in the second round, A finding open after the third round, The owner asks for a fix, The owner keeps a finding, A stale sentence after a fix, A round with tests, code and docs findings, The routes of a round and Verify finds a fault.
- [ ] 10.2 Add `set` to `findings.py`, with the debt entry of a kept finding; its tests of 10.1 pass.
- [ ] 10.3 Rewrite `skills/slice-build/FIX-ROUND.md` for up to three rounds, the route `docs` with a fresh docs writer, the order of writers and commits, the routes and outcomes in the records, and the questions after the third round; and the step of `skills/verify/SKILL.md` that starts the next pass; the text tests of 10.1 pass.

## 11. The decisions reader and the criterion changed-decision

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 11.1 Add text tests of `skills/slice-build/READERS.md` and `skills/owner-gate/SKILL.md` for the scenarios Code that breaks an answer of the owner, A departure with no entry, A departure that the ledger records, A changed decision of Product design and A changed choice of Program design.
- [ ] 11.2 Write the section `## Decisions` of `READERS.md`, and add the criterion `changed-decision` to the table of the result gate in `skills/owner-gate/SKILL.md`, with the listed changes of Program design in its summary; the tests of 11.1 pass.
