## MODIFIED Requirements

### Requirement: The skill holds one form for each kind of message, and the length
The file `MESSAGES.md` of the skill SHALL hold one form for each kind of message of a run that a session words itself: the words of a stage opener, a report with its attached file, the words before a round, an answer to a question of the owner, a message that says what the run waits for, the hand-over of a build and the message at the end of a fix round. Each form SHALL open with one line that says what the message is and whether it asks something.

#### Scenario: A form opens with what the message is
- **WHEN** a session writes a message that reports a result and asks nothing
- **THEN** by the form of the file its first line says what the message is and that nothing is asked

#### Scenario: The hand-over of a build has three lines
- **WHEN** the form of the hand-over of a build is read
- **THEN** it holds three lines after its first line: what was built, the docs and the tests, and what comes next, and it names `build-report.md` as the attached file
