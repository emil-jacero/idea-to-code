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
