## REMOVED Requirements

### Requirement: Verify runs in six stages
**Reason**: Verify has five stages: the result gate and the hand-off are no stage of verify, because the result gate is the first stage of Ship.
**Migration**: Use the requirement "Verify runs in five stages".

### Requirement: A changed decision of Product design or Architecture design opens the result gate
**Reason**: The result gate is now the first stage of Ship, and its criteria no longer decide whether the owner looks. The owner sees the final review for every change whose result gate is on.
**Migration**: The requirement "A changed decision of Product design or Architecture design goes first in the final review" holds the same rule in its new form.

## ADDED Requirements

### Requirement: A changed decision of Product design or Architecture design goes first in the final review
The overview of the final review SHALL put first the criterion `changed-decision` when the ledger of the change holds an entry of the phase build or verify that replaces an entry of Product design or Architecture design. The criterion SHALL NOT decide whether the owner sees the final review. A replaced choice of Program design SHALL be listed in the summary of the final review, and SHALL hold no criterion.

#### Scenario: A changed decision of Product design
- **WHEN** an entry of the phase build replaces an answer of Product design, and Ship starts the final review
- **THEN** the overview holds the criterion `changed-decision` first, and shows the old and the new decision to the owner

#### Scenario: A changed choice of Program design
- **WHEN** the only entry of the phase build replaces a choice of Program design, and no other criterion holds
- **THEN** the overview holds no criterion `changed-decision`, and its summary lists the changed choice

### Requirement: A passed verify hands over to Ship and applies no gate
Verify SHALL apply no owner gate, push nothing and mark no pull request ready. After a passed verdict, verify SHALL append the event `ended` of the step `verify` and name `/idea-to-code:ship <change>`. At the autonomy `run`, the session SHALL then start Ship itself, in the same session. When verify ends with a finding that is with the owner, it SHALL append `stopped` with a note that names what is with the owner, and SHALL name no Ship.

#### Scenario: Verify applies no gate
- **WHEN** a pass gives the verdict passed
- **THEN** verify applies no owner gate, pushes nothing and marks no pull request ready

#### Scenario: A passed verify at the autonomy run
- **WHEN** a pass gives the verdict passed, and the autonomy of the run is `run`
- **THEN** verify appends `ended` of the step `verify`, and the session starts Ship in the same session

#### Scenario: A passed verify at the autonomy step
- **WHEN** a pass gives the verdict passed, and the autonomy of the run is `step`
- **THEN** verify appends `ended` of the step `verify`, names `/idea-to-code:ship <change>`, and the session starts no Ship

#### Scenario: A verify that ends with the owner
- **WHEN** a finding of the change is still open after the third round and waits for the owner's answer
- **THEN** verify appends `stopped` with a note that names the finding, and names no Ship

### Requirement: Verify runs in five stages
Verify SHALL run in five stages, in this order: Intake, Mechanical checks, Reading checks, Report and verdict, and Fix round. The stage Fix round SHALL run only when the report of a pass holds a finding. The result gate and the hand-off to Ship SHALL be no stage of verify.

#### Scenario: The verify skill names the five stages
- **WHEN** the text of the verify skill is read
- **THEN** it names the five stages in this order, and names no stage Repo checks and no stage Result gate and hand-off

### Requirement: A scoped pass reads nothing that the default branch brought
The readers of a scoped pass SHALL read the diff that the ship tool gives with `unseen --base <Base> --since <from> --patch`, where `<from>` is the last commit of the pass before. That diff SHALL be the plain diff of the commits when no merge of the default branch lies among them. After a merge of the default branch it SHALL hold the resolution of each conflict and the other changes of the working branch, and nothing that the default branch brought.

#### Scenario: A scoped pass with no merge in its range
- **WHEN** a scoped pass starts, and no merge of the default branch lies between the last commit of the pass before and `HEAD`
- **THEN** its readers read the same diff as the plain diff between those two commits

#### Scenario: A scoped pass after a merge of the default branch
- **WHEN** a scoped pass starts after a merge round that merged the default branch into the working branch
- **THEN** its readers read the resolution of the conflict and the other changes of the working branch, and nothing that the default branch brought
