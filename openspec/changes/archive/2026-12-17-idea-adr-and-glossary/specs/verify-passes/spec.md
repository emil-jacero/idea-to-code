## ADDED Requirements

### Requirement: The ADR review accepts a record that the owner ticked
The review of a decision record SHALL raise no finding for a record that fails the tests of a decision record when the decisions file of the change shows an ADR card on which the owner ticked that decision. Every other question of the review SHALL hold for such a record.

#### Scenario: A record ticked against the recommendation
- **WHEN** the diff adds a decision record whose decision the ADR card did not recommend, and the decisions file of the change shows that the owner ticked it
- **THEN** the review raises no finding on the tests of a decision record for it

#### Scenario: A ticked record with no bad consequence
- **WHEN** the diff adds a decision record that the owner ticked and that states no bad consequence
- **THEN** the review raises a finding on its consequences
