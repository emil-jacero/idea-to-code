# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
