# Spec Delta

## ADDED Requirements

### Requirement: Every new entry names its parent
`ask` and `choice` SHALL take the option `--opened-by`, with the id of an entry of the ledger or the word `idea`, and SHALL write its value to the field `opened_by` of the new entry. The word `idea` SHALL stand for an entry that the idea itself opened. `choice`, and `ask` with no `--replaces`, SHALL exit 1 and write nothing when the option is missing.

#### Scenario: A question with no parent is refused
- **WHEN** a session runs `ask` with every other option that it needs and no `--opened-by`
- **THEN** the exit code is 1 and the output names `--opened-by`
- **AND** `questions.yaml` and its hash file are byte for byte the same

#### Scenario: A first question names the idea
- **WHEN** a session runs `ask --opened-by idea` on a ledger with no entry
- **THEN** the new entry holds `opened_by: idea`

#### Scenario: A choice names its parent
- **WHEN** a session runs `choice --opened-by` with the id of a settled entry
- **THEN** the new entry holds that id in `opened_by`

#### Scenario: A choice with no parent is refused
- **WHEN** a session runs `choice` with every other option that it needs and no `--opened-by`
- **THEN** the exit code is 1 and the ledger holds no new entry

#### Scenario: A parent that is no entry
- **WHEN** a session runs `choice --opened-by` with an id that no entry of the ledger holds
- **THEN** the exit code is 1 and the output names the id

### Requirement: A replacing entry takes the parent of the old entry
`replace` SHALL take the option `--opened-by` in the same form. An entry that replaces another, written by `replace` or by `ask` with `--replaces`, SHALL take the `opened_by` of the entry that it replaces when no `--opened-by` is given, also when that entry holds none.

#### Scenario: A replace with no parent named
- **WHEN** a session runs `replace` with no `--opened-by` on a settled entry whose `opened_by` names another entry
- **THEN** the new entry holds the same `opened_by` as the entry that it replaces

#### Scenario: A replace with a parent of its own
- **WHEN** a session runs `replace --opened-by` with the id of a third entry
- **THEN** the new entry holds the id of the third entry in `opened_by`

#### Scenario: A question asked again takes the parent
- **WHEN** a session runs `ask` with the phase `build`, `--replaces` with the id of a settled entry, and no `--opened-by`
- **THEN** the new entry holds the same `opened_by` as the entry that it names in `replaces`

### Requirement: A ledger from before stays valid
`check` SHALL accept the word `idea` as a value of `opened_by`. It SHALL accept an entry that holds no `opened_by`, as the entries of a ledger from before hold none.

#### Scenario: A ledger from before still passes the check
- **WHEN** `check` runs on a ledger whose entries hold no `opened_by`
- **THEN** the exit code is 0

#### Scenario: A ledger whose first entry names the idea
- **WHEN** `check` runs on a ledger whose first entry holds `opened_by: idea`
- **THEN** the exit code is 0

### Requirement: A replaced decision marks what it opened
When an entry that replaces another entry is settled with another answer than the replaced entry held, the tool SHALL write the id of the replacing entry to the field `second_look` of each settled entry whose `opened_by` names the replaced entry, or names an entry that the replaced entry itself replaced, back through every earlier replacement of the same decision. It SHALL NOT change the status or the answer of a marked entry.

#### Scenario: Another answer marks the entries below
- **WHEN** a settled entry has opened two settled entries, and a session replaces it with an entry that is settled with another answer
- **THEN** each of the two entries holds `second_look` with the id of the replacing entry
- **AND** the status and the answer of each are unchanged

#### Scenario: Only the entries that the replaced entry opened are marked
- **WHEN** a settled entry is replaced by another answer, and a third entry names one of its marked children in `opened_by`
- **THEN** the third entry holds no `second_look`

#### Scenario: A decision replaced twice marks what its first entry opened
- **WHEN** a settled entry has opened one settled entry, a session replaces it with an entry that is settled with the same answer, and then replaces that entry with an entry that is settled with another answer
- **THEN** the entry that the first entry opened holds `second_look` with the id of the last replacing entry

