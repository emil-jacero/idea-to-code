# ship-phase Specification

## Purpose

Defines Ship, the last phase of the flow: its step command and four stages, the final review and the commit that an approval covers, the roads of a comment, the merge test, the wait for the checks of the host, and the ship tool that answers the questions of Ship.

## Requirements

### Requirement: Ship is a step command with four stages
The plugin SHALL hold a step command `/idea-to-code:ship <change>`. It SHALL make the checks of the start and select the change as verify does, append the event `started` of the step `ship`, and name the autonomy of the run in its first answer. Ship SHALL run in four stages, in this order and in one go at every value of the autonomy: Final review, Push and checks, Archive, Ready and merge.

#### Scenario: The owner starts Ship
- **WHEN** the owner types `/idea-to-code:ship <change>` in a repo that is set up
- **THEN** the command makes the checks of the start, says which change it uses, appends the event `started` of the step `ship`, and names the autonomy of the run

#### Scenario: The stages run in their order
- **WHEN** Ship runs on a change that verify passed, the owner approves the final review, and the checks of the host are green
- **THEN** the session applies the result gate, then pushes and waits for the checks, then archives, then marks the draft ready, in that order and with no stop between two stages

### Requirement: Ship takes in only a change that verify passed
Ship SHALL go on to the final review only when verify passed on what the working branch holds: the change has a pass, no finding of it is open, and no commit after the last pass changes a file outside the change folder. The ship tool SHALL answer this with `verified --change <name>`: exit 0 and `verified: pass <n>`, or exit 1 and one line that starts with `not verified:`. On exit 1, Ship SHALL name `/idea-to-code:verify <change>` and stop.

#### Scenario: A change that verify passed
- **WHEN** `verified` runs on a change whose last pass is pass 3 and whose findings are all closed
- **THEN** it prints `verified: pass 3` and exits 0

#### Scenario: A change with an open finding
- **WHEN** `verified` runs on a change that holds a finding with no outcome
- **THEN** it prints a line that starts with `not verified:` and names the id of the finding, and exits 1

#### Scenario: A change with no pass
- **WHEN** `verified` runs on a change that holds no record of a pass
- **THEN** it prints a line that starts with `not verified:` and says that the change has no pass, and exits 1

#### Scenario: A code commit after the last pass
- **WHEN** a commit after the last pass changes a file outside the change folder, and `verified` runs
- **THEN** it prints a line that starts with `not verified:` and names the commit and the file, and exits 1

#### Scenario: A commit of the change folder after the last pass
- **WHEN** the only commits after the last pass change files of the change folder, and `verified` runs
- **THEN** it exits 0

#### Scenario: Ship meets a change that is not verified
- **WHEN** Ship starts on a change for which `verified` exits 1
- **THEN** Ship shows the line of the tool, names `/idea-to-code:verify <change>`, appends `stopped`, and applies no gate and pushes nothing

### Requirement: Ship passes the text of a tool or of the owner as plain text
Where Ship puts a text that comes from a tool, from git, from the host or from the owner into a command, as in the note of a `stopped` event or the why of a finding, it SHALL pass that text in single quotes, with each single quote inside it escaped, and never in double quotes: inside double quotes a shell still runs backticks and `$(...)`.

#### Scenario: A file name that holds a command
- **WHEN** the line of `verified` names a committed file whose name holds `$(...)`, and Ship appends `stopped` with a note that holds the line
- **THEN** the note holds the name as text, and the shell of the session runs nothing from it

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

### Requirement: A review that the record holds as approved does not wait
A final review SHALL count as waiting only while the owner has not answered it. When the note of the last event of the step `ship` names the commit that the `result` record of `gates.json` holds as its approved commit, the owner has approved that review: no review SHALL wait, and the session SHALL go on as for a change that has its outcome.

#### Scenario: Ship starts again after the approval
- **WHEN** a session starts Ship for a change whose last event of the step `ship` holds the note of the final review at `H`, and the result record holds the outcome `reviewed` and the commit `H`
- **THEN** no review waits, and with nothing unseen since `H` the session shows no second review and goes on to the stage Push and checks

#### Scenario: Ship starts again while a later review waits
- **WHEN** the result record holds the commit `H1` of an approved review, and the last event of the step `ship` holds the note of the final review at a later head `H2`
- **THEN** the review at `H2` waits, and the session asks what is unseen since `H2`

