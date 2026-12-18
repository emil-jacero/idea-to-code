## MODIFIED Requirements

### Requirement: A migration program takes a config file to the current version
The setup skill SHALL hold a migration program that a session runs as a command on a folder. It SHALL read the `i2c.yaml` of that folder, find its version, and apply one step for each version up to the current one, in order. It SHALL need only `python3` and the YAML parser that the check script needs. The file that it writes SHALL pass the check script.

#### Scenario: A file from before the version
- **WHEN** the program runs on a repo whose `i2c.yaml` holds the blocks `parts` and `gates`, and the migration needs no value
- **THEN** the file holds the current version, `version: 8`, the block `global` and the block `repo`
- **AND** the check script passes on it

#### Scenario: No config file
- **WHEN** the program runs on a folder that holds no `i2c.yaml`
- **THEN** it exits 2 and names the missing file

#### Scenario: A file that is ahead
- **WHEN** the program runs on a file whose version is higher than the current one
- **THEN** it writes nothing, exits 1 and names the update of the plugin

### Requirement: The first step moves each key to its home
The step to version 1 SHALL move each key of the six blocks of the old form under `global` or `repo`, as the list of the keys names its home, and SHALL write the version as the first line. A file that holds the block `workspace` and no block of a repo SHALL become a workspace file: its `plannotator` SHALL become `global.plannotator`, and its block `workspace` SHALL hold no key. A block `agents` in such a file SHALL be removed and printed, because the old form did not read it there.

#### Scenario: The keys of a session
- **WHEN** the old file holds `parts.plannotator: on` and `agents.autonomy: run`
- **THEN** the new file holds `global.plannotator: on` and `global.autonomy: run`

#### Scenario: The older keys
- **WHEN** the old file holds `parts.review_tool: none` and `parts.chief_of_staff: on`
- **THEN** the new file holds `global.plannotator: off` and `global.autonomy: chief`, and neither old key

#### Scenario: A workspace file
- **WHEN** the old file holds only `workspace.plannotator: on`
- **THEN** the new file holds the current version, `version: 8`, as its first line, `global.plannotator: on` and a block `workspace` with no key

#### Scenario: A workspace file with an agents block
- **WHEN** the old file holds `workspace.plannotator: on` and `agents.autonomy: run`, and no block of a repo
- **THEN** the new file holds no `global.autonomy`, and the output names `agents.autonomy` as removed, with its value

#### Scenario: A file that was set up for many repos
- **WHEN** the old file holds `parts.many_repos: on` beside the blocks of a repo
- **THEN** the new file is a repo file, and the output names `parts.many_repos` as removed

### Requirement: The second step changes only the line of the version
Version 2 changes no key of `i2c.yaml`: it exists because the example OpenSpec config that setup copies into a repo changed. The step to version 2 SHALL change no key and no value, and SHALL need no value. On a file of version 1, the program SHALL write the current version on the line of the version, and SHALL keep each other byte of the file, each comment included. A file of version 1 SHALL still work: on such a file the check script SHALL exit 0 and print its line of news.

#### Scenario: A file of version 1
- **WHEN** the program runs on a file of version 1
- **THEN** the file holds the current version, `version: 8`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A file of version 1 with comments
- **WHEN** the program runs on a file of version 1 that holds a comment on the line of a key and a comment line between two blocks
- **THEN** the new file differs from the old one only in the line of the version, and the output holds no line that starts with `comment:`

#### Scenario: A trial run on a file of version 1
- **WHEN** the program runs with `--dry-run` on a file of version 1
- **THEN** the output says that the file would be at version 8, and the bytes of the file are unchanged

#### Scenario: A file of version 1 before its migration
- **WHEN** the check script runs on a file of version 1 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

### Requirement: The third step changes only the line of the version
Version 3 exists because the example OpenSpec config that setup copies into a repo changed two rules for the field `Evidence:`. The step to version 3 SHALL change no key and no value, and SHALL need no value. On a file of version 2, the program SHALL write the current version on the line of the version and SHALL keep each other byte of the file. A file of version 1 or 2 SHALL still work: the check script SHALL exit 0 on it and print its line of news.

