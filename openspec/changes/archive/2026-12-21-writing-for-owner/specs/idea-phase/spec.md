# Spec Delta

## ADDED Requirements

### Requirement: A plan of more than eight slices is proposed as parts
When the cut of the stage Slices and tests gives more than eight slices, the session SHALL propose to the owner, as one question before the write stage, to cut the run into parts, each a change with its own pull request, and SHALL name the slices of each part. The owner picks: the parts, or one change with all its slices. A cut of eight slices or fewer SHALL ask nothing.

#### Scenario: A cut of nine slices
- **WHEN** the cut of a change gives nine slices
- **THEN** the session asks the owner one question that proposes parts, with the slices of each part, and writes no change folder before the answer

#### Scenario: The owner keeps one change
- **WHEN** the owner answers that the nine slices stay one change
- **THEN** the session writes the plan with its nine slices and asks no second time

#### Scenario: A cut of eight slices
- **WHEN** the cut of a change gives eight slices
- **THEN** the session asks nothing on parts and goes on to the write stage

### Requirement: The pick of a waiting run has one home and goes in the chat
The rule that asks the owner which run to take, when the Idea command starts with no input and several runs wait for the write stage, SHALL stand once, in the file of the run folder of the grilling skill, and the idea skill SHALL point at it. The question SHALL go to the chat, because no run and so no thread is picked yet, and it SHALL get no `question` record.

#### Scenario: Several runs wait for the write stage
- **WHEN** the Idea command starts with no input and two runs wait for the write stage
- **THEN** the session asks the owner in the chat one question that lists the two runs, sends no message to a thread for it, and writes no record of it
