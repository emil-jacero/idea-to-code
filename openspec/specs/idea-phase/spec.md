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
The write stage of the Idea phase SHALL start only when the grill's stop rule has ended the questions, no entry of the ledger is open, and no entry waits for a second look. Before it writes, it SHALL run `ledger.py settled` on the run folder, and on exit 1 it SHALL write no change file and go back to the grill for each entry that the command lists.

#### Scenario: An open entry holds the write back
- **WHEN** the ledger of a run holds one entry with the status `open` and the grill is about to end
- **THEN** `ledger.py settled` exits 1 and names the entry, and the session writes no change file

#### Scenario: A settled ledger starts the write
- **WHEN** every entry of the ledger is settled, replaced or dropped, and none waits for a second look
- **THEN** `ledger.py settled` exits 0, and the write stage starts in the same session with no question to the owner

#### Scenario: A marked entry holds the write back
- **WHEN** no entry of the ledger is open, and one settled entry waits for a second look
- **THEN** `ledger.py settled` exits 1 and names the entry, and the session writes no change file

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

### Requirement: The Idea phase runs in eight stages
The Idea phase SHALL run in eight stages, in this order: Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate. The stages Product design, Architecture design, Program design and Slices and tests SHALL be the levels of the design, from the most abstract to the most concrete.

#### Scenario: The skill names the eight stages
- **WHEN** the text of the Idea skill is read
- **THEN** it names the eight stages in order, and no sentence of it says that the phase has two stages

### Requirement: The levels are settled in order
The session SHALL ask the open decisions of a level only when no decision of a level above it is open. Between two levels it SHALL NOT stop for the owner when no decision is open.

#### Scenario: The levels in order
- **WHEN** a run holds an open product decision and an open point of architecture
- **THEN** the session asks the product decision first, and asks the point of architecture when no product decision is open

#### Scenario: A level with no open decision makes no stop
- **WHEN** the level Architecture design of a run holds no decision that needs the owner
- **THEN** the session settles its own choices of that level and goes on to Program design with no question and no request for approval

### Requirement: A wrong decision is replaced at its own level
When a level finds that a decision of a level above it cannot hold, the session SHALL replace that decision at its own level. It SHALL give each decision that then waits for a second look that look before it goes on at the lower level.

#### Scenario: A lower level finds an upper decision wrong
- **WHEN** the session finds at Program design that a decision of Architecture design cannot hold
- **THEN** it replaces that decision with an entry of the scope `architecture`, and looks again at each decision that the replaced one opened, before it makes another choice of Program design

### Requirement: Side work is a branch from a level
A prototype, a research run, a record of a term or of a decision, and a diagnosis of a bug SHALL run as side work from the level that needs it, and the session SHALL go on at that level with the finding. No text of the Idea phase SHALL name side work as a stage.

#### Scenario: Research from the level Architecture design
- **WHEN** a point of architecture rests on a fact that only a wider search settles
- **THEN** the session starts a research run in its own folder, asks the other open points of the level meanwhile, and settles the point at the level Architecture design when the finding is back

### Requirement: The name of a change is checked when the run takes it
Before it creates the run folder, the Idea phase SHALL check the name of the run against the active changes and the branches of the repo. When one holds the name and the input did not name that change, it SHALL ask the owner one question before any write: refine that change, or take a new name. A name that changes later SHALL be checked in the same way. The write stage SHALL ask no question on the name.

#### Scenario: The name is taken by an active change
- **WHEN** the owner types `/idea-to-code:idea` with an idea, and the name that the session takes for it is the name of an active change folder
- **THEN** the session asks one question, refine that change or take a new name, and writes no run folder before the answer

#### Scenario: The name is free
- **WHEN** no change folder and no branch holds the name of the run
- **THEN** the session creates the run folder and asks no question on the name

#### Scenario: The write stage asks no name question
- **WHEN** the write stage creates the branch of a change whose name was checked at Intake
- **THEN** it asks the owner nothing on the name