#### Scenario: A file of version 2
- **WHEN** the program runs on a file of version 2
- **THEN** the file holds the current version, `version: 8`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A file of version 2 with comments
- **WHEN** the program runs on a file of version 2 that holds a comment on the line of a key and a comment line between two blocks
- **THEN** the new file differs from the old one only in the line of the version, and the output holds no line that starts with `comment:`

#### Scenario: A trial run on a file of version 2
- **WHEN** the program runs with `--dry-run` on a file of version 2
- **THEN** the output says that the file would be at version 8, and the bytes of the file are unchanged

#### Scenario: A file of version 2 before its migration
- **WHEN** the check script runs on a file of version 2 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

### Requirement: The step to version 4
Version 4 exists because the block `workspace` gained the optional key `openspec_store`. The step to version 4 SHALL change no key and no value, and SHALL need no value. On a file of version 3, the program SHALL write the current version on the line of the version and SHALL keep each other byte of the file. A file of version 1, 2 or 3 SHALL still work: the check script SHALL exit 0 on it and print its line of news.

#### Scenario: A file of version 3
- **WHEN** the program runs on a repo file of version 3
- **THEN** the file holds the current version, `version: 8`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A workspace file of version 3
- **WHEN** the program runs on a workspace file of version 3 that holds `workspace: {}`
- **THEN** the file holds the current version, `version: 8`, and `workspace: {}`, and each other byte is unchanged

#### Scenario: A file of version 3 with comments
- **WHEN** the program runs on a file of version 3 that holds a comment on the line of a key and a comment line between two blocks
- **THEN** the new file differs from the old one only in the line of the version

#### Scenario: A file of version 3 before its migration
- **WHEN** the check script runs on a file of version 3 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

### Requirement: The program turns a file into the kind of its folder
The migration program SHALL take `--kind workspace` and `--kind repo`. With `--kind workspace`, a repo file SHALL become a workspace file: `global` stays, `repo.openspec_store` becomes `workspace.openspec_store`, `repo.tracker` becomes `workspace.tracker`, and each other value of `repo` is removed and printed. A file from before the version SHALL go through the step to version 1 first. A file of the kind named SHALL keep its block. Without `--kind`, the kind of the file SHALL stay.

#### Scenario: A repo file in a workspace
- **WHEN** the program runs with `--kind workspace --yes` on a folder whose file holds `global.plannotator: on` and a block `repo` with gates, commands and rules
- **THEN** the file holds the current version, `version: 8`, `global.plannotator: on` and the block `workspace`, and the output names each value of the block `repo` as removed

#### Scenario: A file from before the version in a workspace
- **WHEN** the program runs with `--kind workspace --yes` on a file that holds the blocks `parts`, `gates` and `rules` and `agents.autonomy: run`
- **THEN** the file is a workspace file of the current version that holds `global.autonomy: run`

#### Scenario: The kind is already right
- **WHEN** the program runs with `--kind workspace` on a current workspace file in a folder that holds nothing of a repo
- **THEN** it exits 0 and changes no byte

#### Scenario: A repo file with a tracker in a workspace
- **WHEN** the program runs with `--kind workspace --yes` on a repo file that holds `repo.tracker` with `kind: issues` and `place: example-org/.github`
- **THEN** the file holds `workspace.tracker` with the same kind and place, and no `repo.tracker`

### Requirement: The fifth step changes only the line of the version
Version 5 exists because the block `repo` gained four optional keys: `commands.test_scope`, `property_tool`, `test_strategy` and `program_design`. The step to version 5 SHALL change no key and no value, and SHALL need no value. On a file of version 4, the program SHALL change only the number on the line of the version, and SHALL keep each other byte, each comment and line end included. A file of version 1 to 4 SHALL still work: the check script SHALL exit 0 on it with its line of news.

