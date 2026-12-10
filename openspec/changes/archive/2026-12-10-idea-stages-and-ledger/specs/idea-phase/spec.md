# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
