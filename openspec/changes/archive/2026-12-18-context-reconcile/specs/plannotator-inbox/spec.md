## MODIFIED Requirements

### Requirement: One name for a run's thread, folder and card
The thread of a run SHALL carry the run name, a short title with no project part. The run folder SHALL carry its kebab form, and the Board card the title. The session SHALL record the thread as a `thread` event in the run's log when it creates or joins it. A thread that the owner started SHALL keep a name that passes the name check. The thread SHALL keep its name when the write stage writes the change. With Plannotator on, the Idea phase SHALL create the thread before it makes the run folder.

#### Scenario: The Idea phase starts a thread
- **WHEN** the Idea phase starts the run named `Upload retries` in the project `shop` with Plannotator on
- **THEN** the Inbox holds a thread named `Upload retries`, the run folder is `upload-retries`, and the Board holds a card of that run linked to it
- **AND** the log of the run holds an `event` of the kind `thread` with that name and its id

#### Scenario: The owner started the thread
- **WHEN** the owner starts a new thread named `Upload retries` to a session that starts a run
- **THEN** the thread keeps the name `Upload retries`, and the run folder is `upload-retries`

#### Scenario: The name does not hold
- **WHEN** the thread that the owner started still has no name after the first reply
- **THEN** the session renames it to the run name with the rename command of the Inbox

#### Scenario: The run is renamed in the write stage
- **WHEN** the write stage writes the change of the run `Upload retries`
- **THEN** the change, the branch and the run folder are `upload-retries`, and the thread is still named `Upload retries`

### Requirement: The form of a multi-choice card
A question of several picks that a run puts to the owner SHALL be one `:::question-multi` block that `context-print cards` printed: the question, a background of one to three sentences, each box as a plain label with its detail, a last box `None of these`, one `Recommended:` line that names each recommended label, a `Why:` line, and a `Stakes:` line with each `Stopped:` or `Holds up:` line. It SHALL hold no `Pros:` or `Cons:` line, and no mark of the recommendation in a label.

#### Scenario: A built multi-choice card
- **WHEN** the session sends a card with three boxes, the first and the third of them recommended
- **THEN** the block is a `:::question-multi` block with four plain labels, the last of them `None of these`, and one `Recommended:` line that names the first and the third label
