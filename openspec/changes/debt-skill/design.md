# Design

## Context

The debt tool `skills/slice-build/debt.py` writes the debt log of a project: `path`, `add`, `list` and `close`, the states `open`, `fixed` and `dropped`, a lock and whole-file writes. Verify's record tool imports it and adds an entry for each lead and each item outside the change. Nothing else calls `debt.py list`. No skill works on the log.

Facts from the survey of the live log of this repo, `evidence/01-debt-log-survey/survey.md`:

- The log holds 56 open entries from eight passes of one change, 36 of them from the smell check. 11 stand in one file and 8 in another.
- The tool refuses only the same place and the same text twice, so the log holds entries that name one problem with other lines or other words.
- Two entries name files that the archive of their change moved, and no entry stores the code at its place.
- The text of every entry repeats its why, about 400 characters, because the record tool passes the why as both.
- The found commit of each entry is a commit of the squash-merged working branch and is not on `main`. The host keeps a branch after its merge, and `gh pr list --head <branch> --state all` finds the merged pull request of a branch by its name.
- A send to the Inbox with a thread name joins the newest open thread of that name in the project, from any session; only a rename, or the naming of a thread that the person started, is refused as taken.

## Goals / Non-Goals

**Goals:**

- The owner tidies, sorts and picks up the debt of a project with one skill, and no entry leaves the log without the owner's yes.
- The log shows which entries a branch is working on.
- Every write of the log stays whole or nothing, under the one lock, and every call to the host passes no text of an entry to a shell.

**Non-Goals:**

- A stored priority or size of an entry; the sort is computed at each call.
- A command that reopens a closed entry, or that moves the place of an entry.
- The fixes of the debt of the debt tool itself: the skill's first pick-up takes them.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- **The reader of tidy can judge wrong.** Two problems that only look alike, or a problem that only seems gone. The owner ticks each close, and a box left empty keeps its entry.
- **A branch that was not fetched reads as gone.** `picked` reads the local and the remote-tracking branches. The skill fetches before it calls `picked`, and a `release` is a proposal that the owner ticks.
- **The sorted list cuts the text at 100 characters.** Two entries of one file can read alike in the list. The pick-up shows the whole text of each picked entry before the owner says yes to the road.
- **One reader over every entry.** A log of a few hundred entries may not fit in one context. The reader brief takes the entries by file group, and a log too long for one reader is read in groups by more than one.
- **A small fix skips verify.** The road is only for a fix in at most two files that changes no spec, no command, no file format and no reference doc, and the owner says yes to it.
- **No test proves the skill text.** The tidy proposals, the road by size, the thread and the issue on the owner's word are skill text, and the suite holds no word test. Verify's readers check each rule against its spec.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The debt tool | its command line, with the home folder set to a temporary folder, in a temporary repo, as the tests of the debt log run it now | the state `picked` with its branch and time, all or none in one call, the release back to open, each refusal with exit 2, the refusal of the same debt as a picked entry, the close of a picked entry, the list that leaves a picked entry out, the order, groups and cut of the sorted list, and a pick beside an add that keeps both | when the skill picks or releases, which the skill text says | the file system, real, in a temporary folder; git, real, in a temporary repo for the project path and its branches |
| The host calls of the debt tool | its command line, with a stand-in `gh` first on the path that records its arguments and the body file and prints a set answer | that no shell reads the text of an entry, that the body goes in a file and holds the text as written, that the issue holds no thread, that the link lands in the entry, each state of the pull requests of a branch and its proposal, and exit 1 when `gh` fails | a change in what the real host answers | `gh`: the stand-in script; git, real, in a temporary repo |
| The new skill folder | the tree check over the repo tree, which the check command runs before every commit | a skill folder that the list of the tree check does not name, and a named folder that is missing | what the skill says | none |
| The skill text | Not proven by a test | nothing | The tidy proposals and the owner's yes, the reader's judgement of duplicates and of gone or fixed problems, the road by size, the fix outside a change, the issue on the owner's word and the thread of each run are text that the session carries out, and the suite holds no word test; verify's readers check each rule against its spec | none |
| The thread hand-over | Not proven by a test | nothing | The hand-over is text in the debt skill and the inbox skill: the Idea run takes the run name from the words that the skill passes, and the Inbox joins the open thread of that name, as `evidence/01-debt-log-survey/survey.md` records; the suite holds no word test | none |

## Interface sheet

Settled at Program design.

### The debt tool

