# context-record Specification

## Purpose

TBD - created by archiving change context-core. Update Purpose after archive.

## Requirements

### Requirement: The record format and the commands of the tool
The tool SHALL be `skills/context/context-record.py`, with the subcommands `add`, `answer` and `check`, each taking `--run <run folder>`. Every command SHALL exit 0 when it did its work, 1 when it refused or a check failed and left the files unchanged, with one line on standard error for each cause, and 2 for a wrong call or a missing file or folder. The record fields, the options and the exit codes are a public contract that other tools and old runs rely on.

#### Scenario: A want is added and its id is printed
- **WHEN** a session runs `add want --text "..." --idea` on a run folder
- **THEN** the exit code is 0, standard output holds the new id alone on one line, and the log holds one record of that id

#### Scenario: An unknown subcommand
- **WHEN** a session runs `context-record frobnicate --run <run folder>`
- **THEN** the exit code is 2 and the log is unchanged

#### Scenario: No run folder
- **WHEN** a session runs `add want --text "x"` with a `--run` folder that does not exist
- **THEN** the exit code is 2 and standard error names the folder

#### Scenario: A refusal leaves the files unchanged
- **WHEN** a session runs `add want` with no `--text`
- **THEN** the exit code is 1, standard error names the field, and `log.jsonl` is as it was

### Requirement: add writes a record of any type
`add <type>` SHALL write one record of any type that has a type file, with one option for each body field, by its name in kebab case. A list field SHALL take its option again for each item, and a group sub-field SHALL bind to the group option before it. `--body-file` SHALL give the whole body as one JSON object and SHALL NOT be combined with field options. `--phase`, `--by`, `--source` and `--about` SHALL have the defaults of the interface sheet.

#### Scenario: Each simple type is added
- **WHEN** a session adds a `want`, a `like`, a `correction`, a `claim`, a `critical`, an `event` and a `status` with their required fields
- **THEN** each exit code is 0 and each record is in the log with its type

#### Scenario: A list field takes the option again
- **WHEN** a session adds a `like` with `--applies-to` twice
- **THEN** the body holds a list of the two values

#### Scenario: A body file gives the body
- **WHEN** a session adds a `want` with `--body-file -` and a JSON object on standard input that holds shell characters
- **THEN** the body is that object word for word

#### Scenario: Options and a body file together are a wrong call
- **WHEN** a session adds a `want` with `--text` and `--body-file`
- **THEN** the exit code is 2

#### Scenario: A body file that is not an object
- **WHEN** a session adds a record with a body file that holds a JSON list, or a file that is missing
- **THEN** the exit code is 2

#### Scenario: An unknown type is a wrong call
- **WHEN** a session adds a record of a type that has no file
- **THEN** the exit code is 2 and standard error names the type

#### Scenario: An unknown field is a wrong call
- **WHEN** a session adds a `want` with an option that is no field of `want`
- **THEN** the exit code is 2 and standard error names the option

#### Scenario: A bad source form
- **WHEN** a session adds a record with `--source` that has no colon, or a kind that is not allowed
- **THEN** the exit code is 2

#### Scenario: The phase defaults to the step of the newest started event
- **WHEN** a run holds an `event` `started` of the step `build` and a session adds a `want` with no `--phase`
- **THEN** the `phase` of the record is `build`; with no `started` event it is `none`

#### Scenario: The source defaults from the session
- **WHEN** `CLAUDE_CODE_SESSION_ID` is `s1` and a session adds a record with no `--source`
- **THEN** the source is `chat` with the ref `s1`; with the variable unset, it is `tool` with the ref `context-record`

#### Scenario: A record by owner needs a quote
- **WHEN** a session adds a `want` with `--by owner` and no `--quote`
- **THEN** the exit code is 1 and standard error names the quote

#### Scenario: A stopped event needs a note
- **WHEN** a session adds an `event` of kind `stopped` with no `--note`
- **THEN** the exit code is 1 and standard error names the note

#### Scenario: The links add to about
- **WHEN** a session adds a question with `--opened-by` set to an earlier record and `--replaces` set to an earlier question
- **THEN** the `about` of the record holds both ids