#### Scenario: A repo file of version 4
- **WHEN** the program runs on a repo file of version 4
- **THEN** the file holds the current version, `version: 8`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A workspace file of version 4
- **WHEN** the program runs on a workspace file of version 4 that holds `workspace.openspec_store`
- **THEN** the file holds the current version, `version: 8`, and the same `workspace.openspec_store`, and each other byte is unchanged

#### Scenario: A file of version 4 with comments and line ends of its own
- **WHEN** the program runs on a file of version 4 that holds a comment on the line of a key, a comment line between two blocks and Windows line ends
- **THEN** the new file differs from the old one only in the digit on the line of the version

#### Scenario: A second run
- **WHEN** the program runs again on the file that it migrated to the current version
- **THEN** it says that the file is current, exits 0 and changes no byte

#### Scenario: A file of version 4 before its migration
- **WHEN** the check script runs on a file of version 4 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

### Requirement: The step to version 6
Version 6 exists because the block `workspace` gained the optional key `tracker`. The step to version 6 SHALL change no key and no value, and SHALL need no value. On a file of version 5, the program SHALL write the current version on the line of the version and SHALL keep each other byte of the file. A file of version 1 to 5 SHALL still work: the check script SHALL exit 0 on it and print its line of news.

#### Scenario: A file of version 5
- **WHEN** the program runs on a repo file of version 5
- **THEN** the file holds the current version, `version: 8`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A workspace file of version 5
- **WHEN** the program runs on a workspace file of version 5 that holds `workspace.openspec_store: platform-enhancements`
- **THEN** the file holds the current version, `version: 8`, and the same store, and each other byte is unchanged

#### Scenario: A file of version 5 before its migration
- **WHEN** the check script runs on a file of version 5 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

### Requirement: The step to version 7
Version 7 exists because the block `repo` gained four optional keys: `commands.coverage`, `commands.planted_bugs`, `commands.doc_examples` and `verify.full_pass_at`. The step to version 7 SHALL change no key and no value, and SHALL need no value. On a file of version 6, the program SHALL write the current version on the line of the version and SHALL keep each other byte of the file. A file of version 1 to 6 SHALL still work: the check script SHALL exit 0 on it and print its line of news.

#### Scenario: A file of version 6
- **WHEN** the program runs on a repo file of version 6
- **THEN** the file holds the current version, `version: 8`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A workspace file of version 6
- **WHEN** the program runs on a workspace file of version 6 that holds `workspace.openspec_store: platform-enhancements`
- **THEN** the file holds the current version, `version: 8`, and the same store, and each other byte is unchanged

#### Scenario: A file of version 6 before its migration
- **WHEN** the check script runs on a file of version 6 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

## ADDED Requirements

### Requirement: The capture step changes only the line of the version
The version that holds `global.capture.proposals` SHALL be the next free version at the time of the build of the change `context-reconcile`. The step to it SHALL change no key and no value, and SHALL need no value, because the key is optional and its default is `confirm`: it writes the new version on the line of the version and keeps each other byte. A file of an older version SHALL still work.

#### Scenario: A file of the version before
- **WHEN** the program runs on a file of the version before the capture version
- **THEN** the file holds the capture version, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A file with comments
- **WHEN** the program runs on a file of the version before that holds a comment on the line of a key and a comment line between two blocks
- **THEN** the new file differs from the old one only in the line of the version, and the output holds no line that starts with `comment:`

#### Scenario: A trial run
- **WHEN** the program runs with `--dry-run` on a file of the version before
- **THEN** the output says that the file would be at the capture version, and the bytes of the file are unchanged

#### Scenario: The guide holds the section
- **WHEN** the migration guide is read
- **THEN** its last section is the capture version, holds each of the six parts, says that a file of an older version still works, and says that the program needs no value

#### Scenario: The record lists the key
- **WHEN** the record of the capture version under `maintainer/fixtures/setup-version/` is read
- **THEN** it holds the key `global.capture.proposals` among its keys

#### Scenario: The version is the next free one
- **WHEN** the build of the change writes the step
- **THEN** the version is one above the highest version that the migration program holds on the base of the branch