### Requirement: The same answer marks nothing
When the replacing entry is settled with the same choice in the same words as the replaced entry held, the tool SHALL mark no entry. The tool SHALL write the marks in the call that settles the replacing entry: `replace` with an answer, `answer` or `pull`.

#### Scenario: The same answer marks nothing
- **WHEN** a session replaces a settled entry that has opened one settled entry, and the replacing entry is settled with the same choice in the same words
- **THEN** no entry holds a `second_look`

#### Scenario: The mark comes with the answer
- **WHEN** a session runs `replace` with no answer on a settled entry that has opened one settled entry, and then runs `answer` on the replacing entry with another choice
- **THEN** the entry below holds no `second_look` after `replace`, and holds it after `answer`

### Requirement: The agent keeps a marked choice with a reason
`keep --run <run folder> --id <id> --why <text>` SHALL take the mark off a settled entry that waits for a second look, and SHALL add to the list `kept` of the entry a record with the id of the replacing entry, the reason and the time. It SHALL exit 1 and write nothing for an entry that holds no mark, for a call with no `--why`, and for an entry whose answer is `by: owner`.

#### Scenario: A marked choice is kept
- **WHEN** a session runs `keep` with a reason on a marked choice of the agent
- **THEN** the entry holds no `second_look`, and `kept` holds one record with the id of the replacing entry and the reason
- **AND** its answer is unchanged

#### Scenario: A keep with no mark
- **WHEN** a session runs `keep` on a settled entry that holds no mark
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A keep of an answer of the owner
- **WHEN** a session runs `keep` on a marked entry whose answer is `by: owner`
- **THEN** the exit code is 1, the output says that the owner answers the entry again, and the ledger is not changed

### Requirement: Every keep of an entry stays on record
An entry that was kept SHALL hold in `kept` a list with one record for each keep, the oldest first. A new mark on an entry SHALL leave each record of `kept` as it is, and a later `keep` SHALL add its record after them.

#### Scenario: A kept entry is marked again
- **WHEN** an entry was kept after a replacement of the decision that opened it, and that decision is replaced once more with another answer
- **THEN** the entry holds `second_look` with the id of the newest replacing entry, and `kept` still holds the record of the first keep, with its id and its reason

#### Scenario: A second keep adds a record
- **WHEN** a session runs `keep` with a reason on an entry that was kept once and is marked again
- **THEN** `kept` holds two records, the first keep first, each with the id of its replacing entry and its own reason

### Requirement: An answer of the owner is replaced only by the owner
An entry that replaces an entry whose answer is `by: owner` SHALL be settled only with `by: owner` or `by: delegated`. `replace` with an answer and `answer` SHALL exit 1 and write nothing when they settle such an entry with `by: agent` or `by: rule`.

#### Scenario: The agent settles the replacement of an owner's answer
- **WHEN** a session runs `replace` with a choice and `--by agent` on an entry whose answer is `by: owner`
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: The owner answers again
- **WHEN** a session runs `replace` with no answer on an entry whose answer is `by: owner`, and then `answer --by owner` on the replacing entry
- **THEN** the replacing entry is settled, and the old entry holds the status `replaced`

#### Scenario: The owner delegates the answer
- **WHEN** a session runs `answer --by delegated` on an entry that replaces an entry whose answer is `by: owner`
- **THEN** the replacing entry is settled

### Requirement: A choice holds the reason for each option not picked
`choice` SHALL take the option `--con <letter>=<text>` for an option, and SHALL write each to the field `cons` of the entry. A `choice` with more than one option SHALL exit 1 and write nothing when an option that was not picked holds no `--con`. A `choice` with one option SHALL need no `--con`. `choice` SHALL exit 1 and write nothing for a `--con` that names the picked option, and for two `--con` that name the same option.

