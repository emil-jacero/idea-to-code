# verify-passes Specification

## Purpose

Defines how verify runs its checks: mechanical checks in full on every pass, one fresh reader for each reading check, full and scoped passes by a count, and the leads of the first pass.

## Requirements

### Requirement: The session starts one sub-agent for the mechanical checks and one reader per reading check
On every pass, the session SHALL start one fresh sub-agent for the mechanical checks and one fresh reader for each reading check, side by side. The session SHALL run no check itself. Each sub-agent SHALL record what it finds with the record tool, and SHALL mark its check as run.

#### Scenario: A pass starts its sub-agents
- **WHEN** a pass of verify starts
- **THEN** the session starts the mechanical sub-agent and one reader for each reading check of the pass, and runs no check itself

#### Scenario: The checks of each kind
- **WHEN** the text of the verify skill is read
- **THEN** it names as mechanical the test command, the check command, the slice check, the test lock, the examples of the docs, the two docs checks by machine, the `Scenario:` and `Fails when:` lines, the libraries and the answered past commits
- **AND** it names as reading checks the code review, the smell check, unasked work, the docs, the ADRs, the decisions, the verify rules of the repo, OpenSpec's comparison, and on the first pass the leads

### Requirement: A later pass reads the whole diff only after a full pass with many findings
The first pass SHALL read the whole diff of the change. A later pass SHALL be full when the last full pass recorded at least `repo.verify.full_pass_at` findings of the change, 3 when the key is absent. Otherwise it SHALL be scoped: its readers SHALL read only the commits since the last pass. A lead and an item outside the change SHALL NOT count.

#### Scenario: The first pass
- **WHEN** the first pass of a change starts
- **THEN** it is full, and its readers read the diff from the merge base of the default branch to `HEAD`

#### Scenario: A pass after a full pass with three findings
- **WHEN** the last full pass recorded three findings of the change, and a fix round has ended
- **THEN** the next pass is full

#### Scenario: A pass after a full pass with two findings
- **WHEN** the last full pass recorded two findings of the change and four leads, and a fix round has ended
- **THEN** the next pass is scoped, and its readers read only the commits after the last commit of the pass before

#### Scenario: A repo that sets its own count
- **WHEN** `i2c.yaml` holds `repo.verify.full_pass_at: 1`, and the last full pass recorded one finding of the change
- **THEN** the next pass is full

### Requirement: A scoped pass runs the mechanical checks in full
On a scoped pass, the mechanical sub-agent SHALL run each mechanical check on the whole change, as on a full pass.

#### Scenario: A scoped pass runs the test command
- **WHEN** a scoped pass starts
- **THEN** the mechanical sub-agent runs the test command and the two docs checks by machine on the whole change

### Requirement: The lead tools run once per change, on the first pass
Where `i2c.yaml` names `repo.commands.coverage` or `repo.commands.planted_bugs`, one lead reader SHALL run each named command through the runner on the first pass, with the base commit, and SHALL judge its output with the diff. Each changed line that no test ran and each planted bug that no test noticed, that the reader keeps, SHALL be a lead. The exit code of a lead tool SHALL decide nothing.

#### Scenario: The first pass of a repo with a coverage command
- **WHEN** the first pass runs in a repo whose `i2c.yaml` names `repo.commands.coverage`
- **THEN** the lead reader runs that command with the base commit as its last word, and records each line it keeps as a lead

#### Scenario: A later pass runs no lead tool
- **WHEN** the second pass of a change starts
- **THEN** no lead reader starts, and neither lead tool runs

#### Scenario: A repo with no lead tool
- **WHEN** `i2c.yaml` names neither `repo.commands.coverage` nor `repo.commands.planted_bugs`
- **THEN** no lead reader starts

#### Scenario: A lead tool that exits non-zero
- **WHEN** the planted-bug command exits 2 because some planted bugs went unnoticed
- **THEN** the exit code is no finding, and the lead reader judges the bugs that the command printed

### Requirement: Verify runs the examples of the docs on every pass
Where `i2c.yaml` names `repo.commands.doc_examples`, the mechanical sub-agent SHALL run it through the runner on every pass. A failure SHALL be a finding.

#### Scenario: A failing example of the docs
- **WHEN** the command of `repo.commands.doc_examples` exits 1
- **THEN** the report holds a finding of the check of the examples

