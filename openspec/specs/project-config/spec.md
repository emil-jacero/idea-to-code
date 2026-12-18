# project-config Specification

## Purpose

Defines the config file of a project: the one committed file that holds the settings of the flow in a repo, how the skills read it, what checks it, and what happens in a repo that does not hold it yet.

## Requirements

### Requirement: Six rules sections stand in the config file
The skills SHALL read the commit rules, the release rules, the pull request rules, the merge rule, the rules on decision records and the written standards from the `repo.rules` block of `i2c.yaml`. No skill SHALL read one of these six sections from the repo guide or from a rules file. The `## Text rules` section SHALL stay in the repo guide, and the skills SHALL read it there.

#### Scenario: The commit skill reads its rules
- **WHEN** the `idea-to-code:commit` skill writes a commit message in a repo whose `i2c.yaml` holds `repo.rules.commit.subject`
- **THEN** the message follows that value
- **AND** the `Project rules:` line of the skill names `i2c.yaml`

#### Scenario: Text rules stay in the repo guide
- **WHEN** the repo guide holds a `## Text rules` section with an `Attribution:` point
- **THEN** the commit skill and the pull request skill follow that point
- **AND** the check script fails on an `i2c.yaml` that holds a `repo.rules.text` key

### Requirement: The form of a rule in the file
A labelled rule SHALL be a key of its section under `repo.rules`, with its value in the words of the project. A rule in free words SHALL be an item of the list `added` of its section. A pointer line SHALL be an item of the list `read` of its section, with a `file` inside the repo and the task `before` which the skill reads it. A section of the project's own SHALL stand under `repo.rules.own`, and the check script SHALL accept any key there.

#### Scenario: An added rule
- **WHEN** `repo.rules.pull_request.added` holds one rule in free words
- **THEN** the pull request skill follows it as written
- **AND** the check script passes

#### Scenario: A section of the project's own
- **WHEN** `repo.rules.own` holds a section that the plugin does not know
- **THEN** the check script passes
- **AND** no skill of the plugin reads that section unless a rule of the project points at it

### Requirement: The commands and the gates stand in the config file
The `repo.commands` block SHALL hold the check command, the test command, the test-file patterns, the two check scripts and the test list command, under the keys `check`, `test`, `test_files`, `slice_check`, `test_check` and `test_scope`. The `repo.gates` block SHALL hold `plan` and `result`, each `on` or `off`. The skills SHALL read them there and run each command through the runner. No skill SHALL read a command or a gate from `openspec/config.yaml` or the repo guide.

#### Scenario: Verify runs the test command
- **WHEN** verify runs in a repo whose `i2c.yaml` holds `repo.commands.test`
- **THEN** verify runs that command once on each pass, through the runner

#### Scenario: A gate is off
- **WHEN** `repo.gates.plan` is `off` and the write stage of the Idea phase has written a change folder
- **THEN** the plan gate has the outcome `off`
- **AND** its record names the config file as the source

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

### Requirement: A key in both places is put to the owner
When a key stands in `i2c.yaml` and in an old place with another value, the conversion SHALL put one question to the owner, and SHALL change neither value before the answer.

#### Scenario: A key stands in both places
- **WHEN** `i2c.yaml` holds `repo.rules.pull_request.word_cap: 250` and an old section holds `Word cap: 300`
- **THEN** the conversion asks the owner one question, and changes neither value before the answer

### Requirement: Plannotator is one switch
`global.plannotator` SHALL be `on` or `off`. With `on`, the questions, gates and reports of a run SHALL go to the Plannotator Inbox. With `off`, they SHALL go to the chat. No other value SHALL name a review tool.

#### Scenario: Plannotator is no tool name
- **WHEN** `i2c.yaml` holds `global.plannotator: none`
- **THEN** the check script fails, and names the key and the values `on` and `off`

