## ADDED Requirements

### Requirement: Each entry of the grill names its parent and its level
The Idea phase SHALL name, for each question that it asks and each choice that it makes, the entry whose answer opened it, or the idea when no entry did. An entry SHALL take the scope of the level that it is settled at: `product`, `architecture`, `program-design` or `slices`. The seam of a part SHALL take the scope `architecture`, and the cut SHALL take the scope `slices`. A seam entry that a ledger holds from before SHALL keep its scope.

#### Scenario: A question that an answer opened
- **WHEN** an answer of the owner on a product decision opens a question of architecture
- **THEN** the session writes that question with the product decision as its parent and with the scope `architecture`

#### Scenario: An entry of the write stage names its parent
- **WHEN** the write stage asks an owner decision that is still open, or records an open choice as an assumption
- **THEN** the session writes the entry with the entry whose answer opened it as its parent, or with the idea when no entry did

#### Scenario: A seam has the scope of Architecture design
- **WHEN** the session settles the seam of a part of the work
- **THEN** the entry of the seam holds the scope `architecture`, and the decisions file prints it under `## Architecture design`

#### Scenario: A seam entry from before
- **WHEN** a run resumes whose ledger holds a settled seam entry with the scope `slices`
- **THEN** the session keeps that entry with its scope, and settles that seam no second time

## REMOVED Requirements

### Requirement: Each entry of the grill names its parent
**Reason**: Its scenario "A seam has the scope of the slices" no longer holds: a seam is settled at the level Architecture design and takes the scope `architecture`.
**Migration**: The rule on the parent of an entry is unchanged, and it stands with the new rule on the scope under the requirement "Each entry of the grill names its parent and its level". A ledger that holds a seam entry with the scope `slices` stays valid.
