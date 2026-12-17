# debt-skill Specification

## Purpose

Defines the debt skill: the skill that the owner invokes outside the main flow to tidy the debt log of a project, sort its open entries, pick up debt to work on, and open an issue from an entry.

## Requirements

### Requirement: The debt skill runs only when the owner invokes it
The debt skill SHALL run only when the owner invokes it, as `/idea-to-code:debt` or by asking for it in words. No hook and no first act of a session SHALL run it. It SHALL work on the debt log of the repo that it runs in, as the debt tool finds it.

#### Scenario: A session starts
- **WHEN** a session starts in a repo whose debt log holds open entries
- **THEN** no part of the debt skill runs, and the session names no entry of the log

#### Scenario: The owner invokes the skill
- **WHEN** the owner types `/idea-to-code:debt` in a linked worktree of a repo
- **THEN** the skill works on the log that the debt tool prints as the path for that repo

### Requirement: Each run of the debt skill has its own thread
With Plannotator on, each run of the debt skill SHALL start with the name question of the Idea phase, in the chat: three names, each of which passes the name check with `--new`. It SHALL then start a thread with the picked name, and SHALL send each proposal, each pick and each report of that run there. With Plannotator off, it SHALL ask and report in the chat.

#### Scenario: A run with Plannotator on
- **WHEN** the owner invokes the debt skill with Plannotator on
- **THEN** the first question, in the chat, offers three names, and the proposals of tidy go to the thread of the picked name

#### Scenario: A run with Plannotator off
- **WHEN** the owner invokes the debt skill with Plannotator off
- **THEN** the skill asks no name question, and puts its proposals to the owner in the chat

#### Scenario: A name that an open thread holds
- **WHEN** an earlier run of the debt skill that left no branch and no run folder still has an open thread named `Findings tidy`, and the owner invokes the skill with Plannotator on
- **THEN** the name question offers no name that an open thread of the project holds, so the new run starts a thread of its own

### Requirement: With Plannotator on, a run of the debt skill makes at most one pick-up
With Plannotator on, one run of the debt skill SHALL make at most one pick-up, under the title of its thread, and a second pick-up SHALL be a new run of the skill. When the name check refuses that title, the skill SHALL pick nothing and SHALL end the run with every entry open. With Plannotator off, a refused title SHALL lead to a question for another title.

#### Scenario: A second pick-up in one run
- **WHEN** a run with Plannotator on has made a pick-up and the owner chooses more entries to pick up
- **THEN** the skill picks nothing more in that run, and tells the owner that a second pick-up is a new run of the skill

#### Scenario: A title that the name check refuses
- **WHEN** with Plannotator on the name check refuses the title of the thread at the pick-up
- **THEN** the skill picks nothing, tells the owner that the name is taken, and ends the run with every entry open

#### Scenario: A refused title with Plannotator off
- **WHEN** with Plannotator off the name check refuses the title of a pick-up
- **THEN** the skill asks the owner for another title and checks it, and the run may make another pick-up after this one, each with a title of its own

### Requirement: Tidy closes only the entries that the owner confirms
Tidy SHALL propose each close with its reason, in one question with one box per close, and SHALL close only the entries whose box the owner ticked, each with the debt tool. For a picked entry it SHALL take the proposal of the debt tool: `fixed` closes the entry as `fixed`, and `release` puts it back to open.

#### Scenario: A picked entry whose work merged
- **WHEN** the debt tool proposes `fixed` for a picked entry
- **THEN** tidy proposes to close the entry as `fixed`

#### Scenario: A picked entry whose work stopped
- **WHEN** the debt tool proposes `release` for a picked entry
- **THEN** tidy proposes to put the entry back to open

#### Scenario: The owner leaves a box empty
- **WHEN** tidy proposes three closes and the owner ticks two
- **THEN** the skill closes the two ticked entries, and the third stays in the log as it was

