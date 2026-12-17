# Spec Delta

## Purpose

Defines how the text of a skill is divided between its `SKILL.md` and its reference files, so that a session reads a part that only some runs need only in those runs.

## ADDED Requirements

### Requirement: The owner-gate skill holds the rules of each gate in a file of that gate
The `SKILL.md` of the owner-gate skill SHALL hold what every load of the skill needs: the two gates with their criteria, how to tell whether a gate is on, the record, the build check and the push check. `PLAN-GATE.md` SHALL hold the whole procedure of the plan gate, with the push and the draft pull request that follow it. `RESULT-GATE.md` SHALL hold the whole procedure of the result gate. `SKILL.md` SHALL link both files and say when a session reads each.

#### Scenario: A session at the plan gate
- **WHEN** a session applies the plan gate to a change
- **THEN** `SKILL.md` sends it to `PLAN-GATE.md`, and the two files hold every rule that it needs to give the gate its outcome, to record it and to push the plan, with no sentence of `RESULT-GATE.md`

#### Scenario: A session at the result gate
- **WHEN** a session applies the result gate to a change
- **THEN** `SKILL.md` sends it to `RESULT-GATE.md`, and the two files hold every rule that it needs to give the gate its outcome and to record it, with no sentence of `PLAN-GATE.md`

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

### Requirement: The idea command holds the rules of a refine in a file of their own
`REFINE.md` in the folder of the idea command SHALL hold the rules of a refine: the Idea command on a written change. The `SKILL.md` of the idea command SHALL send a session to `REFINE.md` when the input names a written change, and SHALL lead a run that is no refine to its end with no sentence of `REFINE.md`.

#### Scenario: The input names a written change
- **WHEN** the input of the idea command names a written change
- **THEN** the route table of `SKILL.md` sends the session to `REFINE.md`, with a link to it

#### Scenario: A run that is no refine
- **WHEN** the input of the idea command is an idea, a topic, a design question or the name of a run
- **THEN** `SKILL.md`, `LEVELS.md` and `WRITE.md` hold every rule that the run needs, and no sentence of them sends the session to `REFINE.md`

#### Scenario: No rule of a refine is lost
- **WHEN** `REFINE.md` is read against the section A written change of the `SKILL.md` from before the change
- **THEN** each rule of the old section stands in `REFINE.md`, and no rule says something else than before

#### Scenario: A pointer to the rules of a refine
- **WHEN** a skill file or a reference document names the rules of a refine
- **THEN** it names `REFINE.md` of the idea command, and no sentence names a section A written change of `SKILL.md`
