# Spec Delta

## MODIFIED Requirements

### Requirement: The ledger holds the checked claims
The ledger SHALL hold a list `claims`. Each claim SHALL hold its text, its mark (`true`, `false` or `open`), its source, and the commit that the checkout was at when the claim was read. The Idea phase SHALL write each claim of its `Checked claims:` list there before the first question, and each later fact that the design rests on when it is looked up. It SHALL write each line of its `Unknowns:` list there as an `open` claim, worded as a guess, before the lookup.

#### Scenario: A claim checked in the code
- **WHEN** the Idea phase checks a claim in a file of the repo
- **THEN** the ledger holds the claim with its mark, the file and the line as its source, and the commit of the checkout

#### Scenario: A claim settled by a side step
- **WHEN** a side step settles a claim
- **THEN** the source of the claim is the folder of that side step

#### Scenario: An unknown before its lookup
- **WHEN** the Idea phase writes a line of its `Unknowns:` list
- **THEN** the ledger holds that line as a claim with the mark `open` before any lookup of it
- **AND** after the lookup the same claim holds the mark `true` or `false` and its source
