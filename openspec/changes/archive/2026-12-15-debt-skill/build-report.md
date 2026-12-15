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
  - When does tidy run? When the owner asks for it, or for the log to be tidied before a sort or a pick-up.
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
- **A changed form of a command.** With no `repo.commands.test_scope`, `runner.py run test_scope --tests <paths>` drops `--tests` and runs the whole suite (`skills/slice-build/runner.py` lines 436 to 437, at `3e83f74`). So the red check of each slice ran its new file alone with the repo's test command, `python3 maintainer/run_tests.py <module>`. Those runs did not go through the runner.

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

## Fix round

Base: origin/main. The local `main` of this machine belongs to another checkout and stood one commit behind (`013faa9`), so verify compared against `origin/main` at `3e83f74`, the merge base of the branch.

### Round 1, after pass 1

Pass 1, full, `3e83f74..393e7c3`: 21 findings of the change, 14 leads (debt entries D64 to D80, with the items outside the change), 2 items outside the change.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F1, CWE-78: the why of tidy went to a shell in double quotes | fix | fixed | `6aa1769`: every command of `skills/debt/SKILL.md` that passes a text of the log, a reader or the owner puts it in single quotes, `'\''` for an inner quote |
| F5: `list --sorted` takes `--type` and `--change` | owner, then test first | answered | The owner kept the filters; the delta spec gained the requirement The sorted list takes the filters of the list (`fa2e849`), whose guard tests pin it |
| F9: `list --sorted --archive` is refused | owner, then test first | answered | As F5: the same requirement asks for the refusal |
| F10: a release outside tidy | fix | fixed | `6aa1769` removed the step; `3621208` corrected `docs/reference/other-roads.md` |
| F11, F17, F24: a refused name gave the run its own thread | fix | fixed | `6aa1769`: one run of the skill makes at most one pick-up, under the name of its thread; a refused title picks nothing and ends the run |
| F13: two tree-check tests that the plan chose against | test first | fixed | `fa2e849` deleted them |
| F16, F18: `picked` counted only `origin` | test first | fixed | `fa2e849` (a red test of a branch on `upstream`, a guard of a longer name), `6aa1769` (every remote, by the exact branch name) |
| F19: the duplicate rule took pairs only | fix | fixed | `6aa1769`: the oldest entry of a group stays, each newer one is proposed as `dropped` and names it |
| F21: tidy fetched only the default branch | fix | fixed | `6aa1769`: `git fetch --all --prune`, and the reader reads the fetched remote ref of the default branch (the leads F20 and F27 at the same place) |
| F22: no whole text before the yes of a pick-up | fix | fixed | `6aa1769` |
| F23: one reader for any size of the log | fix | fixed | `6aa1769`: more than 40 open entries go to more than one reader, whole file groups each |
| F29: the sorted line names no commit | owner | kept | Debt entry D81, beside D44 |
| F30: the build report cited `runner.py` lines with no commit | fix | fixed | This report commit (`at 3e83f74`) |
| F31: a ledger reason cites a test line with no commit | owner | kept | Debt entry D82 |
| F32: "cleaned", a word the glossary avoids | fix | fixed | `6aa1769`; this report commit for its own sentence |
| F33: the reading map left out the debt log | docs | fixed | `3621208` (`docs/reference/README.md`, `workflow.html`) |
| F34: the tidy question is a third exception to the question form | docs | fixed | `6aa1769` (`skills/grilling/SKILL.md`), `3621208` (`docs/reference/README.md`) |
| F35: the docstring said "open debt entries" | fix | fixed | `6aa1769` |

**Questions to the owner**, answered in the thread of the run:
- What `list --sorted` does with the other options of `list`: "Keep the filters and the refusal, written into the spec".
- Whether each line of the sorted list names the commit of its place: "Keep it as debt, beside D44".
- How a reason in the ledger that names a test line with no commit is handled: "Keep it as debt".

No past commit and no test-lock finding came up, so no record line goes under Answers.

