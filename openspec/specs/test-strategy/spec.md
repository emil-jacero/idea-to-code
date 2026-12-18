# test-strategy Specification

## Purpose

Defines the test strategy document that a repo may keep: the template and the eight worked examples of the kit, the draft that setup writes on the owner's approval, the readers of the document in the Idea phase and in the build, and the edits that the Idea phase proposes when a change brings something new.

## Requirements

### Requirement: A repo may keep a test strategy document
A repo MAY keep one test strategy document, at the path that `repo.test_strategy` names. The document SHALL hold four sections in this order: `## Kinds of test`, a table with the columns Kind, Runs against, Where, Catches, Misses and Costs; `## Outside systems`, a table with the columns System and Stand-in; `## Not tested`, a list with a reason on each line; and `## Criteria of a critical behaviour`, one line per criterion: `- <name>: <one sentence>`.

#### Scenario: The template holds the four sections
- **WHEN** the template of the kit, `examples/test-strategy.md`, is read
- **THEN** it holds the four sections in that order, the table of the kinds of test has the six columns, and the table of the outside systems has the two columns

#### Scenario: A criterion of the project
- **WHEN** a document holds the line `- destructive operation: a command that deletes resources outside the repo` under `## Criteria of a critical behaviour`
- **THEN** `destructive operation` is a criterion that a critical mark of the repo may take

### Requirement: The kit holds a template and eight worked examples
The kit SHALL hold the template `examples/test-strategy.md` and a worked example for each of eight kinds of repo under `examples/test-strategy/`: `web-service.md`, `infrastructure-as-code.md`, `configuration-language.md`, `agent-kit.md`, `library.md`, `command-line-tool.md`, `frontend-app.md` and `data-pipeline.md`. Each example SHALL hold the four sections of the template in its order, the kinds of test in the six columns, and plain lines with no quote and no link.

#### Scenario: Eight examples in the form of the template
- **WHEN** the files under `examples/test-strategy/` are read
- **THEN** there are the eight files, and each holds the four sections in the order of the template, a table of the kinds of test with the six columns, no link and no quote

### Requirement: The template names the candidates of a criterion of the project
The template SHALL name five candidates for a criterion of the project: an irreversible or destructive operation, availability, safety, privacy, and accessibility for a repo with a user interface. It SHALL say that a repo lists only the candidates that fit it.

#### Scenario: The candidates of the criteria
- **WHEN** the template is read
- **THEN** its section on the criteria names the five candidates, and says that a repo lists only those that fit it

### Requirement: Setup drafts the test strategy document
When a repo has no `repo.test_strategy`, setup SHALL offer to draft the document. It SHALL name the kind of the repo from its files and read the worked example of each kind that fits. It SHALL draft from the template and from the test folders, the fakes and the outside systems that the code calls, with the source file on each line, and SHALL propose a candidate criterion only where the repo shows it.

#### Scenario: The text of setup holds the draft
- **WHEN** the text of the setup skill is read
- **THEN** it names the template, the eight worked examples, the kind of the repo, and the source file on each line of the draft

#### Scenario: A mixed repo
- **WHEN** setup runs in a repo that holds a web service and its Terraform files
- **THEN** setup reads the worked examples of a web service and of infrastructure as code, and names both kinds when it shows the draft

### Requirement: Setup writes the document only on the owner's approval
Setup SHALL propose the path `docs/test-strategy.md`, which the owner may change, and SHALL show the draft with the kinds of repo that it read. It SHALL write the document and `repo.test_strategy` only when the owner approves the draft or a corrected one. When `repo.test_strategy` names a file that exists, setup SHALL draft nothing.

#### Scenario: The owner approves
- **WHEN** the owner approves the draft with the path `docs/test-strategy.md`
- **THEN** setup writes the document there and writes `repo.test_strategy: docs/test-strategy.md`

#### Scenario: The owner declines
- **WHEN** the owner declines the draft
- **THEN** setup writes no document and no `repo.test_strategy`

#### Scenario: A repo that has a document
- **WHEN** setup runs again in a repo whose `repo.test_strategy` names a file that exists
- **THEN** setup drafts nothing and leaves the file as it is

### Requirement: The Idea phase reads the test strategy document
Where `repo.test_strategy` names a document, the Idea phase SHALL read it at Architecture design: the seam map SHALL take the kinds of test and the stand-ins of the document where they fit a part, and a critical mark MAY take a criterion of the project from its last section. Where the repo has no document, the Idea phase SHALL work as it does without one.

#### Scenario: A seam row from the document
- **WHEN** the document names a real database in a container as the stand-in of the database, and a part of a change writes to the database
- **THEN** the seam row of that part names the real database in a container as its stand-in, or the record of the row in the log says why it differs

#### Scenario: The text of the levels names the document
- **WHEN** the text of the levels of the Idea phase is read
- **THEN** its level Architecture design names the test strategy document as what the seam map and the critical marks read

### Requirement: The test writer reads the test strategy document
Where `repo.test_strategy` names a document, the brief of the test writer SHALL name its path, so that the test writer takes the stand-ins and the kinds of test from it. Where the repo has no document, the brief SHALL name none.

#### Scenario: A repo with a document
- **WHEN** the session starts a test writer in a repo whose `repo.test_strategy` is `docs/test-strategy.md`
- **THEN** the brief names `docs/test-strategy.md` with the reason that it gives the stand-ins and the kinds of test

#### Scenario: A repo with no document
- **WHEN** the session starts a test writer in a repo with no `repo.test_strategy`
- **THEN** the brief names no test strategy document

### Requirement: The Idea phase proposes an edit when a change brings something new
At Architecture design, when a seam row or a critical mark needs what the document does not hold (a new outside system, kind of test or criterion), the session SHALL ask the owner one question per gap, all in one message, with the edit that it proposes. An accepted edit SHALL wait as a capture in `captures/` of the run folder with the document as its target, and the write stage SHALL write it in the plan commit. With no document, the session SHALL ask no such question.

#### Scenario: A change that adds a queue
- **WHEN** a change adds a part that sends to a message queue, and the document names no message queue under `## Outside systems`
- **THEN** the session asks the owner one question with a proposed row for the queue, and on a yes the plan commit holds that row in the document

#### Scenario: Two gaps in one change
- **WHEN** a change brings a new outside system and a new criterion
- **THEN** both questions stand in one message

#### Scenario: A critical mark that waits for a new criterion
- **WHEN** a critical mark needs a criterion that the document does not list, and the owner accepts the edit that adds the criterion
- **THEN** the mark waits until the write stage has written the edit into the document, and the write stage then adds the mark with `context-record add critical`

#### Scenario: A repo with no document
- **WHEN** a change brings a new outside system in a repo with no `repo.test_strategy`
- **THEN** the session asks no question on a document
