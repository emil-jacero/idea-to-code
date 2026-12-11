## MODIFIED Requirements

### Requirement: A migration program takes a config file to the current version
The setup skill SHALL hold a migration program that a session runs as a command on a folder. It SHALL read the `i2c.yaml` of that folder, find its version, and apply one step for each version up to the current one, in order. It SHALL need only `python3` and the YAML parser that the check script needs. The file that it writes SHALL pass the check script.

#### Scenario: A file from before the version
- **WHEN** the program runs on a repo whose `i2c.yaml` holds the blocks `parts` and `gates`, and the migration needs no value
- **THEN** the file holds the current version, `version: 2`, the block `global` and the block `repo`
- **AND** the check script passes on it

#### Scenario: No config file
- **WHEN** the program runs on a folder that holds no `i2c.yaml`
- **THEN** it exits 2 and names the missing file

#### Scenario: A file that is ahead
- **WHEN** the program runs on a file whose version is higher than the current one
- **THEN** it writes nothing, exits 1 and names the update of the plugin

### Requirement: The program writes the whole file or nothing
When a step needs a value that the old file does not hold, the program SHALL write nothing, SHALL print each value that it needs with its key, and SHALL exit 3. A call that gives each needed value with the option `--set` SHALL write the whole file once. The program SHALL never leave a file that is migrated in part. A value given with `--set` that the file does not need SHALL get one line of the output that starts with `note:` and names its key, and SHALL NOT be written into the file.

#### Scenario: A value is needed
- **WHEN** the program runs on an old file that holds `parts.enhancement_store: on`
- **THEN** the bytes of the file are unchanged, the output names `repo.openspec_store`, and the program exits 3

#### Scenario: The value is given
- **WHEN** the program runs on that file with `--set repo.openspec_store=platform-enhancements`
- **THEN** the file holds `repo.openspec_store` with that id, and the check script passes on it

#### Scenario: A given value of the wrong kind
- **WHEN** the program gets a value that its key does not accept
- **THEN** it writes nothing and names the key

#### Scenario: A value that the file does not need
- **WHEN** the program runs with `--set repo.openspec_store=platform-enhancements` on a file whose migration needs no value, from before the version or of version 1
- **THEN** the output holds one line that starts with `note:` and names `repo.openspec_store`, the new file holds no `repo.openspec_store`, and the program exits 0

### Requirement: The program reports each move
The program SHALL print each key of the old file with its new key, or with the word removed. It SHALL print each value that it removed, in full. On a file from before the version, it SHALL keep the comment lines that stand above the first key of the old file, below the version, and SHALL print each other comment with its line and the old key that it stood at. On a file of version 1, each comment stays at its place, and the program SHALL print no comment.

#### Scenario: A key that moves
- **WHEN** the program migrates a file that holds `commands.check`
- **THEN** the output holds one line with `commands.check` and `repo.commands.check`

#### Scenario: A value is removed
- **WHEN** the program migrates a file that holds `parts.check_scripts: off` and `commands.slice_check` with a command
- **THEN** the new file holds no `repo.commands.slice_check`, and the output holds the command in full

#### Scenario: A comment between two blocks
- **WHEN** the program migrates a file with a comment line between the block `gates` and the block `rules`
- **THEN** the output holds the text of the comment, its line and the key `rules`

### Requirement: The first step moves each key to its home
The step to version 1 SHALL move each key of the six blocks of the old form under `global` or `repo`, as the list of the keys names its home, and SHALL give the file a version, which each later step raises. The program SHALL write the version as the first line. A file that holds the block `workspace` and no block of a repo SHALL become a workspace file: its `plannotator` SHALL become `global.plannotator`, and its block `workspace` SHALL hold no key. A block `agents` in such a file SHALL be removed and printed, because the old form did not read it there.

#### Scenario: The keys of a session
- **WHEN** the old file holds `parts.plannotator: on` and `agents.autonomy: run`
- **THEN** the new file holds `global.plannotator: on` and `global.autonomy: run`

