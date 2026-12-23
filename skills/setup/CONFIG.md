# The keys of `i2c.yaml`

`i2c.yaml` is the config file of a project. It stands at the root of the repo, and a commit carries it. It holds the choices of the project, the same for every person and agent. This file lists every key: its kind of value and the skill that reads it. The default of a key stays in the skill that reads it, and `examples/i2c.yaml` of the plugin writes each default out. A key that is the switch of its part has no default: the example shows a value or a placeholder for it. `python3 <folder of the setup skill>/check_config.py --keys` prints the same keys, and a test holds the two lists together.

## The file

- The top-level keys are `version`, the block `global` and exactly one of the blocks `repo` and `workspace`, and no other key. A file with `repo` is a repo file. A file with `workspace` is a workspace file.
- A repo file states five switches: `global.plannotator`, `repo.specs`, `repo.side_steps`, `repo.gates.plan` and `repo.gates.result`. Every other key is optional. In a workspace file each key of `global` is optional.
- An absent key keeps the default of the skill that reads it. The exceptions are a key that names a place or a command, which is the switch of its part, and `repo.commands.test_files`, as the section `repo` says.
- A switch is `on` or `off`, written as those two words. The check script also accepts the YAML values true and false.
- Check the file after each write: `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. Exit 0: the file is well formed. The script prints its reports: one line that starts with `news:` for a file that is behind and still works, one line for each key of `global` that the workspace file states, one line that says `chief` acts as `run` while Plannotator is off, and one `warning:` line for each unused OpenSpec skill folder or link that is back in the repo. Exit 1: one line per finding, with the file, the key and what it accepts. Exit 2: the root holds no `i2c.yaml`.
- A file with no `version` is a file from before the version, such as one that holds the old block `parts`. The check script gives one finding for the whole file, names `/idea-to-code:setup`, and checks no key of the old form. A file whose version is below the oldest version that still works gets the same one finding. A file whose version is below the current one and not below that oldest version exits 0 with one line of news that names `/idea-to-code:setup`. A file whose version is above the current one, a repo file or a workspace file, exits 1 with one finding that names the update of the plugin, and no key of it is checked.

## `version`

A whole number of 1 or more. The current version is 8. Setup writes it as the first line of the file. Each change of the plugin that changes what setup writes into a repo raises it by one.

## `global`

The choices that a workspace file may state for each repo below it. In a repo file only `global.plannotator` is required.

| Key | Value | Read by |
|---|---|---|
| `global.plannotator` | `on` or `off`: `on` sends the questions, gates and reports of a run to the Plannotator Inbox, `off` to the chat | `idea-to-code:owner-gate`, `idea-to-code:grilling` |
| `global.compaction_hooks` | `on` or `off`; this key may be absent, and then it means `on` | the hooks of the plugin, for a compaction |
| `global.autonomy` | `step`, `run` or `chief`; `chief` acts as `run` while `global.plannotator` is `off`, and the check script reports it | `idea-to-code:grilling`, `idea-to-code:chief-of-staff` |
| `global.models` | the block of the three keys below, each optional | each skill that starts a sub-agent |
| `global.models.small` | text, a model name | each skill that starts a sub-agent |
| `global.models.medium` | text, a model name | each skill that starts a sub-agent |
| `global.models.large` | text, a model name | each skill that starts a sub-agent |
| `global.capture` | the block of the one key below, optional | the proposer and the capture hooks of the log |
| `global.capture.proposals` | `confirm`, `direct` or `off`, written in quotes for `off` because YAML reads a bare off as false; this key may be absent, and then it means `confirm` | the proposer and the capture hooks of the log |

The workspace file wins for each key of `global`: a key that it states wins over the same key of the repo file, and a key that it leaves out leaves the value of the repo file. A session names the file that the value came from. The workspace file is the `i2c.yaml` in the folder that holds the primary checkout of the repo, when that file holds the block `workspace`. A file there that holds the block `repo` is another repo.

## `repo`

The choices of one repo. A key that names a place or a command is the switch of its part: a present key means that the repo has the part, and an absent key means that it has none. This holds for `repo.glossary`, `repo.adr_folder`, `repo.openspec_store`, `repo.tracker`, `repo.commands.slice_check`, `repo.commands.test_check`, `repo.commands.coverage`, `repo.commands.planted_bugs`, `repo.commands.doc_examples`, `repo.commands.test_scope`, `repo.property_tool`, `repo.test_strategy` and `repo.rules.release.releases`. The file holds no second key that turns such a part on or off.

| Key | Value | Read by |
|---|---|---|
| `repo.specs` | `on` or `off`, required | `idea-to-code:slice-build`, `idea-to-code:verify` |
| `repo.glossary` | path of the glossary file, inside the repo | `idea-to-code:domain-modeling`, `idea-to-code:idea`, `idea-to-code:tdd`, `idea-to-code:diagnosing-bugs`, `idea-to-code:codebase-design`, `idea-to-code:pr`, `idea-to-code:code-review`, `idea-to-code:slice-build` |
| `repo.adr_folder` | path of the folder of the decision records, inside the repo | `idea-to-code:domain-modeling`, `idea-to-code:code-review`, `idea-to-code:tdd`, `idea-to-code:diagnosing-bugs`, `idea-to-code:slice-build`, `idea-to-code:idea`, `idea-to-code:verify` |
| `repo.openspec_store` | text, the id of the OpenSpec store | `idea-to-code:idea` |
| `repo.tracker` | the block of the two keys below | `idea-to-code:idea`, `idea-to-code:setup`, `idea-to-code:tracking` |
| `repo.tracker.kind` | `issues`; required with `repo.tracker` | `idea-to-code:idea`, `idea-to-code:setup`, `idea-to-code:tracking` |
| `repo.tracker.place` | text; required with `repo.tracker` | `idea-to-code:idea`, `idea-to-code:setup`, `idea-to-code:tracking` |
| `repo.side_steps` | `on` or `off`, required | `idea-to-code:idea`, `idea-to-code:grilling`, `idea-to-code:library-check` |
| `repo.property_tool` | text, the name of the property-based test tool; a present key means that the repo has one | `idea-to-code:slice-build` |
| `repo.test_strategy` | path of the test strategy document, inside the repo | `idea-to-code:slice-build`, `idea-to-code:idea` |
| `repo.program_design` | the block of the four switches below | `idea-to-code:idea` |
| `repo.program_design.interfaces` | `on` or `off`; absent means `on` | `idea-to-code:idea` |
| `repo.program_design.libraries` | `on` or `off`; absent means `on` | `idea-to-code:idea` |
| `repo.program_design.errors` | `on` or `off`; absent means `on` | `idea-to-code:idea` |
| `repo.program_design.layout_and_names` | `on` or `off`; absent means `on` | `idea-to-code:idea` |

### `repo.gates`

The switch of the owner gates. Both are required.

| Key | Value | Read by |
|---|---|---|
| `repo.gates.plan` | `on` or `off` | `idea-to-code:owner-gate` |
| `repo.gates.result` | `on` or `off` | `idea-to-code:owner-gate` |

### `repo.commands`

The commands of the repo. A command has no default: a skill that needs `repo.commands.check` or `repo.commands.test` and finds the file does not name it asks the owner. Each of `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples` is optional, and an absent key turns its step of verify off: verify asks no question for it.

`repo.commands.test_files` holds patterns, one for each kind of test file. With no such key, a build takes the patterns of the repo's language and test runner, and the result gate with Plannotator on cannot cut its reviews: `ship.py review` exits 2 and Ship stops at the final review.

| Key | Value | Read by |
|---|---|---|
| `repo.commands.check` | text, one command | `idea-to-code:commit`, `idea-to-code:slice-build`, `idea-to-code:verify` |
| `repo.commands.test` | text, one command | `idea-to-code:slice-build`, `idea-to-code:verify` |
| `repo.commands.test_files` | list of text, one pattern each | `idea-to-code:slice-build` |
| `repo.commands.slice_check` | text, one command; a present key means that the repo has a slice check script | `idea-to-code:idea`, `idea-to-code:slice-build`, `idea-to-code:verify` |
| `repo.commands.test_check` | text, one command; a present key means that the repo has a test check script | `idea-to-code:slice-build` |
| `repo.commands.coverage` | text that is not empty, one command; a present key means that the repo has a coverage tool, and the runner adds the merge base as its last argument | `idea-to-code:verify` |
| `repo.commands.planted_bugs` | text that is not empty, one command; a present key means that the repo has a planted-bug (mutation) tool, and the runner adds the merge base as its last argument | `idea-to-code:verify` |
| `repo.commands.doc_examples` | text that is not empty, one command; a present key means that the repo has examples in its docs to run | `idea-to-code:verify` |
| `repo.commands.test_scope` | the block of the two keys below; a present key means that the repo runs the tests of a slice by their own list | `idea-to-code:slice-build` |
| `repo.commands.test_scope.command` | list of words, not empty; required with `repo.commands.test_scope` | `idea-to-code:slice-build` |
| `repo.commands.test_scope.each` | `path` or `folder`: how a test is passed to the command | `idea-to-code:slice-build` |

### `repo.verify`

The choices of verify, a block that holds no other key than the one below, and is optional.

| Key | Value | Read by |
|---|---|---|
| `repo.verify.full_pass_at` | a whole number of 1 or more; a later pass reads the whole diff again when the last full pass recorded at least this many findings of the change; absent means 3 | `idea-to-code:verify` |

## `repo.rules`

The rules of the project, under `repo`. A section of labels holds one key for each label, in snake case: the label `Tests commit:` is the key `tests_commit`. A value keeps the words of the project, as one YAML string. `word_cap` is a number, and `types` is a list of text.

Each section of labels may also hold two lists:

- `added` (for example `repo.rules.commit.added`): each item is an added rule in free words. The skill follows it as written.
- `read` (for example `repo.rules.commit.read`): each item is a pointer line, with `file` (a path inside the repo) and `before` (the task before which the skill reads the file). The skill opens the file only for that task.

The lists of the four sections are the keys `repo.rules.commit.added`, `repo.rules.commit.read`, `repo.rules.release.added`, `repo.rules.release.read`, `repo.rules.pull_request.added`, `repo.rules.pull_request.read`, `repo.rules.decision_records.added` and `repo.rules.decision_records.read`.

`repo.rules.own` holds the sections of the project's own, and the check script accepts any key there. A skill reads a section under `repo.rules.own` only when a rule of the project points at it. A section under `repo.rules.own` stays there, also when no skill reads it.

`repo.rules.text` is refused. The text rules stay in the `## Text rules` section of the repo guide (`AGENTS.md`, else `CLAUDE.md`), because a harness loads only the repo guide at session start. `idea-to-code:commit` and `idea-to-code:pr` read that section there.