### Requirement: Chief with Plannotator off is reported
With Plannotator off for the repo, the check script SHALL report `global.autonomy: chief` as acting as `run`, and SHALL NOT fail for it.

#### Scenario: Chief with Plannotator off
- **WHEN** `i2c.yaml` holds `global.autonomy: chief` and `global.plannotator: off`
- **THEN** the check script passes, and reports that `chief` acts as `run` while Plannotator is off

### Requirement: The switch of the compaction hooks is optional
The `global` block SHALL accept the switch `compaction_hooks`, `on` or `off`, for the compaction hooks. This key SHALL NOT be required: the check script SHALL pass on a file without it, and an absent key SHALL mean `on`.

#### Scenario: The switch of the compaction hooks is absent
- **WHEN** `i2c.yaml` holds each required key and no `global.compaction_hooks`
- **THEN** the check script passes

#### Scenario: The switch of the compaction hooks is stated
- **WHEN** `i2c.yaml` holds `global.compaction_hooks: off`
- **THEN** the check script passes

#### Scenario: The switch of the compaction hooks holds another value
- **WHEN** `i2c.yaml` holds `global.compaction_hooks: sometimes`
- **THEN** the check script fails and names `global.compaction_hooks`

### Requirement: Idea and setup convert the old places
An old place is a rules section of the six in the repo guide or in a rules file, the `Rules file:` line, or a command line or a gate line outside `i2c.yaml`. Idea and setup SHALL convert a repo that holds one: they SHALL move each old value into `i2c.yaml` in its own words, at its key of the current version, remove the old line, make no commit, and tell the owner each file that changed.

#### Scenario: Idea finds a rules file
- **WHEN** the Idea phase starts in a repo whose rules file holds `## Commit rules` and whose repo guide holds a `Rules file:` line
- **THEN** `i2c.yaml` holds those rules under `repo.rules.commit`, and the heading and the `Rules file:` line are gone
- **AND** the Idea phase names each file that changed and makes no commit

### Requirement: Idea, build and verify need the config file
Idea, build, verify and ship SHALL stop in a repo that holds no `i2c.yaml` and no rule in an old place. The stop SHALL name `/idea-to-code:setup`, and SHALL come before any other write. A method skill that runs outside the four step commands SHALL go on with its defaults in such a repo.

#### Scenario: Idea in a repo with no config file
- **WHEN** a person starts the Idea phase in a repo that holds no `i2c.yaml` and no rule in an old place
- **THEN** the Idea phase writes no run folder and names `/idea-to-code:setup`

#### Scenario: A method skill runs alone
- **WHEN** a person asks for a commit in a repo that holds no `i2c.yaml`, outside the four step commands
- **THEN** the commit skill writes the commit with its defaults

### Requirement: The check script warns of an unused OpenSpec skill
When the repo holds the folder of one of the seven OpenSpec skills that setup deletes, the check script SHALL print a warning that names each such folder and `/idea-to-code:setup`, and SHALL still exit 0 when the config file passes.

#### Scenario: An update brought apply back
- **WHEN** `.claude/skills/openspec-apply-change` exists and `i2c.yaml` is valid
- **THEN** the check script prints a warning that names that folder and `/idea-to-code:setup`
- **AND** it exits 0

### Requirement: One config file at the root of a repo
A repo that runs the flow SHALL hold one config file, `i2c.yaml`, at its root, and a commit SHALL carry it. The file SHALL hold the choices of the project, the same for every person and agent, and no choice of one person.

#### Scenario: A fresh clone
- **WHEN** a person clones a repo that is set up, outside any workspace
- **THEN** `i2c.yaml` at the root of the clone holds the version, the switches, the gates, the commands and the six rules sections of the project
- **AND** a step command runs there with no other file of the flow than the repo guide and the OpenSpec config

