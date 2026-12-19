## ADDED Requirements

### Requirement: Verify records each stage and opens each pass
The verify skill SHALL tell the session to run `context-send stage <stage name>` at the start of each stage of verify, in every pass. The stage Mechanical checks SHALL so open each pass with a stage opener in the thread of the run.

#### Scenario: The verify skill names the call at each stage
- **WHEN** the text of the verify skill is read
- **THEN** each of the five stages names `context-send stage` with its stage name

#### Scenario: A second pass opens
- **WHEN** a verify run starts its second pass after a fix round
- **THEN** the session runs `context-send stage "Mechanical checks"` again, and the thread of the run gets a second stage opener