### `repo.rules.commit`

Read by `idea-to-code:commit`. `idea-to-code:pr` takes the title form through it, and `idea-to-code:slice-build` reads `repo.rules.commit.tests_commit`.

| Key | Value |
|---|---|
| `repo.rules.commit.form` | text |
| `repo.rules.commit.types` | list of text |
| `repo.rules.commit.scope` | text |
| `repo.rules.commit.subject` | text |
| `repo.rules.commit.body` | text |
| `repo.rules.commit.tests_commit` | text |

### `repo.rules.release`

Read by `idea-to-code:commit`. `idea-to-code:pr` reads `repo.rules.release.squash_commit`, `repo.rules.release.breaking_footer` and `repo.rules.release.body_traps`. Each key holds text.

| Key | What it says |
|---|---|
| `repo.rules.release.release_tool` | the release tool of the repo |
| `repo.rules.release.releases` | which commit type cuts which release; a present key means that the repo has the rule, and an absent key means that the commit type follows the kind of the edit |
| `repo.rules.release.title_check` | the types that the check of a pull request title refuses |
| `repo.rules.release.typing` | which type a kind of change takes |
| `repo.rules.release.squash_commit` | how a breaking footer reaches the squash commit |
| `repo.rules.release.breaking_footer` | where the breaking footer stands |
| `repo.rules.release.body_traps` | line shapes that a release tool misreads |
| `repo.rules.release.forced_version` | how to force a version |
| `repo.rules.release.prerelease_line` | the prerelease line |
| `repo.rules.release.tags` | who creates, moves or deletes a tag |
| `repo.rules.release.release_branches` | the release branches |
| `repo.rules.release.publishing` | who publishes, and how |
| `repo.rules.release.docs_fixes` | how a docs fix ships |