### Requirement: The cut starts with a tracer bullet
In the stage Slices and tests, the session SHALL cut the change so that the first slice is the tracer bullet: the one scenario that crosses every layer that the change touches, with the least behaviour, on real code. Each later slice SHALL add one capability and SHALL name at least one scenario that no earlier slice made true.

#### Scenario: The first slice crosses every layer
- **WHEN** a change touches an interface, a service behind it and a store
- **THEN** the first slice of the plan depends on no slice and delivers one scenario that passes through the interface, the service and the store

#### Scenario: A slice makes a new scenario true
- **WHEN** the plan of a change holds four slices
- **THEN** each slice after the first names a scenario that no slice before it names

### Requirement: Some changes have no tracer bullet
A change of one slice, a slice that only adds tests, and a refactor that changes no behaviour SHALL have no tracer bullet, and the rule of the cut SHALL NOT apply to them.

#### Scenario: A change of one slice
- **WHEN** a change holds one slice
- **THEN** the session cuts nothing, and the plan names no tracer bullet

### Requirement: The cut comes before the seams
The cut SHALL be an entry of the ledger with the scope `slices`. The session SHALL ask each seam after the cut is recorded, one question for each distinct seam.

#### Scenario: The cut, then the seams
- **WHEN** the stage Slices and tests of a run starts
- **THEN** the session records the cut as an entry of the scope `slices`, and then asks each seam with the cut as its parent

### Requirement: A slice names the tests it may affect
Where the rule of the repo for the Slices section names the field `May affect`, each slice block of a plan SHALL hold it after the field `Seam`: the paths of the existing test files that the slice may break, or the word `none`. Where the rule of the repo names no such field, the write stage SHALL write none.

#### Scenario: A repo whose rule names the field
- **WHEN** the write stage writes the plan of a change in a repo whose rule for the Slices section names `May affect`
- **THEN** each slice block holds a line `May affect:` with paths of test files that exist, or `none`

#### Scenario: A repo with the older rule
- **WHEN** the write stage writes the plan of a change in a repo whose rule names four fields
- **THEN** no slice block holds a line `May affect:`

### Requirement: The example config names the five fields of a slice
The example config of the kit, `examples/openspec-config.yaml`, and the config of this repo, `openspec/config.yaml`, SHALL hold the rule for the Slices section with five fields: Delivers, Seam, May affect, Depends on and Done when.

#### Scenario: The example config names the field
- **WHEN** `examples/openspec-config.yaml` is read
- **THEN** its rule for the Slices section names the five fields Delivers, Seam, May affect, Depends on and Done when

### Requirement: The agent marks its least-confident choices
At the end of the level Program design, the session SHALL mark with a doubt each of its own choices that it is least sure of: at least one when it made a choice of its own at a level of the design, and at most five. A doubt SHALL say in one sentence what could make the choice wrong.

#### Scenario: The agent made choices of its own
- **WHEN** the level Program design of a run ends, and the ledger holds six choices of the agent
- **THEN** between one and five of them hold a doubt

#### Scenario: Every decision was the owner's
- **WHEN** the ledger of a run holds no choice of the agent at a level of the design
- **THEN** the session marks nothing

### Requirement: The plan gate shows the least-confident choices first
The plan gate SHALL show the section `## Least confident` of `decisions.md` before any other part of the plan: at the top of the overview of the guided review, or at the top of the summary in the chat.

#### Scenario: A guided review of a plan
- **WHEN** the plan gate of a change is a guided review, and `decisions.md` lists two least-confident choices
- **THEN** the overview of the guide opens with those two choices and their doubts

#### Scenario: A summary in the chat
- **WHEN** the plan gate of a change is shown in the chat
- **THEN** the summary opens with the least-confident choices, before it says what the change does

### Requirement: A refine goes on at the level of the replaced decision
When a refine replaces a decision of a written change, the grill of the refine SHALL go on at the level of that decision. It SHALL ask no question of a level above it, and SHALL give each decision that waits for a second look that look.

#### Scenario: A design flaw at the level Architecture design
- **WHEN** a build stops on a design flaw that replaces a decision of Architecture design, and the refine starts
- **THEN** the grill replaces that decision, looks again at each decision that it opened, and asks no product question
