# idea-phase Specification

## Purpose

The Idea phase takes the owner's idea to a written, validated and committed OpenSpec change that the owner reviews at the plan gate. It holds the grill and the write stage in one step command.

## Requirements

### Requirement: One step command takes an idea to a reviewed change
The plugin SHALL offer one step command for the Idea phase, `/idea-to-code:idea`. It SHALL take an idea, a topic, the name of a run or the name of a written change as its input. The plugin SHALL offer no command named `/idea-to-code:explore` or `/idea-to-code:propose`, and no skill of the plugin SHALL name either command.

#### Scenario: The owner starts with an idea
- **WHEN** the owner types `/idea-to-code:idea` with an idea in one sentence
- **THEN** the session starts a run and the grill of the Idea phase

#### Scenario: No old command is left
- **WHEN** `maintainer/check_tree.py` reads the tree
- **THEN** it finds no folder `skills/explore/` or `skills/propose/`, and no file under `skills/` that names `/idea-to-code:explore` or `/idea-to-code:propose`

### Requirement: The grill comes before the write
The Idea phase SHALL look up the facts and run the grill before it writes any file of the checkout. While the grill runs, the session SHALL write only the run folder; the grill of a refine SHALL also write the ledger in the change folder, `openspec/changes/<change>/questions.yaml`, and no other file of the checkout.

#### Scenario: The grill writes no file of the checkout
- **WHEN** the grill of a run has asked two questions and waits for the owner
- **THEN** `git status --porcelain` of the checkout is empty

#### Scenario: The grill of a refine writes the ledger of the change
- **WHEN** the grill of a refine records an answer
- **THEN** `openspec/changes/<change>/questions.yaml` holds it, and no other file of the checkout has changed

### Requirement: A design question stops before the grill
An idea that asks how to make something possible SHALL show its researched design, the open questions and one next step, and stop for the owner before the grill. The session SHALL load the repo's `openspec-explore` skill only for such a design question.

#### Scenario: A design question stops before the grill
- **WHEN** the idea asks how to make a thing possible
- **THEN** the session shows the design and its recommendation, writes no change folder and asks no grill question before the owner approves the design

#### Scenario: A decided idea skips OpenSpec's explore skill
- **WHEN** the idea names what to build and asks no design question
- **THEN** the session looks up the facts and runs the grill without loading `openspec-explore`

### Requirement: The write stage waits for a settled ledger
The write stage of the Idea phase SHALL start only when the grill's stop rule has ended the questions and no entry of the ledger is open. Before it writes, it SHALL run `ledger.py settled` on the run folder, and on exit 1 it SHALL write no change file and go back to the grill for each open entry.

#### Scenario: An open entry holds the write back
- **WHEN** the ledger of a run holds one entry with the status `open` and the grill is about to end
- **THEN** `ledger.py settled` exits 1 and names the entry, and the session writes no change file

#### Scenario: A settled ledger starts the write
- **WHEN** every entry of the ledger is settled, replaced or dropped
- **THEN** `ledger.py settled` exits 0, and the write stage starts in the same session with no question to the owner

### Requirement: The plan gate is the only stop after the grill
After the grill, the Idea phase SHALL stop for the owner only at the plan gate, at an owner decision that the write stage finds open, or at a seam that is still open. It SHALL ask no question on whether to write the change.

#### Scenario: The grill ends at step
- **WHEN** the grill of a run whose autonomy is `step` ends with every entry settled
- **THEN** the session writes the change and applies the plan gate, and names no other command in between

### Requirement: A decided change has a grill with no question
A small change with no open decision SHALL go through the same Idea phase, with a grill that asks no question. The session SHALL still look up the facts, write the claims, ask each open seam, and apply the plan gate.

#### Scenario: A small decided change
- **WHEN** the owner types `/idea-to-code:idea` with a change whose outcome, done-test and seam are given and that holds no open decision
- **THEN** the session asks no grill question, writes the ledger with its claims and the agreed seam, and writes the change

