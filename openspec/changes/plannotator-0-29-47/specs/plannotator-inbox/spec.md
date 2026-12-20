## ADDED Requirements

### Requirement: A kept build-or-park question gets no second message
When the session withdraws the build-or-park question of the plan gate in the message that closes the item of the review, and Plannotator keeps the question because the owner ticked a choice on it and did not send it, the message that closes the item SHALL still go. The question SHALL stay as the owner left it, and the session SHALL send no second message on it: the verdict of the review is the outcome of the gate.

#### Scenario: The owner ticked the build-or-park question and did not send it
- **WHEN** the owner ticks a choice on the build-or-park question, does not press Send, and approves the guided review of the plan
- **THEN** the message that closes the item goes, and the thread holds no open action item of the gate
- **AND** the build-or-park question keeps the tick of the owner, and the session sends no second message on it
