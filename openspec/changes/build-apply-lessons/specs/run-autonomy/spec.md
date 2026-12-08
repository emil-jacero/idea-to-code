# Spec Delta

## ADDED Requirements

### Requirement: At run a design-flaw stop goes back to Idea by itself
At the autonomy `run`, when the build stops on a design flaw, the session SHALL start the refine of the change by itself, with no word of the owner. The grill of the refine SHALL still put each question to the owner, and the plan gate SHALL still wait for the owner. When the plan gate has its outcome and the owner did not park the change, the session SHALL resume the build by itself. At `step`, the session SHALL name `/idea-to-code:idea <change>` and stop.

#### Scenario: A flaw at run
- **WHEN** the build stops on a design flaw in a run whose autonomy is `run`
- **THEN** the session starts the refine with no word of the owner, and asks the owner about the flaw

#### Scenario: A flaw at step
- **WHEN** the build stops on a design flaw in a run whose autonomy is `step`
- **THEN** the session names `/idea-to-code:idea <change>` and starts nothing

## MODIFIED Requirements

### Requirement: After the plan gate the branch is pushed and a draft pull request is opened
After the plan gate has its outcome (approve, approve with changes, passed, off or skipped), the session SHALL push the change's branch and open a draft pull request, at every autonomy. The pull request SHALL stay a draft until Ship marks it ready for review. After the plan gate of a refine on a part-built change, the session SHALL push nothing and open no second pull request: the draft of the first plan gate stays, the build resumes, and Ship pushes the branch after the result gate.

#### Scenario: The plan gate ends at step
- **WHEN** the plan gate gets its outcome in a run whose autonomy is `step`
- **THEN** the session pushes the branch and opens a draft pull request, and starts no build

#### Scenario: The plan gate is off
- **WHEN** `gates.plan` is `off`
- **THEN** the session pushes the branch and opens a draft pull request after the plan gate has the outcome `off`

#### Scenario: The plan gate of a refine on a part-built change
- **WHEN** the plan gate of a refine has its outcome, and the branch holds the code commit of a closed slice
- **THEN** the session pushes nothing and opens no pull request, and the build resumes
- **AND** the remote branch still holds only the plan commits of the first plan gate
