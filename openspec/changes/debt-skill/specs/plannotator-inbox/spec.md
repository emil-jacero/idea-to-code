## ADDED Requirements

### Requirement: The debt skill talks in a thread of its own
The debt skill is no run, and with Plannotator on it SHALL still talk to the owner in a thread: each run of the skill SHALL ask the name question of the Idea phase in the chat, start a thread with the picked name, and send its proposals, picks and reports there. The inbox skill SHALL hold this rule, beside the rule that setup, which is no run, asks in the chat.

#### Scenario: The debt skill starts a thread
- **WHEN** the owner invokes the debt skill with Plannotator on and picks the name `Findings tidy`
- **THEN** the Inbox holds an open thread named `Findings tidy`, and the proposals of tidy are messages of that thread

#### Scenario: Setup still asks in the chat
- **WHEN** setup asks the owner a question with Plannotator on
- **THEN** the question goes to the chat, and no thread is started

### Requirement: A run that a pick-up starts joins the skill's thread
A run of the flow that a pick-up of the debt skill starts SHALL take the name of the skill's thread as its run name, and SHALL join that thread when it sends with that name, so one piece of debt keeps one thread.

#### Scenario: A pick-up joins the thread
- **WHEN** a pick-up of the debt skill in the thread `Findings tidy` starts the Idea phase with that name
- **THEN** the questions of the Idea phase are messages of the thread `Findings tidy`, and the Inbox holds no second thread of that name
