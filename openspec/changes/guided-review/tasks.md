# Tasks

## 1. The review cut of the slices

- [ ] 1.1 Add tests at the command line of `ship.py`, in a temporary git repo with a built change whose commits carry `Tests-For: S<n>` and `Text-Only: S<n>`, for the scenarios A change with slices and a fix round (its slice part), Skill text is code, No slice commit, An out folder inside the repo and No change folder.
- [ ] 1.2 Add the command `review` to `skills/slice-build/ship.py`: the parts of the slices from their trailers, each file under the prefix of its part, the sort into `code.patch` and `tests.patch` by `repo.commands.test_files`, the change folder with no prefix in `code.patch`, `parts.json`, the printed lines and the exit codes of the block The review cut of the interface sheet; the tests of 1.1 pass.

## 2. The docs pass, the fix rounds and the cut since a commit

- [ ] 2.1 Add tests for the scenarios A change with slices and a fix round (its docs pass and fix round), Since an approved commit, Nothing to review and A since that is no ancestor.
- [ ] 2.2 Give `review` the parts `docs-pass` and `fix-<n>` from the docs commit after the last slice and the report commits, the docs patch from the code spans of the Docs section of `design.md` that name a changed file and from the files that only docs commits changed, and the option `--since`; the tests of 2.1 pass.

## 3. The guide check of the placement

- [ ] 3.1 Add tests at the command line of `ship.py`, with a patch, a guide and a message in a temporary folder, for the scenarios A guide with no fault, A file placed twice, A note outside its hunk and A guide that is no JSON.
- [ ] 3.2 Add the command `guide-check` to `ship.py`: each file of the patch placed once, no file that the patch lacks, each note inside one hunk, at most ten chapters, the printed lines and the exit codes of the block The guide check; the tests of 3.1 pass.

## 4. The guide check of the writing rules

- [ ] 4.1 Add tests for the scenarios A table in the overview, A chapter named by its number, A message without its kind and A short overview of a code review.
- [ ] 4.2 Give `guide-check` the checks of the form: no table, numbered list or fenced block in a text, no chapter named by a number, an intent of one line, the title that starts with the thread name and a colon, a Legend box in each diagram, the kind in bold on the first line of the message, and at the kind `code` an overview of 200 to 400 words with its four headings; the tests of 4.1 pass.

## 5. The brief of the guide writer

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 5.1 Write `skills/owner-gate/REVIEW.md`, the brief of a guide writer: the form of every guided review (scenarios A title of a code review, A pointer to a chapter and A list in a text), the four sections of the code review's overview (A critical behaviour with no test, Where the owner can stop), the chapters of each of the three reviews, and the shared map with its colours, tags, Legend and the list `How to read the map below` (The map of a slice chapter, The map of a test chapter).
- [ ] 5.2 Say in the brief that the writer runs `ship.py guide-check` on its guide and its message, and hands the session a guide only when the check exits 0.

## 6. The gates in the skill text

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 6.1 In `skills/owner-gate/SKILL.md`, make the result gate up to three guided reviews: `ship.py review` cuts the patches, one writer per review with `REVIEW.md`, the sends in the order code, tests, docs, a review with no file not sent (scenarios Three reviews in their order, A change with no doc change).
- [ ] 6.2 In the same file, give the result record the list `approved` and write the outcome and the commit only when every review sent is approved at one head (One of three reviews approved, The last review approved), and cut the review after feedback and the review of later commits in three (A fix that changes code and a test).
- [ ] 6.3 In the same file, make the plan gate's guided review follow `REVIEW.md` with its chapters in the fixed order (A plan with three spec folders, A requirement named by its slice, Too many spec folders).
- [ ] 6.4 In `skills/ship/SKILL.md` and `skills/inbox/SKILL.md`, name the three reviews of the stage Final review and the first line of the message that says which review it is (The test review after feedback).