### Requirement: A config file holds a version, the block global and one kind block
The file `i2c.yaml` SHALL hold the key `version`, the block `global`, and exactly one of the blocks `repo` and `workspace`, and no other top-level key. A file with the block `repo` is a repo file. A file with the block `workspace` is a workspace file. The check script SHALL fail on a file that holds both blocks or neither, and on any other top-level key, and SHALL name the key.

#### Scenario: A repo file
- **WHEN** `i2c.yaml` holds `version`, `global` and `repo`, each with its required keys
- **THEN** the check script passes

#### Scenario: Both kinds in one file
- **WHEN** `i2c.yaml` holds the block `repo` and the block `workspace`
- **THEN** the check script fails and names `workspace`

#### Scenario: Neither kind
- **WHEN** `i2c.yaml` holds `version` and `global`, and neither `repo` nor `workspace`
- **THEN** the check script fails and names both blocks as the ones that it accepts

#### Scenario: A block that the file does not know
- **WHEN** a file with `version: 1` holds a top-level key `parts`
- **THEN** the check script fails and names the key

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

### Requirement: The keys of the global block
The block `global` SHALL hold only the keys `plannotator`, `compaction_hooks` and `autonomy`, and the block `models`. `global.autonomy` SHALL be `step`, `run` or `chief`. `global.models` SHALL hold only `small`, `medium` and `large`, each the name of a model as text. In a repo file each key but `global.plannotator` SHALL be optional. In a workspace file each key SHALL be optional. The check script SHALL fail and name any other key, and any value that a key does not accept.

#### Scenario: No autonomy in the file
- **WHEN** a repo file holds no `global.autonomy`
- **THEN** the check script passes
- **AND** each run of the repo has the autonomy `step` unless its run file or the workspace file names another

#### Scenario: The project sets a default autonomy
- **WHEN** a repo file holds `global.autonomy: run`
- **THEN** the check script passes

#### Scenario: A value that is no autonomy
- **WHEN** `i2c.yaml` holds `global.autonomy: gate`
- **THEN** the check script fails, and names the key and the three values that it accepts

#### Scenario: One model and no autonomy
- **WHEN** `i2c.yaml` holds `global.models.large` and no other optional key of the block
- **THEN** the check script passes

#### Scenario: An unknown size
- **WHEN** `i2c.yaml` holds `global.models.huge`
- **THEN** the check script fails and names the key

### Requirement: The workspace file wins for each key of global
The workspace file is the `i2c.yaml` in the folder that holds the main checkout of a repo, when that file holds the block `workspace`. A key of `global` that the workspace file states SHALL win over the same key of the repo file. A key that it leaves out SHALL leave the value of the repo file. A session SHALL name the file that such a value came from. A repo SHALL run with no workspace file.

#### Scenario: The workspace wins
- **WHEN** the `i2c.yaml` of a repo holds `global.plannotator: off` and the workspace file holds `global.plannotator: on`
- **THEN** the questions and gates of a run go to the Inbox, and the session names the workspace file as the source

#### Scenario: The workspace leaves a key out
- **WHEN** the workspace file holds no `global.autonomy` and the repo file holds `global.autonomy: run`
- **THEN** a run of the repo has the autonomy `run`, from the repo file

#### Scenario: A lone clone
- **WHEN** the folder above the repo holds no `i2c.yaml`
- **THEN** the session uses the `global` block of the repo

#### Scenario: The file above is a repo file
- **WHEN** the `i2c.yaml` in the folder above the main checkout holds the block `repo` and `global.plannotator: off`, and the repo below holds `global.plannotator: on`
- **THEN** Plannotator is on for the repo below

### Requirement: The check script checks the workspace file
When the check script runs on a repo, it SHALL also check the workspace file, and SHALL name that file in each finding on it. The block `workspace` SHALL hold only the keys that the requirement on the block `workspace` names, and a workspace file SHALL hold no key of a repo. On a pass, the check script SHALL print one line for each key of `global` that the workspace file states, with the key, its value and the file.

#### Scenario: Another key in the block
- **WHEN** a `workspace` block holds a `gates` key
- **THEN** the check script fails and names the key

