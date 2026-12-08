# The keys of `i2c.yaml`

`i2c.yaml` is the config file of a project. It stands at the root of the repo, and a commit carries it. It holds the choices of the project, the same for every person and agent. This file lists every key: its kind of value and the skill that reads it. The default of a key stays in the skill that reads it, and `examples/i2c.yaml` of the plugin writes each default out.

## The file

- The top-level keys are the six blocks `parts`, `gates`, `commands`, `rules`, `workspace` and `agents`, and no other key.
- The `parts` block and the `gates` block are required, with each of their keys, except `parts.compaction_hooks`, which may be absent and then means `on`.
- Every key of `commands`, of `rules` and of `agents` is optional. An absent key keeps the default of the skill that reads it.
- A switch is `on` or `off`, written as those two words. The check script also accepts the YAML values true and false.
- Check the file after each write: `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. Exit 0: the file is well formed. The script prints its reports, such as one line for each key of a part that is off, and one `warning:` line for each unused OpenSpec skill folder or link that is back in the repo. Exit 1: one line per finding, with the key and what it accepts. Exit 2: the root holds no `i2c.yaml`.

## `parts`

One switch for each optional part of the flow. A switch that is off wins over each other key of its part. `parts.glossary_and_decision_records` off leaves only `rules.decision_records.decision_home`, `rules.decision_records.cross_repo_decisions` and `rules.decision_records.term_backing` unread, because only the capture of `idea-to-code:domain-modeling` reads them. Other skills still read `rules.decision_records.adr_folder`.

| Key | Value | Read by |
|---|---|---|
| `parts.enhancement_store` | `on` or `off` | `idea-to-code:idea` |
| `parts.tracker_issues` | `on` or `off` | `idea-to-code:idea` |
| `parts.many_repos` | `on` or `off` | each skill that resolves the repo of the work: `idea-to-code:code-review`, `idea-to-code:slice-build` |
| `parts.commit_type_releases` | `on` or `off` | `idea-to-code:commit` |
| `parts.specs` | `on` or `off` | `idea-to-code:slice-build`, `idea-to-code:verify` |
| `parts.side_steps` | `on` or `off` | `idea-to-code:idea`, `idea-to-code:grilling` |
| `parts.glossary_and_decision_records` | `on` or `off` | `idea-to-code:domain-modeling` |
| `parts.check_scripts` | `on` or `off` | `idea-to-code:idea`, `idea-to-code:slice-build`, `idea-to-code:verify` |
| `parts.plannotator` | `on` or `off`: `on` sends the questions, gates and reports of a run to the Plannotator Inbox, `off` to the chat | `idea-to-code:owner-gate`, `idea-to-code:grilling` |
| `parts.compaction_hooks` | `on` or `off`; this key alone may be absent, and then it means `on` | the hooks of the plugin, for a compaction |

## `gates`

The switch of the owner gates.

| Key | Value | Read by |
|---|---|---|
| `gates.plan` | `on` or `off` | `idea-to-code:owner-gate` |
| `gates.result` | `on` or `off` | `idea-to-code:owner-gate` |

## `commands`

The commands of the repo. A command has no default: a skill that needs a command that the file does not name asks the owner.

| Key | Value | Read by |
|---|---|---|
| `commands.check` | text, one command | `idea-to-code:commit`, `idea-to-code:slice-build`, `idea-to-code:verify` |
| `commands.test` | text, one command | `idea-to-code:slice-build`, `idea-to-code:verify` |
| `commands.test_files` | list of text, one pattern each | `idea-to-code:slice-build` |
| `commands.slice_check` | text, one command | `idea-to-code:idea`, `idea-to-code:slice-build`, `idea-to-code:verify`, when `parts.check_scripts` is `on` |
| `commands.test_check` | text, one command | `idea-to-code:slice-build`, when `parts.check_scripts` is `on` |

## `rules`

The rules of the project. A section of labels holds one key for each label, in snake case: the label `Tests commit:` is the key `tests_commit`. A value keeps the words of the project, as one YAML string. `word_cap` is a number, and `types` is a list of text.

Each section of labels may also hold two lists:

- `added`: each item is an added rule in free words. The skill follows it as written.
- `read`: each item is a pointer line, with `file` (a path inside the repo) and `before` (the task before which the skill reads the file). The skill opens the file only for that task.

`rules.own` holds the sections of the project's own, and the check script accepts any key there. A skill reads a section under `rules.own` only when a rule of the project points at it. A section under `rules.own` stays there, also when no skill reads it.

`rules.text` is refused. The text rules stay in the `## Text rules` section of the repo guide (`AGENTS.md`, else `CLAUDE.md`), because a harness loads only the repo guide at session start. `idea-to-code:commit` and `idea-to-code:pr` read that section there.

