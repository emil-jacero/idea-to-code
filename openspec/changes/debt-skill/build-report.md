# Build report: debt-skill

Base: main

## Slices and commits

- **S1, pick and release, with the skill folder.**
  - `a74d2a1` test(debt): cover pick, release and the picked state of the log: 41 tests in `maintainer/test_debt_pick.py`, all red before the code.
  - `0e8edd7` feat(debt): pick and release entries of the debt log. Tasks 1.1 to 1.4.
- **S2, the sorted list.**
  - `3f3e401` test(debt): cover the sorted list of the open debt entries: 16 tests in `maintainer/test_debt_sorted.py`, all red.
  - `d7fd392` feat(debt): list the open debt entries in the pick order. Tasks 2.1 and 2.2.
- **S3, an issue from an entry.**
  - `13804e4` test(debt): cover the issue of a debt entry through gh: 26 tests in `maintainer/test_debt_issue.py`, all red.
  - `2cfa816` feat(debt): open a github issue from a debt entry. Tasks 3.1 and 3.2.
- **S4, the proposals of the picked entries.**
  - `f701670` test(debt): cover the proposals of the picked debt entries: 26 tests in `maintainer/test_debt_picked.py`, all red.
  - `980fbb2` feat(debt): propose a close or release for each picked entry. Tasks 4.1 and 4.2.
- **S5, tidy, sort, pick up and issue in the skill (text only).**
  - `607b782` feat(debt): tidy, sort, pick up and issue debt in the skill, with the trailer `Text-Only: S5`. Tasks 5.1 to 5.6.
- **S6, the thread of the debt skill in the inbox skill (text only).**
  - `e38c6ca` feat(inbox): give the debt skill a thread that its runs join, with the trailer `Text-Only: S6`. Task 6.1.

Each tests commit carries `Tests-For: S<n>` and the attribution line, checked with `git log -1 --format='%(trailers)'`. The test lock held at each code commit. The test list of each slice with tests (the whole suite, because the repo has no `repo.commands.test_scope`) passed before its code commit: 41, 42, 43 and 44 test files.

## Assumptions

Each assumption with the question it answered.

- **S1 test writer.**
  - Where do the tests go? In a new file, `maintainer/test_debt_pick.py`, with the two tree-check tests.
  - How can a refusal test be red when an unknown command already exits 2? Each refusal test of `pick` and `release` first picks another entry.
  - How are the output lines read? Split at white space, in any order.
  - What is "no branch" after a release? The key `picked` is gone or empty.
  - Which branch values mark the edges? `""` and no `--branch` against `x`, and `-x`, `-` and `--force` in both forms against `x-`.
  - Is a pick by two sessions at once in scope? Yes, under the lock: exactly one is done.
  - What does the archive keep of a picked entry? The whole `picked` mapping.
- **S1 code writer.**
  - A repeated id in one call? Handled once.
  - Is a branch of white space only a name? No: it is refused like an empty one.
  - A `pick` of an entry whose state is not `open`? Refused as not open.
  - Must the help and refusal texts stay true? Yes: the refusals of `close` say "not an open or a picked entry", and the refusal of `add` names the state of the entry that matched.
- **S2 test writer.**
  - What does "oldest" mean? `found.at` to the second. Entries found in one second are of one age, and the tie goes to the path.
  - What names the group of a file? The part of `where` before its colon.
  - Does a security entry count in its file group? No: it stands in the group `security` only.
  - Does a group with no open entry print a line? No.
  - Does the cut add a mark? No: a text of 100 characters or fewer is printed whole.
- **S2 code writer.**
  - Does `--sorted` combine with `--archive`? No: exit 2.
  - Does `--sorted` take `--type` and `--change`? Yes, as filters before the grouping, as plain `list` does. The interface sheet is silent on this, and the plan had taken `--type` out of `list --sorted` for want of a scenario. **A point for verify.**
  - Where does a missing `found.at` sort? Oldest.
  - When is white space collapsed? Before the cut.
  - How are two entries of one age ordered? By id.
- **S3 test writer.**
  - What may a test pin beyond the THEN lines? What the requirement and the interface sheet name: the printed link, a picked entry, the cut at 70 and 71 characters, the folder of `gh`, the body file outside the repo and removed after the call, the race of two calls, the fields of the body, and exit 2 and 4 of `gh`.
  - May the call of `gh` hold other words? No: exactly `issue create`, `--title` and `--body-file`.
  - What is the short commit? Its first 7 characters.
  - Does the refusal of an unknown id name the id? Yes.
  - Where is the link? The last non-blank line on stdout.
  - What does a failed `gh` give? Exit 1, with one line of the tool's own on stderr.
  - How is the real host kept out? The stand-in is first on the PATH, `GH_TOKEN` and `GITHUB_TOKEN` are dropped, and `GH_CONFIG_DIR` points at an empty folder.
- **S3 code writer.**
  - What form does the body take? The brief fixes the content, not the form. The body is lines `Type:`, `Place: <where> (at commit <7>)`, the text, `Why:` when it differs, `Project:`, and `Change`, `Pass` and `Check` when set.
  - A missing `gh`, or output with no link? Exit 1.
  - Where does `gh` run? At `git rev-parse --show-toplevel`.
