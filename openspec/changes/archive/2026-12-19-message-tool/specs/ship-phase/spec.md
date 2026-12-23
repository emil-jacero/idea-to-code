## ADDED Requirements

### Requirement: Ship records each stage and opens with a stage opener
The ship skill SHALL tell the session to run `context-send stage <stage name>` at the start of each of the four stages of Ship. The stage Final review SHALL so open Ship with a stage opener in the thread of the run, before the session submits the review.

#### Scenario: The ship skill names the call at each stage
- **WHEN** the text of the ship skill is read
- **THEN** each of the four stages names `context-send stage` with its stage name

#### Scenario: Ship opens before the review
- **WHEN** a session starts Ship on a change that verify passed, with Plannotator on
- **THEN** the thread of the run gets the stage opener of Ship before the guided review of the final review
