## MODIFIED Requirements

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

## ADDED Requirements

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