### `rules.commit`

Read by `idea-to-code:commit`. `idea-to-code:pr` takes the title form through it, and `idea-to-code:slice-build` reads `rules.commit.tests_commit`.

| Key | Value |
|---|---|
| `rules.commit.form` | text |
| `rules.commit.types` | list of text |
| `rules.commit.scope` | text |
| `rules.commit.subject` | text |
| `rules.commit.body` | text |
| `rules.commit.tests_commit` | text |

### `rules.release`

Read by `idea-to-code:commit`. `idea-to-code:pr` reads `rules.release.squash_commit`, `rules.release.breaking_footer` and `rules.release.body_traps`. Each key holds text.

| Key | What it says |
|---|---|
| `rules.release.release_tool` | the release tool of the repo |
| `rules.release.releases` | which commit type cuts which release |
| `rules.release.title_check` | the types that the check of a pull request title refuses |
| `rules.release.typing` | which type a kind of change takes |
| `rules.release.squash_commit` | how a breaking footer reaches the squash commit |
| `rules.release.breaking_footer` | where the breaking footer stands |
| `rules.release.body_traps` | line shapes that a release tool misreads |
| `rules.release.forced_version` | how to force a version |
| `rules.release.prerelease_line` | the prerelease line |
| `rules.release.tags` | who creates, moves or deletes a tag |
| `rules.release.release_branches` | the release branches |
| `rules.release.publishing` | who publishes, and how |
| `rules.release.docs_fixes` | how a docs fix ships |

### `rules.pull_request`

Read by `idea-to-code:pr`.

| Key | Value |
|---|---|
| `rules.pull_request.word_cap` | number |
| `rules.pull_request.not_counted` | text |
| `rules.pull_request.style` | text |
| `rules.pull_request.required_lines` | text |
| `rules.pull_request.exempt` | text |

### `rules.decision_records`

Read by `idea-to-code:domain-modeling`. `idea-to-code:code-review`, `idea-to-code:tdd`, `idea-to-code:diagnosing-bugs`, `idea-to-code:slice-build`, `idea-to-code:idea` and `idea-to-code:verify` read `rules.decision_records.adr_folder`.

| Key | Value |
|---|---|
| `rules.decision_records.adr_folder` | text |
| `rules.decision_records.decision_home` | text |
| `rules.decision_records.cross_repo_decisions` | text |
| `rules.decision_records.term_backing` | text |

### The other keys of `rules`

| Key | Value | Read by |
|---|---|---|
| `rules.merge` | text, the merge rule | `idea-to-code:pr` |
| `rules.written_standards` | list of paths inside the repo; it adds to the default list and never shortens it | `idea-to-code:code-review` |
| `rules.tracking` | text: how the repo names its enhancement store and its tracker issues | `idea-to-code:idea` |
| `rules.own` | the sections of the project's own, any key | no skill, unless a rule of the project points at it |

## `workspace`

Only in the `i2c.yaml` in the folder that holds the primary checkout of the repo, such as a workspace. The block holds only one key. Its value wins over `parts.plannotator` of the repo, and the owner gate names the file that the switch came from. The check script checks the block of that file too, also when its root is a linked worktree in another folder, and names that file in a finding on it.

| Key | Value | Read by |
|---|---|---|
| `workspace.plannotator` | `on` or `off` | `idea-to-code:owner-gate` |

## `agents`

The autonomy of a run and the model of each size. The block, `agents.autonomy` and each key of `agents.models` are optional.

| Key | Value | Read by |
|---|---|---|
| `agents.autonomy` | `step`, `run` or `chief`; `chief` acts as `run` while `parts.plannotator` is `off`, and the check script reports it | `idea-to-code:grilling`, `idea-to-code:chief-of-staff` |
| `agents.models.small` | text, a model name | each skill that starts a sub-agent |
| `agents.models.medium` | text, a model name | each skill that starts a sub-agent |
| `agents.models.large` | text, a model name | each skill that starts a sub-agent |

The old keys `parts.review_tool`, `parts.chief_of_staff` and `workspace.review_tool` are refused: the check script names the new key and `/idea-to-code:setup`, which mends the file.
