# Spec Delta

## MODIFIED Requirements

### Requirement: The autonomy gates the chief of staff
The chief of staff skill SHALL read `global.autonomy` of `i2c.yaml` before any other act, where a value of the workspace file wins. When the value is not `chief`, or the repo has no `i2c.yaml`, it SHALL start no worker session, and SHALL answer with one line that names `global.autonomy` and `/idea-to-code:setup`. When the value is `chief` and Plannotator is off, it SHALL start no worker session, and SHALL answer with one line that says that `chief` acts as `run` while Plannotator is off.

#### Scenario: The autonomy is not chief
- **WHEN** a session loads the chief of staff skill in a repo with `global.autonomy: run`
- **THEN** it starts no worker session
- **AND** its answer names `global.autonomy` and `/idea-to-code:setup`

#### Scenario: Plannotator is off for the chief
- **WHEN** a session loads the chief of staff skill in a repo with `global.autonomy: chief` and `global.plannotator: off`
- **THEN** it starts no worker session, and its answer says that `chief` acts as `run` while Plannotator is off
