# fix-rounds Specification

## Purpose

Defines the fix rounds after verify: up to three rounds by the session, the owner after the third, the docs writer, and a finding that the owner keeps.

## Requirements

### Requirement: Verify runs up to three fix rounds by itself
When the report of a pass holds a finding, the session SHALL run a fix round and then the next pass, up to three rounds in a verify run. After the third round, each finding still open SHALL go to the owner as one question, and verify SHALL NOT pass before the answers. Verify SHALL NOT pass while a finding of the change is open, of the last pass or of an earlier pass.

#### Scenario: A finding that a round left open
- **WHEN** a round leaves a finding open, and the next pass records no finding
- **THEN** verify does not pass, and the finding goes to the next round, or to the owner after the third round

#### Scenario: A finding fixed in the second round
- **WHEN** the first round leaves one finding open, and the second round fixes it
- **THEN** the pass after the second round holds no finding, and verify passes

#### Scenario: A finding open after the third round
- **WHEN** a finding is still open in the pass after the third round
- **THEN** the session puts it to the owner as one question, and starts no fourth round before the answer

### Requirement: The owner's answer after the third round starts the next round
An answer that asks for a fix SHALL start the next round. An answer that keeps a finding SHALL close it with the outcome `kept`, and the finding SHALL get a debt entry that names its record.

#### Scenario: The owner asks for a fix
- **WHEN** the owner answers a finding after the third round with a fix
- **THEN** the session runs a fourth round for it, and then the next pass

#### Scenario: The owner keeps a finding
- **WHEN** the owner answers a finding after the third round with keep it
- **THEN** its record holds the outcome `kept`, and the debt log holds an open entry that names the record

### Requirement: A docs finding goes to a docs writer
A finding of the docs check, a finding of the two docs checks by machine, and a finding of the check `result_gate` whose place is a doc, SHALL take the route Docs and go to a fresh docs writer that works from the four lists of the Docs section of the design. The writers of a round SHALL work in this order: the test writer, the code writer, the docs writer; and the commits SHALL follow: tests, fix, docs, report.

#### Scenario: A stale sentence after a fix
- **WHEN** a pass holds a finding of the docs check
- **THEN** a fresh docs writer corrects it, and no code writer changes a doc in that round

#### Scenario: A round with tests, code and docs findings
- **WHEN** a round holds a Test first finding, a Fix finding and a docs finding
- **THEN** its commits are, in order, the tests commit, the fix commit, the docs commit and the commit of the report

#### Scenario: A comment of the owner on a doc
- **WHEN** the owner comments at the final review that a doc is wrong, and the session records it as a finding of the check `result_gate` whose place is that doc
- **THEN** the finding takes the route Docs, and a fresh docs writer corrects it

### Requirement: Each record of a round gets its route and its outcome
The session SHALL write the route of each finding of a round into its record before the writers start, and its outcome after the round. A change to code, tests or a doc that the owner asks for at the final review SHALL be a record of the kind `finding` of the last pass, with the check `result_gate`, that cites the owner's comment. A round that such a finding starts, and a round that a finding of the check `host_check` or `merge` starts, SHALL be a round of its own, outside the count of three.

#### Scenario: The routes of a round
- **WHEN** a round sorts one finding to Fix and one to the docs writer, and both are fixed
- **THEN** both records hold their route and the outcome `fixed`

#### Scenario: A change that the owner asks for at the result gate
- **WHEN** the owner asks for one change to the code at the final review after pass 2, and the round that it starts leaves the change open
- **THEN** the record tool holds it as a record of the kind `finding` of pass 2 with the check `result_gate`, and the report of pass 3 lists it under `## Open from earlier passes`

#### Scenario: A red check of the host
- **WHEN** a check of the host fails for the pull request, and the session records a finding of the check `host_check` with the name and the link of the check
- **THEN** the finding starts a round of its own, and the round does not count against the three rounds of the verify run

### Requirement: The commands run after the docs writer of a round
After the docs commit of a fix round, the session SHALL run the test command and the check command. When one of them fails, the session SHALL start a fresh docs writer once more, with the failure in its brief, and make the docs commit again. A failure that stays after that SHALL go to the owner as one question, with the output of the command, and the round SHALL write no report before the answer.

#### Scenario: A docs commit that breaks a test
- **WHEN** the test command fails after the docs commit of a round
- **THEN** a fresh docs writer starts once more with the failure in its brief, and the session makes the docs commit again

#### Scenario: A failure that stays after the second docs writer
- **WHEN** the test command still fails after the docs commit of the second docs writer
- **THEN** the owner gets one question with the output of the command, and the round writes no report before the answer

### Requirement: A finding of the check merge takes the route merge
A finding of the check `merge` SHALL take the route `merge`, in a round of its own outside the count of three. In that round the session SHALL start the merge of the default branch into the working branch, and one fresh writer SHALL resolve the conflicted files and change no other file. The session SHALL check that the writer changed no other file, run the whole suite and make one merge commit. The next pass of verify SHALL check the merge.

#### Scenario: A conflict is resolved
- **WHEN** the working branch conflicts with the default branch, and the session records a finding of the check `merge`
- **THEN** the session starts the merge, one fresh writer resolves the conflicted files, the whole suite passes, and the session makes one merge commit

#### Scenario: The writer changed another file
- **WHEN** the writer of a merge round changed a file that the merge did not list as conflicted
- **THEN** the session finds it in its check, and the round does not commit that change

#### Scenario: The suite fails after the merge
- **WHEN** the whole suite fails after the merge is resolved
- **THEN** the owner gets one question with the output of the command, as for a failure that stays in a round, and the round makes no merge commit before the answer

#### Scenario: A merge round does not count
- **WHEN** a finding of the check `merge` starts a round after three rounds of the verify run
- **THEN** the round runs, and the count of three is not changed by it

### Requirement: A fix round ends with one short message
When a fix round ends, the session SHALL send one short message to the thread of the run: what the round fixed, what stays open and what comes next, with `build-report.md` attached, whose `## Fix round` section holds the full report of the round. With Plannotator off the message SHALL go to the chat.

#### Scenario: A round that fixed two findings
- **WHEN** a fix round of a run with Plannotator on has fixed two findings and left none open
- **THEN** the thread of the run gets one short message that says that two findings are fixed, that none stays open and that the next pass follows, with `build-report.md` attached

#### Scenario: A round with Plannotator off
- **WHEN** a fix round ends in a repo with `global.plannotator: off`
- **THEN** the chat gets the same short message, and the session names the path of `build-report.md`
