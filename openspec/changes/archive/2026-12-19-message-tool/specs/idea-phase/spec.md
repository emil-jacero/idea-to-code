## ADDED Requirements

### Requirement: The Idea phase records each stage and opens each design level
The Idea skill SHALL tell the session to run `context-send stage <stage name>` at the start of each of its eight stages, also on a refine and on a resume, for the stage that the session goes on with. Each of the four design levels SHALL so open with a stage opener in the thread of the run, and the session SHALL go on without waiting for an answer to it.

#### Scenario: The Idea skill names the call at each stage
- **WHEN** the text of the Idea skill, of its levels file and of its write file is read
- **THEN** each of the eight stages names `context-send stage` with its stage name as its first act

#### Scenario: A design level opens and stops nothing
- **WHEN** a session of the Idea phase starts Architecture design with Plannotator on
- **THEN** the thread of the run gets the stage opener of Architecture design, and the session asks its first question of the level without an answer to the opener