#### Scenario: An about id that names no record
- **WHEN** a session adds a record with `--about` set to an id that no record of the project has
- **THEN** the exit code is 1 and standard error names the id

#### Scenario: The command refuses a state the type lacks
- **WHEN** a session adds a `status` with the state `fixed` about a `want`
- **THEN** the exit code is 1 and standard error lists the states of a `want`

### Requirement: A question and a decision carry groups of choices
`add question` SHALL require the ask, the background, the answers of the four tests and, unless `kind` is `text`, the choices, each with a label. `add decision` SHALL require the ask, the choices, the pick and the reason. The `recommended` label of a question and the `pick` of a decision SHALL be one of the labels. The command SHALL refuse a question whose normalized first line equals that of an open question of the run, unless the question replaces that open question.

#### Scenario: A question with a group of choices
- **WHEN** a session adds a question with `--ask`, `--background`, the four answers and two `--choice` options, each followed by `--pro` and `--con`
- **THEN** the body holds a list of two choices, each with its label, its pro and its con

#### Scenario: A choice with no label
- **WHEN** a session adds a question with `--pro` before any `--choice`
- **THEN** the exit code is 2

#### Scenario: A recommended label that is no choice
- **WHEN** a session adds a question with `--recommended` set to a label that no choice has
- **THEN** the exit code is 1 and standard error names the label

#### Scenario: A pick that is no choice
- **WHEN** a session adds a decision with a `--pick` that is no label of its choices
- **THEN** the exit code is 1

#### Scenario: A text question needs no choices
- **WHEN** a session adds a question with `--kind text`, the four answers and no choice
- **THEN** the exit code is 0

#### Scenario: A second open question with the same first line
- **WHEN** a session adds a question whose ask differs from an open question's only in case, emphasis marks, spacing and closing punctuation
- **THEN** the exit code is 1 and standard error names the open question

#### Scenario: A decision of the agent is recorded
- **WHEN** a session adds a decision with the ask, two choices with their cons, the pick and the reason
- **THEN** the exit code is 0 and the record is `by` `agent`

#### Scenario: A question that replaces an open one keeps its first line
- **WHEN** a session adds a question with `--replaces` set to the id of an open question and the same first line as that question
- **THEN** the exit code is 0, and the replay lists the new question as open and the replaced one as not open

### Requirement: answer settles a question with the checks an answer needs
`answer <question id>` SHALL write an `answer` that names an open question, or a question that needs a why, with `--by owner|agent|rule` and one of `--choice <label or letter>` or `--other <text>`. `--rule` SHALL be required with `--by rule`. `--delegated` SHALL write the answer by `agent` with `delegated` true. An owner answer that picks another label than the recommended one with no `--why` SHALL be written, with exit 0 and one line that says the question needs a why.

#### Scenario: A chat answer settles a question
- **WHEN** a session answers an open question with `--by owner --choice <label> --why "..." --quote "..."`
- **THEN** the exit code is 0, standard output holds the new id, and a replay shows the question settled

#### Scenario: A letter picks a label
- **WHEN** a session answers with `--choice b`
- **THEN** the body holds the label of the second choice

#### Scenario: Own words answer a question
- **WHEN** a session answers with `--other "something else"` and no `--choice`
- **THEN** the body holds the words as `other`

#### Scenario: A pick of another label with no why
- **WHEN** an owner answer picks a label other than the recommended one and gives no `--why`
- **THEN** the exit code is 0, one line says that the question needs a why, and a later answer with a why settles the need

#### Scenario: Both or neither of choice and other
- **WHEN** a session answers with both `--choice` and `--other`, or with neither
- **THEN** the exit code is 1

#### Scenario: A label that is not the question's
- **WHEN** a session answers with a `--choice` that is no label and no letter of the question
- **THEN** the exit code is 1 and standard error lists the labels

#### Scenario: A choice on a text question
- **WHEN** a session answers a question of kind `text` with `--choice`
- **THEN** the exit code is 1, standard error says that its labels are none and holds no traceback, and the log is unchanged

#### Scenario: A settled question is refused
- **WHEN** a session answers a question that is settled, dropped or replaced
- **THEN** the exit code is 1 and the log is unchanged

