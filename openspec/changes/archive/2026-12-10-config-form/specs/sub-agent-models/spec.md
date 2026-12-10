# Spec Delta

## MODIFIED Requirements

### Requirement: A size names a model in Claude Code
In Claude Code, the session SHALL start each sub-agent on the model of its size. The table SHALL give the default model of each size: Haiku for `small`, Sonnet for `medium` and Opus for `large`. A value of `global.models.small`, `global.models.medium` or `global.models.large` in `i2c.yaml` SHALL replace the default of that size.

#### Scenario: No model in the config
- **WHEN** a build starts a code writer in Claude Code, in a repo whose `i2c.yaml` holds no `global.models`
- **THEN** the code writer runs on Sonnet

#### Scenario: The project changes one size
- **WHEN** `i2c.yaml` holds `global.models.medium: opus`
- **THEN** the code writer and the docs writer run on Opus, and the test writer still runs on the default of `large`

### Requirement: In agy a sub-agent runs on the model of the session
In `agy`, a skill SHALL start each sub-agent with no model, and the table SHALL say in one sentence that the sizes hold in Claude Code only.

#### Scenario: A build in agy
- **WHEN** a build starts a test writer in `agy`, in a repo whose `i2c.yaml` holds `global.models.large`
- **THEN** the test writer runs on the model of the session, and the build goes on
