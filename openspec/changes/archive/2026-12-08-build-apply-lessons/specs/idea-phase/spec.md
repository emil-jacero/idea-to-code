# Spec Delta

## REMOVED Requirements

### Requirement: A written change can be refined
**Reason**: A refine ended at the first tests commit, so a design flaw found during the build had no way back to the Idea phase.
**Migration**: The requirement A written or part-built change can be refined takes its place; its scenario A parked change is refined keeps its text.

## ADDED Requirements

### Requirement: A written or part-built change can be refined
`/idea-to-code:idea <change>` SHALL refine a written change, also when its build has closed slices. The refine SHALL read the ledger in the change folder, check its claims, reopen the grill only for what changed, rewrite the change files, commit them on the change's own branch and apply the plan gate again.

#### Scenario: A parked change is refined
- **WHEN** the owner types `/idea-to-code:idea <change>` for a parked change with no tests commit
- **THEN** the session reads `openspec/changes/<change>/questions.yaml`, asks only what changed, rewrites the files and applies the plan gate again

### Requirement: A refine keeps the closed slices
On a part-built change, a slice whose code commit exists SHALL be closed. The refine SHALL leave the design block, the task section and the commits of each closed slice as they are, and SHALL rewrite only the open slices. A change that a closed slice needs SHALL be a new fix slice. The build SHALL write the tests of a rewritten open slice again, also when that slice has a tests commit from before the refine.

#### Scenario: A design flaw in the second slice
- **WHEN** the build stopped on a design flaw in S2, with S1 closed, and the refine runs
- **THEN** the refine asks about the flaw only, rewrites S2 and the slices after it, and leaves the block, the tasks and the commits of S1 as they are
- **AND** after the plan gate, the build resumes at S2

#### Scenario: The flaw touches a closed slice
- **WHEN** the answer to the flaw changes the behaviour that closed slice S1 delivered
- **THEN** the refine adds a fix slice for it, and S1 keeps its block and its tasks