#### Scenario: No such question
- **WHEN** a session answers an id that no record has
- **THEN** the exit code is 2

#### Scenario: A rule answer names its rule
- **WHEN** a session answers with `--by rule` and no `--rule`
- **THEN** the exit code is 1; with `--rule` it is 0

#### Scenario: A delegated answer is by the agent
- **WHEN** a session answers with `--by agent --delegated`
- **THEN** the record is `by` `agent` and its body holds `delegated` true

### Requirement: answer refuses a by that does not fit its option
`answer` with `--rule` and a `--by` other than `rule` SHALL be refused with exit 1. `answer` with `--delegated` and `--by owner` or `--by rule` SHALL be refused with exit 1.

#### Scenario: A rule with another by is refused
- **WHEN** a session answers with `--by agent --rule some-rule`
- **THEN** the exit code is 1 and the log is unchanged

#### Scenario: A delegated answer by owner or rule is refused
- **WHEN** a session answers with `--delegated` and `--by owner`, or with `--delegated` and `--by rule`
- **THEN** the exit code is 1 and the log is unchanged

### Requirement: answer takes the phase as add does
`answer` SHALL take `--phase` as `add` does. With no `--phase` the phase of the answer SHALL be the step of the newest started event, or `none` with no started event.

#### Scenario: The phase of an answer
- **WHEN** a session answers with `--phase build`, and another time with no `--phase` in a run whose newest started event is of the step `idea`
- **THEN** the first answer has the phase `build` and the second has the phase `idea`

### Requirement: check finds what is wrong in the log
`check` SHALL find each line that does not parse, record that does not fit its type, `about` id that does not resolve and home path, and a torn last line. `--settled` SHALL find each open question, question that needs a why, second look and record that waits by its type file. `--claims` SHALL find each claim whose source changed since its `read_at` commit. It SHALL print one line per finding, write nothing, and exit 0 when clean, 1 with findings, 2 with no run folder.

#### Scenario: A clean log
- **WHEN** a session runs `check` on a log with sound records
- **THEN** the exit code is 0 and the output is empty

#### Scenario: A bad line and a torn last line
- **WHEN** a log holds a line that is not JSON and ends with half a line
- **THEN** the exit code is 1 and the output names the number of each line

#### Scenario: A record that does not fit its type
- **WHEN** a log holds a record with a required field removed by hand
- **THEN** the exit code is 1 and the output names the record id

#### Scenario: A home path in a record
- **WHEN** a log holds a record with a home path written by hand
- **THEN** the exit code is 1 and the output names the record id

#### Scenario: An about id that does not resolve
- **WHEN** a log holds a record whose `about` names an id that no record has
- **THEN** the exit code is 1 and the output names both ids

#### Scenario: Settled finds an open question
- **WHEN** a session runs `check --settled` on a log with an open question
- **THEN** the exit code is 1 and the output names it; once it is answered the exit code is 0

#### Scenario: Settled finds a question that needs a why
- **WHEN** a log holds an owner answer that picks another label with no why
- **THEN** `check --settled` exits 1 and names the question

#### Scenario: Settled finds a second look
- **WHEN** a log holds a decision that waits for a second look
- **THEN** `check --settled` exits 1 and names the decision

#### Scenario: Claims finds a changed source
- **WHEN** a claim cites a file and line and its `read_at` commit, and the file changed after that commit
- **THEN** `check --claims` exits 1 and names the claim

#### Scenario: A claim whose source did not change
- **WHEN** the cited file is the same as at the `read_at` commit
- **THEN** `check --claims` exits 0

### Requirement: check --change reads the design as the old lint did
The checks of the sections of `design.md` SHALL run only on a design that holds `## Slices`; a design with no `## Slices` (a small change) SHALL get none of them. A `Seam:` line SHALL be read only in a slice block, a `### ` heading under `## Slices`, and outside a code fence.

#### Scenario: A small-change design
- **WHEN** the change folder holds a `design.md` with only `## Context` and `## Libraries`
- **THEN** `check --change` reports no section of `design.md`