#### Scenario: A choice with its reasons
- **WHEN** a session runs `choice` with three options, a pick, and a `--con` for each of the two options that were not picked
- **THEN** the entry is settled, and `cons` holds the two texts under their letters

#### Scenario: A choice with no reason for an option not picked
- **WHEN** a session runs `choice` with two options and no `--con` for the option that was not picked
- **THEN** the exit code is 1, the output names the letter of that option, and the ledger holds no new entry

#### Scenario: A choice of one option by a rule
- **WHEN** a session runs `choice --by rule` with one option, its rule file and no `--con`
- **THEN** the entry is settled

#### Scenario: A reason against the picked option
- **WHEN** a session runs `choice` with two options, a pick, a `--con` for the option that was not picked and a `--con` for the picked option
- **THEN** the exit code is 1, the output names the letter of the picked option, and the ledger holds no new entry

#### Scenario: Two reasons against one option
- **WHEN** a session runs `choice` with two options, a pick and two `--con` for the option that was not picked
- **THEN** the exit code is 1, the output names the letter of that option, and the ledger holds no new entry

### Requirement: The agent marks a choice with a doubt
`doubt --run <run folder> --id <id> --text <text>` SHALL write the text to the field `doubt` of a choice of the agent: a settled entry whose answer is `by: agent`, whichever command wrote the entry. It SHALL exit 1 and write nothing for another entry and for an empty text. An entry with no doubt SHALL hold `doubt: null`.

#### Scenario: A doubt on a choice of the agent
- **WHEN** a session runs `doubt` with a text on a settled choice of the agent
- **THEN** the entry holds the text in `doubt`, and its answer is unchanged

#### Scenario: A doubt on a question that the agent answered
- **WHEN** a session runs `doubt` with a text on an entry that `ask` wrote and `answer` settled with `by: agent`
- **THEN** the entry holds the text in `doubt`, and its answer is unchanged

#### Scenario: A doubt on an answer of the owner
- **WHEN** a session runs `doubt` on an entry whose answer is `by: owner`
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A doubt on a choice by a rule
- **WHEN** a session runs `doubt` on a choice whose answer is `by: rule`
- **THEN** the exit code is 1 and the ledger is not changed

### Requirement: The level Slices and tests has a scope
`ask`, `choice` and `replace` SHALL take `slices` as a value of `--scope`, beside `product`, `architecture`, `program-design` and `flow`. `check` SHALL accept an entry with the scope `slices`.

#### Scenario: A seam with the scope of the slices
- **WHEN** a session runs `ask --scope slices`
- **THEN** the new entry holds `scope: slices`, and `check` exits 0

#### Scenario: An unknown scope
- **WHEN** a session runs `ask --scope tests`
- **THEN** the exit code is 2 and the ledger holds no new entry

### Requirement: The tool prints the decisions file
`decisions --run <folder>` SHALL write the file `decisions.md` beside the ledger, from the settled entries of the scopes `product`, `architecture`, `program-design` and `slices`, in the order of the ledger. It SHALL print no entry of the scope `flow`, no entry that is open, dropped or replaced, and no entry that a settled entry replaces. The file SHALL say in its first lines that the tool printed it from the ledger, and SHALL name no id of the ledger.

#### Scenario: Every settled decision stands in the file
- **WHEN** `decisions` runs on a ledger with settled entries of the four scopes, one entry of the scope `flow`, one dropped entry and one replaced entry
- **THEN** `decisions.md` holds each settled entry of the four scopes once, in the order of the ledger
- **AND** it holds no line of the `flow` entry, of the dropped entry or of the replaced entry

#### Scenario: The file names no id
- **WHEN** `decisions` runs on a ledger whose texts name no id
- **THEN** `decisions.md` holds no id of an entry and no id of a claim

#### Scenario: A decision that was asked again
- **WHEN** `decisions` runs on a ledger in which a settled entry, written by `ask` with `--replaces`, names a settled entry
- **THEN** `decisions.md` holds the new decision, and not the decision that it replaces

