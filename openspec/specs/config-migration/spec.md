# config-migration Specification

## Purpose

Defines how a repo that is set up follows a newer plugin: the migration program that rewrites the config file, the migration guide that the session follows, and the checks of the kit that keep both in step with the version.

## Requirements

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

### Requirement: The program refuses an old file that misses a switch
The program SHALL refuse a file from before the version that misses a switch of the block `parts` which every release of the old form required: one of `enhancement_store`, `tracker_issues`, `many_repos`, `commit_type_releases`, `specs`, `side_steps`, `glossary_and_decision_records` and `check_scripts`, or the switch of Plannotator, which is `plannotator` or the older `review_tool`. It SHALL write nothing, exit 1 and name each missing switch.

#### Scenario: An old file that misses a switch
- **WHEN** the program runs on a file from before the version whose block `parts` holds no `commit_type_releases`
- **THEN** it writes nothing, exits 1 and names `parts.commit_type_releases`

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

### Requirement: A second run changes nothing
On a file of the current version the program SHALL write nothing, SHALL say that the file is current, and SHALL exit 0.

#### Scenario: A second run
- **WHEN** the program runs a second time on a file that it migrated
- **THEN** the file holds the same bytes as after the first run, and the output says that the file is current

### Requirement: The program can show its moves without a write
With the option `--dry-run`, the program SHALL print what it would do, and SHALL write nothing.

#### Scenario: A trial run
- **WHEN** the program runs with `--dry-run` on an old file that needs no value
- **THEN** the output holds each move, and the bytes of the file are unchanged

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

### Requirement: No value is lost without a word
Each value of the old file SHALL stand in the new file unchanged, at its new key, or SHALL be printed as removed. A text SHALL keep each character, a list its items and their order, and a switch its state.

#### Scenario: A text with marks
- **WHEN** the program migrates a file whose `rules.merge` holds a colon, a backtick and a double quote
- **THEN** `repo.rules.merge` of the new file, read by the parser, equals the old text

#### Scenario: A switch written as a YAML boolean
- **WHEN** the old file holds `gates.plan: true`
- **THEN** the new file holds `repo.gates.plan: on`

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

### Requirement: The first step turns five switches into places
The step to version 1 SHALL write no switch for a part that a key names. A switch that was `on` SHALL give the key of its part: the path `GLOSSARY.md`, the folder of the old rule on decision records when the repo holds it, and a needed value for the store and for the tracker. A switch that was `off` SHALL give no key, and the values of its part SHALL be removed. The ADR folder is the one exception, with a requirement of its own.

#### Scenario: The glossary is on
- **WHEN** the old file holds `parts.glossary_and_decision_records: on`
- **THEN** the new file holds `repo.glossary: "GLOSSARY.md"`

#### Scenario: The glossary is off
- **WHEN** the old file holds `parts.glossary_and_decision_records: off`
- **THEN** the new file holds no `repo.glossary`

#### Scenario: An ADR folder that exists
- **WHEN** the old rule on the ADR folder names `adr/`, and the repo holds a folder `adr`
- **THEN** the new file holds `repo.adr_folder: "adr/"`

#### Scenario: An ADR folder that does not exist
- **WHEN** the old rule on the ADR folder names `adr/`, and the repo holds no such folder
- **THEN** the new file holds no `repo.adr_folder`

#### Scenario: The tracker is on
- **WHEN** the old file holds `parts.tracker_issues: on`, and the call gives no value
- **THEN** the program writes nothing and names `repo.tracker.place` as a value that it needs

#### Scenario: Releases from commit types are off
- **WHEN** the old file holds `parts.commit_type_releases: off` and `rules.release.releases` with a text
- **THEN** the new file holds no `repo.rules.release.releases`, and the output holds the text in full

### Requirement: The first step finds the ADR folder of the old rule
The old rule on the ADR folder is the text of `rules.decision_records.adr_folder`, or, in a file with no such key, the old default: the folder `adr/`. The step to version 1 SHALL take a folder from that rule only as a name in backticks, as a word that holds a slash, or as the whole text of the rule: never a part of a name, and never another word of a sentence. The output SHALL name the folder that the step took.

#### Scenario: The ADR folder of the old default
- **WHEN** the old file holds no rule on the ADR folder, and the repo holds a folder `adr`
- **THEN** the new file holds `repo.adr_folder: "adr/"`

#### Scenario: An ADR folder below another folder
- **WHEN** the old rule on the ADR folder is `docs/adr`, and the repo holds the folder `docs/adr`
- **THEN** `repo.adr_folder` of the new file names the folder `docs/adr`, and not the folder `docs`

#### Scenario: An ADR folder named by one word
- **WHEN** the old rule on the ADR folder is `decisions`, and the repo holds a folder `decisions`
- **THEN** `repo.adr_folder` of the new file names the folder `decisions`

