## MODIFIED Requirements

### Requirement: One step command takes an idea to a reviewed change
The plugin SHALL offer one step command for the Idea phase, `/idea-to-code:idea`. It SHALL take an idea, a topic, the name of a run or the name of a written change as its input. The plugin SHALL offer no command named `/idea-to-code:explore` or `/idea-to-code:propose`.

#### Scenario: The owner starts with an idea
- **WHEN** the owner types `/idea-to-code:idea` with an idea in one sentence
- **THEN** the session starts a run and the grill of the Idea phase

#### Scenario: No old command is left
- **WHEN** `maintainer/check_tree.py` reads the tree
- **THEN** it finds no folder `skills/explore/` or `skills/propose/`

## ADDED Requirements

### Requirement: The plan marks a slice of text only by its Seam line
The write stage SHALL give a slice that changes only text, and whose behaviour no test proves, a `Seam` line that names only rows of the seam map that say `Not proven by a test`. It SHALL add no other field, and no kind line. A slice that changes code, or that a test proves, SHALL name the row that its tests go through.

#### Scenario: A slice that edits skill text
- **WHEN** the write stage cuts a slice that changes only the text of a skill, and the seam map holds the row `The build rule for text-only slices` with `Not proven by a test`
- **THEN** the `Seam` line of the slice reads `The build rule for text-only slices`

#### Scenario: A slice that changes code and text
- **WHEN** the write stage cuts a slice that changes a script and the text that names it
- **THEN** the `Seam` line of the slice names the row that the tests of the script go through