**Commits of the round:**
- `fa2e849` test(debt): cover the sorted filters and branches of any remote, with the trailer `Tests-For: verify`. It also carries the spec edit and the design edits that the owner's answer and the any-remote rule needed. The red check: the test of a branch on another remote was red, and nine guards passed, each failing under its break.
- `6aa1769` fix(debt): quote texts, keep one thread and count every remote. The test lock held against `fa2e849`, and the whole suite passed, 46 of 46.
- `3621208` docs(debt): bring the debt log docs in line with the fixed skill. The test command and the check command passed after it.

**Assumptions of the writers:**
- Test writer: the tests of F16 and F18 take the scenario No pull request and no branch. "Any remote" counts every ref `refs/remotes/<remote>/<branch>`, whether or not a remote of that name is set up. Two docstrings of test files were corrected beside the deletion.
- Code writer: past 40 open entries tidy starts more than one reader, each with whole file groups. The duplicate rule then reads only within one reader's entries. A remote name with a `/` is not supported: the first path part of the ref is the remote.
- Docs writer: the walkthrough is `workflow.html` at the root of the repo.

**Leads:** the 14 of pass 1, each a debt entry (D64 to D80). They start no fix.

Project rules: i2c.yaml rules.commit, rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at `6aa1769` and `3621208` (10 checks, 0 failed)

### Round 2, after pass 2

Pass 2, full, `3e83f74..788cb43`: 9 findings of the change, 9 leads (debt entries D83 to D91), 2 items answered by the debt that the owner kept in round 1 (F48 by D81, F49 by D82).

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F39, CWE-78: the tidy reader built `git show` from a log place with no quoting | fix | fixed | `3bc17bb`: `skills/debt/TIDY.md` gives the reader the single-quote rule, and its command is `git show '<default commit>:<path>'` |
| F43: tidy splits a long log over more readers, which no entry of the ledger records | fix | fixed | `b22c40f`: the ledger replaced the choice Who reads the entries at tidy? in the verify phase, by agent |
| F44: `picked` misread a remote whose name holds a `/` | test first | fixed | `b22c40f` (a red test of the remote `team/fork`, a guard of `origin/old/<branch>`), `3bc17bb` (a ref counts under a remote that `git remote` lists or under a single path part) |
| F45: one pick-up per run also with Plannotator off | fix | fixed | `3bc17bb`: the limit holds with Plannotator on only; with it off a refused title asks the owner for another |
| F47: a `fixed` close at tidy named no commit of the ref it read | fix | fixed | `3bc17bb`: the session takes the short commit of the default ref, the reader reads at it, and the why of a `fixed` close names it |
| F51: the interface sheet still said one reader and a fetch of the default branch | fix | fixed | `b22c40f`: `design.md` and task 5.2 |
| F54: the tidy bullet of `other-roads.md` misstated the proposals of `picked` | docs | fixed | `ba8b439` |
| F55: the grilling row of `skills/CREDITS.md` left out the third exception | docs | fixed | `ba8b439` |
| F56: `skills/CREDITS.md` said no skill writes issues | docs | fixed | `ba8b439` |

Two of the findings came from the briefs of round 1. The code brief scoped the quoting rule of F1 to `skills/debt/SKILL.md`, so `TIDY.md` kept its unquoted command (F39). The fix of F11, F17 and F24 set one pick-up per run without a case for Plannotator off (F45).

**The owner's request in the round.** The owner asked in the thread that a picked entry name the thread of the run that works on it: "So one thread name and id for the registration of the debt then another for when it is picked up." The ledger replaced the choice Where do the picked state and the issue link stand in an entry? with that answer, by the owner, in the verify phase. The delta spec gained the requirement A pick names the thread that works on it, the design gained the keys `picked: { at, branch, thread_id, thread_name }`, and `tasks.md` gained the tasks 1.5 and 5.7.

**Commits of the round:**
- `b22c40f` test(debt): cover a remote whose name holds a slash, with the trailer `Tests-For: verify`. It also carries the ledger entry of F43 and the design and task edits of F51.
- `3bc17bb` fix(debt): quote reader paths, name the read commit, match any remote. The test lock held against `b22c40f`, and the whole suite passed, 46 of 46.
- `f95192f` test(debt): cover the thread that a pick names, with the trailer `Tests-For: verify`. It also carries the ledger entry, the spec, the design and the tasks of the owner's request. 12 of its 13 tests were red; the one guard failed under its break.
- `e7f74af` feat(debt): record the thread of the run that picks an entry. The test lock held against `f95192f`, and the whole suite passed, 47 of 47. It ticks the tasks 1.5 and 5.7.
- `ba8b439` docs(debt): match the tidy, pick and issue notes to the skill. The test command and the check command passed after it.