#### Scenario: A word of a sentence is no folder
- **WHEN** the old rule on the ADR folder is the sentence "Decision records go to docs/adr, beside the other docs", and the repo holds a folder `docs` and no folder `docs/adr`
- **THEN** the new file holds no `repo.adr_folder`, and the output holds the sentence in full as removed

#### Scenario: The output names the folder
- **WHEN** the step writes `repo.adr_folder` from the old rule `docs/adr`, or from the old default
- **THEN** one line of the output names `repo.adr_folder` with the folder that the step took

### Requirement: The ADR folder is kept when the switch of the glossary was off
The step to version 1 SHALL write `repo.adr_folder` when the repo holds the folder of the old rule, also when the old switch of the glossary was `off`: the old form read that folder whatever the switch said. The output SHALL then say that the offer to record a decision is now on.

#### Scenario: An ADR folder with the glossary off
- **WHEN** the old file holds `parts.glossary_and_decision_records: off`, and the repo holds the folder of the old rule on the ADR folder
- **THEN** the new file holds `repo.adr_folder`, and one line of the output says that the offer to record a decision is now on

### Requirement: The first step says when the offer of a decision is lost
When the old switch of the glossary was `on` and the new file names neither `repo.adr_folder` nor the rule of a decision home, the output of the step to version 1 SHALL say that the offer to record a decision is off, and SHALL name the two keys that turn it on.

#### Scenario: The glossary was on and the repo has no place for a decision
- **WHEN** the old file holds `parts.glossary_and_decision_records: on` and no rule of a decision home, and the repo holds no ADR folder
- **THEN** the output says that the offer to record a decision is off, and names `repo.adr_folder` and the rule of the decision home as the keys that turn it on

### Requirement: The sentence on tracking follows the store and the tracker
The step to version 1 SHALL move the sentence of `rules.tracking` to `repo.rules.own.tracking` when the switch of the store or of the tracker was `on`, and SHALL remove and print it when both were `off`. A key `rules.own.tracking` of the old file SHALL keep its value: the sentence is then printed as removed, and the output SHALL say that the track question now reads `repo.rules.own.tracking`.

#### Scenario: The sentence on tracking
- **WHEN** the old file holds `rules.tracking` with a text and `parts.tracker_issues: on`, and the call gives the place of the tracker
- **THEN** the new file holds that text under `repo.rules.own.tracking`

#### Scenario: The sentence on tracking with the store and the tracker off
- **WHEN** the old file holds `rules.tracking` with a text, and both `parts.enhancement_store` and `parts.tracker_issues` are `off`
- **THEN** the new file holds no `repo.rules.own.tracking`, and the output holds the text in full

#### Scenario: A section of the project's own that is named tracking
- **WHEN** the old file holds `rules.own.tracking` and `rules.tracking`, each with a value, and `parts.tracker_issues: on`
- **THEN** the new file holds the value of `rules.own.tracking` unchanged, the output holds the text of `rules.tracking` in full as removed, and one line says that the track question now reads `repo.rules.own.tracking`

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

### Requirement: The version stands in four places that agree
The current version SHALL stand in the check script, as the last step of the migration program, as the last section of the migration guide and in the example config file. The tree check of the kit SHALL fail when two of them differ.

#### Scenario: The guide is behind
- **WHEN** the check script holds a current version that is one above the version of the last section of the migration guide
- **THEN** the tree check fails and names the migration guide

### Requirement: A change to what setup writes raises the version
The kit SHALL hold a stored record for the current version: the keys that the check script accepts, and a hash of each example file that setup copies into a repo. A test of the kit SHALL fail when the keys or such a file differ from the record. Its message SHALL name what the change owes: a new version, a step of the program and a section of the guide.

#### Scenario: A key is added and the version stays
- **WHEN** the check script accepts a key that the record of the current version does not hold
- **THEN** the test fails, and its message names the new version, the step and the section

#### Scenario: A copied example file changes and the version stays
- **WHEN** the example OpenSpec config differs from its hash in the record of the current version
- **THEN** the test fails, and its message names the file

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

### Requirement: The program removes what an earlier setup wrote into a workspace
With `--kind workspace`, the program SHALL list each item in the folder that setup writes into a repo and not into a workspace: the block `repo` of `i2c.yaml`, `openspec/`, each folder `openspec-*` that is no link and the file `.openspec-target` under `.agents/skills/`, each folder or link `openspec-*` under `.claude/skills/`, the build line and the verify line word for word in `AGENTS.md` and `CLAUDE.md`, and each folder that the removal leaves empty. The list SHALL hold nothing else.