### Requirement: The decisions command refuses an archived change
`decisions` SHALL exit 1 and write nothing for a change folder inside `openspec/changes/archive/`.

#### Scenario: An archived change folder
- **WHEN** `decisions` runs on a ledger inside `openspec/changes/archive/`
- **THEN** the exit code is 1, and the folder holds no `decisions.md`

### Requirement: Each level of the decisions file opens with a table
The file SHALL hold the sections `## Product design`, `## Architecture design`, `## Program design` and `## Slices and tests`, in that order, for the scopes `product`, `architecture`, `program-design` and `slices`, and each decision SHALL stand in the section of its scope. Each section SHALL open with a table of the columns Decision, Decided and By. A section with no decision SHALL hold its heading and one line that says so.

#### Scenario: A level opens with its table
- **WHEN** `decisions` runs on a ledger with two settled product decisions, one by the owner and one by the agent
- **THEN** the section `## Product design` holds a table with the header Decision, Decided, By and one row for each decision, with `owner` and `agent` in the last column

#### Scenario: A seam stands under Slices and tests
- **WHEN** `decisions` runs on a ledger with a settled entry of the scope `slices`
- **THEN** that decision stands in the section `## Slices and tests`, after the section `## Program design`

#### Scenario: A level with no decision
- **WHEN** `decisions` runs on a ledger with no settled entry of the scope `slices`
- **THEN** the section `## Slices and tests` holds its heading and one line that says that the level holds no decision

### Requirement: A decision shows its answer, its why and what was not chosen
Below the table of its level, each decision SHALL stand under a `###` title of its question, with what was decided as a quoted line, a `**Why:**` line, and a `**Not chosen:**` list of each option that was not picked with its reason. A `---` line SHALL stand between two decisions of a level. A decision that was kept after a second look SHALL show the reason of its newest keep.

#### Scenario: A decision shows what was not chosen
- **WHEN** `decisions` runs on a ledger with a question of three options that the owner answered
- **THEN** the decision holds what was decided as a quoted line, a `**Why:**` line, and a `**Not chosen:**` list with the two other options and the con of each

#### Scenario: A choice of the agent shows its reasons
- **WHEN** `decisions` runs on a ledger with a choice of the agent of two options
- **THEN** the decision holds the reason of the choice on its `**Why:**` line, and the option that was not picked with its con under `**Not chosen:**`

#### Scenario: A kept decision shows why it was kept
- **WHEN** `decisions` runs on a ledger with a choice that was kept after a second look
- **THEN** the decision holds the reason of the keep

#### Scenario: A decision kept twice shows its newest reason
- **WHEN** `decisions` runs on a ledger with a choice that was kept twice
- **THEN** the decision holds the reason of the second keep, and not the reason of the first

### Requirement: The least-confident choices stand first
Before the sections of the levels, the file SHALL hold a section `## Least confident` with each choice of the agent that holds a doubt: its question, what was decided and the doubt. `decisions` SHALL exit 1 and write nothing when the ledger holds a settled choice of the agent at one of the four scopes and none of those choices holds a doubt.

#### Scenario: The least-confident choices come first
- **WHEN** `decisions` runs on a ledger in which one of three choices of the agent holds a doubt
- **THEN** the section `## Least confident` stands before `## Product design` and holds that choice with its doubt, and neither of the other two choices

#### Scenario: A question that the agent answered is on the list
- **WHEN** `decisions` runs on a ledger in which a question that `ask` wrote and the agent answered holds a doubt
- **THEN** the section `## Least confident` holds that decision with its doubt

#### Scenario: Choices with no doubt
- **WHEN** `decisions` runs on a ledger with two settled choices of the agent at the scope `program-design` and no doubt
- **THEN** the exit code is 1, the output says that no choice holds a doubt, and no `decisions.md` is written

