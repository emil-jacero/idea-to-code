# Spec Delta

## MODIFIED Requirements

### Requirement: An optional part may be bound to one harness
A skill of an optional part MAY work in one supported harness only. Such a skill SHALL name that harness in its first paragraph, and SHALL stop with one line that names the reason when a session of another harness loads it. Every other skill of the plugin SHALL work in each supported harness, as before. The chief of staff skill and the worker skill SHALL be bound to Claude Code. In a harness other than Claude Code, the value `chief` of `agents.autonomy` SHALL act as `run`.

#### Scenario: The chief of staff skill is loaded in agy
- **WHEN** a session in `agy` loads the chief of staff skill
- **THEN** the session starts no worker session and writes no file
- **AND** its answer is one line that says the chief of staff needs Claude Code

#### Scenario: The rest of the plugin in agy
- **WHEN** a session in `agy` runs a step command in a repo with `agents.autonomy: chief`
- **THEN** the step command runs at `run`, and names `chief` acting as `run` in its first answer
