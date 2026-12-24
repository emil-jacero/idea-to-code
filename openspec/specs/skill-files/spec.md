# skill-files Specification

## Purpose

Defines how the text of a skill is divided between its `SKILL.md` and its reference files, so that a session reads a part that only some runs need only in those runs.

## Requirements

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

### Requirement: The slice-build skill holds the start and the end of a build in files of their own
`BEFORE-FIRST-SLICE.md` in the folder of the slice-build skill SHALL hold the rules of Before the first slice, and `AFTER-LAST-SLICE.md` SHALL hold the rules of After the last slice, with the docs pass and the report. The `SKILL.md` of the slice-build skill SHALL link both files and say when a session reads each: a build reads `BEFORE-FIRST-SLICE.md` before part (a) of its first slice, also on a resume, and `AFTER-LAST-SLICE.md` after the code commit of its last slice.

#### Scenario: A build reads the start and the end of a build
- **WHEN** the build command runs a build from Before the first slice to After the last slice
- **THEN** `SKILL.md` sends the session to `BEFORE-FIRST-SLICE.md` before the first slice and to `AFTER-LAST-SLICE.md` after the last one, and the three files hold every rule that the build needs

#### Scenario: A fix round reads neither
- **WHEN** verify or Ship loads the slice-build skill for its fix round
- **THEN** `SKILL.md` and `FIX-ROUND.md` hold every rule that the fix round needs, and no sentence on its way sends the session to `BEFORE-FIRST-SLICE.md` or `AFTER-LAST-SLICE.md`

#### Scenario: No rule of the start or the end of a build is lost
- **WHEN** the two new files are read against the sections Before the first slice and After the last slice of the `SKILL.md` from before the change
- **THEN** each rule of the old sections stands in one of the two files, and no rule says something else than before

#### Scenario: A pointer to a moved section of the slice-build skill
- **WHEN** a skill file or a reference document names Before the first slice or After the last slice
- **THEN** it names the file that holds the section now, and a link to the section resolves

### Requirement: The setup skill holds the path of a workspace in a file of its own
`WORKSPACE.md` in the folder of the setup skill SHALL hold the rules of The path of a workspace. The `SKILL.md` of the setup skill SHALL send a session to `WORKSPACE.md` where The kind of the folder decides that the folder is a workspace, with a link, and SHALL lead a setup in a repo to its end with no sentence of `WORKSPACE.md`.

#### Scenario: A setup in a workspace
- **WHEN** The kind of the folder decides that the folder is a workspace
- **THEN** `SKILL.md` sends the session to `WORKSPACE.md`, and the two files hold every rule that the setup of the workspace needs

#### Scenario: A setup in a repo
- **WHEN** The kind of the folder decides that the folder is a repo
- **THEN** `SKILL.md` holds every rule that the setup of the repo needs, with the files that it names already, and no sentence on its way sends the session to `WORKSPACE.md`

#### Scenario: No rule of the path of a workspace is lost
- **WHEN** `WORKSPACE.md` is read against the section The path of a workspace of the `SKILL.md` from before the change
- **THEN** each rule of the old section stands in `WORKSPACE.md`, and no rule says something else than before

#### Scenario: A pointer to the path of a workspace
- **WHEN** a skill file or a reference document names The path of a workspace
- **THEN** it names `WORKSPACE.md` of the setup skill, and a link to it resolves

### Requirement: The ship command holds the roads of a failed answer of a tool in a file of their own
`FAILURES.md` in the folder of the ship command SHALL hold what follows each answer of `ship.py merge` and of `ship.py checks` other than a clean merge test and green or absent checks, and the paragraph After the archive commit. The `SKILL.md` of the ship command SHALL keep the road of a clean merge test and of green or absent checks, and SHALL send a session to `FAILURES.md`, with a link, at each call of those tools whose answer is another.

#### Scenario: A run of Ship whose tools answer clean and green
- **WHEN** every merge test of a run of Ship answers `merge: clean` and every call for the checks answers `checks: green` or `checks: none`
- **THEN** `SKILL.md` holds every rule that the run needs, and no sentence on its way sends the session to `FAILURES.md`

#### Scenario: A tool answer other than clean, green or none
- **WHEN** a call of `ship.py merge` or of `ship.py checks` gives another answer, or a stop comes after the archive commit
- **THEN** `SKILL.md` sends the session to the road of that answer in `FAILURES.md`, and the two files hold every rule that the road needs

#### Scenario: No road of a failed answer is lost
- **WHEN** `FAILURES.md` is read against the stages Push and checks and Archive of the `SKILL.md` from before the change
- **THEN** each road of the old stages stands in `SKILL.md` or in `FAILURES.md`, and no rule says something else than before

#### Scenario: A pointer to a moved road of the ship command
- **WHEN** a skill file or a reference document names a road that moved, such as After the archive commit
- **THEN** it names `FAILURES.md` of the ship command, and a link to it resolves

### Requirement: The form of a guided review has a file of its own
`REVIEW.md` of the owner-gate skill SHALL hold the form of a guided review, which both gates follow, and the brief of its writer.

#### Scenario: A writer of a guide
- **WHEN** a fresh sub-agent writes the test review of a change
- **THEN** `REVIEW.md` holds every rule on the form of its guide and its message, with no sentence of `PLAN-GATE.md`
