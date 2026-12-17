# debt-log Specification

## Purpose

Defines the log of the debt of a project: one file outside every repo that holds each open entry, its archive of closed entries, the four types, and the entries that verify writes.

## Requirements

### Requirement: The debt log is one file per project
The debt tool SHALL keep the log of a project in `<home>/.i2c/debt/<project>/debt.yaml`, where `<project>` is the project of the run folder. Every worktree of a repo SHALL write the same log. The log SHALL hold only open and picked entries.

#### Scenario: The first entry of a project
- **WHEN** the debt tool adds an entry in a repo whose project has no log
- **THEN** it creates `debt.yaml` in the debt folder of that project, with that one entry

#### Scenario: Two worktrees of one repo
- **WHEN** the debt tool adds one entry in the main checkout and one in a linked worktree of the same repo
- **THEN** both entries stand in the same log

#### Scenario: The path of the log
- **WHEN** the debt tool prints the path of the log
- **THEN** it prints the path of `debt.yaml` in the debt folder of the project

### Requirement: The debt log stays out of the repo
The debt tool SHALL write no file inside a repo. No skill of the flow SHALL copy the log into a repo or into an issue unless the owner asks for it. The thread of an entry SHALL stand only in the debt log: the record tool SHALL write it into no file of the repo.

#### Scenario: No file in the repo
- **WHEN** the debt tool adds an entry in a repo
- **THEN** `git status` of that repo shows no new or changed file

#### Scenario: The thread stays out of the repo
- **WHEN** the record tool writes a debt entry with a thread id and a thread name, for a lead or for a finding that the owner keeps
- **THEN** the debt entry holds the thread id and the thread name, and `findings.yaml` holds neither

### Requirement: An entry says what, where, why and at which commit it was found
Each entry SHALL hold an id, a type, a state, one line of text, the place as a file and a line, one sentence on why, and where it was found: the time, the commit, and, for an entry of verify, the change, the pass, the check and the record. The type SHALL be `security`, `code`, `test` or `docs`. The tool SHALL refuse an entry with no commit, no text, no why, a place with no line, an unknown type, or the same place and text as an entry that is open or picked.

#### Scenario: An entry from verify
- **WHEN** the record tool adds an entry for a lead of the smell check
- **THEN** the log holds the entry with the state `open` and its found with the time, the commit, the change, the pass, the check and the record

#### Scenario: An entry with no commit
- **WHEN** an entry is added with no commit
- **THEN** the debt tool refuses it, writes nothing and exits 2

#### Scenario: An entry with no why
- **WHEN** an entry is added with an empty why, or with a place that names no line
- **THEN** the debt tool refuses it, writes nothing and exits 2

#### Scenario: An unknown type
- **WHEN** an entry is added with the type `design`
- **THEN** the debt tool refuses it, names the four types, writes nothing and exits 2

#### Scenario: The same debt twice
- **WHEN** an entry is added with the place and the text of an open entry
- **THEN** the debt tool refuses it, names the open entry, writes nothing and exits 2

#### Scenario: The same debt as a picked entry
- **WHEN** an entry is added with the place and the text of a picked entry
- **THEN** the debt tool refuses it, names the picked entry, writes nothing and exits 2

### Requirement: An entry names its project and the thread of its run
The found of each entry SHALL hold the project and the thread of the run in the Inbox. The project SHALL be the folder name of the main checkout of the repo. The thread SHALL be its id and its name, each empty when the caller gives none.

#### Scenario: An entry names its project and its thread
- **WHEN** the debt tool adds an entry in a linked worktree with a thread id and a thread name
- **THEN** the found of the entry holds the folder name of the main checkout as the project, the thread id and the thread name

#### Scenario: An entry with no thread
- **WHEN** the debt tool adds an entry with no thread id and no thread name
- **THEN** the found of the entry holds the project, and an empty thread id and thread name

### Requirement: Closing an entry moves it to the archive
Closing an entry that is open or picked SHALL move it from `debt.yaml` to `debt.archive.yaml` beside it, in the same call, with the state `fixed` or `dropped`, the time and one sentence on why. An id SHALL never be used twice in a project.

