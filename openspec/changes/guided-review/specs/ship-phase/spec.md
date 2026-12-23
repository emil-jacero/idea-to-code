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

### Requirement: The ship tool answers by its exit code
Each command of the ship tool SHALL answer by its exit code: 0 for yes, 1 for no, 3 for checks that still run, and 2 for a refusal or a failure of git or of `gh`, with one line on standard error that starts with `ship:` and nothing on standard output. The tool SHALL change no file of the repo, nothing of the index and no branch. It SHALL write only the fetch of `merge`, the files of `review` in the folder `--out` outside the repo, and the git objects that its commands add to the object store.

#### Scenario: A refusal
- **WHEN** `unseen` runs with neither `--change` nor `--since`
- **THEN** it exits 2, prints one line on standard error that starts with `ship:`, and prints nothing on standard output

#### Scenario: A branch that the repo does not hold
- **WHEN** `merge --base <branch>` names a branch that the repo and its remote do not hold
- **THEN** it exits 2 with one line on standard error that starts with `ship:`

#### Scenario: The host program fails
- **WHEN** `gh` leaves with an error while `checks` asks it
- **THEN** `checks` exits 2 with one line on standard error that starts with `ship:` and names the error of `gh`

#### Scenario: The tool leaves the repo as it was
- **WHEN** `verified`, `unseen` and `merge` have run in a repo with a change in its working tree
- **THEN** the working tree, the index and the head are as they were before

#### Scenario: The review cut writes only outside the repo
- **WHEN** `review` has cut a built change into the folder `--out`, in a repo with a change in its working tree
- **THEN** the working tree, the index, the head and the branches are as they were before, and the patches stand in that folder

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
The result record SHALL hold a list `approved` with the kinds, code, tests or docs, whose newest review the owner approved. A new review of a kind SHALL take that kind off the list, and a kind that a fix did not change SHALL keep its approval. After each write of the record, before the first review and at each verdict, the session SHALL commit `gates.json` in a commit of its own.

#### Scenario: One of three reviews approved
- **WHEN** the owner approves the code review at the head `H`, and the test and docs reviews wait
- **THEN** the result record holds `approved: [code]` and no outcome, and Ship pushes nothing

#### Scenario: A fix that changes the approved code
- **WHEN** the owner approved the code review at `H1`, and the fix for a comment on the test review changes one code file
- **THEN** the session sends a new code review of that fix, and the list `approved` holds no `code` until the owner approves it

#### Scenario: A verdict is saved when it arrives
- **WHEN** the owner approves the code review while the test review waits
- **THEN** the session writes the approval into the result record and makes one commit that holds only `gates.json`, so a new session finds the approval

### Requirement: A later review is cut into the same three reviews
A review after feedback, and a review of commits made after an approval, SHALL be cut into the code, test and docs reviews in the same way as the first, each sent only when it holds a file. When the new code patch holds only record files of the change folder, the code review stands approved and another review is sent, the session SHALL send no code review: the approval SHALL stay, and the message before the reviews SHALL name each of those files and what changed in it.

#### Scenario: A fix that changes code and a test
- **WHEN** the owner sent feedback on the code review at `H1`, and the fix changes one code file and one test file
- **THEN** the session sends a code review and a test review of what changed since `H1`, and no docs review

#### Scenario: A fix that changes a test and the records
- **WHEN** the owner approved the code review and sent feedback on the test review, and the fix changes one test file, `build-report.md` and `findings.yaml` of the change
- **THEN** the session sends one test review, `approved` still holds `code`, and the message before the review names the two record files and what changed in each

### Requirement: The gate passes when every kind is approved
The outcome `reviewed` and the commit SHALL be written when every kind that was sent is on the list `approved` and no review waits for a verdict. Until then the result record SHALL hold no outcome, except the outcome of an earlier approval with its commit.

#### Scenario: The last review approved
- **WHEN** the owner approves the docs review at `H`, and the code and test reviews at `H` are approved already
- **THEN** the result record holds the outcome `reviewed`, the commit `H` and `approved: [code, tests, docs]`

#### Scenario: A fix that leaves the approved code alone
- **WHEN** the owner approved the code and docs reviews at `H1` and sent feedback on the test review, and the fix that ends at `H2` changes one test file only
- **THEN** the session sends one test review, and when the owner approves it the record holds the outcome `reviewed`, the commit `H2` and `approved: [code, tests, docs]`

### Requirement: The comments of a verdict wait for every verdict
The session SHALL start no change for a comment on a review of the final review while another review that was sent waits for its verdict. When every review that was sent has its verdict, one fix round SHALL serve all the comments.

#### Scenario: Feedback on one of three reviews
- **WHEN** the owner sends feedback on the code review, and the test and docs reviews still wait
- **THEN** the session records the verdict, closes the item of the code review and starts no fix, and the fix round starts after the last of the three verdicts

### Requirement: The owner settles a review that gets no new version
When a kind has no approval, no review of it waits and the next cut holds no patch of it, the session SHALL ask the owner in one question whether the last review of that kind now stands approved. Only a yes SHALL put the kind on the list `approved`; any other answer SHALL count as a comment on that review.

#### Scenario: Feedback that changes no file of its review
- **WHEN** the owner sent feedback on the docs review, and no doc changed after it
- **THEN** the session asks whether the docs review now stands approved, and the gate stays with no outcome until the owner answers

### Requirement: The final review stops when a review cannot be made
Ship SHALL stop, send no review, push nothing and show the owner the line of the tool when the review cut exits 2, or exits 1 for a first review. When a guide still has a fault as its writer hands it over, the session SHALL replace the writer once; when the guide of the second writer has a fault too, Ship SHALL stop in the same way and show those faults.

#### Scenario: The review cut refuses
- **WHEN** `review` exits 2 at the final review
- **THEN** Ship shows the line of the tool, records that it stopped, and sends and pushes nothing

#### Scenario: Two writers fail the check
- **WHEN** the guide of the test review fails the guide check, and the guide of the fresh writer that took its place fails it too
- **THEN** Ship shows the fault lines, records that it stopped, and sends none of the reviews
