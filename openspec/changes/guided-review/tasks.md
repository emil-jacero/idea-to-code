# Tasks

## 1. The review cut of the slices

- [x] 1.1 Add tests in `maintainer/test_ship_review.py` at the command line of `ship.py`, in a temporary git repo with a built change whose commits carry `Tests-For: S<n>` and `Text-Only: S<n>`, for the scenarios A change with slices and a fix round (its slice part), Skill text is code, No slice commit, An out folder inside the repo, No change folder and A base that starts with a dash.
- [x] 1.2 Add the command `review` to `skills/slice-build/ship.py`: the parts of the slices from their trailers, each file under the prefix of its part, the sort into `code.patch` and `tests.patch` by `repo.commands.test_files`, the change folder without its `gates.json` and with no prefix in `code.patch`, `parts.json`, the printed lines and the exit codes of the block The review cut of the interface sheet; the tests of 1.1 pass.

## 2. The docs pass, the fix rounds and the cut since a commit

- [x] 2.1 Add tests for the scenarios A change with slices and a fix round (its docs pass and fix round), Since an approved commit, Nothing to review, Only the gate record changed and A since that is no ancestor.
- [x] 2.2 Give `review` the parts `docs-pass` and `fix-<n>` from the docs commit after the last slice and the report commits, the docs patch from the code spans of the Docs section of `design.md` that name a changed file and from the files that only docs commits changed, and the option `--since`; the tests of 2.1 pass.

## 3. Merges and commits with no trailer

- [x] 3.1 Add tests for the scenarios A clean merge of the default branch, A merge with a conflict solved by hand and A commit with no trailer.
- [x] 3.2 Let `review` walk the branch itself and not what a merge brought, give what was changed by hand in a merge the part `merge-<n>`, and put a commit that nothing else places into the part before it; the tests of 3.1 pass.

## 4. The guide check of the placement

- [x] 4.1 Add tests in `maintainer/test_ship_guide_check.py` at the command line of `ship.py`, with a patch, a guide and a message in a temporary folder, for the scenarios A guide with no fault, A file placed twice, A file placed in no chapter, A file that the patch lacks, A note outside its hunk, Eleven chapters, A guide that is no JSON and A patch that cannot be read.
- [x] 4.2 Add the command `guide-check` to `ship.py`: each file of the patch placed once, no file that the patch lacks, each note inside one hunk, at most ten chapters, the printed lines and the exit codes of the block The guide check; the tests of 4.1 pass.

## 5. The guide check of the writing rules

- [ ] 5.1 Add tests for the scenarios A table in the overview, A numbered list and a fenced block, A chapter named by its number, A title and an intent out of form, A map with no Legend, A message without its kind, A message without its item, A short overview of a code review and A short review of a fix.
- [ ] 5.2 Give `guide-check` the checks of the form, the item of the message, the overview of a code review with the section `## Your comments` left out of its count, and the option `--later`, as the block The guide check says; the tests of 5.1 pass.

## 6. The form and the brief of the guide writer

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 6.1 Write `skills/owner-gate/REVIEW.md`, the form of every guided review and the brief of its writer: the form (scenarios A title of a code review, A pointer to a chapter and A list in a text), the four sections of the code review's overview with what stands first in them (A critical behaviour with no test, Where the owner can stop, A fix round and an open lead, A code review after feedback), the chapters of each of the three reviews, and the shared map with its colours, tags, Legend and the list `How to read the map below` (The map of a slice chapter, The map of a test chapter).
- [ ] 6.2 Say in the brief that the writer reads the slice summaries `slices/S<n>.md` as a source, runs `ship.py guide-check` on its guide and its message, and hands both to the session only when the check exits 0.
- [ ] 6.3 Link `REVIEW.md` from `skills/owner-gate/SKILL.md`, and say when a session and a writer read it (A writer of a guide).

## 7. The final review in the skill text

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 7.1 In `skills/owner-gate/RESULT-GATE.md`, make the result gate up to three guided reviews: `ship.py review` cuts the patches, one writer per review with `REVIEW.md` and the skill `idea-to-code:writing-for-owner`, the session sends them in the order code, tests, docs, and a review with no file is not sent (scenarios Three reviews in their order, A change with no doc change, The result gate in the Inbox, A session at the result gate). With Plannotator off, the summary takes the order of the four sections (Plannotator is off).
- [ ] 7.2 In the same file, cut the review after feedback and the review of later commits with `ship.py review --since` (A review after feedback, The owner asks for the whole diff again, A fix that changes code and a test, The test review after feedback), and send the documents of the docs review in one message before it (The documents of the docs review).
- [ ] 7.3 In `skills/owner-gate/SKILL.md`, give the result record the list `approved`, and say when a kind joins and leaves it and when the outcome is written (One of three reviews approved, The last review approved, A fix that leaves the approved code alone, A fix that changes the approved code).
- [ ] 7.4 In `skills/ship/SKILL.md`, name the three reviews at the stage Final review, and take the patches of items 3 and 4 from `ship.py review --since` (Ship starts again after a new commit).
- [ ] 7.5 In `skills/inbox/SKILL.md`, let the item of each review name it, let a new review replace only the item of its own kind, and say that the session sends every guided review, in the sections A gate that waits and Who writes (Three reviews of the result gate wait, A review takes the place of a review that waits, The result gate waits, A later review of the result gate waits, The owner approves and leaves the item alone).

## 8. The plan gate in the skill text

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 8.1 In `skills/owner-gate/PLAN-GATE.md`, make the plan gate's guided review follow `REVIEW.md` with its chapters in the fixed order, and run `ship.py guide-check --kind plan` before the send (A plan with three spec folders, A requirement named by its slice, Too many spec folders, A session at the plan gate).
- [ ] 8.2 In the same file, send one message before the review that attaches every file of the plan, with links that name the capability of each spec, and name the message of each gate in `skills/writing-for-owner/SKILL.md` (The files of a plan with two specs).
