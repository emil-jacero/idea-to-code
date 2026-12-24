## MODIFIED Requirements

### Requirement: The owner-gate skill holds the rules of each gate in a file of that gate
The `SKILL.md` of the owner-gate skill SHALL hold what every load of the skill needs: the two gates with their criteria, how to tell whether a gate is on, the record, the build check and the push check. `PLAN-GATE.md` SHALL hold the whole procedure of the plan gate, with the push and the draft pull request that follow it. `RESULT-GATE.md` SHALL hold the whole procedure of the result gate. `SKILL.md` SHALL link both files and `REVIEW.md`, and say when a session reads each.

#### Scenario: A session at the plan gate
- **WHEN** a session applies the plan gate to a change
- **THEN** `SKILL.md` sends it to `PLAN-GATE.md`, and to `REVIEW.md` when it writes the guided review, and these files hold every rule that it needs to give the gate its outcome, to record it and to push the plan, with no sentence of `RESULT-GATE.md`

#### Scenario: A session at the result gate
- **WHEN** a session applies the result gate to a change
- **THEN** `SKILL.md` sends it to `RESULT-GATE.md`, and the writers of the guides to `REVIEW.md`, and these files hold every rule that it needs to give the gate its outcome and to record it, with no sentence of `PLAN-GATE.md`

#### Scenario: A session at the build check or the push check
- **GIVEN** a change whose `gates.json` holds the outcome that the check asks for
- **WHEN** a session makes the build check or the push check
- **THEN** `SKILL.md` alone holds every rule that the check needs

#### Scenario: No rule of a gate is lost
- **WHEN** the three files of the owner-gate skill are read against its `SKILL.md` from before the change
- **THEN** each rule of the old file stands in one of the three files, and no rule says something else than before

#### Scenario: A pointer to a moved section of the owner-gate skill
- **WHEN** a skill file or a reference document names a section of the owner-gate skill that moved, such as Push and draft
- **THEN** it names the file that holds the section now, and a link to the section resolves

## ADDED Requirements

### Requirement: The form of a guided review has a file of its own
`REVIEW.md` of the owner-gate skill SHALL hold the form of a guided review, which both gates follow, and the brief of its writer.

#### Scenario: A writer of a guide
- **WHEN** a fresh sub-agent writes the test review of a change
- **THEN** `REVIEW.md` holds every rule on the form of its guide and its message, with no sentence of `PLAN-GATE.md`
