## ADDED Requirements

### Requirement: The step to version 7
Version 7 exists because the block `repo` gained four optional keys: `commands.coverage`, `commands.planted_bugs`, `commands.doc_examples` and `verify.full_pass_at`. The step to version 7 SHALL change no key and no value, and SHALL need no value. On a file of version 6, the program SHALL write the current version on the line of the version and SHALL keep each other byte of the file. A file of version 1 to 6 SHALL still work: the check script SHALL exit 0 on it and print its line of news.

#### Scenario: A file of version 6
- **WHEN** the program runs on a repo file of version 6
- **THEN** the file holds `version: 7`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A workspace file of version 6
- **WHEN** the program runs on a workspace file of version 6 that holds `workspace.openspec_store: platform-enhancements`
- **THEN** the file holds `version: 7` and the same store, and each other byte is unchanged

#### Scenario: A file of version 6 before its migration
- **WHEN** the check script runs on a file of version 6 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

### Requirement: The migration to version 7 takes two checks out of the verify rules
In the migration to version 7, the session SHALL remove the check of the code review and the check for unasked work from a repo's `openspec/verify.md` where each stands as the template of an earlier version wrote it, and SHALL keep each other line of the file. A check that the repo changed SHALL stay, and verify's reader of the verify rules skips it.

#### Scenario: The verify rules of a migrated repo
- **WHEN** a repo of version 6 holds `openspec/verify.md` with the two checks as the template wrote them, and setup migrates it to version 7
- **THEN** the file holds neither check, and each other line stays as it was

#### Scenario: A check that the repo changed
- **WHEN** the repo changed the text of the check of the code review in its `openspec/verify.md`
- **THEN** the migration to version 7 leaves that check in the file

## MODIFIED Requirements

### Requirement: A migration program takes a config file to the current version
The setup skill SHALL hold a migration program that a session runs as a command on a folder. It SHALL read the `i2c.yaml` of that folder, find its version, and apply one step for each version up to the current one, in order. It SHALL need only `python3` and the YAML parser that the check script needs. The file that it writes SHALL pass the check script.

#### Scenario: A file from before the version
- **WHEN** the program runs on a repo whose `i2c.yaml` holds the blocks `parts` and `gates`, and the migration needs no value
- **THEN** the file holds the current version, `version: 7`, the block `global` and the block `repo`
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
- **THEN** the new file holds the current version, `version: 7`, as its first line, `global.plannotator: on` and a block `workspace` with no key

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

#### Scenario: The section of version 3
- **WHEN** the migration guide is read
- **THEN** its section of version 3 holds each of the six parts, says that a file of version 1 or 2 still works, and says that the program needs no value

#### Scenario: The stale rules of version 3
- **WHEN** the section of version 3 is read
- **THEN** it names the rule on the Slices section and the rule on a change with no Slices section, the two rules of the OpenSpec config that version 3 changed in the example, and says to show them to the owner first

#### Scenario: The section of version 4
- **WHEN** the migration guide is read
- **THEN** its section of version 4 holds each of the six parts, says that a file of version 1, 2 or 3 still works, and says that the program needs no value for the step

#### Scenario: The cleanup of version 4
- **WHEN** the section of version 4 is read
- **THEN** it says to run the program with `--kind workspace --dry-run` in a folder that setup names a workspace, to show the owner the whole list, to ask one yes, and only then to run it with `--yes`
- **AND** it says to ask the owner whether to keep an `openspec/` folder that the program refuses

#### Scenario: The section of version 5
- **WHEN** the migration guide is read
- **THEN** its section of version 5 holds each of the six parts, names the four new optional keys, says that a file of version 1, 2, 3 or 4 still works, and says that the program needs no value for the step

#### Scenario: The section of version 6
- **WHEN** the migration guide is read
- **THEN** its section of version 6 holds each of the six parts, says that a file of version 1 to 5 still works, and says that the program needs no value for the step

#### Scenario: The section of version 7
- **WHEN** the migration guide is read
- **THEN** its section of version 7 holds each of the six parts, names the four new optional keys `repo.commands.coverage`, `repo.commands.planted_bugs`, `repo.commands.doc_examples` and `repo.verify.full_pass_at`, says that a file of version 1 to 6 still works, and says that the program needs no value for the step
- **AND** it says that the session asks the owner three questions, one for each of the three commands, with none as an answer, and that none writes no key
- **AND** it says to recommend a command that the repo already shows, and to ask no question for `repo.verify.full_pass_at`

### Requirement: Each step of the program has a test on an old file
For each step of the migration program, the kit SHALL hold an old example file and a test that runs the program on it as a command. The test SHALL fail unless the check script passes on the result, and unless a second run changes nothing.