### Requirement: A stop while a review waits keeps the note of the review
When a session that started Ship stops while a final review still waits, the event `stopped` SHALL hold the note of the review that waits, so that the next start finds it: when verify has not passed on the head, when the ship tool refuses, and when git fails. Ship SHALL show the line of the tool, send no review and push nothing.

#### Scenario: The tool fails while a review waits
- **WHEN** `unseen --since` exits 2 in a session that started Ship for a change whose final review waits
- **THEN** Ship shows the line of the tool, appends `stopped` with the note of the final review that waits, and sends no review

#### Scenario: A change is not verified while a review waits
- **WHEN** `verified` exits 1 in a session that started Ship for a change whose final review waits
- **THEN** Ship shows the line of the tool, names `/idea-to-code:verify <change>`, and appends `stopped` with the note of the final review that waits

### Requirement: The owner sees the final review for every change
Where the result gate is on, the owner SHALL see the final review for every change. The criteria of the result gate SHALL decide what the overview of the review puts first, and never whether the owner looks. A review that ran with no criterion SHALL be recorded with the outcome `reviewed`, the source `always` and an empty list of criteria.

#### Scenario: A change with no criterion
- **WHEN** Ship reaches the final review of a change for which no criterion of the result gate holds, and the gate is on
- **THEN** the owner still gets the review, and after the approval the record of the gate holds the outcome `reviewed`, the source `always` and an empty list of criteria

#### Scenario: A change with a criterion
- **WHEN** verify needed a fix round for the change
- **THEN** the overview of the review states first that a fix round ran, and the record holds the source `criteria` with `fix-round`

### Requirement: The overview lists the open leads
The overview of the final review, and the summary in the chat, SHALL list each open lead of the change with its entry in the debt log, and SHALL ask nothing about a lead. A lead SHALL stay in the debt log. A lead that the owner names in a comment or a reply, to have it fixed before the change ships, SHALL go back to verify as a finding.

#### Scenario: The overview lists the open leads
- **WHEN** the change has two open leads in the debt log
- **THEN** the overview lists both with their entries, and holds no question about them

#### Scenario: The owner names a lead
- **WHEN** the owner names one of the listed leads in a comment and asks to have it fixed before the change ships
- **THEN** the session writes one finding of the check `result_gate` at the place of the lead, and the change goes back to verify

### Requirement: An approval of the final review covers one commit
An approval of the final review SHALL cover one commit: the head that the review showed. Ship SHALL push, archive and mark ready only while nothing is unseen since that commit. The commit of the gate record, the archive commit of Ship, and a merge of the default branch that git made with no conflict SHALL need no new review. Every other commit SHALL bring a review of the new commits only.

#### Scenario: A commit follows the approved commit
- **WHEN** a commit after the approved commit changes one source file
- **THEN** `unseen --change` prints the path of that file and exits 1, and Ship shows the owner a review of that commit only before it pushes

#### Scenario: A change that has its outcome
- **WHEN** Ship starts again on a change whose result gate has an outcome and nothing is unseen
- **THEN** Ship shows no second review and goes on to the stage Push and checks

### Requirement: The ship tool says what is unseen since a commit
The ship tool SHALL answer what is unseen with `unseen --base <branch>` and either `--change <name>`, for the commit of the result record of the change, with `gates.json` of the change left out, or `--since <commit>`. It SHALL exit 0 with no output when nothing is unseen, and exit 1 with the path of each file that holds something unseen, or with `--patch` the patch in the form of `git diff`. What the default branch brought in a merge SHALL never count as unseen.

#### Scenario: Nothing follows the approved commit
- **WHEN** the head is the approved commit, and `unseen --change` runs
- **THEN** it prints nothing and exits 0

#### Scenario: Only the record of the gate follows
- **WHEN** the one commit after the approved commit changes only `gates.json` of the change
- **THEN** `unseen --change` prints nothing and exits 0

#### Scenario: A clean merge of the default branch follows
- **WHEN** a merge of the default branch that git made with no conflict follows the approved commit, and the default branch changed another file
- **THEN** `unseen --change` prints nothing and exits 0

#### Scenario: A merge with a resolution follows
- **WHEN** a merge of the default branch follows the approved commit, one file had a conflict that a writer resolved, and the default branch also changed a second file
- **THEN** `unseen --change` prints only the path of the resolved file and exits 1, and with `--patch` the patch holds the resolution and no line of the second file

#### Scenario: The local default branch is behind its remote
- **WHEN** the working branch merged the default branch from the remote with no conflict, and the local default branch is older than that merge
- **THEN** `unseen --change` prints nothing and exits 0

