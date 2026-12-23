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
- **THEN** the session shows the summary in the chat, with where the risk is, what differs from the plan, what is open and the parts of the change in this order, and asks the one question of the gate there

### Requirement: A session that starts Ship again finds the review that waits
A session that starts Ship SHALL read the last event of the step `ship` before it appends its own `started`. When that event holds the note of a final review that waits, the session SHALL ask what is unseen since the commit of the note, before it applies the result gate. With nothing unseen, the review SHALL wait as before, and the session SHALL send no second review. With a commit unseen, it SHALL send the reviews of the unseen commits, each in place of the waiting review of its kind.

#### Scenario: Ship starts again and nothing is unseen
- **WHEN** a session starts Ship for a change whose final review waits, and no commit follows the commit of the note
- **THEN** it sends no second review, and the review waits as before

#### Scenario: Ship starts again after a new commit
- **WHEN** a session starts Ship for a change whose final review waits, and a commit of code follows the commit of the note
- **THEN** it sends the owner the code review of the unseen commits, in place of the code review that waits, and a test review that waits stays open

### Requirement: The record of the result gate names the approved commit
The record of the result gate in `gates.json` SHALL hold a field `commit` whenever its outcome is `reviewed`: the full hash of the head that the newest approved reviews showed. A record with the outcome `off` or `skipped` SHALL hold no commit. A record with an outcome and no commit, written before this requirement, SHALL still count as an outcome.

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
The session SHALL never change code, a test or a doc on a comment and go on with no second look. An approval with comments SHALL cover the commit that the review showed and no more. After feedback, the next reviews SHALL show only what changed since the commit of the reviews before, unless the owner asks for the whole diff. Each comment and the change made for it SHALL stand in a section `## Your comments`, first in the overview of the review that holds the change.

#### Scenario: An approval with comments
- **WHEN** the owner approves the review at the head `H` and adds a comment that asks for a change
- **THEN** the approval covers `H`, the change is made as a finding, and Ship pushes only after the owner approved the review of the new commits

#### Scenario: A review after feedback
- **WHEN** the owner sent feedback on the review at the head `H1`, and the changes for it end at the head `H2`
- **THEN** the next reviews show the patches that `review --since H1` cuts, and the overview of each opens with the comments whose change it holds

#### Scenario: The owner asks for the whole diff again
- **WHEN** the owner asks for the whole diff after feedback
- **THEN** the next reviews show the patches that `review` cuts with no `--since`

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
The result record SHALL hold a list `approved` with the kinds, code, tests or docs, whose newest review the owner approved. A new review of a kind SHALL take that kind off the list, and a kind that a fix did not change SHALL keep its approval.

#### Scenario: One of three reviews approved
- **WHEN** the owner approves the code review at the head `H`, and the test and docs reviews wait
- **THEN** the result record holds `approved: [code]` and no outcome, and Ship pushes nothing

#### Scenario: A fix that changes the approved code
- **WHEN** the owner approved the code review at `H1`, and the fix for a comment on the test review changes one code file
- **THEN** the session sends a new code review of that fix, and the list `approved` holds no `code` until the owner approves it

### Requirement: A later review is cut into the same three reviews
A review after feedback, and a review of commits made after an approval, SHALL be cut into the code, test and docs reviews in the same way as the first, each sent only when it holds a file.

#### Scenario: A fix that changes code and a test
- **WHEN** the owner sent feedback on the code review at `H1`, and the fix changes one code file and one test file
- **THEN** the session sends a code review and a test review of what changed since `H1`, and no docs review

### Requirement: The gate passes when every kind is approved
The outcome `reviewed` and the commit SHALL be written when every kind that was sent is on the list `approved` and no review waits for a verdict. Until then the result record SHALL hold no outcome, except the outcome of an earlier approval with its commit.

#### Scenario: The last review approved
- **WHEN** the owner approves the docs review at `H`, and the code and test reviews at `H` are approved already
- **THEN** the result record holds the outcome `reviewed`, the commit `H` and `approved: [code, tests, docs]`

#### Scenario: A fix that leaves the approved code alone
- **WHEN** the owner approved the code and docs reviews at `H1` and sent feedback on the test review, and the fix that ends at `H2` changes one test file only
- **THEN** the session sends one test review, and when the owner approves it the record holds the outcome `reviewed`, the commit `H2` and `approved: [code, tests, docs]`
