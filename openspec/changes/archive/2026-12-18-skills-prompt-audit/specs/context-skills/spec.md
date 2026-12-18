# Spec Delta

## MODIFIED Requirements

### Requirement: The build checks the claims of the change before its first slice
The text of the build and of the slice build SHALL run `context-record check --claims` before the first slice, and SHALL send the change to a refine when a claim changed its mark.

#### Scenario: The first slice waits for the check
- **WHEN** the text of `skills/slice-build/BEFORE-FIRST-SLICE.md` is read
- **THEN** it runs `context-record check --claims` before the first slice and names no `claims check` of `ledger.py`

#### Scenario: A claim that changed
- **WHEN** the same text is read for the case of a claim whose mark changed
- **THEN** it writes a later `claim` record for the new mark, writes no test, and names `/idea-to-code:idea <change>`

### Requirement: The owner gates read the prints
The owner gates SHALL read the decisions of a change from `decisions.md` and the autonomy from `context-print autonomy`. An owner correction of a critical mark at the plan gate SHALL be a `critical` record or a `status` `dropped` written through `context-record`.

#### Scenario: The plan gate reads the decisions print
- **WHEN** the text of `skills/owner-gate/PLAN-GATE.md` is read
- **THEN** it opens the overview with `## Least confident` and the critical behaviours from `decisions.md`, and reads the autonomy with `context-print autonomy`

#### Scenario: The owner corrects a critical mark
- **WHEN** the same text is read for an owner correction at the plan gate
- **THEN** it writes the correction through `context-record add`, and prints `decisions.md` again in the same plan commit