#### Scenario: Since a named commit
- **WHEN** `unseen --since <commit>` runs and one commit after that commit changes a file
- **THEN** it prints the path of that file and exits 1

#### Scenario: A record with no commit
- **WHEN** the result record of the change holds an outcome and no commit, as a record from before this requirement or a record with the outcome `off` or `skipped` does
- **THEN** `unseen --change` prints nothing on standard output, says on standard error that the record names no commit, and exits 0

#### Scenario: A change with no outcome of the gate
- **WHEN** `unseen --change` runs on a change whose `gates.json` holds no result record
- **THEN** it exits 2 with one line on standard error

#### Scenario: A source file changes after the approved commit
- **WHEN** a commit after the approved commit changes one source file, and `unseen --change` runs
- **THEN** it prints the path of that file and exits 1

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

### Requirement: A comment of the final review takes its road
Each comment of the owner at the final review SHALL take one of three roads. A comment that asks for a change to code, a test or a doc SHALL go back to verify as a finding of the check `result_gate`. A comment that adds or changes a requirement SHALL go back to the Idea phase as a refine of the built change. A requirement that the owner puts off SHALL become a card on the Board in To do, or with Plannotator off a line in the last report of Ship.

#### Scenario: A comment asks for a change to code
- **WHEN** the owner comments on a line of code at the final review and asks for a change
- **THEN** the session writes one finding of the check `result_gate` at that line, a fix round and the next pass of verify run, and after a passed verdict the owner gets a review of the new commits only

#### Scenario: A comment asks for a change to a doc
- **WHEN** the owner comments on a line of a doc and asks for a change
- **THEN** the session writes one finding of the check `result_gate` at that line, and the docs writer of the round corrects it

#### Scenario: A comment adds a requirement
- **WHEN** the owner asks at the final review for behaviour that no requirement of the change holds
- **THEN** Ship appends `stopped`, the Idea phase refines the built change, and the owner gets the plan gate on the changed plan before the new slice is built

#### Scenario: The owner puts a requirement off
- **WHEN** the owner answers "later" for a new requirement, with Plannotator on
- **THEN** the session creates a card on the Board in To do with a link to the thread of the run, and the change ships without the requirement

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

### Requirement: Ship tests the merge with the default branch
Before the push of the stage Push and checks, and again before the archive, Ship SHALL test whether the working branch merges with the default branch. A branch that is only behind SHALL need nothing more: Ship merges nothing into it. A conflict SHALL become one finding of the check `merge` and send the change back to verify, to the merge round, and the owner SHALL then review only the resolution.

#### Scenario: Ship meets a conflict
- **WHEN** `merge` exits 1 before the push
- **THEN** Ship writes one finding of the check `merge` that names the conflicted files, pushes nothing, and the merge round runs before the next final review

#### Scenario: Ship meets a branch that is only behind
- **WHEN** `merge` exits 0 with `behind 2` before the push
- **THEN** Ship merges nothing into the working branch and goes on to the push

### Requirement: The ship tool tests a merge and writes nothing
The ship tool SHALL answer with `merge --base <branch>`. It SHALL fetch the branch from the remote `origin` where the repo has that remote, and SHALL change no file of the working tree and nothing of the index. It SHALL print `merge: clean, behind <n>` and exit 0, or `merge: conflict` and each conflicted file on a line of its own and exit 1.

#### Scenario: The branch merges cleanly
- **WHEN** the default branch has not moved since the branch started, and `merge` runs
- **THEN** it prints `merge: clean, behind 0` and exits 0

#### Scenario: The branch is only behind
- **WHEN** the default branch gained two commits that change other files than the branch
- **THEN** `merge` prints `merge: clean, behind 2` and exits 0, and Ship pushes without a merge

#### Scenario: The branch has a conflict
- **WHEN** the default branch and the working branch changed the same line of one file
- **THEN** `merge` prints `merge: conflict` and the path of that file, exits 1, and leaves the working tree and the index as they were

#### Scenario: The default branch moved on the remote
- **WHEN** the conflicting commit is on the default branch of the remote and not on the local default branch
- **THEN** `merge` still prints `merge: conflict` and exits 1

### Requirement: Ship waits for the checks of the host
After the push, Ship SHALL wait for every check that the host reports for the pull request, the required ones and the others, before it archives. With green checks Ship SHALL go on. With no check Ship SHALL say so and go on. With a red check Ship SHALL write one finding of the check `host_check` for each failed check, with its name and its link, and send the change back to verify.

