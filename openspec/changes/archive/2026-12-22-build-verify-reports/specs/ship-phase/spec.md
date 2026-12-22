## MODIFIED Requirements

### Requirement: The result gate starts when the report of the pass is shown where a report goes
The result gate SHALL start only when the explained file of the pass that passed has been shown to the owner where a report of a run goes: with Plannotator on, in the thread of the run, as a file attached to a message, with the summary file of each slice attached beside it; with Plannotator off, as text in the reply of the session. With Plannotator on, the session SHALL put no copy of the file into the chat for the gate.

#### Scenario: The report went to the thread
- **WHEN** Ship reaches the result gate with Plannotator on, and the explained file of the pass that passed went to the thread of the run as an attached file
- **THEN** the gate starts, and the chat holds one line that names the thread and no copy of the file

#### Scenario: The report with Plannotator off
- **WHEN** Ship reaches the result gate with Plannotator off
- **THEN** the gate starts only after the session has shown the explained file as text in its reply

#### Scenario: The summaries of the slices are attached
- **WHEN** Ship shows the explained file of the last pass for a change whose folder holds three slice summaries, with Plannotator on
- **THEN** the message that attaches the explained file attaches the three summary files too