#### Scenario: A ledger with no choice of the agent
- **WHEN** `decisions` runs on a ledger whose settled entries are all answers of the owner
- **THEN** the exit code is 0, and the section `## Least confident` says that the agent made no choice of its own

### Requirement: A decision changed in the build stands in its own section
When a settled entry of the phase `build` or `verify` replaces an entry, the file SHALL hold a section `## Changed in the build` after `## Least confident`: the question, what was decided before, what is decided now and by whom. A file with no such entry SHALL hold no such section.

#### Scenario: A decision changed in the build
- **WHEN** `decisions` runs on a ledger in which a settled entry of the phase `build` replaces a product decision
- **THEN** the section `## Changed in the build` names the question, the decision before and the decision now
- **AND** the section `## Product design` holds the new decision and not the replaced one

#### Scenario: No section for the build in a plan
- **WHEN** `decisions` runs on a ledger whose entries all hold the phase `idea`
- **THEN** the file holds no section `## Changed in the build`

### Requirement: The decisions file follows the ledger
When a `decisions.md` stands beside the ledger, each command that writes the ledger SHALL print the file again in the same call. The print at a write SHALL NOT refuse for a missing doubt. `check` SHALL fail when a `decisions.md` beside the ledger differs from what the tool prints from the ledger, and SHALL pass on a ledger with no `decisions.md` beside it.

#### Scenario: A write prints the file again
- **WHEN** a folder holds a ledger and its `decisions.md`, and a session runs `replace` with an answer on a product decision
- **THEN** `decisions.md` holds the new decision after the call

#### Scenario: A write that leaves no doubt
- **WHEN** a folder holds a ledger and its `decisions.md`, and a session replaces the one choice that holds a doubt with a choice that holds none
- **THEN** the exit code is 0, and `decisions.md` holds the new decision and a section `## Least confident` that says that no choice holds a doubt

#### Scenario: A hand edit of the decisions file
- **WHEN** a person changes one word of `decisions.md` with an editor and `check` runs
- **THEN** the exit code is 1 and the output names `decisions.md`

#### Scenario: A ledger with no decisions file
- **WHEN** `check` runs on a sound ledger in a folder with no `decisions.md`
- **THEN** the exit code is 0, and no `decisions.md` is written

## MODIFIED Requirements

### Requirement: The settled command finds the open entries
`settled --run <run folder>` SHALL read the ledger of the run folder and exit 0 when no entry holds the status `open` and no settled entry holds a `second_look`. It SHALL exit 1 and list each such entry otherwise, and SHALL say for each whether it is open or waits for a second look. It SHALL write nothing. It SHALL exit 2 and name the missing file when the run folder holds no `questions.yaml`.

#### Scenario: No entry is open
- **WHEN** a session runs `settled --run <run folder>` on a temporary run folder whose entries are all settled, dropped or replaced, and none holds a `second_look`
- **THEN** the exit code is 0

#### Scenario: Two entries are open
- **WHEN** a session runs `settled --run <run folder>` on a run folder with two open entries
- **THEN** the exit code is 1 and the output lists both entries
- **AND** `questions.yaml` and its hash file are byte for byte the same

#### Scenario: No ledger
- **WHEN** a session runs `settled --run <run folder>` on a run folder with no `questions.yaml`
- **THEN** the exit code is 2 and the output names the missing file

#### Scenario: An entry waits for a second look
- **WHEN** a session runs `settled --run <run folder>` on a run folder with no open entry and one settled entry that holds a `second_look`
- **THEN** the exit code is 1 and the output lists that entry as waiting for a second look

#### Scenario: A kept entry no longer waits
- **WHEN** a session runs `keep` on the one marked entry of a run folder and then `settled`
- **THEN** the exit code is 0

### Requirement: The check finds a broken ledger
`check` SHALL fail on an unknown value of `phase`, `scope`, `kind`, `status`, `type` or `leads_to`, on an id that stands twice, on `replaces` that names no entry, and on `opened_by` that names neither an entry nor the word `idea`. The values of `phase` SHALL be `idea`, `build` and `verify`, and `check` SHALL also accept `explore` and `propose` in a ledger written before the Idea phase existed.