### Requirement: The tidy reader proposes the closes of the open entries
A reader SHALL read each open entry with its file on the default branch. It SHALL propose to close as `dropped` an entry that repeats the problem of an older entry, with a why that names the older one, and an entry whose file is gone or moved into the archive of a change. It SHALL propose to close as `fixed` an entry whose problem no longer stands at its place, and nothing for an entry whose file moved elsewhere in the repo.

#### Scenario: Two entries name one problem
- **WHEN** the log holds an older and a newer entry that both say the user-story check of one file is commented out, at lines 9 to 11 and at line 9
- **THEN** tidy proposes to close the newer entry as `dropped`, with a why that names the older one, and proposes nothing for the older one

#### Scenario: A file moved into the archive of a change
- **WHEN** an entry names a file of a change folder that the archive of the change moved
- **THEN** tidy proposes to close the entry as `dropped`

#### Scenario: A problem that a later change fixed
- **WHEN** the place of an entry no longer holds the problem that its text names
- **THEN** tidy proposes to close the entry as `fixed`

### Requirement: The debt skill shows the open entries in the pick order
The skill SHALL show the open entries to pick from in the order of the sorted list of the debt tool, with each group of a file as one group to pick. It SHALL store no order and no priority in the log.

#### Scenario: The owner asks what to work on
- **WHEN** the owner asks the skill for the debt to work on
- **THEN** the skill shows the groups of the sorted list in their order, and the log is as it was

### Requirement: A pick-up proposes its road by the size of the work
The skill SHALL propose one road for a pick and wait for the owner's yes. A pick is small when its entries stand in at most two files and its fix changes no spec, no command or file format and no reference doc: its road is a fix outside a change. Any other pick is the idea of a new run. On the owner's yes, the skill SHALL check the name of the work with the name check, pick the entries with the debt tool and the branch of that name, and start the road. With no yes, it SHALL pick nothing.

#### Scenario: A pick in one file
- **WHEN** the owner picks three entries of one test file whose fix changes no spec, no command, no file format and no reference doc
- **THEN** the skill proposes a fix outside a change, and picks nothing before the owner's yes

#### Scenario: A pick that changes a spec
- **WHEN** the owner picks an entry whose fix changes a requirement of a spec
- **THEN** the skill proposes a new run

#### Scenario: The owner declines the road
- **WHEN** the owner answers no to the road that the skill proposes
- **THEN** every entry of the pick stays open

### Requirement: A fix outside a change ends in a draft pull request
On the owner's yes to the road of a fix outside a change, which covers the push and the draft pull request, the skill SHALL make the fix on the picked branch from the fresh default branch: test first for code, as the tdd skill says, and a plain edit for a doc. It SHALL commit with the commit skill and open a draft pull request with the pr skill. The picked entries SHALL stay picked until tidy proposes their close.

#### Scenario: A small fix is done
- **WHEN** the session has made the fix of a small pick
- **THEN** a draft pull request holds the fix, its entries hold the state `picked` and its branch, and no verify runs

### Requirement: A pick-up that becomes a run keeps the skill's thread
On the owner's yes to the road of a new run, the skill SHALL start the Idea phase with the picked entries as the idea and the name of the skill's thread as the name of the run, so the run asks no name question and takes the skill's thread.

#### Scenario: A pick becomes a run
- **WHEN** the owner says yes to a new run for a pick, in the thread `Findings tidy`
- **THEN** the Idea phase starts the run `Findings tidy` with the picked entries as its idea, asks no name question, and sends its questions to the thread `Findings tidy`

### Requirement: The skill opens an issue from an entry on the owner's word
The skill SHALL open a GitHub issue from an entry only when the owner asks for that entry, with the debt tool, and SHALL report the link. The entry SHALL stay in the log with the link.

#### Scenario: The owner asks for an issue
- **WHEN** the owner asks for an issue from one entry
- **THEN** the skill opens it with the debt tool, reports its link, and the entry stays in the log with the link

#### Scenario: No issue without an ask
- **WHEN** a run of the skill tidies, sorts and picks, and the owner asks for no issue
- **THEN** no issue is opened
