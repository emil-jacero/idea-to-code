## MODIFIED Requirements

### Requirement: The messages of a run from its first step to its ready pull request
The session SHALL send one message with the slice summary when a slice of the build closes, one short message when a side step finishes, with its finding and its folder, a hand-over when a step ends, one when the run waits for the owner, one when the owner parks the change, and one when the run ends. A run at `run` SHALL end when the draft pull request is marked ready for review. With Plannotator on they SHALL go to the thread of the run; with Plannotator off, to the chat.

#### Scenario: A slice closes
- **WHEN** a slice of the build closes with its code commit in a run with Plannotator on
- **THEN** the thread of the run gets one message that names the slice and holds its summary, the slice diagram and the progress line

#### Scenario: A side step finishes
- **WHEN** a research run of the run reports
- **THEN** the thread of the run gets one short message with the finding and the folder of the research run

#### Scenario: A step ends
- **WHEN** a step ends, such as the Idea phase at its plan gate
- **THEN** the thread of the run gets a hand-over that names what follows

#### Scenario: The run waits
- **WHEN** the run stops for a question of the owner or a gate
- **THEN** the thread of the run gets one message that says what waits for the owner

#### Scenario: The owner parks the change
- **WHEN** the owner parks the change at the plan gate
- **THEN** the thread of the run gets one message that names the branch, the draft pull request and `/idea-to-code:build <change>`, and the card of the run leaves In review

#### Scenario: The run ends
- **WHEN** a run at `run` has marked its draft pull request ready for review
- **THEN** the thread of the run gets one message with the pull request, and the card of the run names it
