# Spec Delta

## MODIFIED Requirements

### Requirement: A switch turns the hooks off
The hooks SHALL read `global.compaction_hooks` in `i2c.yaml` at the root of the checkout that the session works in, and in the workspace file, whose value wins. With the switch `off`, each hook SHALL print nothing and save nothing. With the switch `on`, or with no such key, the hooks SHALL run. In a file from before the version, the hooks SHALL read `parts.compaction_hooks`. In a checkout with no `i2c.yaml`, each hook SHALL print nothing and save nothing.

#### Scenario: The switch is off
- **GIVEN** an `i2c.yaml` that holds `global.compaction_hooks: off`
- **WHEN** the hook before a compaction and the hook at the start of a session run
- **THEN** neither hook prints a text

#### Scenario: No summary is saved with the switch off
- **GIVEN** an `i2c.yaml` that holds `global.compaction_hooks: off`, and a run whose run file names the session
- **WHEN** the hook after a compaction runs
- **THEN** no file is written

#### Scenario: The key is absent
- **GIVEN** an `i2c.yaml` with no `global.compaction_hooks`
- **WHEN** the hook before a compaction runs
- **THEN** its output names the heading `Session state`

#### Scenario: A checkout that is not set up
- **GIVEN** a checkout with no `i2c.yaml`
- **WHEN** the hook before a compaction and the hook at the start of a session run
- **THEN** neither hook prints a text

#### Scenario: No summary is saved in a checkout that is not set up
- **GIVEN** a checkout with no `i2c.yaml`, and a run whose run file names the session
- **WHEN** the hook after a compaction runs
- **THEN** no file is written

#### Scenario: A session in a subfolder
- **GIVEN** a session whose working directory is a subfolder of a checkout that is set up
- **WHEN** the hook before a compaction runs
- **THEN** it reads the `i2c.yaml` at the root of that checkout

#### Scenario: The workspace file turns the hooks off
- **GIVEN** a workspace file that holds `global.compaction_hooks: off`, and a repo below it whose `i2c.yaml` holds no such key
- **WHEN** the hook before a compaction runs in the repo
- **THEN** the hook prints no text

#### Scenario: A file from before the version
- **GIVEN** an `i2c.yaml` with no `version` that holds `parts.compaction_hooks: off`
- **WHEN** the hook before a compaction runs
- **THEN** the hook prints no text