#### Scenario: A duplicate id
- **WHEN** `check` runs on a ledger in which two entries hold the id `dup`
- **THEN** the exit code is 1 and the output names `dup`

#### Scenario: An old ledger with the phase explore
- **WHEN** `check` runs on a ledger whose entries hold `phase: explore` and `phase: propose`
- **THEN** the exit code is 0

#### Scenario: A parent that no entry holds
- **WHEN** `check` runs on a ledger in which one entry holds an `opened_by` that is neither the id of an entry nor the word `idea`
- **THEN** the exit code is 1 and the output names the entry

### Requirement: A question is written before it is shown, with both predictions
`ask` SHALL write the entry with the status `open` and SHALL print the question only after the write. It SHALL print the question in the form of the grilling skill, with the options in the same order and the same recommendation as the entry. It SHALL refuse a question that lacks the predicted answer or the predicted outcome. The predicted outcome MAY be `none`. An entry of the phase `build` or `verify` that replaces another entry MAY hold no prediction.

#### Scenario: A question with both predictions
- **WHEN** a session runs `ask` with a question, its parent, its options, a recommendation, a reason and both predictions
- **THEN** the ledger holds an open entry with those values and a time from the clock
- **AND** the output holds the same question and the same options

#### Scenario: A question with no prediction
- **WHEN** a session runs `ask` with no predicted answer
- **THEN** the exit code is 1, the output names the missing prediction, and the ledger holds no new entry

#### Scenario: The outcome is none
- **WHEN** a session runs `ask` with the predicted outcome `none` and a predicted answer
- **THEN** the ledger holds the entry

#### Scenario: A replacing entry in build
- **WHEN** a session runs `ask` with the phase `build`, `--replaces` and no prediction
- **THEN** the ledger holds the entry with both predictions `null`

### Requirement: A choice of the agent is an entry
`choice` SHALL write a settled entry of `kind: choice`, with the options weighed, the pick, and `by: agent`. With `--by rule` it SHALL require the file that holds the rule. It SHALL write no predicted answer, and SHALL require the predicted outcome.

#### Scenario: A choice of the agent
- **WHEN** a session runs `choice` with its parent, two options, a pick, a reason for the option that was not picked, and a predicted outcome
- **THEN** the entry is settled with `by: agent` and its predicted answer is `null`

#### Scenario: A choice by a rule with no rule file
- **WHEN** a session runs `choice --by rule` with no rule file
- **THEN** the exit code is 1 and the ledger holds no new entry

### Requirement: A lint finds ledger ids in change files
`lint <change folder>` SHALL read the ledger of the change folder and take the id of each entry and each claim. It SHALL search `proposal.md`, `design.md`, `tasks.md`, `decisions.md` and each spec of the change for each id as a whole word. It SHALL exit 1 and list each hit with its file and line when it finds one, and SHALL exit 0 when it finds none. It SHALL NOT read the ledger itself or the folder `evidence/`.

#### Scenario: A clean change folder
- **WHEN** no change file names an id of the ledger and `lint` runs
- **THEN** the exit code is 0

#### Scenario: An id in a change file
- **WHEN** `design.md` names the id of an entry as a word and `lint` runs
- **THEN** the exit code is 1 and the output names `design.md` and the line

#### Scenario: A claim id in a change file
- **WHEN** a spec of the change names the id of a claim and `lint` runs
- **THEN** the exit code is 1 and the output names the spec file and the line

#### Scenario: A change folder with no ledger
- **WHEN** `lint` runs on a folder that holds no ledger
- **THEN** the exit code is 2 and the output names the missing file

#### Scenario: An id in the decisions file
- **WHEN** the reason of an entry names the id of another entry, `decisions` has printed the file, and `lint` runs
- **THEN** the exit code is 1 and the output names `decisions.md` and the line
