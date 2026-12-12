## MODIFIED Requirements

### Requirement: The entry of a design flaw names its parent
When the build writes the question for a design flaw, it SHALL name in `opened_by` the decision of the plan that the flaw puts in question, or the record of the idea when the flaw names no decision.

#### Scenario: A flaw in a decision of the plan
- **WHEN** a writer hands back a design flaw that puts a decision of the plan in question, and the build writes its entry
- **THEN** the question names that decision in `opened_by`

#### Scenario: A flaw that names no decision
- **WHEN** a writer hands back a design flaw that no decision of the log covers
- **THEN** the question names the record of the idea in `opened_by`
