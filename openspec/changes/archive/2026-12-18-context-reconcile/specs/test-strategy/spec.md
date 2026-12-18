## MODIFIED Requirements

### Requirement: The Idea phase reads the test strategy document
Where `repo.test_strategy` names a document, the Idea phase SHALL read it at Architecture design: the seam map SHALL take the kinds of test and the stand-ins of the document where they fit a part, and a critical mark MAY take a criterion of the project from its last section. Where the repo has no document, the Idea phase SHALL work as it does without one.

#### Scenario: A seam row from the document
- **WHEN** the document names a real database in a container as the stand-in of the database, and a part of a change writes to the database
- **THEN** the seam row of that part names the real database in a container as its stand-in, or the record of the row in the log says why it differs

#### Scenario: The text of the levels names the document
- **WHEN** the text of the levels of the Idea phase is read
- **THEN** its level Architecture design names the test strategy document as what the seam map and the critical marks read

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
