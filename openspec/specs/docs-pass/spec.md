# docs-pass Specification

## Purpose

Defines how the docs of a repo follow a change: a docs pass at the end of the build corrects them, and verify checks them. A doc here is a file of the repo that is written for a reader and is not run: a README, a file of a docs folder. A changelog that a release tool writes is no doc.

## Requirements

### Requirement: The build ends with a docs pass
After the code commit of the last slice and before the build report, the build SHALL start one fresh sub-agent, the docs writer. It SHALL read the diff of the working branch and the change folder, and SHALL correct each doc that the change made false or incomplete. It SHALL change no code and no test file. The build SHALL commit its work as one docs commit, and SHALL make no commit when no doc changed. The build report SHALL name the docs commit, or SHALL say that no doc changed.

#### Scenario: A change that alters documented behaviour
- **WHEN** a build has closed its last slice, and a README of the repo describes behaviour that the change replaced
- **THEN** the docs writer corrects that README
- **AND** the working branch holds one docs commit after the last code commit and before the commit of the build report

#### Scenario: No doc is touched by the change
- **WHEN** the docs writer finds no doc that the change made false or incomplete
- **THEN** the build makes no docs commit, and the build report says that no doc changed

#### Scenario: A doc that the plan forgot
- **WHEN** no task of the change names a doc that the change made false
- **THEN** the docs writer still corrects it

### Requirement: The docs pass leaves the checks green
After the docs pass, the build SHALL run the test command and the check command of the repo. When one fails, a fresh docs writer SHALL correct the docs once more. A failure that then stays SHALL go to the owner as one question, and the build SHALL write no build report before the answer.

#### Scenario: A docs test fails after the docs pass
- **WHEN** the test command fails after the docs commit, in a repo that tests its docs
- **THEN** a fresh docs writer corrects the docs, and the test command runs again

#### Scenario: The failure stays
- **WHEN** the test command still fails after the second docs writer
- **THEN** the build puts one question to the owner, and writes no build report before the answer

### Requirement: Verify checks the docs
Verify SHALL read each doc that the diff of the change touched, and each doc that names a thing that the diff changed: a command, a flag, a key, a file or a behaviour. A sentence of such a doc that the change made false SHALL be a finding that names the doc and the line. The verify report SHALL list these findings under a source of their own.

#### Scenario: A doc still names a removed flag
- **WHEN** the diff removes a flag, and a doc that the diff did not touch still tells the reader to use it
- **THEN** the verify report holds a finding of the docs check that names that doc and the line

#### Scenario: The docs are true
- **WHEN** no doc of the repo holds a sentence that the change made false
- **THEN** the verify report lists the docs check with no finding