#### Scenario: No command for the examples
- **WHEN** `i2c.yaml` names no `repo.commands.doc_examples`
- **THEN** the mechanical sub-agent runs no examples, and records no finding for them

### Requirement: The decisions reader holds the code to the decisions of the change
The decisions reader SHALL read the decisions of the change and the diff of its pass. Code that breaks an answer of the owner SHALL be a finding. Code that departs from a choice of the agent SHALL be a finding when no record of the log of the phase build or verify replaces that choice.

#### Scenario: Code that breaks an answer of the owner
- **WHEN** the owner answered that the runner adds the base as the last word, and the code puts the base in the middle of the command
- **THEN** the report holds a finding of the decisions check that cites that answer

#### Scenario: A departure with no entry
- **WHEN** the code stores its records in another file than the choice of the agent names, and no record of the log replaces that choice
- **THEN** the report holds a finding of the decisions check that cites that choice

#### Scenario: A departure that the ledger records
- **WHEN** a record of the phase build replaces a choice of the agent, and the code follows the new record
- **THEN** the decisions check records no finding for it

### Requirement: A changed decision of Product design or Architecture design goes first in the final review
The overview of the final review SHALL put first the criterion `changed-decision` when the log of the run holds a record of the phase build or verify that replaces a record of Product design or Architecture design. The criterion SHALL NOT decide whether the owner sees the final review. A replaced choice of Program design SHALL be listed in the summary of the final review, and SHALL hold no criterion.

#### Scenario: A changed decision of Product design
- **WHEN** a record of the phase build replaces an answer of Product design, and Ship starts the final review
- **THEN** the overview holds the criterion `changed-decision` first, and shows the old and the new decision to the owner

#### Scenario: A changed choice of Program design
- **WHEN** the only record of the phase build replaces a choice of Program design, and no other criterion holds
- **THEN** the overview holds no criterion `changed-decision`, and its summary lists the changed choice

### Requirement: A passed verify hands over to Ship and applies no gate
Verify SHALL apply no owner gate, push nothing and mark no pull request ready. After a passed verdict, verify SHALL append the event `ended` of the step `verify` and name `/idea-to-code:ship <change>`. At the autonomy `run`, the session SHALL then start Ship itself, in the same session. When verify ends with a finding that is with the owner, it SHALL append `stopped` with a note that names what is with the owner, and SHALL name no Ship.

#### Scenario: Verify applies no gate
- **WHEN** a pass gives the verdict passed
- **THEN** verify applies no owner gate, pushes nothing and marks no pull request ready

#### Scenario: A passed verify at the autonomy run
- **WHEN** a pass gives the verdict passed, and the autonomy of the run is `run`
- **THEN** verify appends `ended` of the step `verify`, and the session starts Ship in the same session

#### Scenario: A passed verify at the autonomy step
- **WHEN** a pass gives the verdict passed, and the autonomy of the run is `step`
- **THEN** verify appends `ended` of the step `verify`, names `/idea-to-code:ship <change>`, and the session starts no Ship

#### Scenario: A verify that ends with the owner
- **WHEN** a finding of the change is still open after the third round and waits for the owner's answer
- **THEN** verify appends `stopped` with a note that names the finding, and names no Ship

### Requirement: Verify runs in five stages
Verify SHALL run in five stages, in this order: Intake, Mechanical checks, Reading checks, Report and verdict, and Fix round. The stage Fix round SHALL run only when the report of a pass holds a finding. The result gate and the hand-off to Ship SHALL be no stage of verify.

#### Scenario: The verify skill names the five stages
- **WHEN** the text of the verify skill is read
- **THEN** it names the five stages in this order, and names no stage Repo checks and no stage Result gate and hand-off

### Requirement: A scoped pass reads nothing that the default branch brought
The readers of a scoped pass SHALL read the diff that the ship tool gives with `unseen --base <Base> --since <from> --patch`, where `<from>` is the last commit of the pass before. That diff SHALL be the plain diff of the commits when no merge of the default branch lies among them. After a merge of the default branch it SHALL hold the resolution of each conflict and the other changes of the working branch, and nothing that the default branch brought.

#### Scenario: A scoped pass with no merge in its range
- **WHEN** a scoped pass starts, and no merge of the default branch lies between the last commit of the pass before and `HEAD`
- **THEN** its readers read the same diff as the plain diff between those two commits