#### Scenario: An entry is fixed
- **WHEN** an open entry is closed as `fixed`
- **THEN** `debt.yaml` no longer holds it, and `debt.archive.yaml` holds it with the state `fixed`, the time and the why

#### Scenario: A picked entry is fixed
- **WHEN** a picked entry is closed as `fixed`
- **THEN** `debt.yaml` no longer holds it, and `debt.archive.yaml` holds it with the state `fixed`, its branch, the time and the why

#### Scenario: An id that is not open
- **WHEN** an entry is closed whose id is not in `debt.yaml`
- **THEN** the debt tool refuses it, writes nothing and exits 2

#### Scenario: The next id after a close
- **WHEN** the highest id of the project is closed, and a new entry is added
- **THEN** the new entry takes the next id, and no id stands twice in the log and its archive

### Requirement: The debt tool writes the whole log or nothing
Each write of the debt tool SHALL leave each file whole: the old file or the new one, never a part. It SHALL hold a lock while it writes, so that two writes at once both keep their entries.

#### Scenario: A write that fails
- **WHEN** the write of the new `debt.yaml` fails before it ends
- **THEN** `debt.yaml` holds every entry it held before, and no part of the new entry

#### Scenario: Two writes at once
- **WHEN** two readers add an entry at the same time
- **THEN** the log holds both entries, with two ids

#### Scenario: A close stopped between the two files
- **WHEN** a close wrote the archive and stopped before it wrote the log
- **THEN** the next call of the debt tool counts the entry as closed, and removes it from the log

### Requirement: The debt tool lists the open entries
The debt tool SHALL list the open entries, one per line, and SHALL take a type and a change to narrow the list. It SHALL leave a picked entry out of the list. With the archive named, it SHALL list the closed entries.

#### Scenario: The open entries of one type
- **WHEN** the log holds two entries of the type `code` and one of the type `docs`, and the tool lists the type `code`
- **THEN** it prints two lines, one per entry, each with its id, type, place and text

#### Scenario: The entries of one change
- **WHEN** the log holds entries found by two changes, and the tool lists one change
- **THEN** it prints only the entries whose found names that change

#### Scenario: The closed entries
- **WHEN** the archive holds one fixed and one dropped entry, and the tool lists the archive
- **THEN** it prints both, each with its state

#### Scenario: A picked entry is not listed
- **WHEN** the log holds two open entries and one picked entry, and the tool lists the open entries
- **THEN** it prints two lines, and none for the picked entry

### Requirement: Verify writes every lead and every item outside the change into the debt log
Each lead of the change and each item that a reader finds outside the change SHALL go into the debt log when verify finds it. Neither SHALL start a fix round, and neither SHALL keep verify from passing.

#### Scenario: A pass with only leads
- **WHEN** a pass records two leads and one item outside the change, and no finding
- **THEN** the debt log holds three more open entries, and verify passes

### Requirement: Picking an entry marks it picked
The debt tool SHALL pick one or more open entries in one call, with the branch of the work: each entry SHALL take the state `picked` and hold the branch and the time of the pick. It SHALL pick all the named entries or none. It SHALL refuse an id that is not in the log, an entry that is picked already, and a branch that is empty or starts with `-`. A refusal SHALL write nothing and exit 2.

#### Scenario: Two entries are picked
- **WHEN** two open entries are picked in one call with the branch `debt-findings-tidy`
- **THEN** both entries hold the state `picked`, the branch `debt-findings-tidy` and the time of the pick, and every other entry of the log is as it was

#### Scenario: An entry that is picked already
- **WHEN** a call picks an open entry and an entry that is picked already
- **THEN** the debt tool refuses the call, names the picked entry, writes nothing and exits 2

#### Scenario: An id that is not in the log
- **WHEN** a call picks an id that `debt.yaml` does not hold
- **THEN** the debt tool refuses the call, writes nothing and exits 2