#### Scenario: The keys that win are named
- **WHEN** the check script runs on a repo below a workspace file that holds `global.autonomy: run`
- **THEN** it passes, and prints one line that names `global.autonomy`, the value `run` and the workspace file

#### Scenario: A workspace file from before the version
- **WHEN** the file above the main checkout holds `workspace.plannotator: on` and no `version`
- **THEN** the check script fails, names that file and names `/idea-to-code:setup`

### Requirement: A key that names a place or a command is the switch of its part
Where a key names a file, a folder, a command or a store, the key SHALL be the switch of its part: a present key means that the repo has the part, and an absent key means that it has none. This holds for `repo.glossary`, `repo.adr_folder`, `repo.openspec_store`, `repo.tracker`, `workspace.tracker`, `repo.commands.slice_check`, `repo.commands.test_check` and `repo.rules.release.releases`. The file SHALL hold no second key that turns such a part on or off.

#### Scenario: The repo names no store
- **WHEN** `i2c.yaml` holds no `repo.openspec_store` and the grill of the Idea phase reaches its track question
- **THEN** the grill asks no track question for a store

#### Scenario: The repo names a store
- **WHEN** `i2c.yaml` holds `repo.openspec_store` with an id, and the grill of the Idea phase reaches its track question
- **THEN** the grill asks one track question for the store, and names the store by that id

#### Scenario: The repo names a tracker
- **WHEN** `i2c.yaml` holds `repo.tracker`, and the grill of the Idea phase reaches its track question
- **THEN** the grill asks whether the work is part of an open tracking item in that place, and offers no new item

#### Scenario: A check script is named
- **WHEN** `i2c.yaml` holds `repo.commands.slice_check` with a command
- **THEN** the build runs that command where a slice is checked

#### Scenario: No check script is named
- **WHEN** `i2c.yaml` holds no `repo.commands.slice_check`
- **THEN** no skill runs a slice check script, and the session checks the slice by hand

#### Scenario: No rule on releases from commit types
- **WHEN** `i2c.yaml` holds no `repo.rules.release.releases`
- **THEN** the commit skill takes the type from the kind of the edit

### Requirement: The places of a repo
`repo.glossary` SHALL be the path of the glossary file, and `repo.adr_folder` the path of the folder of the decision records, each inside the repo. `repo.openspec_store` SHALL be the id of the OpenSpec store of the repo, as text. `repo.tracker` SHALL hold `kind` and `place`: `kind` SHALL be `issues`, and `place` SHALL be text. The check script SHALL fail and name the key on a value of another kind.

#### Scenario: A path outside the repo
- **WHEN** `i2c.yaml` holds `repo.glossary: "../GLOSSARY.md"`
- **THEN** the check script fails and names the key

#### Scenario: A tracker of another kind
- **WHEN** `i2c.yaml` holds `repo.tracker.kind: files`
- **THEN** the check script fails, and names the key and the value `issues`

#### Scenario: A tracker with no place
- **WHEN** `i2c.yaml` holds `repo.tracker.kind: issues` and no `repo.tracker.place`
- **THEN** the check script fails and names `repo.tracker.place`

### Requirement: The offers to write a term or a decision follow the places
The grill SHALL offer to write a settled term only in a repo that names `repo.glossary`, and SHALL write it into that file. It SHALL offer to record a decision only in a repo that names `repo.adr_folder` or the rule `repo.rules.decision_records.decision_home`. A write that the owner asks for in the session SHALL still run.

#### Scenario: No glossary is named
- **WHEN** a grill settles a new term in a repo whose `i2c.yaml` holds no `repo.glossary`
- **THEN** the grill makes no offer to write the term

#### Scenario: A decision home and no ADR folder
- **WHEN** the owner answers an architecture question in a repo that names a decision home and no `repo.adr_folder`
- **THEN** the grill may offer to record the decision, and writes it into the decision home on a yes

