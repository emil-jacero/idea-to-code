# Spec Delta

## ADDED Requirements

### Requirement: The briefs of the writers name the decisions file
Where the change folder holds a file `decisions.md`, the brief of each writer SHALL hold the path of that file beside the paths of `contextFiles`, because the CLI does not return it. Where the change folder holds no such file, the brief SHALL name none.

#### Scenario: A change folder with a decisions file
- **WHEN** the session starts a code writer for a slice of a change whose folder holds `decisions.md`
- **THEN** the brief holds the path of `decisions.md` beside the paths of `contextFiles`

#### Scenario: A change folder from before
- **WHEN** the session starts a writer for a slice of a change whose folder holds no `decisions.md`
- **THEN** the brief names no decisions file

### Requirement: The entry of a design flaw names its parent
When the build writes the open entry of a design flaw, it SHALL name as the parent of the entry the decision of the plan that the flaw puts in question, or the idea when the flaw names no decision.

#### Scenario: A flaw in a decision of the plan
- **WHEN** a writer hands back a design flaw that puts a decision of the plan in question, and the build writes its entry
- **THEN** the entry names that decision as its parent

#### Scenario: A flaw that names no decision
- **WHEN** a writer hands back a design flaw that no decision of the ledger covers
- **THEN** the entry names the idea as its parent

### Requirement: The test writer gets the tests that a slice may affect
Where the slice block holds a field `May affect`, the brief of the test writer SHALL hold that field with the other fields of the block.

#### Scenario: A slice with the field
- **WHEN** the session starts a test writer for a slice whose block holds a line `May affect:`
- **THEN** the brief holds that line with the Delivers, Seam and Done when of the slice

#### Scenario: A slice without the field
- **WHEN** the session starts a test writer for a slice whose block holds four fields
- **THEN** the brief holds the Delivers, Seam and Done when of the slice, and no line `May affect:`

## MODIFIED Requirements

### Requirement: The writers get the context of the CLI
The session SHALL give each writer the `context` text and the `contextFiles` paths that `openspec instructions apply --change <change> --json` returns, in place of fixed paths of the files that the CLI returns. The `operationGuidance` SHALL stay with the session.

#### Scenario: The brief of a writer
- **WHEN** the session starts a test writer for a slice
- **THEN** the brief holds the project context of `openspec/config.yaml` and each path of `contextFiles`