#### Scenario: A pick with no branch
- **WHEN** a call picks an open entry with an empty branch, or with a branch that starts with `-`
- **THEN** the debt tool refuses the call, writes nothing and exits 2

#### Scenario: A pick and an add at the same time
- **WHEN** one reader picks an entry while another adds an entry
- **THEN** the log holds the picked entry and the new entry, each whole

### Requirement: A pick names the thread that works on it
The pick of an entry SHALL hold the id and the name of the thread of the run that picks it, as the call gives them, beside the thread of its found, each empty when the call gives none.

#### Scenario: A pick names the thread that works on it
- **WHEN** an open entry, found in the thread `Verify change`, is picked with the branch `debt-findings-tidy`, the thread id `msg_02` and the thread name `Findings tidy`
- **THEN** its pick holds the thread id `msg_02` and the thread name `Findings tidy`, and its found still holds the thread `Verify change`

#### Scenario: A pick with no thread
- **WHEN** an open entry is picked with a branch and no thread
- **THEN** its pick holds an empty thread id and an empty thread name

### Requirement: Releasing an entry puts it back to open
The debt tool SHALL release one or more picked entries in one call: each SHALL take the state `open` again and hold no branch. It SHALL refuse an id that is not a picked entry, write nothing and exit 2.

#### Scenario: A picked entry is released
- **WHEN** a picked entry is released
- **THEN** it holds the state `open` and no branch, and the list of the open entries prints it again

#### Scenario: An open entry is released
- **WHEN** a call releases an entry whose state is `open`
- **THEN** the debt tool refuses the call, writes nothing and exits 2

### Requirement: The sorted list puts security first and groups the entries by file
The debt tool SHALL print the open entries in the pick order. The security entries SHALL come first, as one group. Then each file SHALL have its group, the file with the most entries first, a tie going to the file with the oldest entry and then to the path. Inside a group, the oldest entry SHALL come first. The sorted list SHALL write nothing.

#### Scenario: Security comes first
- **WHEN** the log holds three `code` entries in one file and one `security` entry in another
- **THEN** the sorted list prints the group of the security entry first, then the group of the file

#### Scenario: The file with the most entries comes first
- **WHEN** the log holds one entry in `a.py` and two entries in `b.py`, none of the type `security`
- **THEN** the sorted list prints the group of `b.py` with the count 2 before the group of `a.py` with the count 1

#### Scenario: The oldest entry comes first in its group
- **WHEN** a file holds two entries, the newer of which has the lower line
- **THEN** the sorted list prints the older entry first in the group of that file

### Requirement: The sorted list takes the filters of the list
The sorted list SHALL take the filters `--type` and `--change` of the list, and SHALL sort only the open entries that they keep, in the groups and the order above. The sorted list SHALL refuse `--archive`: it writes nothing and exits 2.

#### Scenario: A sorted list of one type
- **WHEN** the log holds a `code` entry and a `test` entry in `a.py`, and a `code` entry in `b.py`, and the sorted list runs with `--type code`
- **THEN** it prints the group of `a.py` with the count 1 and the group of `b.py` with the count 1, and no line for the `test` entry

#### Scenario: A sorted list of one change
- **WHEN** the change `alpha` found two entries and the change `beta` one, and the sorted list runs with `--change alpha`
- **THEN** it prints the two entries of `alpha` in the pick order, and no line for the entry of `beta`

#### Scenario: A sorted list of the archive
- **WHEN** the sorted list runs with `--archive`
- **THEN** the debt tool refuses the call with one line on stderr that starts with `debt:`, writes nothing and exits 2

### Requirement: The sorted list shows one short line per entry
Each group of the sorted list SHALL start with a line that names it and gives its count. Each entry SHALL take one line with its id, its type, its place and its text cut at 100 characters. A picked entry SHALL be left out.

#### Scenario: A picked entry is not sorted
- **WHEN** the log holds two open entries and one picked entry
- **THEN** the sorted list prints the two open entries and not the picked one

