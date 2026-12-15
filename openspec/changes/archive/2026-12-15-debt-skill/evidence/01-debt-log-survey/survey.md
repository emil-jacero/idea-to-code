# The debt log of idea-to-code on 2026-12-15

Read from `<home>/.i2c/debt/<project>/debt.yaml` and `debt.archive.yaml` of this repo, with the repo at `3e83f74` (main after #68).

## Counts

- 56 open entries, 7 closed in the archive (D33, D57 to D60, D62, D63, all `fixed`).
- Types: 25 `code`, 20 `test`, 11 `docs`, no `security`.
- Every entry came from one change, `verify-passes-and-findings`, in the thread "Phases review: Verify": 36 from the smell check, 9 from the openspec check, 6 from the docs check, 2 from the code review, 1 each from verify_rules, decisions and unasked.
- Passes: 13 from pass 1, 7 from pass 2, 6 from pass 3, 9 from pass 4, 8 from pass 5, 10 from pass 6, 2 from pass 7, 1 from pass 8.

## The text of an entry

- In all 56 entries the field `text` equals the field `why`: the record tool passes `args.why` as both (`skills/slice-build/findings.py:314`, the call `debt.add_entry(root, args.debt_type, args.why, args.where, args.why, ...)`). The debt log already holds this as D3.
- The median length of the text is 393 characters, so `debt.py list` prints one long line per entry.

## Duplicates that the tool does not refuse

The tool refuses only an entry with the same place and the same text as an open entry (`skills/slice-build/debt.py:223-226`). These open entries name one problem twice or more, with another place or other words:

- D1 and D54: the user-story check of `openspec/verify.md` stays commented out (`openspec/verify.md:9-11` and `:9`), found by pass 1 and again by a later pass.
- D7, D28 and D47: the seeded-entry helper `new_entries` and the one-entry checks of the debt tests are copied across four test files.
- D3 and D45: the long parameter list of `debt.add_entry` (ten, then twelve parameters).
- D30 and D46: a name of `debt.py` that holds two meanings (`kind`, `project`).
- In the archive, D58 and D59 name the same test of `maintainer/test_check_config.py:644`, and both were closed as fixed.

## Places that are gone

- D20 names `openspec/changes/verify-passes-and-findings/specs/finding-records/spec.md:10` and D32 names `openspec/changes/verify-passes-and-findings/decisions.md:69-73`. Both files moved into `openspec/changes/archive/2026-12-14-verify-passes-and-findings/` when the change was archived. The archive is a record that no change edits.
- Every other place names a file that exists at `3e83f74`. No entry stores the code at its place, so whether the problem still stands can only be judged by reading the file.

## The found commits

- The 56 entries name 8 commits, each a commit of the working branch `verify-passes-and-findings`. The branch was squash-merged as `3e83f74`, so none of the 8 is on `main` (`git branch --all --contains fda8cd17` lists only `verify-passes-and-findings` and `origin/verify-passes-and-findings`).
- The host keeps a branch after its merge: `delete_branch_on_merge` is `false` (`gh api repos/emil-jacero/idea-to-code`), and the remote holds 37 branches. A found commit resolves as long as its branch is not deleted by hand.

## Clusters by file

11 entries in `skills/slice-build/findings.py`, 8 in `maintainer/test_finding_records.py`, 4 in `skills/slice-build/debt.py`, 3 each in `maintainer/test_findings.py`, `skills/slice-build/FIX-ROUND.md` and `skills/verify/SKILL.md`, 2 each in four more files, and 1 in each of 17 others.

## The host finds the pull request of a branch

- `gh pr list --head verify-passes-and-findings --state all --json number,state,mergedAt,url` prints #68 with the state `MERGED` and `mergedAt` 2026-12-14T20:20:19Z, so the pull request of a squash-merged branch and its state are found from the branch name alone, although no commit of the branch is on `main`.
- Nothing in `skills/` or `maintainer/` calls `debt.py list` other than its own CLI and its tests (`grep -rn 'debt.py list\|list_entries'`).

## A thread name joins the open thread of that name

- `plannotator inbox --help`, section Threads, rule 2: a send with `thread` (a name) lands in "the newest open thread of that name in this project, from any session. With none open, a new thread under that name." The refusal `thread_name_taken` comes only when a session names a thread the person started, or renames a thread, to a name that another open thread holds. So an Idea run that sends with the name of the thread the debt skill started joins that thread.
