## ADDED Requirements

### Requirement: A pass shows its explained file to the owner
After each pass, and before its verdict, the session SHALL print the explained file of the pass with the record tool and show it to the owner word for word: with Plannotator on, as a file attached to one short message in the thread of the run, which says how many findings the pass holds and what comes next; with Plannotator off, as text in its reply. The session SHALL change no word of the file.

#### Scenario: A pass with findings
- **WHEN** a pass of a run with Plannotator on ends with two findings
- **THEN** the thread of the run gets one short message that names the pass and its two findings, with the explained file of the pass attached, and the chat gets one line that names the thread

#### Scenario: A pass with no finding
- **WHEN** a pass of a run with Plannotator on ends with no finding
- **THEN** the thread of the run still gets the message with the explained file attached, before the verdict

#### Scenario: A pass with Plannotator off
- **WHEN** a pass ends in a repo with `global.plannotator: off`
- **THEN** the session shows the explained file as text in its reply, word for word

### Requirement: Each caller that records a finding gives its plain explanation
The part that every brief of a sub-agent of a pass shares SHALL tell it to give a plain explanation with each finding, lead and item outside the change: what is wrong and why it matters, in two to four sentences, for a junior developer who has not seen the code. Ship, for a finding of the check `merge` or `host_check`, and the session, for a finding of the check `result_gate`, SHALL give one too.

#### Scenario: A reader records a finding
- **WHEN** a reader of a pass records a finding
- **THEN** its call of the record tool gives a plain explanation of two to four sentences, as its brief says

#### Scenario: A reader records a lead
- **WHEN** a reader of a pass records a lead or an item outside the change
- **THEN** its call of the record tool gives a plain explanation too, as its brief says

#### Scenario: The mechanical sub-agent records a finding
- **WHEN** the mechanical sub-agent records a finding for a failed check
- **THEN** its call of the record tool gives a plain explanation, as the same part of its brief says

#### Scenario: Ship records a conflict
- **WHEN** Ship records a finding of the check `merge` for a conflict with the default branch
- **THEN** its call of the record tool gives a plain explanation that names what conflicts and what the merge round does

#### Scenario: The owner asks for a change at the final review
- **WHEN** the session records a finding of the check `result_gate` for a comment of the owner
- **THEN** its call of the record tool gives a plain explanation that says what the owner asked for
