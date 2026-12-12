## ADDED Requirements

### Requirement: The capture key sets what a proposal does
The `global` block SHALL accept the block `capture` with the one key `proposals`, whose value is `confirm`, `off` or `direct`. This key SHALL NOT be required: the check script SHALL pass on a file without it, and an absent key SHALL mean `confirm`. The check script SHALL fail on another value of `proposals`, on another key under `global.capture`, and on a `capture` that is not a mapping, and SHALL name the key and the values it accepts.

#### Scenario: Each value passes
- **WHEN** `i2c.yaml` holds `global.capture.proposals` set to `confirm`, `direct` or `off`
- **THEN** the check script passes for each

#### Scenario: The key is absent
- **WHEN** `i2c.yaml` holds each required key and no `global.capture`
- **THEN** the check script passes

#### Scenario: Another value
- **WHEN** `i2c.yaml` holds `global.capture.proposals: sometimes`
- **THEN** the check script fails and names `global.capture.proposals` and the three values

#### Scenario: Another key under capture
- **WHEN** `i2c.yaml` holds `global.capture.transcripts: on`
- **THEN** the check script fails and names `global.capture.transcripts`

#### Scenario: Capture is no mapping
- **WHEN** `i2c.yaml` holds `global.capture: on`
- **THEN** the check script fails and names `global.capture`

### Requirement: The key is listed and the workspace file wins
The list of the check script (`--keys`) SHALL name `global.capture.proposals` as optional with its three values, and `skills/setup/CONFIG.md` SHALL name it in a code span. A workspace file that states the key SHALL give one line that names the key, its value and the file, and says that the workspace file wins over the repo file.

#### Scenario: The key is in the list
- **WHEN** the check script runs with `--keys`
- **THEN** one line names `global.capture.proposals` as optional

#### Scenario: The workspace file states the key
- **WHEN** a workspace `i2c.yaml` holds `global.capture.proposals: direct`
- **THEN** the check script prints one line that names the key, `direct` and the file, and says that the workspace file wins

### Requirement: The capture key raises no config version
The check script SHALL accept a file at the current config version that holds `global.capture.proposals`, and this change SHALL not change the current version. The next free version belongs to the reconcile change.

#### Scenario: A file at the current version holds the key
- **WHEN** `i2c.yaml` is at the current version and holds the key
- **THEN** the check script passes and prints no `news:` line
