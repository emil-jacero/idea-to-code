## MODIFIED Requirements

### Requirement: The box keeps its place at Ship and is not counted
At Ship, the session SHALL write the body for the built diff with the box first, as at the draft. The words of the box SHALL NOT count toward the word number of the body.

#### Scenario: Ship rewrites the body
- **WHEN** Ship updates the body of the draft for the built diff
- **THEN** the body still starts with the same box

#### Scenario: The word count
- **WHEN** the session counts the prose words of a body against the word number
- **THEN** the words of the box are not counted

## ADDED Requirements

### Requirement: The word number of a body is an indicator
The word number of a body, `repo.rules.pull_request.word_cap` with the default 250, SHALL be an indicator and no hard rule. Code blocks and the box of the run SHALL NOT be counted. When a body is over the number, the session SHALL say so in its report, with the count, and SHALL go on. The key SHALL keep its name, its type and its default.

#### Scenario: A body over the number
- **WHEN** the session writes a body of 310 prose words in a repo whose word number is 250
- **THEN** its report says that the body is over the number, with the count of 310, and the session goes on

#### Scenario: Code and the box are not counted
- **WHEN** a body holds 200 prose words, a code block of 80 words and the box of the run
- **THEN** the count of the body is 200, and the session says nothing about the number

### Requirement: Ship writes the body from the built work
At Ship, the session SHALL write the body by the template of the `idea-to-code:pr` skill, from the built diff, the build report and the verify report, apart from the review.

#### Scenario: The body at Ship
- **WHEN** Ship updates the body of the draft pull request
- **THEN** the body follows the template of the `idea-to-code:pr` skill and tells what the built diff does, as the build report and the verify report show it
