## ADDED Requirements

### Requirement: The reference of the Idea phase tells the test work of each level
`docs/reference/idea.md` SHALL tell the test work of the Idea phase at the stage that does it: the critical behaviours at `Product design`, the seam map at `Architecture design`, the interface sheet at `Program design`, and at `Slices and tests` that a slice names a row of the seam map. `maintainer/check_tree.py` SHALL fail when one of these stages does not hold its words, whatever their case.

#### Scenario: Each stage holds its words
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the stages Product design, Architecture design, Program design and Slices and tests of `idea.md` hold the words `critical behaviour`, `seam map`, `interface sheet` and `seam map`

#### Scenario: Words with a capital letter count
- **GIVEN** a copy of the repo tree where the stage `Architecture design` of `docs/reference/idea.md` holds `Seam map` with a capital letter and in no other form
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check passes

#### Scenario: A stage Architecture design without the seam map fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage `Architecture design` of `docs/reference/idea.md` does not hold the words `seam map`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero

#### Scenario: A stage Program design without the interface sheet fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage `Program design` of `docs/reference/idea.md` does not hold the words `interface sheet`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero

## MODIFIED Requirements

### Requirement: The stage Slices and tests marks the missing test strategy
The stage `Slices and tests` of `docs/reference/idea.md` SHALL tell what the flow does today for tests, and SHALL hold one note that starts with `**Open:**` and holds the words `test strategy document`: the note says that a repo has no test strategy document yet. `maintainer/check_tree.py` SHALL fail when the stage has no such note.

#### Scenario: The stage Slices and tests holds the Open note
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the stage `Slices and tests` of `idea.md` holds one note that starts with `**Open:**` and holds the words `test strategy document`

#### Scenario: A stage Slices and tests without the Open note fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage `Slices and tests` of `docs/reference/idea.md` holds no note that starts with `**Open:**`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero

#### Scenario: An Open note that names no document fails check_tree.py
- **GIVEN** a copy of the repo tree where the Open note of the stage `Slices and tests` holds the words `test strategy` and not the words `test strategy document`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero
