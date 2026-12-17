## ADDED Requirements

### Requirement: A requirement added at the final review is a refine of the built change
A requirement that the owner adds or changes at the final review of Ship SHALL go back to the Idea phase as a refine of the built change. The refine SHALL keep each closed slice, SHALL add the requirement with its scenario and a slice at the next free number, and SHALL apply the plan gate again. Nothing SHALL be pushed for it. A finding of verify, a red check of the host and a conflict with the default branch SHALL be no refine.

#### Scenario: The owner adds a requirement at the final review
- **WHEN** the owner comments at the final review that the upload must also retry on a timeout, and the built change has four closed slices
- **THEN** the refine keeps S1 to S4, adds the requirement with its scenario and the slice S5, and applies the plan gate again
- **AND** nothing is pushed for the refine

#### Scenario: The plan gate shows the changed plan
- **WHEN** the refine of a requirement from the final review has written the changed plan
- **THEN** the plan gate shows it to the owner, and no slice is built before the owner's answer

#### Scenario: A finding of verify is no refine
- **WHEN** verify records a finding on a built change
- **THEN** the finding goes to a fix round, and the Idea phase does not refine the change

#### Scenario: A red check or a conflict is no refine
- **WHEN** a check of the host fails, or the working branch conflicts with the default branch
- **THEN** it goes back to verify as a finding, and the Idea phase does not refine the change

### Requirement: The plan gate of a requirement from the final review shows the plan at every autonomy
While the plan gate is on, the plan gate of a refine that a requirement of the final review started SHALL show the changed plan to the owner at every value of the autonomy, also when none of its criteria holds. With no criterion at `step`, its record SHALL hold the outcome `reviewed` and the source `owner`, and never the outcome `passed`. The build of the new slice SHALL start only after the owner's answer. A plan gate that is off SHALL stay off.

#### Scenario: No criterion holds at step
- **WHEN** the refine of a requirement from the final review has written a changed plan that rests on no assumption and touches no public contract, in a run whose autonomy is `step`, with `gates.plan` on
- **THEN** the plan gate shows the changed plan to the owner, and its record holds the outcome `reviewed` and the source `owner`
- **AND** no slice is built before the owner's answer

#### Scenario: The plan gate is off for the refine
- **WHEN** `gates.plan` is `off`, and the refine of a requirement from the final review has written the changed plan
- **THEN** the plan gate has the outcome `off`