- **S4 test writer.**
  - What does `<link or ->` name? The url of the pull request that gives the state, or `-` for `none`.
  - Does the state order hold over every pull request of the branch? Yes: merged, else open, else closed, in any order of the answer.
  - When does the branch lookup run? Only for `none`.
  - What counts as a branch? Exactly `refs/heads/<branch>` or `refs/remotes/origin/<branch>`, packed refs too, not a tag and not a longer name.
  - A failed lookup on one branch of two? The whole call exits 1.
- **S4 code writer.**
  - Does `picked` need the lock? No, because it only reads.
  - No picked entry? It prints nothing, exits 0 and calls no `gh`.
  - Malformed JSON from `gh`? Exit 1.
  - Which link when pull requests share the state? The first in the answer of `gh`.
- **S5 writer.**
  - What form does one box per close take? A `:::question-multi` block with Plannotator on, and lettered closes in the chat with it off.
  - Where do the proposals of `debt.py picked` go? Into the same one question as the reader's closes. The why of a `fixed` is the link of the pull request.
  - How is the reader started? The session fills the output of `debt.py list` and the default branch into its brief, and the reader runs no write command.
  - When does tidy run? When the owner asks for it, or for a clean log before a sort or a pick-up.
- **S6 writer.**
  - How does the inbox skill name the skill? As `idea-to-code:debt`.
  - Does the inbox skill repeat the steps? No: it states the rule and points to the debt skill.
- **Docs writer.**
  - Is the debt skill one of the local skills of `skills/CREDITS.md`? Yes: eight local skills.
  - Does the opening sentence of `other-roads.md` change? No, because the debt log is no change of the path.

**Points the spec left vague.** The writers listed these; no test fixes them.

- S1: a blank branch, a project with no log, and the wording of the refusals.
- S2: "oldest" (the found time or the id), and `--sorted` with the filters.
- S3: a shell call with right quoting cannot be told from a list call at the seam. Also left open: stdout or stderr for the link, and the root of a linked worktree.
- S4: the spec says "a remote-tracking branch of that name", and the interface sheet says `refs/remotes/origin/<branch>`. **A point for verify:** a branch on another remote gives `keep` by the spec and `release` by the sheet, and the tests follow the sheet.

## Bugs, fix slices and leads

- No bug was fixed and no fix slice was added.
- The session sent faults back to the writers before two commits:
  - **S1.**
    - The refusal of `add` said "an open entry" for a picked one.
    - `skills/debt/SKILL.md` named the tool as `../slice-build/debt.py`, which fails from the repo root. It now uses `<folder of the slice-build skill>/debt.py`.
  - **S5.**
    - `TIDY.md` quoted real entries of the owner's live debt log as examples. They are now made up, because the owner keeps the log out of the repo.
    - The pick-up checked a second title, so the picked branch and the branch of the run could differ. One title now names the branch, the run and the thread.
    - The tidy question named no Inbox form. It now names `:::question-multi`, with lettered closes in the chat.
- Leads for verify:
  - `list --sorted` takes the filters `--type` and `--change`.
  - The ref of a remote other than `origin` does not count.

## Disputed tests

None.

## Guard tests

None. Every new test was red before its code.

## Break checks

- **S1.** 18 tests of the critical requirement Picking an entry marks it picked (lost data). Each failed on its assertion under its break in `skills/slice-build/debt.py`.
- **S3.** 22 tests of the critical requirement An issue from an entry passes its text to no shell (security). Each failed on its assertion under its break, among them `shell=True` with a built command string. The writer's first break of the stderr test was too weak and passed. The redone break failed that test.
- Each break was restored from a copy outside the repo, and `cmp` showed the file identical.

## Base and checkout failures

None. The set-up runs passed: the whole suite, 40 of 40, and the check command, 10 checks with 0 failed.

## Failed checks

- None: no red check, test lock, test command or check command failed.
- **A changed form of a command.** With no `repo.commands.test_scope`, `runner.py run test_scope --tests <paths>` drops `--tests` and runs the whole suite (`skills/slice-build/runner.py` lines 436 to 437). So the red check of each slice ran its new file alone with the repo's test command, `python3 maintainer/run_tests.py <module>`. Those runs did not go through the runner.

## Stops

- None.
- **An incident in S1.** The code writer's first break run ran a stale script of another run from the shared scratchpad, which changed one line of `skills/setup/check_config.py`. The writer restored that clean file. The session's `git status` then showed only the three files of S1. Later writers got scratch folders of their own.

## Project rules

Project rules: i2c.yaml rules.commit, rules.release, AGENTS.md ## Text rules

## Check command

Check command: python3 -I -B maintainer/check_tree.py, passed at each code commit, at the docs commit and after it (10 checks, 0 failed)

## Docs

`fe5a332` docs(debt): describe the debt skill and the picked entries.

- `README.md`: the count of the method skills is seventeen, and a row for `idea-to-code:debt`.
- `docs/reference/setup.md` and both `plugin.json` files: the count of the method skills.
- `skills/CREDITS.md`: the counts, and a bullet for `idea-to-code:debt`.
- `docs/reference/verify.md`: the debt log holds open and picked entries, and the debt tool has the commands `pick`, `release`, `list --sorted`, `issue` and `picked`.
- `docs/reference/other-roads.md`: a new section, The debt log.

The whole suite passed before the docs pass (44 of 44) and after the docs commit (44 of 44).

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 11 | 41 | 164.2 |
| S2 | 6 | 16 | 172.9 |
| S3 | 5 | 26 | 178.7 |
| S4 | 7 | 26 | 164.6 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 170.8 |
| Whole suite and docs | 160.2 |
| Whole suite and docs | 144.8 |
