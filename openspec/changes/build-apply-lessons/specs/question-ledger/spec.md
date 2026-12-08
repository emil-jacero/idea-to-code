# Spec Delta

## REMOVED Requirements

### Requirement: The idea command refines a written change
**Reason**: The refine ended at the first tests commit, and the fix round was the only road after it, so a design flaw found during the build could not go back to the Idea phase.
**Migration**: The requirement The idea command refines a written or part-built change takes its place; its scenario A refine after a changed claim keeps its text.

## ADDED Requirements

### Requirement: The idea command refines a written or part-built change
`/idea-to-code:idea <change>` on a written change SHALL refine it, also after tests of the change are committed. It SHALL read the ledger in the change folder, reopen the grill for what changed, rewrite the change files and apply the plan gate again. The fix round SHALL stay the road for a finding of verify.

#### Scenario: A refine after a changed claim
- **WHEN** the owner starts `/idea-to-code:idea <change>` for a change with no committed tests, after the build named a claim whose mark changed
- **THEN** the grill holds an open entry for that claim, read from the ledger in the change folder
- **AND** when the entry is settled, the change files are rewritten and the plan gate applies again

#### Scenario: A refine after a design-flaw stop
- **WHEN** the build stopped on a design flaw after its first tests commit, and the owner starts `/idea-to-code:idea <change>`
- **THEN** the grill holds an open entry for the flaw, read from the ledger in the change folder