#### Scenario: A Seam line in a code fence
- **WHEN** a slice block of `design.md` holds a code fence with a line `Seam: Nothing real`, and every `Seam:` line outside the fence names a row of the seam map
- **THEN** `check --change` reports no seam name

#### Scenario: A Seam line outside the slices
- **WHEN** a `Seam:` line that names no row of the seam map stands in `## Context`, before `## Slices`
- **THEN** `check --change` reports no seam name

### Requirement: check --change checks the change folder against the log
`check --change <change folder>` SHALL find each record id in a file of the change folder, each critical behaviour of the log that is no requirement name of a spec of the change, each section of `design.md` that is missing, out of order or after `## Slices` (in a design that holds `## Slices`), each name on a `Seam:` line of a slice block that is no row of the seam map, and a `decisions.md` that is not equal to the decisions print. A missing change folder SHALL be exit 2.

#### Scenario: A record id in a change file
- **WHEN** a file of the change folder holds a record id
- **THEN** the exit code is 1 and the output names the file and line

#### Scenario: A critical behaviour with no requirement
- **WHEN** the log holds a `critical` whose behaviour is no requirement name of the change's specs
- **THEN** the exit code is 1 and the output names the behaviour

#### Scenario: Sections out of order
- **WHEN** `design.md` holds `## Interface sheet` before `## Seam map`, or a section after `## Slices`
- **THEN** the exit code is 1 and the output names the section

#### Scenario: A seam name that is no row
- **WHEN** a `Seam:` line names a part that the seam map does not hold
- **THEN** the exit code is 1 and the output names the name and the line

#### Scenario: A decisions file that differs from its print
- **WHEN** `decisions.md` was edited by hand after it was printed
- **THEN** the exit code is 1 and the output names the file

#### Scenario: A clean change folder
- **WHEN** the change folder holds no record id, names each critical behaviour, keeps its section order and seam names, and holds the printed `decisions.md`
- **THEN** the exit code is 0 and the output is empty

#### Scenario: No change folder
- **WHEN** the `--change` folder does not exist
- **THEN** the exit code is 2

### Requirement: add writes a whole-number option as a number
`context-record add` SHALL write the value of an option whose field has the type `integer` as a number, and SHALL refuse with exit 1 a value that is not a whole number.

#### Scenario: A size is written as a number
- **WHEN** `context-record add artifact --kind attachment --location a.md --normalized a.md --size 2048` runs
- **THEN** the exit code is 0, and the record holds `size` as the number 2048

#### Scenario: A size that is not a whole number is refused
- **WHEN** `context-record add artifact --kind attachment --location a.md --normalized a.md --size big` runs
- **THEN** the exit code is 1, and standard error names the field `size`

### Requirement: A multi-choice card is a question of the kind multi
`context-record add question --kind multi` SHALL write a card: a question that the owner answers by ticking none, one or several boxes. Each `--choice` SHALL be a box, with an optional one-line `--detail`. `recommended_picks` SHALL hold each recommended label, or `None of these` alone when the card recommends no box, and `predicted_picks` MAY hold the labels that the agent expects, in the same form. A card SHALL need its background and its `recommended_picks`.

#### Scenario: A card with three boxes
- **WHEN** a session runs `context-record add question --kind multi` with an ask, a background, three choices, a detail for the first choice, and the first and the third label as `--recommended-picks`
- **THEN** the exit code is 0, and the log holds one open `question` of the kind `multi` with the three labels in their order, the detail of the first, and the two recommended labels as a list

#### Scenario: A card that recommends no box
- **WHEN** a session writes a card of two boxes with `--recommended-picks "None of these"`
- **THEN** the exit code is 0, and the `recommended_picks` of the card hold `None of these` alone

#### Scenario: A card with no recommendation
- **WHEN** a session writes a card of two boxes with no `--recommended-picks`
- **THEN** the exit code is 1, standard error names `recommended_picks`, and the log is unchanged

### Requirement: A malformed card is refused
`context-record add question` SHALL refuse a card with a `pro`, a `con`, a `recommended` or a `predicted`; a box labelled `None of these` in any case; a label that holds a dash with a space on each side; two boxes with one label; a pick that is no label; and `None of these` beside another label. It SHALL refuse a `detail`, `recommended_picks` or `predicted_picks` on a question of another kind. A refusal SHALL exit 1, name each cause on standard error and write nothing.