**Assumptions of the writers:**
- Test writers: a remote that no named remote starts is read with its first path part as the remote. The found of the scenario of a pick holds the thread id `msg_01`. An empty thread of a pick is the YAML value `null`, as in the found.
- Code writers: a ref counts when any reading of it gives the branch (`keep` is the safe side). An empty `--thread-id` or `--thread-name` of `pick` passes through as `add` passes it.
- Docs writer: the note on issues in `skills/CREDITS.md` names the two skills that write issues, `idea-to-code:tracking` and `idea-to-code:debt`; the grilling row gains the third exception in place of a new row.

**Leads:** the 9 of pass 2, each a debt entry (D83 to D91). They start no fix. One of them is worth the owner's eye: the tidy reader reads each place on the default branch, so an entry that verify found on a branch not yet merged reads as a gone file (D89).

Check command: python3 -I -B maintainer/check_tree.py, passed at `3bc17bb`, `e7f74af` and `ba8b439` (10 checks, 0 failed)

### Round 3, after pass 3

Pass 3, full, `3e83f74..1aedcde`: 5 findings of the change, 13 leads (debt entries D92 to D101), 3 items answered (F64 by D81, F65 by D82, F76 by the owner's answer on the thread of a pick). The mechanical reader also marked `slice_check` and `doc_examples` as run, each with the note that `i2c.yaml` names no such command; the record stands as written.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F62: the Delivers line of S1 left out the two scenarios of the thread of a pick | fix | fixed | `d714187`: `design.md`; the same gap of S2 (the three sorted-filter scenarios of round 1) too |
| F63: the Delivers line of S5 left out A pick names the thread that works on it | fix | fixed | `d714187`: `design.md` |
| F66: one pick-up per run with Plannotator on, also on the road of a fix outside a change | owner | answered | The owner chose one pick-up per run; the debt-skill delta spec gained the requirement With Plannotator on, a run of the debt skill makes at most one pick-up, with three scenarios (`d714187`) |
| F71: a debt run that leaves no branch or folder lets a later run join its open thread | fix | fixed | `d714187`: with Plannotator on, the name question counts a name that an open thread of the project holds as taken; the scenario A name that an open thread holds |
| F75: the same gap, against the owner's answer that each run asks for a new thread | fix | fixed | As F71 |

**Questions to the owner**, answered in the thread of the run:
- With Plannotator on, how many pick-ups one run of the debt skill may make: "One pick-up per run".
- Which leads in the skill text round 3 fixes too: the why of a fixed close (D95, D97, D99), the thread in the pick command (D96), the tidy exception in the inbox skill (D98) and the glossary term Picked entry (D101). The issue test of the pick thread (D100) stays debt. The docs writer's edit of the term also corrects its sentence that tidy's proposal alone moves an entry (D90), the same sentence.

**Commits of the round:**
- No tests commit: the round changed skill text, the plan and docs only.
- `d714187` fix(debt): count open threads as taken names, keep one pick-up. It carries the spec, design and task edits of the owner's answer and ticks task 5.8. The test lock held against `1aedcde`, and the whole suite passed, 47 of 47.
- `1969134` docs(debt): name the pick thread and the taken thread names. The test command and the check command passed after it.

**Assumptions of the writers:**
- Code writer: the open-thread check sits in the bullet of the name question, before the names are proposed. The inbox exception names the three block lines that the tidy question does not take: `Pros:`, `Cons:` and `Recommended:`.
- Docs writer: the one pick-up per run already stood in `docs/reference/other-roads.md` and needed no new sentence; `docs/reference/verify.md`, `docs/reference/README.md` and `skills/CREDITS.md` were already true.

**Debt closed by the round:** D90, D95, D96, D97, D98, D99 and D101, each as `fixed` with the commit that fixed it.

**Leads:** the other leads of pass 3 (D92, D93, D94, D100) are debt entries. They start no fix.

Check command: python3 -I -B maintainer/check_tree.py, passed at `d714187` and `1969134` (10 checks, 0 failed)

### The round after pass 4

Pass 4, full, `3e83f74..6a25526`: 5 findings of the change, which name 4 gaps (F84 and F86 are one), 5 leads (debt entries D102 to D106), 3 items answered (F82 by D81, F83 by D82, F89 by the owner's answer on the thread of a pick). After the third round each open finding went to the owner as one question, and the owner answered each.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F77, CWE-78: tidy ran the reader's ids unquoted | owner (Fix it), then fix | fixed | `e995513`: one rule in The thread of `skills/debt/SKILL.md`: a value from a reader's reply or a tool's output is checked against its form (an id `D<n>`, a state `fixed`, `dropped` or `release`) before a command, and a failing line is dropped and reported; Tidy steps 4 and 5 apply it |
| F84: the open-thread list held only the 20 newest threads | owner (Fix it), then fix | fixed | `e995513`: the name question reads the list with `limit` 100; when the first line shows fewer threads than the count, the session tells the owner and takes a name only on the owner's word |
| F86: the same gap, against the owner's answer on a new thread | owner (Fix it), then fix | fixed | As F84 |
| F87: tidy's readers do not see picked entries for duplicates | owner (Keep it) | kept | Debt entry D107 |
| F88: `picked` reads a slashed branch under a slashed remote wrongly | owner (Keep it) | kept | Debt entry D108 |

**Questions to the owner**, answered in the thread of the run: whether to fix the unquoted ids ("Fix it"), whether the open-thread check reads every open thread ("Fix it"), whether tidy compares open entries with picked ones ("Keep it"), and whether `picked` handles a slashed branch under a slashed remote ("Keep it").

**A fact checked by the session.** The code writer paged the thread list with `before`, which `plannotator inbox --help` documents only inside a thread. A call of `read_thread` with no id and `before` was refused ("expand, before and after read one thread"), so the session replaced the paging sentence with the count of the list's first line before the commit.

**Commits of the round:**
- No tests commit: the round changed skill text only.
- `e995513` fix(debt): check reply values by form, list up to 100 threads. The whole suite passed, 47 of 47.

**Assumptions of the writer:** the step 4 of the pick-up takes only the owner's text and the output of the name check, so the form check covers the tidy replies and the output of `picked`.

**Leads:** the 5 of pass 4 (D102 to D106). They start no fix.

Check command: python3 -I -B maintainer/check_tree.py, passed at `e995513` (10 checks, 0 failed)

### The round after pass 5

Pass 5, full, `3e83f74..113f18c`: 1 finding of the change, 5 leads (debt entries D109 to D113), 7 items answered (F92 and F100 by D107, F93 and F101 by D108, F94 by the owner's answer on the thread of a pick, F96 by D81, F97 by D82). The owner answered each question of the pass.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F102: the docstring of `read_both` called the entries of `debt.yaml` open only | owner (Fix it), then fix | fixed | `8cd2ab4`: `skills/slice-build/debt.py` |

**Questions to the owner**, answered in the thread of the run: whether to fix the stale docstring ("Fix it"), and whether the same round narrows the form check of tidy that four readers flagged as leads, D109, D110, D111 and D113 ("Fix it in the same round"). The form check of round 4 named the form of only an id and a close state but covered every value of a reply, so a word-for-word reading failed the `<state>` cell and the `keep` lines of `debt.py picked`, the reader's `no close` and the thread id. `8cd2ab4` narrows it to the id and the state or proposal of a line that proposes a close or a release, and Tidy step 4 names the cell it checks.

**Commits of the round:**
- No tests commit: the round changed a docstring and skill text only.
- `8cd2ab4` fix(debt): check only the lines that propose a close. The whole suite passed, 47 of 47.

**Debt closed by the round:** D109, D110, D111 and D113, each as `fixed` with `8cd2ab4`.

**Leads:** D112 of pass 5 stays a debt entry. It starts no fix.

Check command: python3 -I -B maintainer/check_tree.py, passed at `8cd2ab4` (10 checks, 0 failed)