#### Scenario: The step to version 1
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file from before the version, and sees a pass of the check script and an unchanged file after a second run

#### Scenario: The step to version 2
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file of version 1, and sees a pass of the check script and an unchanged file after a second run

#### Scenario: The step to version 3
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file of version 2, and sees a pass of the check script and an unchanged file after a second run

#### Scenario: The step to version 4
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file of version 3, and sees a pass of the check script and an unchanged file after a second run

#### Scenario: The step to version 5
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file of version 4, and sees a pass of the check script and an unchanged file after a second run

#### Scenario: The step to version 6
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file of version 5, and sees a pass of the check script and an unchanged file after a second run

#### Scenario: The step to version 7
- **WHEN** the tests of the kit run
- **THEN** one test runs the program on an example file of version 6, and sees a pass of the check script and an unchanged file after a second run

### Requirement: The second step changes only the line of the version
Version 2 changes no key of `i2c.yaml`: it exists because the example OpenSpec config that setup copies into a repo changed. The step to version 2 SHALL change no key and no value, and SHALL need no value. On a file of version 1, the program SHALL write the current version on the line of the version, and SHALL keep each other byte of the file, each comment included. A file of version 1 SHALL still work: on such a file the check script SHALL exit 0 and print its line of news.

#### Scenario: A file of version 1
- **WHEN** the program runs on a file of version 1
- **THEN** the file holds the current version, `version: 7`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A file of version 1 with comments
- **WHEN** the program runs on a file of version 1 that holds a comment on the line of a key and a comment line between two blocks
- **THEN** the new file differs from the old one only in the line of the version, and the output holds no line that starts with `comment:`

#### Scenario: A trial run on a file of version 1
- **WHEN** the program runs with `--dry-run` on a file of version 1
- **THEN** the output says that the file would be at version 7, and the bytes of the file are unchanged

#### Scenario: A file of version 1 before its migration
- **WHEN** the check script runs on a file of version 1 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

### Requirement: The third step changes only the line of the version
Version 3 exists because the example OpenSpec config that setup copies into a repo changed two rules for the field `Evidence:`. The step to version 3 SHALL change no key and no value, and SHALL need no value. On a file of version 2, the program SHALL write the current version on the line of the version and SHALL keep each other byte of the file. A file of version 1 or 2 SHALL still work: the check script SHALL exit 0 on it and print its line of news.

#### Scenario: A file of version 2
- **WHEN** the program runs on a file of version 2
- **THEN** the file holds the current version, `version: 7`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A file of version 2 with comments
- **WHEN** the program runs on a file of version 2 that holds a comment on the line of a key and a comment line between two blocks
- **THEN** the new file differs from the old one only in the line of the version, and the output holds no line that starts with `comment:`

#### Scenario: A trial run on a file of version 2
- **WHEN** the program runs with `--dry-run` on a file of version 2
- **THEN** the output says that the file would be at version 7, and the bytes of the file are unchanged

#### Scenario: A file of version 2 before its migration
- **WHEN** the check script runs on a file of version 2 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

### Requirement: The step to version 4
Version 4 exists because the block `workspace` gained the optional key `openspec_store`. The step to version 4 SHALL change no key and no value, and SHALL need no value. On a file of version 3, the program SHALL write the current version on the line of the version and SHALL keep each other byte of the file. A file of version 1, 2 or 3 SHALL still work: the check script SHALL exit 0 on it and print its line of news.

#### Scenario: A file of version 3
- **WHEN** the program runs on a repo file of version 3
- **THEN** the file holds the current version, `version: 7`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A workspace file of version 3
- **WHEN** the program runs on a workspace file of version 3 that holds `workspace: {}`
- **THEN** the file holds the current version, `version: 7`, and `workspace: {}`, and each other byte is unchanged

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
- **THEN** the file holds the current version, `version: 7`, `global.plannotator: on` and the block `workspace`, and the output names each value of the block `repo` as removed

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
- **THEN** the file holds the current version, `version: 7`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A workspace file of version 4
- **WHEN** the program runs on a workspace file of version 4 that holds `workspace.openspec_store`
- **THEN** the file holds the current version, `version: 7`, and the same `workspace.openspec_store`, and each other byte is unchanged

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
- **THEN** the file holds the current version, `version: 7`, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A workspace file of version 5
- **WHEN** the program runs on a workspace file of version 5 that holds `workspace.openspec_store: platform-enhancements`
- **THEN** the file holds the current version, `version: 7`, and the same store, and each other byte is unchanged

#### Scenario: A file of version 5 before its migration
- **WHEN** the check script runs on a file of version 5 that holds each required key
- **THEN** it exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`