#### Scenario: No place for a decision
- **WHEN** the owner answers an architecture question in a repo that names neither `repo.adr_folder` nor a decision home
- **THEN** the grill makes no offer to record the decision

### Requirement: The config file holds a version
`version` SHALL be a whole number of 1 or more. It says which setup the folder holds. Each change of the plugin that changes what setup writes into a repo SHALL raise the current version by one. A file with no `version` is a file from before the version.

#### Scenario: The first version
- **WHEN** a repo file holds `version: 1` and each required key
- **THEN** the check script passes

#### Scenario: A version that is no whole number
- **WHEN** `i2c.yaml` holds `version: v1alpha1`
- **THEN** the check script fails, and names the key and that it accepts a whole number of 1 or more

### Requirement: The check script acts on the version
The check script SHALL compare the `version` of a file with the current version of the plugin. On a file from before the version, and on a file whose version no longer works, it SHALL exit 1 and name `/idea-to-code:setup`. On a file that is behind and still works, it SHALL exit 0 and print one line that starts with `news:` and names `/idea-to-code:setup`. On a file whose version is higher than the current one, it SHALL exit 1 and name the update of the plugin.

#### Scenario: A file from before the version
- **WHEN** `i2c.yaml` holds the blocks `parts` and `gates` and no `version`
- **THEN** the check script exits 1 with one finding that names `/idea-to-code:setup`

#### Scenario: A file that is behind and still works
- **WHEN** the version of a file is one below the current version, and a file of that version still works
- **THEN** the check script exits 0 and prints one line that starts with `news:` and names `/idea-to-code:setup`

#### Scenario: A file that is ahead
- **WHEN** the version of a file is one above the current version
- **THEN** the check script exits 1 and names the update of the plugin

#### Scenario: A current file
- **WHEN** the version of a file is the current version
- **THEN** the check script prints no line that starts with `news:`

### Requirement: A step command shows the news of the check script
When the check script exits 0 and prints a line that starts with `news:`, each of the four step commands SHALL show that line in its first answer, and SHALL go on.

#### Scenario: A build in a repo that is behind
- **WHEN** the build starts in a repo whose file is behind and still works
- **THEN** the first answer of the build holds the line of news, and the build goes on

### Requirement: The check script lists the keys that it accepts
With the option `--keys`, the check script SHALL print each key that it accepts, one per line, with its kind of value and whether it is required, and SHALL read no config file. The list of the keys in the setup skill SHALL name each of them.

#### Scenario: The list on request
- **WHEN** the check script runs with `--keys`
- **THEN** it exits 0, and its output holds a line for `repo.gates.plan` that names a switch and says required

#### Scenario: The list of the setup skill is complete
- **WHEN** the list of the keys in the setup skill is compared with the output of `--keys`
- **THEN** each key of the output stands in the list

### Requirement: The kit names only keys of the current form
No file under `skills/`, `docs/reference/`, `examples/` or `profiles/`, and neither `README.md` nor `workflow.html`, SHALL name a key of the old form of `i2c.yaml`. The tree check of the kit SHALL fail on such a name, and SHALL name the file and the line. The migration program and the migration guide are left out, because they name the old keys that they move.

#### Scenario: An old key in a skill
- **WHEN** a skill file names `parts.specs`
- **THEN** the tree check fails, and names the file and the line

#### Scenario: The migration guide names an old key
- **WHEN** the migration guide names `parts.enhancement_store`
- **THEN** the tree check does not fail for it

### Requirement: The reference says that the form is not final
The reference document of setup SHALL say that the form of `i2c.yaml` is not final: a new version may stop the step commands until setup has run. It SHALL say that setup can run again at any time, and that a run in a current repo changes nothing.

#### Scenario: The reference document of setup
- **WHEN** `docs/reference/setup.md` is read
- **THEN** it holds a sentence that says that a new version may stop the step commands until setup has run