#### Scenario: A scoped pass after a merge of the default branch
- **WHEN** a scoped pass starts after a merge round that merged the default branch into the working branch
- **THEN** its readers read the resolution of the conflict and the other changes of the working branch, and nothing that the default branch brought

### Requirement: The ADR review accepts a record that the owner ticked
The review of a decision record SHALL raise no finding for a record that fails the tests of a decision record when the decisions file of the change shows an ADR card on which the owner ticked that decision. Every other question of the review SHALL hold for such a record.

#### Scenario: A record ticked against the recommendation
- **WHEN** the diff adds a decision record whose decision the ADR card did not recommend, and the decisions file of the change shows that the owner ticked it
- **THEN** the review raises no finding on the tests of a decision record for it

#### Scenario: A ticked record with no bad consequence
- **WHEN** the diff adds a decision record that the owner ticked and that states no bad consequence
- **THEN** the review raises a finding on its consequences

### Requirement: The code review of verify reports no commit title for its length
The reader of the code review SHALL report no commit for the length of its title, in a repo with commit rules of its own and in a repo with none. It SHALL still report each commit message that breaks another commit rule of the repo. The fix round SHALL put no question to the owner on the length of a title.

#### Scenario: A long title
- **WHEN** a pass of verify reads a commit whose title holds 90 characters and breaks no other commit rule
- **THEN** the pass holds no finding on that commit, and the fix round asks the owner nothing about it

#### Scenario: A title with no scope
- **WHEN** a pass of verify reads a commit whose title has no scope, in a repo whose commit rules ask for one
- **THEN** the pass holds a finding on that commit, as before

### Requirement: Verify records each stage and opens each pass
The verify skill SHALL tell the session to run `context-send stage <stage name>` at the start of each stage of verify, in every pass. The stage Mechanical checks SHALL so open each pass with a stage opener in the thread of the run.

#### Scenario: The verify skill names the call at each stage
- **WHEN** the text of the verify skill is read
- **THEN** each of the five stages names `context-send stage` with its stage name

#### Scenario: A second pass opens
- **WHEN** a verify run starts its second pass after a fix round
- **THEN** the session runs `context-send stage "Mechanical checks"` again, and the thread of the run gets a second stage opener

### Requirement: A pass shows its explained file to the owner
After each pass, and before its verdict, the session SHALL print the explained file of the pass with the record tool and show it to the owner word for word: with Plannotator on, as a file attached to one short message in the thread of the run, which says how many findings the pass holds and what comes next; with Plannotator off, as text in its reply. The session SHALL change no word of the file.

#### Scenario: A pass with findings
- **WHEN** a pass of a run with Plannotator on ends with two findings
- **THEN** the thread of the run gets one short message that names the pass and its two findings, with the explained file of the pass attached, and the chat gets one line that names the thread

#### Scenario: A pass with no finding
- **WHEN** a pass of a run with Plannotator on ends with no finding
- **THEN** the thread of the run still gets the message with the explained file attached, before the verdict

#### Scenario: A pass with Plannotator off
- **WHEN** a pass ends in a repo with `global.plannotator: off`
- **THEN** the session shows the explained file as text in its reply, word for word

### Requirement: Each caller that records a finding gives its plain explanation
The part that every brief of a sub-agent of a pass shares SHALL tell it to give a plain explanation with each finding, lead and item outside the change: what is wrong and why it matters, in two to four sentences, for a junior developer who has not seen the code. Ship, for a finding of the check `merge` or `host_check`, and the session, for a finding of the check `result_gate`, SHALL give one too.

#### Scenario: A reader records a finding
- **WHEN** a reader of a pass records a finding
- **THEN** its call of the record tool gives a plain explanation of two to four sentences, as its brief says

#### Scenario: A reader records a lead
- **WHEN** a reader of a pass records a lead or an item outside the change
- **THEN** its call of the record tool gives a plain explanation too, as its brief says

#### Scenario: The mechanical sub-agent records a finding
- **WHEN** the mechanical sub-agent records a finding for a failed check
- **THEN** its call of the record tool gives a plain explanation, as the same part of its brief says

#### Scenario: Ship records a conflict
- **WHEN** Ship records a finding of the check `merge` for a conflict with the default branch
- **THEN** its call of the record tool gives a plain explanation that names what conflicts and what the merge round does

#### Scenario: The owner asks for a change at the final review
- **WHEN** the session records a finding of the check `result_gate` for a comment of the owner
- **THEN** its call of the record tool gives a plain explanation that says what the owner asked for
