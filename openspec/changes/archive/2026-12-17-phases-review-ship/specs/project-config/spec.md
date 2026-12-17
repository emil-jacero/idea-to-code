## MODIFIED Requirements

### Requirement: An absent key keeps its default
A key of the `repo.commands` block, of the `repo.rules` block or of the `global` block that `i2c.yaml` does not state SHALL keep the default of the skill that reads it. A key that is the switch of its part is the exception: when it is absent, the repo has no such part.

#### Scenario: No word cap in the file
- **WHEN** `i2c.yaml` holds no `repo.rules.pull_request.word_cap`
- **THEN** the pull request skill uses its default of 250 words as the indicator of the length of a body

#### Scenario: No model for a size
- **WHEN** `i2c.yaml` holds `global.models.large` and no `global.models.medium`
- **THEN** a medium sub-agent runs on the default model of the table

### Requirement: A check script checks the config file
The plugin SHALL hold a check script that a skill runs as a command on a repo. The script SHALL fail and name the key when the file holds an unknown key, a value of the wrong kind or no value for a required key. It SHALL need only `python3` and a YAML parser. Setup SHALL run it after each write of the file. Each of the four step commands SHALL run it before its first other write, and SHALL stop when it fails.

#### Scenario: A key with a typing error
- **WHEN** `i2c.yaml` holds `repo.rules.pull_request.wordcap`
- **THEN** the check script fails and names that key

#### Scenario: A wrong kind of value
- **WHEN** `repo.gates.plan` holds `maybe`
- **THEN** the check script fails and names the key and the values that it accepts

#### Scenario: A step command meets a broken file
- **WHEN** a step command starts in a repo whose `i2c.yaml` fails the check script
- **THEN** the step command writes nothing else and shows the messages of the script

### Requirement: Build, verify and a method skill alone stop at an old place
Build, verify, ship and a method skill that reads a rule (commit, pull request, code review, domain modeling) and runs outside the four step commands SHALL NOT convert. In a repo that holds an old place, each SHALL stop before any write and name `/idea-to-code:setup`.

#### Scenario: Build finds old places
- **WHEN** build starts in a repo whose OpenSpec config still holds a `Tests:` line in its `context:` block
- **THEN** build writes nothing and names `/idea-to-code:setup`

#### Scenario: Ship finds old places
- **WHEN** Ship starts in a repo whose OpenSpec config still holds a `Tests:` line in its `context:` block
- **THEN** Ship writes nothing and names `/idea-to-code:setup`

### Requirement: Idea, build and verify need the config file
Idea, build, verify and ship SHALL stop in a repo that holds no `i2c.yaml` and no rule in an old place. The stop SHALL name `/idea-to-code:setup`, and SHALL come before any other write. A method skill that runs outside the four step commands SHALL go on with its defaults in such a repo.

#### Scenario: Idea in a repo with no config file
- **WHEN** a person starts the Idea phase in a repo that holds no `i2c.yaml` and no rule in an old place
- **THEN** the Idea phase writes no run folder and names `/idea-to-code:setup`

#### Scenario: A method skill runs alone
- **WHEN** a person asks for a commit in a repo that holds no `i2c.yaml`, outside the four step commands
- **THEN** the commit skill writes the commit with its defaults

### Requirement: The switches of a repo file
A repo file SHALL hold these switches, each `on` or `off`: `global.plannotator`, `repo.specs`, `repo.side_steps`, `repo.gates.plan` and `repo.gates.result`. Each SHALL be required. `repo.gates.result` SHALL switch the final review at Ship: with `on` the owner sees the final review, with `off` Ship shows none. The check script SHALL fail and name a switch that is missing or that holds another value.

#### Scenario: A switch is missing
- **WHEN** a repo file holds no `repo.side_steps`
- **THEN** the check script fails and names the key

#### Scenario: The switch of Plannotator is missing
- **WHEN** a repo file holds every other required key and no `global.plannotator`
- **THEN** the check script fails and names `global.plannotator`

#### Scenario: The result gate is on
- **WHEN** `repo.gates.result` is `on` and verify has passed a change
- **THEN** Ship shows the final review to the owner before it pushes

#### Scenario: The result gate is off
- **WHEN** `repo.gates.result` is `off` and verify has passed a change
- **THEN** Ship shows no final review and goes on

### Requirement: A step command shows the news of the check script
When the check script exits 0 and prints a line that starts with `news:`, each of the four step commands SHALL show that line in its first answer, and SHALL go on.

#### Scenario: A build in a repo that is behind
- **WHEN** the build starts in a repo whose file is behind and still works
- **THEN** the first answer of the build holds the line of news, and the build goes on