#### Scenario: A trial run on a workspace set up as a repo
- **WHEN** the program runs with `--kind workspace --dry-run` on a folder that holds a repo file, `openspec/` with only its config and `verify.md`, twelve folders `openspec-*` under `.agents/skills/` and under `.claude/skills/`, and the build line and the verify line in `AGENTS.md`
- **THEN** the output lists each of those items, and no byte of the folder changes

#### Scenario: A line of the owner's own
- **WHEN** `AGENTS.md` holds a line that mentions `openspec-apply-change` and is not the build line word for word
- **THEN** that line is not on the list

#### Scenario: A link under the generated skills
- **WHEN** the folder holds a link `openspec-*` under `.agents/skills/`, to a folder or to nothing
- **THEN** the list of `--kind workspace --dry-run` does not name that link, and `--yes` keeps it

### Requirement: The cleanup waits for one yes
With `--dry-run`, the program SHALL print the cleanup list and write nothing. Without `--yes`, and with a list that is not empty, it SHALL exit 3, print the list and the line `needs: --yes`, and write nothing. With `--yes`, it SHALL write the file and remove exactly the list; `.claude/settings.json`, the line `@AGENTS.md`, the section `## Text rules` and every other line and file SHALL stay. A second run SHALL find nothing to remove.

#### Scenario: No yes
- **WHEN** the program runs with `--kind workspace` and no `--yes` on that folder
- **THEN** it exits 3, prints the list and `needs: --yes`, and no byte of the folder changes

#### Scenario: The yes
- **WHEN** the program runs with `--kind workspace --yes` on that folder
- **THEN** each listed item is gone, `.claude/settings.json`, the line `@AGENTS.md` and the section `## Text rules` are unchanged, and a second run lists nothing

### Requirement: The program keeps an openspec folder that holds work
With `--kind workspace`, the program SHALL refuse a folder whose `openspec/` holds a change folder other than `archive/`, or a spec: it SHALL exit 1, name each change and each spec, and write nothing. With `--keep-openspec`, it SHALL leave `openspec/` out of the list, and SHALL go on.

#### Scenario: A change in the folder
- **WHEN** the program runs with `--kind workspace --yes` on a folder whose `openspec/changes/` holds the change `add-login`
- **THEN** it exits 1, names `add-login`, and no byte of the folder changes

#### Scenario: The owner keeps the folder
- **WHEN** the program runs with `--kind workspace --keep-openspec --yes` on that folder
- **THEN** `openspec/` with its change stays, and each other item of the list is gone

### Requirement: The repo kind turns a workspace file into a repo file
With `--kind repo`, a workspace file SHALL become a repo file, with the switches of a repo at the defaults of the example file, `workspace.openspec_store` SHALL become `repo.openspec_store`, and `workspace.tracker` SHALL become `repo.tracker`.

#### Scenario: A workspace file in a repo
- **WHEN** the program runs with `--kind repo --yes` on a folder whose file holds `global.plannotator: on` and `workspace.openspec_store: platform-enhancements`
- **THEN** the file is a repo file that holds the five switches of a repo and `repo.openspec_store: platform-enhancements`, and the check script passes on it

#### Scenario: A workspace file with a tracker in a repo
- **WHEN** the program runs with `--kind repo --yes` on a workspace file that holds `workspace.tracker` with `kind: issues` and `place: example-org/.github`
- **THEN** the repo file holds `repo.tracker` with the same kind and place, and the check script passes on it

### Requirement: The repo kind removes what setup writes only into a workspace
With `--kind repo`, the program SHALL list the two sections that setup writes into the guide of a workspace, `## Workspace` and the section on shared terms and decisions, where `AGENTS.md` or `CLAUDE.md` holds them as setup wrote them. It SHALL treat that list as the kind `workspace` treats its own: `--dry-run`, exit 3 with `needs: --yes`, and the removal with `--yes`.

#### Scenario: A folder set up as a workspace by mistake
- **WHEN** the program runs with `--kind repo --yes` on a folder whose `AGENTS.md` holds the section `## Workspace` that setup wrote, and a section of the owner's own
- **THEN** the section `## Workspace` is gone, the owner's section stays, and the file `i2c.yaml` is a repo file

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

### Requirement: The migration to version 7 takes two checks out of the verify rules
In the migration to version 7, the session SHALL remove the check of the code review and the check for unasked work from a repo's `openspec/verify.md` where each stands as the template of an earlier version wrote it, and SHALL keep each other line of the file. A check that the repo changed SHALL stay, and verify's reader of the verify rules skips it.

#### Scenario: The verify rules of a migrated repo
- **WHEN** a repo of version 6 holds `openspec/verify.md` with the two checks as the template wrote them, and setup migrates it to version 7
- **THEN** the file holds neither check, and each other line stays as it was

#### Scenario: A check that the repo changed
- **WHEN** the repo changed the text of the check of the code review in its `openspec/verify.md`
- **THEN** the migration to version 7 leaves that check in the file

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