#### Scenario: A card with a pro
- **WHEN** a session writes a card of two boxes with a `--pro` for one of them
- **THEN** the exit code is 1, standard error names `pro`, and the log is unchanged

#### Scenario: A box for none
- **WHEN** a session writes a card with a box labelled `none of these`
- **THEN** the exit code is 1, standard error names the label, and the log is unchanged

#### Scenario: Two boxes with one label
- **WHEN** a session writes a card whose two boxes hold the same label
- **THEN** the exit code is 1, standard error names the label, and the log is unchanged

#### Scenario: A label with the dash of a detail
- **WHEN** a session writes a card with a box labelled `Retries — in the config`
- **THEN** the exit code is 1, standard error names the label, and the log is unchanged

#### Scenario: A recommended pick that is no box
- **WHEN** a session writes a card of the boxes `Queue` and `Gateway` with `--recommended-picks Cache`
- **THEN** the exit code is 1, standard error names `Cache`, and the log is unchanged

#### Scenario: None beside a box
- **WHEN** a session writes a card with `--recommended-picks "None of these"` and `--recommended-picks Queue`
- **THEN** the exit code is 1, standard error names `None of these`, and the log is unchanged

#### Scenario: A detail on a question of one pick
- **WHEN** a session writes a question with no `--kind multi` and a `--detail` on a choice
- **THEN** the exit code is 1, standard error names `detail`, and the log is unchanged

### Requirement: A card is answered with its picks
`context-record answer` on a card SHALL take `--pick` once for each ticked box, as a label or a letter, or `--pick none` alone for no box, or `--other` with the owner's words. It SHALL write an `answer` whose `picks` hold the labels in the order of the boxes, or `None of these` alone. Only an answer by `owner` or a delegated answer SHALL settle a card. A card SHALL need no why. `context-record answer` SHALL take no `--note`: the owner's note comes from the Inbox, and the reader writes it.

#### Scenario: Two picks by letter
- **WHEN** the owner ticks the third and the first box of an open card of three boxes, and the session runs `context-record answer` with `--pick c --pick a --by owner` and the owner's words as `--quote`
- **THEN** the log holds an `answer` whose `picks` are the first and the third label in that order, the card is no longer open, and `context-record check --settled` lists nothing for it

#### Scenario: No box
- **WHEN** the session answers an open card with `--pick none --by owner` and a quote
- **THEN** the `picks` of the answer hold `None of these` alone

#### Scenario: A delegated answer of a card
- **WHEN** the session answers an open card with `--delegated --pick b`
- **THEN** the answer is by `agent`, its `delegated` is true, and its `picks` hold the second label

#### Scenario: An answer of the agent on a card
- **WHEN** the session answers an open card with `--by agent --pick a`, and again with `--by rule --rule AGENTS.md --pick a`
- **THEN** each call exits 1, standard error names the owner and the delegated answer, and the log is unchanged

#### Scenario: A choice on a card
- **WHEN** the session answers an open card with `--choice a`
- **THEN** the exit code is 1, standard error names `--pick`, and the log is unchanged

#### Scenario: A pick on a question of one pick
- **WHEN** the session answers an open question of the kind `single` with `--pick a`
- **THEN** the exit code is 1, standard error names `--choice`, and the log is unchanged

#### Scenario: None beside a box in an answer
- **WHEN** the session answers an open card with `--pick none --pick a`
- **THEN** the exit code is 1, standard error names `None of these`, and the log is unchanged

#### Scenario: A pick that names no box
- **WHEN** the session answers an open card of three boxes with `--pick d`
- **THEN** the exit code is 1, standard error lists the labels of the card, and the log is unchanged

### Requirement: A question takes the four tests and a part for each yes
`add question` SHALL take the answers of the four tests `new`, `shape`, `weight` and `fork`, each `yes` or `no`, and one part for each yes: `topic` for `new`, `shows` for `shape`, `cost` for `weight`, and `leads` on each choice for `fork`. It SHALL refuse, with exit 1 and nothing written, a question with fewer than the four answers, a yes with no part, and a part whose test is not yes, and SHALL name the test and the part on standard error.

