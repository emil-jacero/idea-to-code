# Tasks

## 1. A pass records a failed test run and a lead, and the lead lands in the debt log

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 1.1 Add tests at the command lines of `findings.py`, `debt.py` and `runner.py`, on a temporary repo with a change folder and a temporary home, for the scenarios A pass is recorded, A finding of the change, The report of a pass, A lead of the change, The first entry of a project, An entry from verify, No file in the repo and A stage of verify.
- [x] 1.2 Write `skills/slice-build/debt.py` with `add` and `path`, as its block of the interface sheet says; the tests of 1.1 on the debt log pass.
- [x] 1.3 Write `skills/slice-build/findings.py` with `pass`, `add` and `report`, where `add` of a lead calls `debt.py add`; the tests of 1.1 on the records pass.
- [x] 1.4 Add the six stages of verify to the stages that `runner.py --stage` takes; the test of A stage of verify passes.
- [x] 1.5 In `skills/verify/SKILL.md`, start each pass with `findings.py pass`, record each finding of the test command with `findings.py add`, and show the report of `findings.py report`; a text test found the three commands in the skill (it covered the scenarios A pass is recorded, A finding of the change and The report of a pass; task 7.3 deleted that test, on the owner's rule that no test reads the words of a skill).

## 2. The debt log in full

- [x] 2.1 Add tests at the command line of `debt.py` for the scenarios Two worktrees of one repo, The path of the log, An entry with no commit, An entry with no why, An unknown type, The same debt twice, An entry is fixed, An id that is not open, The next id after a close, A write that fails, Two writes at once, A close stopped between the two files, The open entries of one type, The entries of one change and The closed entries.
- [x] 2.2 Add `list` and `close` to `debt.py`, the refusals with exit 2, the lock, the whole-file write and the move to `debt.archive.yaml`; the tests of 2.1 pass.

## 3. The finding records in full and the count rule

- [x] 3.1 Add tests at the command line of `findings.py` for the scenarios A finding with no why, A finding with no citation, An unknown check, A lead with no type, A place with no line, A check with no finding, A note of a check, An answered offence, An item outside the change, Two readers record at once, Leads do not count and Findings of the change count.
- [x] 3.2 Add `done`, the kinds `outside` and `answered`, the refusals with exit 2, the lock, and the count rule of `pass` with `repo.verify.full_pass_at`; the tests of 3.1 pass.

## 4. The docs checks by machine

- [x] 4.1 Add tests at the command line of `findings.py docs`, on a temporary repo with a change folder, for the scenarios A retired name in a living doc, A link to a removed doc, A retired name in a record, A retired name in a main spec with a delta, A design with no Docs section and A file that is no text.
- [x] 4.2 Add `docs` to `findings.py`, as its block of the interface sheet says; the tests of 4.1 pass.

## 5. The keys of verify and version 7

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 5.1 Add tests at the command lines of `check_config.py` and `migrate_config.py` for the scenarios A repo with the three commands, A count of zero, A command that is no text, The keys of verify are listed, A file of version 6, A workspace file of version 6, A file of version 6 before its migration and The step to version 7, and update the tests of the scenarios whose current version becomes 7.
- [x] 5.2 Add the four keys to `check_config.py` with `--keys`, raise `CURRENT_VERSION` to 7, and add the step to version 7 to `migrate_config.py`; the tests of the check script and the program pass.
- [x] 5.3 Add `## Version 7` to `skills/setup/MIGRATE.md` with the step and the four keys, `version: 7` with the four keys as comments to `examples/i2c.yaml`, and the record `maintainer/fixtures/setup-version/7/`; `python3 maintainer/check_tree.py` exits 0, and the tests of 5.1 pass.

## 6. The runner runs the three commands, with the base for two

- [x] 6.1 Add tests at the command line of `runner.py`, with stand-in commands in a temporary `i2c.yaml`, for the scenarios The base reaches the planted-bug command, A lead tool with no base and The examples of the docs.
- [x] 6.2 Add the keys `coverage`, `planted_bugs` and `doc_examples` to the runner, with `--base` for the first two and the merge base as the last word; the tests of 6.1 pass.

## 7. The stages, the mechanical sub-agent and the readers of verify

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 7.1 Write `skills/slice-build/READERS.md` with the sections of the interface sheet, and rewrite the steps of `skills/verify/SKILL.md` into the six stages, with the mechanical sub-agent, one reader per reading check, the full and scoped passes, and the report of `findings.py report` shown word for word.
- [x] 7.2 Add the mechanical sub-agent and the readers of verify to `skills/grilling/MODELS.md`.
- [x] 7.3 Delete the three word tests of S1, the class `TheVerifySkillRunsEachPassThroughTheRecordTool` of `maintainer/test_findings.py`, with what only they use and the words of the docstring that name them; `python3 maintainer/check_tree.py` exits 0.

## 8. The smell reader

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 8.1 Split the brief of `skills/code-review/SKILL.md` into the standards brief and the smell brief, with Fowler's 24 smells, the test smells and the CWE Top 25, the lead and the security finding, the files read in full and the items outside the change; have verify start each brief as a reader of its own.

## 9. The lead tools and the examples of the docs

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 9.1 Write the section `## Leads` of `READERS.md` and the run of the examples of the docs in the brief of the mechanical sub-agent, each skipped where its key is absent.

## 10. The route and the outcome of a record

- [x] 10.1 Add tests at the command line of `findings.py set` for the scenarios The owner keeps a finding and The routes of a round.
- [x] 10.2 Add `set` to `findings.py`, with the debt entry of a kept finding; the tests of 10.1 pass.

## 11. The decisions reader and the criterion changed-decision

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 11.1 Write the section `## Decisions` of `READERS.md`, and add the criterion `changed-decision` to the table of the result gate in `skills/owner-gate/SKILL.md`, with the listed changes of Program design in its summary.

## 12. Setup's three questions

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 12.1 Add the three questions on `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples` to `skills/setup/SKILL.md`, for a fresh repo and for a repo that it migrates from version 6, and the section of version 7 to the sections that a file reads in its migration; add the three questions to the section `## Version 7` of `skills/setup/MIGRATE.md`.

## 13. Up to three fix rounds, with a docs writer

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 13.1 Rewrite `skills/slice-build/FIX-ROUND.md` for up to three rounds, the route `docs` with a fresh docs writer, the order of writers and commits, the routes and outcomes in the records with `findings.py set`, and the questions after the third round; and the step of `skills/verify/SKILL.md` that starts the next pass.

## 14. The verify rules template holds only the rules of a repo

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 14.1 Remove the check of the code review and the check for unasked work from `examples/verify.md` and from this repo's `openspec/verify.md`, number the checks that stay again, and write the new hash of `examples/verify.md` into `maintainer/fixtures/setup-version/7/hashes.txt`; `python3 maintainer/check_tree.py` exits 0, and `python3 maintainer/run_tests.py test_setup_version` passes.
- [x] 14.2 Add to the section `## Version 7` of `skills/setup/MIGRATE.md`, in its part on the other files, that the session removes the two checks from a repo's `openspec/verify.md` where each stands as the template of an earlier version wrote it, keeps each other line, and leaves a check that the repo changed; and add it to the part that says when the migration of version 7 is done.
