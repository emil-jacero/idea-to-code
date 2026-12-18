## MODIFIED Requirements

### Requirement: The decisions reader holds the code to the decisions of the change
The decisions reader SHALL read the decisions of the change and the diff of its pass. Code that breaks an answer of the owner SHALL be a finding. Code that departs from a choice of the agent SHALL be a finding when no record of the log of the phase build or verify replaces that choice.

#### Scenario: Code that breaks an answer of the owner
- **WHEN** the owner answered that the runner adds the base as the last word, and the code puts the base in the middle of the command
- **THEN** the report holds a finding of the decisions check that cites that answer

#### Scenario: A departure with no entry
- **WHEN** the code stores its records in another file than the choice of the agent names, and no record of the log replaces that choice
- **THEN** the report holds a finding of the decisions check that cites that choice

#### Scenario: A departure that the ledger records
- **WHEN** a record of the phase build replaces a choice of the agent, and the code follows the new record
- **THEN** the decisions check records no finding for it

### Requirement: A changed decision of Product design or Architecture design goes first in the final review
The overview of the final review SHALL put first the criterion `changed-decision` when the log of the run holds a record of the phase build or verify that replaces a record of Product design or Architecture design. The criterion SHALL NOT decide whether the owner sees the final review. A replaced choice of Program design SHALL be listed in the summary of the final review, and SHALL hold no criterion.

#### Scenario: A changed decision of Product design
- **WHEN** a record of the phase build replaces an answer of Product design, and Ship starts the final review
- **THEN** the overview holds the criterion `changed-decision` first, and shows the old and the new decision to the owner

#### Scenario: A changed choice of Program design
- **WHEN** the only record of the phase build replaces a choice of Program design, and no other criterion holds
- **THEN** the overview holds no criterion `changed-decision`, and its summary lists the changed choice
