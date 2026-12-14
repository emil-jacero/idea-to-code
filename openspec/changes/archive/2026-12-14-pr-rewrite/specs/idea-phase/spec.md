## ADDED Requirements

### Requirement: The owner may give the name of a run
The name of a run SHALL be optional in the input of the Idea phase. When the owner's words give a name for a new idea, the session SHALL take it. When they give none, or give one that the name check refuses, the session SHALL ask one question in the chat before it creates the thread, with three names from the idea that each pass the name check with `--new`. With Plannotator on, the session SHALL then create the thread with the picked name, and ask again when Plannotator refuses it as taken.

#### Scenario: The owner gives a name
- **WHEN** the owner types `/idea-to-code:idea` with an idea and the words `call it PR Rewrite`
- **THEN** the session asks no name question, and the thread is named `PR Rewrite`

#### Scenario: The owner gives no name
- **WHEN** the owner types `/idea-to-code:idea` with an idea and no name
- **THEN** the first question of the session, in the chat and before any thread exists, offers three names, each of at most 3 words and 24 characters
- **AND** the thread is created only after the owner picks one, and takes that name

#### Scenario: A name over the limit
- **WHEN** the owner gives the name `Upload retries with backoff`, which has four words
- **THEN** the session asks the name question, and its background says that a name has at most 3 words

#### Scenario: The thread name is taken
- **WHEN** Plannotator refuses to create the thread `Upload retries` because another thread holds that name
- **THEN** the session asks the name question again, with three new names, and creates no thread before the owner picks one
- **AND** no run folder exists until the thread with the picked name is created

### Requirement: The change takes the run name
The write stage SHALL give the change the kebab form of the run name, so the change, its branch and the run folder carry one name. Only when the run is cut into several changes SHALL each change take a name of its own, and the session SHALL record the part of each change with the ledger tool in the run folder of that change.

#### Scenario: A run of one change
- **WHEN** the write stage writes the one change of the run named `PR Rewrite`
- **THEN** the change folder and the branch are `pr-rewrite`, and the run folder is not renamed

#### Scenario: A run cut into several changes
- **WHEN** a run is cut into six changes
- **THEN** the `run.yaml` of each change holds its part, its number of 6 and the change before it

## MODIFIED Requirements

### Requirement: The name of a change is checked when the run takes it
Before it creates the run folder, the Idea phase SHALL check the name of the run with the name check of the ledger tool, with `--new`. When an active change or a branch holds the name and the input did not name that change, it SHALL ask the owner one question before any write: refine that change, or take a new name. A name that changes later SHALL be checked in the same way. The write stage SHALL ask no question on the name.

#### Scenario: The name is taken by an active change
- **WHEN** the owner types `/idea-to-code:idea` with an idea, and the name that the session takes for it is the name of an active change folder
- **THEN** the session asks one question, refine that change or take a new name, and writes no run folder before the answer

#### Scenario: The name is free
- **WHEN** no change folder, no branch and no run folder holds the kebab form of the name of the run, and the name is within its limit
- **THEN** the session creates the run folder and asks no question on the name

#### Scenario: The write stage asks no name question
- **WHEN** the write stage creates the branch of a change whose name was checked at Intake
- **THEN** it asks the owner nothing on the name