#### Scenario: Ship meets a red check
- **WHEN** `checks` exits 1 with `checks: red` after the push of the stage Push and checks
- **THEN** Ship writes one finding of the check `host_check` with the name and the link of the failed check, archives nothing, and the fix round and the next pass of verify run before the next final review

#### Scenario: Ship meets no check
- **WHEN** `checks` exits 0 with `checks: none` after the push
- **THEN** Ship says that the host reported no check, and goes on to the archive

### Requirement: Ship stops when the checks do not finish or cannot be read
While the ship tool answers that checks still run, Ship SHALL ask again, four times in all, and SHALL then append `stopped`, tell the owner and stop. In a repo whose host the tool cannot ask, Ship SHALL say so and ask the owner one question: whether the checks of the pull request are green. Before the archive, a conflict that the host reports SHALL be treated as a conflict with the default branch.

#### Scenario: The checks still run after four waits
- **WHEN** `checks` exits 3 four times in a row
- **THEN** Ship appends `stopped`, tells the owner which checks still run, and archives nothing

#### Scenario: A host that the tool cannot ask
- **WHEN** the session has no `gh` program, or the repo is on another host than GitHub
- **THEN** Ship says that it cannot read the checks and asks the owner whether they are green, as one question

#### Scenario: Ship meets a conflict on the host
- **WHEN** `checks` exits 1 with `checks: conflict` before the archive
- **THEN** Ship writes one finding of the check `merge`, as for a conflict that its own merge test finds

### Requirement: Ship stops when the pushed branch does not reach the host
When `checks` exits 2 and says that the branch is not pushed, Ship SHALL show the line of the tool, append `stopped` with a note that holds `not pushed`, and stop. It SHALL not ask the owner whether the checks are green, and after the archive it SHALL mark nothing ready.

#### Scenario: Ship meets a branch that is not pushed
- **WHEN** `checks` exits 2 with a line that says that the branch is not pushed
- **THEN** Ship shows the line, appends `stopped` and stops, and asks no question on the checks

### Requirement: The ship tool reads the checks of the host
The ship tool SHALL answer with `checks`, for the pull request given with `--pr <number>` or else for the pull request of the current branch. It SHALL ask the host through `gh` every `--every` seconds (15 when not given) for at most `--wait` seconds (480 when not given). It SHALL print one line for each check, with its bucket, its name and its link, and a last line that starts with `checks:`.

#### Scenario: One line for each check
- **WHEN** the host reports two checks, and `checks` runs
- **THEN** it prints two lines, each with the bucket, the name and the link of one check, and then one line that starts with `checks:`

### Requirement: The ship tool waits for the host to show the pushed head
The command `checks` SHALL answer only for the head of the local branch. While the host shows another head for the pull request, the tool SHALL keep asking every `--every` seconds, because a host can show the old head for a moment after a push. When the host still shows another head after `--wait` seconds, the tool SHALL exit 2 and say that the branch is not pushed.

#### Scenario: The pull request is behind the branch
- **WHEN** the head of the pull request on the host is still not the head of the local branch when the wait is over
- **THEN** `checks` exits 2 and says on standard error that the branch is not pushed

#### Scenario: The host shows the pushed head a moment later
- **WHEN** the host shows an older head of the pull request at the first ask, and the head of the local branch at a later ask within the wait
- **THEN** `checks` answers from the checks of that head, and refuses nothing

### Requirement: The settle time starts when the host shows the pushed head
The settle time of `checks` SHALL count from the first ask at which the host shows the head of the local branch, so that the host has the whole settle time to list the checks of that head.

#### Scenario: The pushed head shows late
- **WHEN** the host shows an older head of the pull request for longer than the settle time, and then the head of the local branch with no check
- **THEN** `checks` prints no `checks: none` before the settle time is over since the host first showed that head

### Requirement: The ship tool refuses a wait value that cannot work
The command `checks` SHALL refuse, with exit 2 and before it asks the host, a value of `--every` under one second, and a value of `--wait`, `--every` or `--settle` that is no whole number of seconds.

#### Scenario: No pause between two asks
- **WHEN** `checks --every 0` runs
- **THEN** it exits 2 with one line on standard error, and asks the host nothing

#### Scenario: A wait value that is no whole number
- **WHEN** `checks --wait 1.5` runs
- **THEN** it exits 2 with one line on standard error, and asks the host nothing

