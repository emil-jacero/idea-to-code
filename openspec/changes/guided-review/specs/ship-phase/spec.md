## MODIFIED Requirements

### Requirement: The final review is the first stage of Ship
The stage Final review SHALL apply the result gate of the change, after it has shown the report of the last pass of verify. `repo.gates.result` SHALL stay the switch of the gate, and the owner's word SHALL still skip it for one change. The review SHALL keep the form of the result gate: with Plannotator on, up to three guided reviews with a verdict each; with Plannotator off, a summary and one question in the chat.

#### Scenario: The result gate is off
- **WHEN** `repo.gates.result` is `off`
- **THEN** Ship shows no review, records the outcome `off` with the source `i2c.yaml`, and goes on to the stage Push and checks

#### Scenario: The owner skips the gate for a change
- **WHEN** the owner says to skip the result gate for this change
- **THEN** Ship shows no review, records the outcome `skipped` with the source `owner`, and goes on

#### Scenario: The review waits for the owner
- **WHEN** Ship has sent the final review and the owner has not answered
- **THEN** Ship appends the event `stopped` with the note `final review at <commit>`, the card of the run stands in In review, and nothing but the plan commits is pushed

#### Scenario: Plannotator is off
- **WHEN** Ship reaches the final review with Plannotator off
- **THEN** the session shows the summary in the chat and asks the one question of the gate there

### Requirement: The record of the result gate names the approved commit
The record of the result gate in `gates.json` SHALL hold a field `commit` whenever its outcome is `reviewed`: the full hash of the head that the last approved reviews showed. A record with the outcome `off` or `skipped` SHALL hold no commit. A record with an outcome and no commit, written before this requirement, SHALL still count as an outcome.

#### Scenario: An approved review
- **WHEN** the owner approves the final review that showed the head `H`
- **THEN** the result record holds the outcome `reviewed`, the result `approve` and the commit `H` as a full hash

#### Scenario: A second approval
- **WHEN** the owner approved a review at `H1`, a fix followed, and the owner approves the review of the new commits at `H2`
- **THEN** the result record holds the commit `H2`

#### Scenario: A gate that is off
- **WHEN** the result gate is off
- **THEN** the result record holds `outcome` and `source` and no commit

### Requirement: A change after a review brings a review of the new commits
The session SHALL never change code, a test or a doc on a comment and go on with no second look. An approval with comments SHALL cover the commit that the review showed and no more. After feedback, the next reviews SHALL show only what changed since the commit of the reviews before, with each comment and the change made for it first in the overview of the review that holds the change, unless the owner asks for the whole diff.

#### Scenario: An approval with comments
- **WHEN** the owner approves the review at the head `H` and adds a comment that asks for a change
- **THEN** the approval covers `H`, the change is made as a finding, and Ship pushes only after the owner approved the review of the new commits

#### Scenario: A review after feedback
- **WHEN** the owner sent feedback on the review at the head `H1`, and the changes for it end at the head `H2`
- **THEN** the next review shows the diff that `unseen --since H1` gives, and its overview lists each comment with the change made for it

#### Scenario: The owner asks for the whole diff again
- **WHEN** the owner asks for the whole diff after feedback
- **THEN** the next review shows the diff of the working branch from the default branch

## ADDED Requirements

### Requirement: The final review sends up to three reviews in a fixed order
With Plannotator on, the final review SHALL send the code review, then the test review, then the docs review, each as a reply to the one before and each with its own verdict. A review whose patch holds no file SHALL NOT be sent, and the gate SHALL wait only for the reviews that were sent.

#### Scenario: Three reviews in their order
- **WHEN** Ship reaches the final review with Plannotator on, for a change that changed code, tests and docs
- **THEN** the session sends the code review, then the test review as a reply to it, then the docs review as a reply to that, and each takes its own verdict

#### Scenario: A change with no doc change
- **WHEN** the review cut of a change writes a code patch and a test patch and no docs patch
- **THEN** the session sends two reviews, and the gate waits for those two

### Requirement: The result record holds the approved reviews while the gate waits
While the gate waits for some of its reviews, the result record SHALL hold a list `approved` with the kinds that the owner approved at the head that the reviews showed, and no outcome. The outcome `reviewed` and the commit SHALL be written only when every review that was sent is approved at that head.

#### Scenario: One of three reviews approved
- **WHEN** the owner approves the code review at the head `H`, and the test and docs reviews wait
- **THEN** the result record holds `approved: [code]` and no outcome, and Ship pushes nothing

#### Scenario: The last review approved
- **WHEN** the owner approves the docs review at `H`, and the code and test reviews at `H` are approved already
- **THEN** the result record holds the outcome `reviewed`, the commit `H` and `approved: [code, tests, docs]`

### Requirement: A later review is cut into the same three reviews
A review after feedback, and a review of commits made after an approval, SHALL be cut into the code, test and docs reviews in the same way as the first, each sent only when it holds a file.

#### Scenario: A fix that changes code and a test
- **WHEN** the owner sent feedback on the code review at `H1`, and the fix changes one code file and one test file
- **THEN** the session sends a code review and a test review of what changed since `H1`, and no docs review