### Requirement: The block workspace names the OpenSpec store and the tracker
The block `workspace` SHALL hold two optional keys: `openspec_store`, the id of the OpenSpec store of the workspace, as text, and `tracker`, which holds `kind` and `place` as `repo.tracker` does. A present key SHALL name its place, and an absent key SHALL mean that the workspace has none. The block SHALL hold no other key. The check script SHALL fail and name a value of another kind and any other key.

#### Scenario: A workspace with a store
- **WHEN** a workspace file holds `workspace.openspec_store: platform-enhancements`
- **THEN** the check script passes on it

#### Scenario: A workspace with no store
- **WHEN** a workspace file holds `workspace: {}`
- **THEN** the check script passes on it

#### Scenario: A glossary in the workspace block
- **WHEN** a workspace file holds `workspace.glossary: "GLOSSARY.md"`
- **THEN** the check script fails and names `workspace.glossary`

#### Scenario: A store that is no text
- **WHEN** a workspace file holds `workspace.openspec_store: [a, b]`
- **THEN** the check script fails, and names the key and that it accepts text

#### Scenario: A workspace with a tracker
- **WHEN** a workspace file holds `workspace.tracker` with `kind: issues` and `place: example-org/.github`
- **THEN** the check script passes on it

#### Scenario: A workspace tracker of another kind
- **WHEN** a workspace file holds `workspace.tracker.kind: files`
- **THEN** the check script fails, and names `workspace.tracker.kind` and the value `issues`

#### Scenario: A workspace tracker with no place
- **WHEN** a workspace file holds `workspace.tracker.kind: issues` and no `workspace.tracker.place`
- **THEN** the check script fails and names `workspace.tracker.place`

### Requirement: A cross-repo decision below a workspace names the store of the workspace
In a repo whose workspace file names `workspace.openspec_store`, and whose `i2c.yaml` holds no `repo.rules.decision_records.cross_repo_decisions`, the domain-modeling skill SHALL name a decision that binds several repos to the owner as an open next step to record in that store, by its id. It SHALL write nothing into the store and nothing into the workspace. A repo's own rule on cross-repo decisions SHALL win. With no workspace file, or no store in it, the default of the skill SHALL stay.

#### Scenario: The store is the default
- **WHEN** the owner settles a decision that binds two repos, in a repo with no rule on cross-repo decisions, below a workspace file that names the store `platform-enhancements`
- **THEN** the skill names the decision as an open next step for the store `platform-enhancements`, and writes no file

#### Scenario: The repo's own rule wins
- **WHEN** the repo's `i2c.yaml` holds a rule on cross-repo decisions that names a tracking issue
- **THEN** the skill follows that rule and does not name the store of the workspace

#### Scenario: A lone clone
- **WHEN** the repo has no workspace file above it
- **THEN** the skill follows its default for a decision that binds several repos

### Requirement: The keys of the test list, the property tool and the test strategy document
The block `repo` SHALL accept three optional keys: `commands.test_scope`, a map of `command`, a list of words that is required and not empty, and `each`, `path` or `folder`, optional; `property_tool`, the name of a tool for property tests that the repo has; and `test_strategy`, the path of the test strategy document from the root of the repo. An absent key SHALL keep the behaviour of today. The check script SHALL fail and name a key whose value has the wrong kind.

#### Scenario: A test list of a Python repo
- **WHEN** a repo file holds `repo.commands.test_scope.command: [python3, -m, pytest]` and no `each`
- **THEN** the check script passes, and the runner passes each test as its path

#### Scenario: A command given as one string
- **WHEN** a repo file holds `repo.commands.test_scope.command: "pytest -q"`
- **THEN** the check script fails, names `repo.commands.test_scope.command` and says that it accepts a list of words

#### Scenario: An unknown way to pass a test
- **WHEN** a repo file holds `repo.commands.test_scope.each: file`
- **THEN** the check script fails, names `repo.commands.test_scope.each` and names `path` and `folder`