- Command: `python3 <folder of the slice-build skill>/debt.py <command> ...`, run inside a repo; `--root <folder>` names another repo. The commands `path`, `add` and `close` keep their form.
- `add`: refuses, with exit 2, the place and the text of an entry that is open or picked.
- `list [--type <type>] [--change <name>] [--archive]`: one line per open entry, `<id>  <type>  <where>  <text>`, sorted by id; a picked entry is left out. With `--archive`, the closed entries.
- `list --sorted`: the open entries in the pick order. The security entries come first, as the group `security`. Then one group per file: the file with the most entries first, a tie going to the file with the oldest entry, then to the path. Each group starts with the line `<group>  <count>`, and each entry follows on a line `  <id>  <type>  <where>  <text>`, oldest first, with the text cut at 100 characters. A picked entry is left out. It takes `--type` and `--change` as the plain `list` does, and sorts only the entries they keep; it refuses `--archive` with exit 2. It writes nothing.
- `pick <id> [<id> ...] --branch <name> [--thread-id <id>] [--thread-name <name>]`: sets each named open entry to the state `picked` with `picked: { at, branch, thread_id, thread_name }`, the thread of the run that picks it, each `null` when the call gives none (as `add` writes the thread of `found`), all or none, and prints `<id> picked <branch>` per entry.
- `release <id> [<id> ...]`: sets each named picked entry to the state `open` again and removes its `picked`, all or none, and prints `<id> open` per entry.
- `close <id> --as <fixed|dropped> --why <one sentence>`: takes an open or a picked entry; a picked entry keeps its `picked` in the archive.
- An entry, as the files hold it: the fields of today, with `state` one of `open`, `picked`, `fixed` or `dropped`, and two keys that stand only when set: `picked: { at, branch, thread_id, thread_name }` and `issue: <link>`. An entry without them has no pick and no issue.
- Exit codes: 0 done; 1 a write that failed, with one line on stderr that starts with `debt:`, and each file whole; 2 a refusal, with one line on stderr that starts with `debt:`, and nothing written. A refusal of `pick`: an id that is not in the log, an entry that is picked already, a branch that is empty or starts with `-`. A refusal of `release`: an id that is not a picked entry.
- Order: each write holds the lock of the debt folder and writes the whole file or nothing, as today.
- It hides: the lock, the whole-file write, the form of the YAML beyond the fields, the sort rule and the cut.

### The host calls of the debt tool

- `issue <id>`: opens the GitHub issue of an open or picked entry, writes `issue: <link>` into the entry, and prints the link. It runs `gh issue create --title <title> --body-file <file>` with a list of arguments and no shell, from the root of the repo, with the body in a temporary file outside the repo that it removes after the call. The title is `<id>: ` and the text cut at 70 characters. The body holds the type, the place with the short found commit, the text, the why when it differs from the text, the project, and the change, pass and check of the found. It holds no thread id and no thread name. The link is the last line that `gh` prints.
- `picked`: one line per picked entry, `<id>  <branch>  <state>  <proposal>  <link or ->`, and it writes nothing. For each branch it runs `gh pr list --head <branch> --state all --json number,state,url` with a list of arguments and no shell. The state is `merged` when a pull request of the branch merged, else `open`, else `closed`, else `none`. The proposal is `fixed` for `merged`, `keep` for `open`, `release` for `closed`, and for `none` it is `release` when the repo holds neither `refs/heads/<branch>` nor `refs/remotes/<remote>/<branch>` of any remote, else `keep`.
- Exit codes: 0 done; 1 `gh` is missing or exits other than 0, with one line on stderr that starts with `debt:`, and nothing written; 2 a refusal of `issue`: an id that is not in the log, or an entry that holds an issue already, with nothing written and no call to `gh`.
- Order: `issue` holds the lock of the debt folder from its check of the entry to the write of the link, so the entry that it links is the entry that it checked.
- It hides: the body file, the arguments of `gh`, the mapping of the states and the branch lookup.

### The skill text

- Invocation: `/idea-to-code:debt`, or the owner's words. The skill works on the log of the repo that it runs in.
- With Plannotator on, the first question is the name question of the Idea phase, in the chat. Its thread then takes every proposal, pick and report of the run.
- Tidy: the session fetches every remote with `git fetch --all --prune`, runs `debt.py picked`, and starts one reader of the size `large` with the brief `TIDY.md`; past 40 open entries it starts more than one, each with whole file groups, and merges their proposals. The reader reads each of its open entries with its place on the fetched remote ref of the default branch, whose commit the brief names, and returns each proposed close with its state and its why; the why of a `fixed` close names that commit. The session puts all the closes to the owner as one question with one box per close, then runs `debt.py close` or `debt.py release` for each ticked box.
- Sort: the session shows the groups of `debt.py list --sorted`.
- Pick up: the session proposes the road by the rule of size, and on the owner's yes checks the name with `ledger.py name --new`, runs `debt.py pick` with the branch of that name, and starts the road. A run starts `/idea-to-code:idea` with the picked entries and the words `call it <name>`.
- Issue: on the owner's word for an entry, the session runs `debt.py issue <id>` and reports the link.
- It hides: the brief of the reader and the order of the calls.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- What the debt skill does and when to invoke it: tidy, sort, pick up and issue, with the roads of a pick-up, in a new section of `docs/reference/other-roads.md`, The debt log.
- The row of `idea-to-code:debt` in the table of the method skills of `README.md`.
- The terms Picked entry and Tidy in `GLOSSARY.md`, which the plan commit writes from the owner's yes.

