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
On every pass, a fresh docs reader SHALL read each doc that the diff of its pass touched, and each doc that names a thing that the diff changed: a command, a flag, a key, a file or a behaviour. It SHALL work from the four lists of the Docs section of the design. A sentence of such a doc that the change made false SHALL be a finding that names the doc and the line. The verify report SHALL list these findings under a source of their own.

#### Scenario: A doc still names a removed flag
- **WHEN** the diff removes a flag, and a doc that the diff did not touch still tells the reader to use it
- **THEN** the verify report holds a finding of the docs check that names that doc and the line

#### Scenario: The docs are true
- **WHEN** no doc of the repo holds a sentence that the change made false
- **THEN** the verify report lists the docs check with no finding

### Requirement: Verify finds a retired name and a link to a removed doc by machine
On every pass, the record tool SHALL search each living doc for each name of the list Retired of the Docs section of the design, and for each link to a doc of the list Removed or to a doc that the diff deletes. Each hit SHALL be a finding that names the doc and the line. A living doc is a tracked text file of the repo, except the archive of changes, the ADR folder, the changelog, the change folder, a main spec that a delta names, and a match of `repo.commands.test_files`.

#### Scenario: A retired name in a living doc
- **WHEN** the list Retired holds `Repo checks`, and `docs/reference/verify.md` still holds those words on line 53
- **THEN** the report holds a finding that names `docs/reference/verify.md`, line 53 and the retired name

#### Scenario: A link to a removed doc
- **WHEN** the diff deletes a doc, and the README still links to it
- **THEN** the report holds a finding that names the README, the line and the removed doc

#### Scenario: A retired name in a record
- **WHEN** a retired name stands only in the archive of changes, the ADR folder, the changelog or the change folder
- **THEN** the docs checks by machine find nothing

#### Scenario: A retired name in a main spec with a delta
- **WHEN** a retired name stands in a main spec that a delta of the change modifies
- **THEN** the docs checks by machine find nothing in that spec, and still read every other main spec

#### Scenario: A design with no Docs section
- **WHEN** the docs checks by machine run on a change whose design holds no `## Docs` section
- **THEN** they refuse with exit 2 and name the missing section

#### Scenario: A retired name in a test file
- **WHEN** `repo.commands.test_files` holds `maintainer/test_*.py`, and `maintainer/test_runner.py` names a retired name as the text of a test
- **THEN** the docs checks by machine find nothing in that file, and still read every other living doc

#### Scenario: A repo with no test-file patterns
- **WHEN** `i2c.yaml` names no `repo.commands.test_files`
- **THEN** the docs checks by machine skip no file as a test file

#### Scenario: A change with no Docs section at verify
- **WHEN** the docs checks by machine refuse with exit 2 at verify, because the change folder holds no `design.md` or its design holds no `## Docs` section
- **THEN** the mechanical sub-agent records no finding of the checks `retired_name` and `removed_link`, marks both with a note that quotes the refusal line, and goes on with its next check

#### Scenario: A file that is no text
- **WHEN** a tracked file holds a NUL byte or does not read as UTF-8
- **THEN** the docs checks by machine skip it