#### Scenario: A long text is cut
- **WHEN** the text of an entry holds 400 characters
- **THEN** its line in the sorted list holds the first 100 characters of the text, and the log still holds the whole text

### Requirement: An issue from an entry passes its text to no shell
The debt tool SHALL open the GitHub issue of an open or picked entry with `gh`, called with a list of arguments and no shell, from the root of the repo, with the body in a file outside the repo. It SHALL write the link of the issue into the entry and print it. It SHALL refuse an entry that holds an issue already, and an id that is not in the log, write nothing and exit 2. When `gh` is missing or fails, it SHALL write nothing and exit 1.

#### Scenario: An issue from an entry
- **WHEN** the debt tool opens the issue of an entry whose text holds a code span in backticks, with a stand-in `gh` on the path
- **THEN** the stand-in receives `issue create` with `--title` and `--body-file`, the body file holds the text with its backticks as written, and the entry holds the link that the stand-in printed

#### Scenario: An entry with an issue
- **WHEN** the debt tool opens the issue of an entry that holds a link of an issue
- **THEN** it refuses the call, names the link, writes nothing and exits 2

#### Scenario: An issue for an id that is not in the log
- **WHEN** the debt tool opens the issue of an id that `debt.yaml` does not hold
- **THEN** it refuses the call, writes nothing, calls no `gh` and exits 2

#### Scenario: The host fails
- **WHEN** the stand-in `gh` exits 1 on `issue create`
- **THEN** the debt tool exits 1 with one line on stderr that starts with `debt:`, and the entry holds no link

### Requirement: An issue holds the entry but not its thread
The title of an issue from an entry SHALL hold the id and the text cut at 70 characters. The body SHALL hold the type, the place with the found commit, the text, the why when it differs from the text, the project, and the change, pass and check that found the entry. Neither SHALL hold the thread id or the thread name.

#### Scenario: The issue holds no thread
- **WHEN** the debt tool opens the issue of an entry whose found holds a thread id and a thread name
- **THEN** neither the title nor the body file holds the thread id or the thread name, and the entry still holds both

### Requirement: The debt tool proposes from the state of each picked branch
The debt tool SHALL print one line for each picked entry, with its id, its branch, the state of the pull request of the branch and a proposal, and SHALL write nothing. It SHALL ask `gh` for the pull requests whose head is the branch, with a list of arguments and no shell. The state SHALL be `merged` when one of them merged, else `open` when one is open, else `closed` when one is closed, else `none`. When `gh` is missing or fails, it SHALL exit 1.

#### Scenario: A merged pull request
- **WHEN** the stand-in `gh` reports a merged pull request for the branch of a picked entry
- **THEN** the line of that entry holds the state `merged` and the proposal `fixed`

#### Scenario: The host fails on a lookup
- **WHEN** the stand-in `gh` exits 1 on `pr list`
- **THEN** the debt tool exits 1 with one line on stderr that starts with `debt:`, and writes nothing

### Requirement: Each state of a picked branch maps to one proposal
The proposal SHALL be `fixed` for the state `merged`, `keep` for `open` and `release` for `closed`. For `none` it SHALL be `release` when the repo holds no local branch and no remote-tracking branch of that name, and `keep` otherwise.

#### Scenario: An open pull request
- **WHEN** the stand-in `gh` reports an open pull request for the branch of a picked entry
- **THEN** the line of that entry holds the state `open` and the proposal `keep`

#### Scenario: A pull request closed unmerged
- **WHEN** the stand-in `gh` reports only a closed pull request that did not merge for the branch of a picked entry
- **THEN** the line of that entry holds the state `closed` and the proposal `release`

#### Scenario: No pull request and no branch
- **WHEN** the stand-in `gh` reports no pull request for the branch of a picked entry, and the repo holds no branch of that name
- **THEN** the line of that entry holds the state `none` and the proposal `release`

#### Scenario: No pull request and a local branch
- **WHEN** the stand-in `gh` reports no pull request for the branch of a picked entry, and the repo holds a local branch of that name
- **THEN** the line of that entry holds the state `none` and the proposal `keep`