### Requirement: The write stage works on the change's own branch
Before it writes the change folder, the write stage SHALL create or switch to the change's own branch: a branch named after the change, unless the apply guidance of the repo's `openspec/config.yaml` names another form. It SHALL never commit on the default branch. The build SHALL use that branch as its working branch.

#### Scenario: The run starts on the default branch
- **WHEN** the write stage starts in a checkout on the default branch
- **THEN** it creates the branch named after the change and writes the change folder there

#### Scenario: The build picks up the branch
- **WHEN** the build starts on a change whose branch exists
- **THEN** it commits on that branch, and creates no other branch

### Requirement: The plan commit and the draft pull request
Before the plan gate, the write stage SHALL commit the change folder and the files it wrote from captures on the change's own branch. A change that the owner asks for at the plan gate SHALL be a further commit on the branch. When the plan gate has its outcome, the session SHALL push the branch and open a draft pull request for the change, at every autonomy. Nothing else of the change SHALL be pushed before the result gate has its outcome.

#### Scenario: The plan gate waits
- **WHEN** the plan gate of a change waits for the owner
- **THEN** the branch holds the plan commit, and nothing of the branch is pushed

#### Scenario: A parked change keeps its captures
- **WHEN** the grill captured a glossary term and the owner parks the change at the plan gate
- **THEN** the plan commit holds the glossary file with that term, and the pushed branch carries it

#### Scenario: The plan gate has its outcome
- **WHEN** the owner approves the plan
- **THEN** the session pushes the branch and opens a draft pull request whose diff holds only the change folder and the files that the write stage wrote from captures

### Requirement: The draft takes the title of the change
The draft pull request SHALL take the title of the change as it will merge, with its type and `!` from the change folder, and not the title of the plan commit. At Ship, the session SHALL update the body for the built diff and check the title against the built change.

#### Scenario: A breaking change opens its draft
- **WHEN** the change folder marks the change as breaking and the plan gate has its outcome
- **THEN** the draft's title carries `!`, and its body links the change folder

### Requirement: Runs from before the merge resume in the Idea phase
A run whose `run.yaml` holds `explore` or `propose` events SHALL resume in the Idea phase from its ledger. The session SHALL ask no settled entry again, and SHALL keep the old events as they are.

#### Scenario: A run that stopped in explore
- **WHEN** the owner types `/idea-to-code:idea <name>` for a run whose last event is a `stopped` of `explore`, and picks resume when the session asks to resume that run or take a new name
- **THEN** the session goes on with the open entries of its ledger, and appends a `started` event of `idea`

### Requirement: A written or part-built change can be refined
`/idea-to-code:idea <change>` SHALL refine a written change, also when its build has closed slices. The refine SHALL read the ledger in the change folder, check its claims, reopen the grill only for what changed, rewrite the change files, commit them on the change's own branch and apply the plan gate again.

#### Scenario: A parked change is refined
- **WHEN** the owner types `/idea-to-code:idea <change>` for a parked change with no tests commit
- **THEN** the session reads `openspec/changes/<change>/questions.yaml`, asks only what changed, rewrites the files and applies the plan gate again

### Requirement: A refine keeps the closed slices
On a part-built change, a slice whose code commit exists SHALL be closed. The refine SHALL leave the design block, the task section and the commits of each closed slice as they are, and SHALL rewrite only the open slices. A change that a closed slice needs SHALL be a new fix slice. The build SHALL write the tests of a rewritten open slice again, also when that slice has a tests commit from before the refine.

#### Scenario: A design flaw in the second slice
- **WHEN** the build stopped on a design flaw in S2, with S1 closed, and the refine runs
- **THEN** the refine asks about the flaw only, rewrites S2 and the slices after it, and leaves the block, the tasks and the commits of S1 as they are
- **AND** after the plan gate, the build resumes at S2

#### Scenario: The flaw touches a closed slice
- **WHEN** the answer to the flaw changes the behaviour that closed slice S1 delivered
- **THEN** the refine adds a fix slice for it, and S1 keeps its block and its tasks