#### Scenario: A test list with no command
- **WHEN** a repo file holds `repo.commands.test_scope` with `each: folder` and no `command`
- **THEN** the check script fails and names `repo.commands.test_scope.command`

#### Scenario: The property tool and the document
- **WHEN** a repo file holds `repo.property_tool: hypothesis` and `repo.test_strategy: docs/test-strategy.md`
- **THEN** the check script passes

#### Scenario: A file of today
- **WHEN** a repo file holds none of the three keys
- **THEN** the check script passes on it, a slice runs the whole suite, the test writer writes no property test, and the repo has no test strategy document

### Requirement: Each topic of Program design has a switch
The block `repo` SHALL accept the optional map `program_design` with four optional switches, each `on` or `off`: `interfaces`, `libraries`, `errors` and `layout_and_names`. An absent switch, and an absent map, SHALL mean `on`. The check script SHALL fail and name a switch that holds another value, and a key of the map that is not one of the four.

#### Scenario: One topic off
- **WHEN** a repo file holds `repo.program_design.libraries: off`
- **THEN** the check script passes, and the other three topics are on

#### Scenario: A switch with another value
- **WHEN** a repo file holds `repo.program_design.errors: maybe`
- **THEN** the check script fails and names `repo.program_design.errors`

#### Scenario: A topic that does not exist
- **WHEN** a repo file holds `repo.program_design.tests: off`
- **THEN** the check script fails and names `repo.program_design.tests`

#### Scenario: The keys are listed
- **WHEN** the check script runs with `--keys`
- **THEN** its output holds a line for each of the four switches, each a switch and not required

### Requirement: The keys of verify
The block `repo` MAY hold four keys of verify, each optional: `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`, each a command as text that is not empty, and `repo.verify.full_pass_at`, a whole number of 1 or more. The check script SHALL refuse a wrong value and name the key and the kind it accepts. An absent command SHALL turn its step off.

#### Scenario: A repo with the three commands
- **WHEN** `i2c.yaml` holds `repo.commands.coverage: "sh scripts/coverage.sh"`, `repo.commands.planted_bugs: "gremlins unleash --diff"` and `repo.commands.doc_examples: "python3 -m doctest README.md"`
- **THEN** the check script passes

#### Scenario: A count of zero
- **WHEN** `i2c.yaml` holds `repo.verify.full_pass_at: 0`
- **THEN** the check script exits 1 and names `repo.verify.full_pass_at` and a whole number of 1 or more

#### Scenario: A command that is no text
- **WHEN** `i2c.yaml` holds `repo.commands.coverage` as a list
- **THEN** the check script exits 1 and names `repo.commands.coverage` and text

#### Scenario: The keys of verify are listed
- **WHEN** the check script runs with `--keys`
- **THEN** it lists the four keys, each with its kind and `optional`

#### Scenario: A file with none of the keys
- **WHEN** a file of version 7 holds none of the four keys
- **THEN** the check script passes, and verify runs no lead tool and no examples, and takes the count 3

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

### Requirement: Each skill that reads the glossary reads repo.glossary first
Each skill that reads the glossary of a repo SHALL read the file that `repo.glossary` in `i2c.yaml` names. With no such key, it SHALL fall back to `GLOSSARY.md`, or to the glossary file that the repo guide names. The config reference SHALL list each such skill as a reader of the key.

#### Scenario: A glossary at another path
- **WHEN** a build starts a code writer in a repo whose `i2c.yaml` holds `repo.glossary: "docs/terms.md"` and whose repo guide names no glossary
- **THEN** the brief of the code writer names `docs/terms.md` as the glossary

#### Scenario: A repo with no key
- **WHEN** the code review lists its standards sources in a repo whose `i2c.yaml` holds no `repo.glossary` and whose root holds `GLOSSARY.md`
- **THEN** `GLOSSARY.md` is on the list, as before
