## ADDED Requirements

### Requirement: Idea and setup convert the old places
An old place is a rules section of the six in the repo guide or in a rules file, the `Rules file:` line, or a command line or a gate line outside `i2c.yaml`. Idea and setup SHALL convert a repo that holds one: they SHALL move each old value into `i2c.yaml` in its own words, remove the old line, make no commit, and tell the owner each file that changed.

#### Scenario: Idea finds a rules file
- **WHEN** the Idea phase starts in a repo whose rules file holds `## Commit rules` and whose repo guide holds a `Rules file:` line
- **THEN** `i2c.yaml` holds those rules under `rules.commit`, and the heading and the `Rules file:` line are gone
- **AND** the Idea phase names each file that changed and makes no commit

### Requirement: Idea, build and verify need the config file
Idea, build and verify SHALL stop in a repo that holds no `i2c.yaml` and no rule in an old place. The stop SHALL name `/idea-to-code:setup`, and SHALL come before any other write. A method skill that runs outside the three step commands SHALL go on with its defaults in such a repo.

#### Scenario: Idea in a repo with no config file
- **WHEN** a person starts the Idea phase in a repo that holds no `i2c.yaml` and no rule in an old place
- **THEN** the Idea phase writes no run folder and names `/idea-to-code:setup`

#### Scenario: A method skill runs alone
- **WHEN** a person asks for a commit in a repo that holds no `i2c.yaml`, outside the three step commands
- **THEN** the commit skill writes the commit with its defaults

## MODIFIED Requirements

### Requirement: The commands and the gates stand in the config file
The `commands` block SHALL hold the check command, the test command, the test-file patterns and the two check scripts of the repo, under the keys `check`, `test`, `test_files`, `slice_check` and `test_check`. The `gates` block SHALL hold the keys `plan` and `result`, each `on` or `off`. The skills SHALL read them there. No skill SHALL read a command or a gate line from the `context:` block of `openspec/config.yaml` or from the repo guide.

#### Scenario: Verify runs the test command
- **WHEN** verify runs in a repo whose `i2c.yaml` holds `commands.test`
- **THEN** verify runs that command once

#### Scenario: A gate is off
- **WHEN** `gates.plan` is `off` and the write stage of the Idea phase has written a change folder
- **THEN** the plan gate has the outcome `off`
- **AND** its record names the config file as the source

### Requirement: A switch that is off wins
A skill SHALL read the switch of a part before any other key of that part. A part that is off SHALL behave as that part does in a repo that does not have it. The check script SHALL report each key of a part that is off, and SHALL NOT fail for it.

#### Scenario: A switch disagrees with a value
- **WHEN** `parts.check_scripts` is `off` and `commands.slice_check` holds a command
- **THEN** no skill runs that command
- **AND** the check script reports the key and passes

#### Scenario: The enhancement store is off
- **WHEN** `parts.enhancement_store` is `off` and the grill of the Idea phase reaches its track question
- **THEN** the grill asks no track question for a store

### Requirement: A check script checks the config file
The plugin SHALL hold a check script that a skill runs as a command on a repo. The script SHALL fail and name the key when the file holds an unknown key, a value of the wrong kind or no value for a required key. It SHALL need only `python3` and a YAML parser. Setup SHALL run it after each write of the file. Each of the three step commands SHALL run it before its first other write, and SHALL stop when it fails.

#### Scenario: A key with a typing error
- **WHEN** `i2c.yaml` holds `rules.pull_request.wordcap`
- **THEN** the check script fails and names that key

#### Scenario: A wrong kind of value
- **WHEN** `gates.plan` holds `maybe`
- **THEN** the check script fails and names the key and the values that it accepts

#### Scenario: A step command meets a broken file
- **WHEN** a step command starts in a repo whose `i2c.yaml` fails the check script
- **THEN** the step command writes nothing else and shows the messages of the script

### Requirement: Build, verify and a method skill alone stop at an old place
Build, verify and a method skill that reads a rule (commit, pull request, code review, domain modeling) and runs outside the three step commands SHALL NOT convert. In a repo that holds an old place, each SHALL stop before any write and name `/idea-to-code:setup`.

#### Scenario: Build finds old places
- **WHEN** build starts in a repo whose OpenSpec config still holds a `Tests:` line in its `context:` block
- **THEN** build writes nothing and names `/idea-to-code:setup`

## REMOVED Requirements

### Requirement: Explore, propose and setup convert the old places
**Reason**: Explore and propose are now the Idea phase.
**Migration**: Use "Idea and setup convert the old places".

### Requirement: A step command needs the config file
**Reason**: Its scenario names explore, which is now the Idea phase.
**Migration**: Use "Idea, build and verify need the config file".
