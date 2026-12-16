## ADDED Requirements

### Requirement: A requirement added at the final review is a refine of the built change
A requirement that the owner adds or changes at the final review of Ship SHALL go back to the Idea phase as a refine of the built change. The refine SHALL keep each closed slice, SHALL add the requirement with its scenario and a slice at the next free number, and SHALL apply the plan gate again. Nothing SHALL be pushed for it. A finding of verify, a red check of the host and a conflict with the default branch SHALL be no refine.

#### Scenario: The owner adds a requirement at the final review
- **WHEN** the owner comments at the final review that the upload must also retry on a timeout, and the built change has four closed slices
- **THEN** the refine keeps S1 to S4, adds the requirement with its scenario and the slice S5, and applies the plan gate again
- **AND** nothing is pushed for the refine

#### Scenario: The plan gate shows the changed plan
- **WHEN** the refine of a requirement from the final review has written the changed plan
- **THEN** the plan gate shows it to the owner as it shows every plan

#### Scenario: A finding of verify is no refine
- **WHEN** verify records a finding on a built change
- **THEN** the finding goes to a fix round, and the Idea phase does not refine the change

#### Scenario: A red check or a conflict is no refine
- **WHEN** a check of the host fails, or the working branch conflicts with the default branch
- **THEN** it goes back to verify as a finding, and the Idea phase does not refine the change