#### Scenario: The older keys
- **WHEN** the old file holds `parts.review_tool: none` and `parts.chief_of_staff: on`
- **THEN** the new file holds `global.plannotator: off` and `global.autonomy: chief`, and neither old key

#### Scenario: A workspace file
- **WHEN** the old file holds only `workspace.plannotator: on`
- **THEN** the new file holds the current version, `version: 2`, as its first line, `global.plannotator: on` and a block `workspace` with no key

#### Scenario: A workspace file with an agents block
- **WHEN** the old file holds `workspace.plannotator: on` and `agents.autonomy: run`, and no block of a repo
- **THEN** the new file holds no `global.autonomy`, and the output names `agents.autonomy` as removed, with its value

#### Scenario: A file that was set up for many repos
- **WHEN** the old file holds `parts.many_repos: on` beside the blocks of a repo
- **THEN** the new file is a repo file, and the output names `parts.many_repos` as removed

### Requirement: A migration guide holds one section per version
The setup skill SHALL hold a migration guide with one section for each version. A section SHALL say why the version exists, whether a file of the version before still works, what the program does, what the session asks the owner, what the session changes in the other files that setup wrote, and when the migration is done. A section SHALL name each value that the program can need.

#### Scenario: The section of version 1
- **WHEN** the migration guide is read
- **THEN** its section of version 1 holds each of the six parts, and names `repo.openspec_store` and `repo.tracker.place` among what the session asks

#### Scenario: A stale line of a copied file
- **WHEN** the section of version 1 is read
- **THEN** it names the two lines of the OpenSpec config that release 0.7.0 changed in the example, and says to show them to the owner first

#### Scenario: The section of version 2
- **WHEN** the migration guide is read
- **THEN** its section of version 2 holds each of the six parts, says that a file of version 1 still works, and says that the program needs no value

#### Scenario: The stale rules of version 2
- **WHEN** the section of version 2 is read
- **THEN** it names each of the four rules of the OpenSpec config that version 2 changed in the example, and says to show them to the owner first

### Requirement: The version stands in four places that agree
The current version SHALL stand in the check script, as the last step of the migration program, as the last section of the migration guide and in the example config file. The tree check of the kit SHALL fail when two of them differ.

#### Scenario: The guide is behind
- **WHEN** the check script holds a current version that is one above the version of the last section of the migration guide
- **THEN** the tree check fails and names the migration guide

### Requirement: Each step of the program has a test on an old file
For each step of the migration program, the kit SHALL hold an old example file and a test that runs the program on it as a command. The test SHALL fail unless the check script passes on the result, and unless a second run changes nothing.

#### Scenario: The step to version 1
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file from before the version, and sees a pass of the check script and an unchanged file after a second run

#### Scenario: The step to version 2
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file of version 1, and sees a pass of the check script and an unchanged file after a second run

## ADDED Requirements

### Requirement: The second step changes only the line of the version
Version 2 changes no key of `i2c.yaml`: it exists because the example OpenSpec config that setup copies into a repo changed. The step to version 2 SHALL change no key and no value, and SHALL need no value. On a file of version 1, the program SHALL write `version: 2` on the line of the version, and SHALL keep each other byte of the file, each comment included. A file of version 1 SHALL still work: on such a file the check script SHALL exit 0 and print its line of news.

#### Scenario: A file of version 1
- **WHEN** the program runs on a file of version 1
- **THEN** the file holds `version: 2`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A file of version 1 with comments
- **WHEN** the program runs on a file of version 1 that holds a comment on the line of a key and a comment line between two blocks
- **THEN** the new file differs from the old one only in the line of the version, and the output holds no line that starts with `comment:`

#### Scenario: A trial run on a file of version 1
- **WHEN** the program runs with `--dry-run` on a file of version 1
- **THEN** the output says that the file would be at version 2, and the bytes of the file are unchanged

#### Scenario: A file of version 1 before its migration
- **WHEN** the check script runs on a file of version 1 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`
