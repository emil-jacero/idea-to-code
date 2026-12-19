# Spec Delta

## ADDED Requirements

### Requirement: The result gate starts when the report of the pass is shown where a report goes
The result gate SHALL start only when the report of the pass that passed has been shown to the owner where a report of a run goes: with Plannotator on, in the thread of the run, as a file attached to a message; with Plannotator off, as text in the reply of the session. With Plannotator on, the session SHALL put no copy of the report into the chat for the gate.

#### Scenario: The report went to the thread
- **WHEN** Ship reaches the result gate with Plannotator on, and the report of the pass that passed went to the thread of the run as an attached file
- **THEN** the gate starts, and the chat holds one line that names the thread and no copy of the report

#### Scenario: The report with Plannotator off
- **WHEN** Ship reaches the result gate with Plannotator off
- **THEN** the gate starts only after the session has shown the report as text in its reply