### Requirement: The last line of checks gives one of five answers
The last line SHALL be `checks: green` when every check passed or was skipped, `checks: none` when the host listed no check for `--settle` seconds (120 when not given), `checks: red` at the first check that failed, `checks: conflict` when the host says that the pull request does not merge, and `checks: running` when a check has not finished after the wait. The tool SHALL exit 0 for green and none, 1 for red and conflict, and 3 for running. A cancelled check SHALL count as running.

#### Scenario: Every check is green
- **WHEN** the host reports two checks for the head of the pull request and both passed
- **THEN** `checks` prints a line for each and `checks: green`, and exits 0

#### Scenario: A skipped check
- **WHEN** the host reports one check that passed and one that was skipped
- **THEN** `checks` prints `checks: green` and exits 0

#### Scenario: A check is red
- **WHEN** the host reports one check that failed while another still runs
- **THEN** `checks` prints the failed check with the bucket `fail` and its link, prints `checks: red`, and exits 1 without waiting for the other

#### Scenario: The host reports no check
- **WHEN** the host lists no check for the pull request during the settle time
- **THEN** `checks` prints `checks: none` and exits 0, and Ship says that the host reported no check and goes on to the archive

#### Scenario: The checks still run after the wait
- **WHEN** a check has not finished when the wait is over
- **THEN** `checks` prints `checks: running` and exits 3

#### Scenario: A cancelled check
- **WHEN** the host reports a cancelled check and no failed one
- **THEN** `checks` does not print `checks: red`, and prints `checks: running` when the check stays cancelled until the wait is over

#### Scenario: The host says that the pull request does not merge
- **WHEN** the host reports a conflict for the pull request
- **THEN** `checks` prints `checks: conflict` and exits 1, and before the archive Ship treats it as a conflict with the default branch

### Requirement: The wait bounds the settle time
When the wait is over before the settle time and the host has listed no check, the command `checks` SHALL print `checks: running` and exit 3. It SHALL print `checks: none` only when the host listed no check for the whole settle time.

#### Scenario: The wait is shorter than the settle time
- **WHEN** `checks --wait 1 --settle 4` runs, and the host lists no check
- **THEN** it prints `checks: running` and exits 3 when the wait is over, and prints no `checks: none`

### Requirement: Ship archives after the checks
Ship SHALL archive the change only after the checks of the pushed branch are green or absent. Before the archive it SHALL test the merge again and ask again that nothing is unseen since the approved commit. It SHALL archive with the repo's `openspec-archive-change` skill, make one archive commit, push it, and wait for the checks of that push. A red check of that push SHALL stop for the owner: Ship SHALL write no finding and start no round for it, because the change is archived.

#### Scenario: The archive follows the checks
- **WHEN** the checks of the pushed branch are green, the branch merges, and nothing is unseen
- **THEN** Ship archives the change, makes one archive commit, pushes it and waits for its checks

#### Scenario: Something is unseen before the archive
- **WHEN** a commit that the owner has not seen stands on the branch before the archive
- **THEN** Ship archives nothing and goes back to the start of the final review: it asks again whether verify passed on the head, and then shows the owner a review of the new commits

#### Scenario: A red check after the archive
- **WHEN** a check of the push of the archive commit is red
- **THEN** Ship marks nothing ready, appends `stopped`, and shows the owner the failed check with its link

### Requirement: A conflict after the archive stops for the owner
When the host reports after the archive that the pull request does not merge with the default branch, Ship SHALL mark nothing ready, append `stopped` and tell the owner, as for a red check of the archive push. It SHALL write no finding of the check `merge` and start no merge round, because the change is archived.

#### Scenario: A conflict after the archive
- **WHEN** `checks` exits 1 with `checks: conflict` for the push of the archive commit
- **THEN** Ship marks nothing ready, appends `stopped`, tells the owner and stops, and writes no finding

### Requirement: A stop after the archive names the ways on
A new start of Ship cannot take up a change whose folder is archived. When Ship stops after the archive commit, it SHALL tell the owner the two ways on: the owner tells the same session to go on, and it takes up the item of the stop again; or the owner marks the pull request ready by hand. A new start of Ship on an archived change SHALL stop at its first item and push nothing.

#### Scenario: The checks of the archive push still run
- **WHEN** `checks` exits 3 four times in a row for the push of the archive commit
- **THEN** Ship marks nothing ready, appends `stopped`, tells the owner which checks still run, and names the two ways on