#### Scenario: A yes with its part is written
- **WHEN** a session adds a question with the four answers, `new` as `yes` and the three others as `no`, and an `topic` text
- **THEN** the exit code is 0 and the body of the record holds the four answers and the `topic` text

#### Scenario: A yes with no part is refused
- **WHEN** a session adds a question with the four answers, `weight` as `yes`, and no `cost`
- **THEN** the exit code is 1, the log is unchanged, and standard error names the test `weight` and the part `cost`

#### Scenario: Fewer than four answers are refused
- **WHEN** a session adds a question that answers `new` and `shape` and no other test, or a question that answers no test
- **THEN** the exit code is 1, the log is unchanged, and standard error names the tests that have no answer

#### Scenario: A test or an answer that does not exist is refused
- **WHEN** a session adds a question with `--test size=yes`, or with `--test new=maybe`
- **THEN** the exit code is 1, the log is unchanged, and standard error names the four tests and the two answers

#### Scenario: A part whose test is no is refused
- **WHEN** a session adds a question with four answers of `no` and a `cost` text
- **THEN** the exit code is 1, the log is unchanged, and standard error names the part `cost` and the test `weight`

#### Scenario: A shows file with no fenced block is refused
- **WHEN** a session adds a question with `shape` as `yes` and a shows file that holds plain text and no fenced block, or two fenced blocks
- **THEN** the exit code is 1, the log is unchanged, and standard error says that the file must hold one fenced block

#### Scenario: A shows file that does not exist
- **WHEN** a session adds a question with `--shows-file` set to a path that names no file
- **THEN** the exit code is 2 and the log is unchanged

#### Scenario: A yes for fork on a card is refused
- **WHEN** a session adds a question of the kind `multi`, or of the kind `text`, with `fork` as `yes`
- **THEN** the exit code is 1, the log is unchanged, and standard error says that the kind has no choice that leads to different work

#### Scenario: The options of add question take the four tests
- **WHEN** a session runs `add question` with `--test new=yes --test shape=yes --test weight=yes --test fork=yes`, `--topic`, `--shows-file` with a file of one fenced block, `--cost`, and `--leads` after each of its two `--choice` options
- **THEN** the exit code is 0, and the body holds the four answers, the `topic` text, the fenced block of the file as `shows`, the `cost` text, and a `leads` text on each choice

#### Scenario: A question from before the change passes the check
- **WHEN** `context-record check` runs on a log whose questions were written before the change and hold no answer of a test
- **THEN** the check names no fault for those questions, and the replay lists them as it did before

### Requirement: Only the two commands require the four tests
The four tests of a question SHALL be required of a question that `context-record add question` or `context-send ask` writes, at the newest version of the type of a question. A program that appends a question through the core at an older version of that type, such as the converter of an old ledger or a test fixture, SHALL write it with no answer of a test, and `context-record check` SHALL name no fault for it.

#### Scenario: The converter writes a question of an old ledger
- **WHEN** the converter turns an old ledger with an open question into a log
- **THEN** the log holds the question with no answer of a test, and `context-record check` exits 0 on that log

### Requirement: A status withdrawn closes no open question
`context-record add status` with the state `withdrawn` SHALL refuse a question that is still open, with no answer, no `status` `dropped` and no later question that replaces it, and SHALL say on standard error that the question is still open. On a question that an answer, a drop or a replacing question closed, it SHALL write the status, and the question SHALL stay closed.

#### Scenario: A withdrawal of an open question is refused
- **WHEN** a session runs `add status --state withdrawn` about a question that holds no answer and no `status` `dropped` and that no later question replaces
- **THEN** the exit code is 1, the log is unchanged, one line on standard error names the question and says that it is still open, and the replay still lists the question as open

#### Scenario: A withdrawal of a settled question is written
- **WHEN** a session runs `add status --state withdrawn` about a question that an answer settled, that a `status` `dropped` closed or that a later question replaced
- **THEN** the exit code is 0, the log holds one new `status` `withdrawn` for the question, and the replay does not list the question as open