### `repo.rules.pull_request`

Read by `idea-to-code:pr`.

| Key | Value |
|---|---|
| `repo.rules.pull_request.word_cap` | number |
| `repo.rules.pull_request.not_counted` | text |
| `repo.rules.pull_request.style` | text |
| `repo.rules.pull_request.required_lines` | text |
| `repo.rules.pull_request.exempt` | text |

### `repo.rules.decision_records`

Read by `idea-to-code:domain-modeling`, and by `idea-to-code:idea` for `decision_home`, to decide whether a run sends the ADR card. The skills that read the folder of the decision records read `repo.adr_folder`.

| Key | Value |
|---|---|
| `repo.rules.decision_records.decision_home` | text |
| `repo.rules.decision_records.cross_repo_decisions` | text |
| `repo.rules.decision_records.term_backing` | text |

### The other keys of `repo.rules`

| Key | Value | Read by |
|---|---|---|
| `repo.rules.merge` | text, the merge rule | `idea-to-code:pr` |
| `repo.rules.written_standards` | list of paths inside the repo; it adds to the default list and never shortens it | `idea-to-code:code-review`, `idea-to-code:idea`, `idea-to-code:grilling` |
| `repo.rules.own` | the sections of the project's own, any key | no skill, unless a rule of the project points at it |

