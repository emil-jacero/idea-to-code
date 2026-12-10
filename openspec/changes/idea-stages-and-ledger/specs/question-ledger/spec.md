# Spec Delta

## ADDED Requirements

### Requirement: Each entry of the grill names its parent
The Idea phase SHALL name, for each question that it asks and each choice that it makes, the entry whose answer opened it, or the idea when no entry did. An entry SHALL take the scope of the level that it is asked at: `product`, `architecture`, `program-design`, or `slices` for the cut and each seam.

#### Scenario: A question that an answer opened
- **WHEN** an answer of the owner on a product decision opens a question of architecture
- **THEN** the session writes that question with the product decision as its parent and with the scope `architecture`

#### Scenario: An entry of the write stage names its parent
- **WHEN** the write stage asks an owner decision that is still open, or records an open choice as an assumption
- **THEN** the session writes the entry with the entry whose answer opened it as its parent, or with the idea when no entry did

#### Scenario: A seam has the scope of the slices
- **WHEN** the session asks the seam of a part of the work
- **THEN** the entry of the seam holds the scope `slices`

### Requirement: A marked decision gets a second look before the write
When the ledger holds a settled entry that waits for a second look, the session SHALL look at each such entry before the write stage starts. A marked choice of the agent or of a rule, and a marked choice that the owner delegated, SHALL be kept with one sentence why, or replaced.

#### Scenario: A choice of the agent is kept
- **WHEN** a product decision is replaced by another answer, and a choice of the agent that it opened still holds
- **THEN** the session keeps the choice with one sentence why, and asks the owner nothing for it

#### Scenario: A marked choice holds the write back
- **WHEN** the ledger of a run holds no open entry and one choice that waits for a second look
- **THEN** the session writes no change file before it has kept or replaced that choice

### Requirement: A marked answer of the owner goes back to the owner
A marked answer of the owner SHALL go back to the owner as a question that replaces it, with the same options and the owner's earlier answer as the recommended choice. The session SHALL NOT keep an answer of the owner by itself.

#### Scenario: An answer of the owner goes back to the owner
- **WHEN** a product decision is replaced by another answer, and it had opened a question that the owner answered
- **THEN** the session asks that question again as an entry that replaces it, with the owner's earlier answer as the recommended choice
- **AND** the write stage starts only when the owner has answered it

#### Scenario: The same answer ends the second look
- **WHEN** the owner gives the earlier answer again
- **THEN** no entry below that answer waits for a second look because of it

### Requirement: The write stage prints the decisions file
After it has moved the ledger into the change folder, the write stage SHALL run the `decisions` command of the ledger tool on the change folder. The plan commit SHALL hold `decisions.md`. A step that writes the ledger of a change folder after the plan SHALL commit `decisions.md` with the ledger.

#### Scenario: The plan commit holds the decisions file
- **WHEN** the write stage has made the plan commit of a change
- **THEN** the commit holds `openspec/changes/<change>/decisions.md`, and `ledger.py check` on the change folder exits 0

#### Scenario: An answer in the build changes the file
- **WHEN** an answer of the owner in the build replaces a decision of the plan
- **THEN** the commit that carries the ledger carries `decisions.md` too, and the file holds the section `## Changed in the build`

### Requirement: The design file holds no decision of its own
`design.md` SHALL hold one line under its `## Decisions` heading that names `decisions.md`, and no decision of its own.

#### Scenario: The design names the decisions file
- **WHEN** the write stage has written the change folder of a change with a design
- **THEN** the `## Decisions` section of `design.md` holds one line that names `decisions.md`, and no `###` title of a decision

## MODIFIED Requirements

### Requirement: The change files and the record of the idea are in plain English
The write stage SHALL run `ledger lint` on the change folder in its check step, and SHALL correct each hit. The change files SHALL NOT name a ledger id, an option letter or a step number. Each decision of the change SHALL stand in `decisions.md`, which the ledger tool prints from the ledger, with what was decided, why, and what was not chosen. The record of the idea for the owner SHALL name no ledger id.

#### Scenario: A ledger id in the design
- **WHEN** the write stage checks a change folder whose `design.md` names a ledger id
- **THEN** `ledger lint` fails, and the write stage corrects the text before it goes on

#### Scenario: The Idea phase ends
- **WHEN** the Idea phase writes its record for the owner
- **THEN** the record describes each decision in words and names no ledger id
