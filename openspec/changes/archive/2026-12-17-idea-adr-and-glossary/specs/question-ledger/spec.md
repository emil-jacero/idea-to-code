## MODIFIED Requirements

### Requirement: Each owner answer holds its why
The answer of an entry settled by the owner SHALL hold a why, in the words of the owner. When the owner picked the recommended option with no note, the why SHALL be the reason of the recommendation, marked as taken from it. An owner answer with no why SHALL NOT be recorded. A multi-choice card is the exception: its answer holds the boxes that the owner ticked, and the note of the owner as its why when the owner wrote one.

#### Scenario: The owner explains the pick
- **WHEN** the owner answers a question and gives a reason
- **THEN** the answer of the entry holds that reason as its why

#### Scenario: The owner picks another option and gives no reason
- **WHEN** the owner picks an option that is not the recommended one and gives no reason
- **THEN** the agent asks for the why before it records the answer

### Requirement: A question holds its background, its pros and cons and its stakes
Each entry of the ledger that is a question put to the owner SHALL hold a background of one to three sentences, a pro and a con for each option (on a multi-choice card: the detail of a box), and, when the question stops the run or holds up work, its stakes and what it stops or holds up. A question block in the Inbox and a question in the chat SHALL be built from these fields. An entry written before these fields existed SHALL stay valid.

#### Scenario: A question with its background
- **WHEN** the Idea phase puts a question with two options to the owner
- **THEN** the entry holds the background, and a pro and a con for each of the two options, written before the question was shown

#### Scenario: An entry from before the fields
- **WHEN** the check of the ledger runs on a ledger whose settled entries hold no background
- **THEN** the check passes