## `workspace`

Only in the `i2c.yaml` in the folder that holds the primary checkout of the repo, such as a workspace. A workspace file holds `version`, `global` and `workspace`, and no `repo`. The block `workspace` holds two optional keys, `openspec_store` and `tracker`. The check script reads that file only when it holds the block `workspace`: it checks its `version` and its `global` block, and names that file in a finding on it, also when its root is a linked worktree in another folder.

| Key | Value | Read by |
|---|---|---|
| `workspace` | a block of the keys below; it may be empty | no skill |
| `workspace.openspec_store` | text, the id of the OpenSpec store of the workspace; delete the key and the workspace names no store | `idea-to-code:domain-modeling`, the sort of an idea in the `WORKSPACE.md` of the `idea-to-code:grilling` skill (loaded by the idea, build, verify and ship commands), and the question of `idea-to-code:setup` on `repo.openspec_store` in a repo below |
| `workspace.tracker` | the block of the two keys below; delete the block and the workspace names no tracker | `idea-to-code:setup`, `idea-to-code:tracking`, the run of the workspace in the `WORKSPACE.md` of the `idea-to-code:grilling` skill |
| `workspace.tracker.kind` | `issues`; required with `workspace.tracker` | `idea-to-code:setup`, `idea-to-code:tracking`, the run of the workspace in the `WORKSPACE.md` of the `idea-to-code:grilling` skill |
| `workspace.tracker.place` | text, the place of the issues of the workspace, such as `example-org/.github`; required with `workspace.tracker` | `idea-to-code:setup`, `idea-to-code:tracking`, the run of the workspace in the `WORKSPACE.md` of the `idea-to-code:grilling` skill |
