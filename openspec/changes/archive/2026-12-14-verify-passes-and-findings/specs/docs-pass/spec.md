## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Verify checks the docs
On every pass, a fresh docs reader SHALL read each doc that the diff of its pass touched, and each doc that names a thing that the diff changed: a command, a flag, a key, a file or a behaviour. It SHALL work from the four lists of the Docs section of the design. A sentence of such a doc that the change made false SHALL be a finding that names the doc and the line. The verify report SHALL list these findings under a source of their own.

#### Scenario: A doc still names a removed flag
- **WHEN** the diff removes a flag, and a doc that the diff did not touch still tells the reader to use it
- **THEN** the verify report holds a finding of the docs check that names that doc and the line

#### Scenario: The docs are true
- **WHEN** no doc of the repo holds a sentence that the change made false
- **THEN** the verify report lists the docs check with no finding