#### Scenario: The owner tells the session to go on
- **WHEN** Ship stopped after the archive commit because checks still ran, and the owner tells the same session to go on
- **THEN** the session appends `started` of the step `ship` and waits for the checks of the archive push again

#### Scenario: A new session starts Ship on an archived change
- **WHEN** a new session starts Ship with the name of a change whose folder is archived
- **THEN** `verified` exits 2, and Ship shows the line of the tool, appends `stopped` and stops

### Requirement: The push of the archive commit needs no push check
Ship SHALL push the archive commit with no push check of the owner gate. The merge test and the question whether anything is unseen, which Ship asks before the archive, SHALL stand in its place: the archive moves the change folder that the push check reads, and the archive commit needs no new review.

#### Scenario: The archive commit is pushed
- **WHEN** Ship has made the archive commit, after a clean merge test and with nothing unseen
- **THEN** it pushes that commit with the lease push, and runs no push check of the owner gate for that push

### Requirement: Ship marks the draft ready and applies the merge rule
Ship SHALL mark the draft pull request ready for review only when the result gate has its outcome, the change is archived, the checks of the archive push are green or absent, and the head is still the archive commit. It SHALL then apply the merge rule of the repo, append the event `ended` of the step `ship`, and report the pull request. Where the merge rule lets the agent merge, the agent SHALL merge only when nothing is unseen since the approved commit.

#### Scenario: The draft is marked ready
- **WHEN** the checks of the archive push are green
- **THEN** Ship marks the draft ready for review, appends `ended` of the step `ship`, and gives the owner the link of the pull request

#### Scenario: The owner merges
- **WHEN** the merge rule of the repo is the default
- **THEN** Ship merges nothing and says that the owner merges

#### Scenario: The head moved after the archive
- **WHEN** a commit stands on the branch after the archive commit
- **THEN** Ship marks nothing ready and shows the owner that commit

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

### Requirement: The ship tool refuses a name that git or gh could read as an option
The ship tool SHALL pass each value to git and to `gh` as one argument, with no shell. It SHALL refuse, with exit 2 and before it runs git or `gh`, a change name that is no plain name (an empty value, `.`, `..`, a value with a path separator, an absolute path), a value of `--base` or of `--since` that starts with a dash, and a value of `--pr` that is no whole number.

#### Scenario: A change name that is no plain name
- **WHEN** `verified --change ../other` runs
- **THEN** it exits 2 with one line on standard error, and reads no file outside the change folders

#### Scenario: A base or a commit that starts with a dash
- **WHEN** `unseen --base main --since=--output=x` runs
- **THEN** it exits 2 with one line on standard error, and runs no git command with that value

#### Scenario: A pull request that is no number
- **WHEN** `checks --pr=--web` runs
- **THEN** it exits 2 with one line on standard error, and does not run `gh`

### Requirement: Ship records each stage and opens with a stage opener
The ship skill SHALL tell the session to run `context-send stage <stage name>` at the start of each of the four stages of Ship. The stage Final review SHALL so open Ship with a stage opener in the thread of the run, before the session submits the review.

#### Scenario: The ship skill names the call at each stage
- **WHEN** the text of the ship skill is read
- **THEN** each of the four stages names `context-send stage` with its stage name

#### Scenario: Ship opens before the review
- **WHEN** a session starts Ship on a change that verify passed, with Plannotator on
- **THEN** the thread of the run gets the stage opener of Ship before the guided review of the final review

### Requirement: The result gate starts when the report of the pass is shown where a report goes
The result gate SHALL start only when the explained file of the pass that passed has been shown to the owner where a report of a run goes: with Plannotator on, in the thread of the run, as a file attached to a message, with the summary file of each slice attached beside it; with Plannotator off, as text in the reply of the session. With Plannotator on, the session SHALL put no copy of the file into the chat for the gate.

#### Scenario: The report went to the thread
- **WHEN** Ship reaches the result gate with Plannotator on, and the explained file of the pass that passed went to the thread of the run as an attached file
- **THEN** the gate starts, and the chat holds one line that names the thread and no copy of the file

#### Scenario: The report with Plannotator off
- **WHEN** Ship reaches the result gate with Plannotator off
- **THEN** the gate starts only after the session has shown the explained file as text in its reply

#### Scenario: The summaries of the slices are attached
- **WHEN** Ship shows the explained file of the last pass for a change whose folder holds three slice summaries, with Plannotator on
- **THEN** the message that attaches the explained file attaches the three summary files too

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
