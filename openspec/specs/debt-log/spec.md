# debt-log Specification

## Purpose

Defines the log of the debt of a project: one file outside every repo that holds each open entry, its archive of closed entries, the four types, and the entries that verify writes.

## Requirements

### Requirement: The debt log is one file per project
The debt tool SHALL keep the log of a project in `<home>/.i2c/debt/<project>/debt.yaml`, where `<project>` is the project of the run folder. Every worktree of a repo SHALL write the same log. The log SHALL hold only open entries.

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
Each entry SHALL hold an id, a type, a state, one line of text, the place as a file and a line, one sentence on why, and where it was found: the time, the commit, and, for an entry of verify, the change, the pass, the check and the record. The type SHALL be `security`, `code`, `test` or `docs`. The tool SHALL refuse an entry with no commit, no text, no why, a place with no line, an unknown type, or the same place and text as an open entry.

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

### Requirement: An entry names its project and the thread of its run
The found of each entry SHALL hold the project and the thread of the run in the Inbox. The project SHALL be the folder name of the main checkout of the repo. The thread SHALL be its id and its name, each empty when the caller gives none.

#### Scenario: An entry names its project and its thread
- **WHEN** the debt tool adds an entry in a linked worktree with a thread id and a thread name
- **THEN** the found of the entry holds the folder name of the main checkout as the project, the thread id and the thread name

#### Scenario: An entry with no thread
- **WHEN** the debt tool adds an entry with no thread id and no thread name
- **THEN** the found of the entry holds the project, and an empty thread id and thread name

### Requirement: Closing an entry moves it to the archive
Closing an entry SHALL move it from `debt.yaml` to `debt.archive.yaml` beside it, in the same call, with the state `fixed` or `dropped`, the time and one sentence on why. An id SHALL never be used twice in a project.

#### Scenario: An entry is fixed
- **WHEN** an open entry is closed as `fixed`
- **THEN** `debt.yaml` no longer holds it, and `debt.archive.yaml` holds it with the state `fixed`, the time and the why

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
The debt tool SHALL list the open entries, one per line, and SHALL take a type and a change to narrow the list. With the archive named, it SHALL list the closed entries.

#### Scenario: The open entries of one type
- **WHEN** the log holds two entries of the type `code` and one of the type `docs`, and the tool lists the type `code`
- **THEN** it prints two lines, one per entry, each with its id, type, place and text

#### Scenario: The entries of one change
- **WHEN** the log holds entries found by two changes, and the tool lists one change
- **THEN** it prints only the entries whose found names that change

#### Scenario: The closed entries
- **WHEN** the archive holds one fixed and one dropped entry, and the tool lists the archive
- **THEN** it prints both, each with its state

### Requirement: Verify writes every lead and every item outside the change into the debt log
Each lead of the change and each item that a reader finds outside the change SHALL go into the debt log when verify finds it. Neither SHALL start a fix round, and neither SHALL keep verify from passing.

#### Scenario: A pass with only leads
- **WHEN** a pass records two leads and one item outside the change, and no finding
- **THEN** the debt log holds three more open entries, and verify passes