### Changed

- The count of the method skills grows from sixteen to seventeen: search `sixteen method skills` and `Sixteen method skills` in `README.md`, `docs/reference/setup.md`, `skills/CREDITS.md`, `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json`, and `The sixteen method skills` in `README.md`.
- The debt log holds open and picked entries, and the debt tool has the commands `pick`, `release`, `list --sorted`, `issue` and `picked`: search `holds open entries only`, `debt.py list` and `as \`fixed\` or \`dropped\`` in `docs/reference/verify.md`.
- The entry Debt log of `GLOSSARY.md` names the picked entries and the debt skill, which the plan commit writes from the owner's yes.

### Retired

none

### Removed

none

## Slices

### S1: Pick and release, with the skill folder
Delivers: Two entries are picked; An entry that is picked already; An id that is not in the log; A pick with no branch; A pick and an add at the same time; A picked entry is released; An open entry is released; The same debt as a picked entry; A picked entry is fixed; A picked entry is not listed; A pick names the thread that works on it; A pick with no thread; A session starts; The owner invokes the skill
Seam: The debt tool; The new skill folder; The skill text
May affect: maintainer/test_debt_log.py, maintainer/test_tree_check_files.py, maintainer/test_tree_check_rules.py
Depends on: none
Done when: In a temporary repo with a temporary home, `debt.py pick D1 D2 --branch <name>` sets both entries to `picked` with that branch, `debt.py release D1` sets it back to `open`, `debt.py list` leaves `D2` out, and the tree check passes with `skills/debt/` in its list.
Evidence: evidence/01-debt-log-survey/survey.md (the entries of the live log, and the refusal of the same debt that covers only an open entry today)

### S2: The sorted list
Delivers: Security comes first; The file with the most entries comes first; The oldest entry comes first in its group; A sorted list of one type; A sorted list of one change; A sorted list of the archive; A picked entry is not sorted; A long text is cut
Seam: The debt tool
May affect: maintainer/test_debt_log.py
Depends on: S1
Done when: `debt.py list --sorted` prints the group of the security entries first, then the file groups by their count, each entry oldest first with its text cut at 100 characters, and no picked entry.
Evidence: evidence/01-debt-log-survey/survey.md (the clusters by file, and the text of an entry that repeats its why)

### S3: An issue from an entry
Delivers: An issue from an entry; The issue holds no thread; An entry with an issue; An issue for an id that is not in the log; The host fails
Seam: The host calls of the debt tool
May affect: none
Depends on: S1
Done when: With a stand-in `gh` first on the path, `debt.py issue <id>` passes a body file that holds the text with its backticks and no thread, writes the printed link into the entry, and exits 1 with no link when the stand-in fails.
Evidence: none

### S4: The proposals of the picked entries
Delivers: A merged pull request; An open pull request; A pull request closed unmerged; No pull request and no branch; No pull request and a local branch; The host fails on a lookup
Seam: The host calls of the debt tool
May affect: none
Depends on: S1
Done when: With a stand-in `gh` first on the path, `debt.py picked` prints for each picked entry the state of its branch and the proposal that the interface sheet maps it to, and exits 1 when the stand-in fails.
Evidence: evidence/01-debt-log-survey/survey.md (the host finds the pull request of a squash-merged branch by its name)

### S5: Tidy, sort, pick up and issue in the skill
Delivers: A run with Plannotator on; A run with Plannotator off; A name that an open thread holds; Two entries name one problem; A file moved into the archive of a change; A problem that a later change fixed; A picked entry whose work merged; A picked entry whose work stopped; The owner leaves a box empty; The owner asks what to work on; A pick in one file; A pick that changes a spec; The owner declines the road; A small fix is done; A pick becomes a run; The owner asks for an issue; No issue without an ask; A pick names the thread that works on it; A second pick-up in one run; A title that the name check refuses; A refused title with Plannotator off
Seam: The skill text
May affect: none
Depends on: S1, S2, S3, S4
Done when: `skills/debt/SKILL.md` holds the thread, tidy, sort, pick up and issue as the skill-text block of the interface sheet says, `skills/debt/TIDY.md` holds the brief of the reader, and the check command passes.
Evidence: evidence/01-debt-log-survey/survey.md (the duplicates and the moved files that tidy must find)

### S6: The thread of the debt skill in the inbox skill
Delivers: The debt skill starts a thread; A pick-up joins the thread; Setup still asks in the chat
Seam: The thread hand-over
May affect: none
Depends on: S5
Done when: `skills/inbox/SKILL.md` says that the debt skill, which is no run, talks in a thread of its own that a pick-up's run joins, beside the rule that setup asks in the chat, and the check command passes.
Evidence: evidence/01-debt-log-survey/survey.md (a send with a thread name joins the open thread of that name)
