# Proposal

## Why

The config file `i2c.yaml` does not say what kind of folder it configures. One switch, `parts.many_repos`, tells a workspace from a repo, and the block `parts` holds ten switches with no shared subject. The owner wants a workspace that holds only what belongs to a workspace, and that needs a file whose blocks say the kind. This change gives the file that form, before the workspace itself is built.

A new form breaks every repo that is set up. Today nothing helps such a repo follow a newer plugin: the file holds no version, a second run of setup cannot see a new choice, a file that setup copied goes stale, and a session rewrites old keys by hand. Release 0.7.0 changed two lines of the example OpenSpec config, and two repos that were set up before it still hold the old lines. So this change also makes setup a command that a person can run again at any time.

## What Changes

- **BREAKING** `i2c.yaml` gets a new form. It holds the key `version`, the block `global`, and exactly one of the blocks `repo` and `workspace`. The six blocks `parts`, `gates`, `commands`, `rules`, `workspace` and `agents` of today are refused.
- **BREAKING** The block `parts` goes. Each of its keys gets a home with its subject:
  - `global` holds what means the same in a repo and in a workspace: `plannotator`, `compaction_hooks`, `autonomy` and `models`.
  - `repo` holds the switches `specs` and `side_steps`, the blocks `gates`, `commands` and `rules`, and four places: `glossary`, `adr_folder`, `openspec_store` and `tracker`.
  - Five switches go, because a key that names a file, a folder, a command or a store is its own switch: the switches of the glossary, the OpenSpec store, the tracker, the check scripts and the releases from commit types.
  - `parts.many_repos` is removed. The kind of the file says it.
- A key of `global` that the workspace file states wins over the same key of each repo one folder below. The check script, the ledger tool and the compaction hook follow that rule.
- `i2c.yaml` holds a version: a whole number that starts at 1. Each later change to what setup writes into a repo raises it. A file with no version is the form from before.
- The check script reads the version. A file from before the version, or one that no longer works, stops each step command and names setup. A file that is behind and still works gives one line of news, and the step command goes on. A file that is ahead of the plugin names the update of the plugin.
- A new migration program in the setup skill takes a file from its version to the current one. It writes the whole file or nothing, and a second run changes nothing.
- A new migration guide in the setup skill holds one section per version: what changed, what the program does, what the session asks, and what it changes in the other files that setup wrote.
- Setup runs the program, follows the guide, and asks only what the program cannot know. Setup in a repo that is current changes no file and asks no question.
- Three checks of the kit keep the version, the program and the guide in step.
- Every key name in the skills, the reference, the specs, the examples and the tests follows: about 680 mentions in 57 files.

## User stories

- As an owner, I want a config file that says by its block that its folder is a repo or a workspace, so that a workspace can later hold only what belongs to a workspace.
- As an owner, I want each key to stand with its subject, so that I find a setting without knowing a list of switches.
- As an owner, I want to run setup again after a plugin update, so that my repo is configured as the installed plugin expects.
- As an owner, I want setup to ask me only what it cannot know, so that a migration of fifty keys costs me a few answers.
- As an owner of several repos in one workspace, I want one setting in the workspace file to hold for each repo below, so that I say it once.
- As a maintainer of the kit, I want a check that fails when a change touches a key and leaves the version as it is, so that the migration guide cannot go stale.

## Capabilities

### New Capabilities

- `config-migration`: how a repo that is set up follows a newer plugin: the migration program, the migration guide, and the checks that keep them in step with the version.

### Modified Capabilities

- `project-config`: the form of the file, the homes of the keys, the keys that are their own switch, the version, the workspace file that wins, and what the check script says.
- `setup-command`: setup migrates a repo that is behind, asks before it writes the workspace file, asks the places of a repo, and can run again at any time.
- `run-autonomy`: the default autonomy stands in `global.autonomy`, and the workspace file is read before the repo file.
- `compaction-hooks`: the switch stands in `global.compaction_hooks`, and the workspace file wins.
- `chief-of-staff`: the skill reads `global.autonomy` and `global.plannotator`.
- `harness-support`: the value `chief` of `global.autonomy` acts as `run` outside Claude Code.
- `plannotator-inbox`: the switch of Plannotator is `global.plannotator`.
- `sub-agent-models`: the model of a size stands in `global.models`.

## Out of scope

- The workspace itself: its keys, its setup, its guide and the routing of work from it. In this change the `workspace` block is accepted and holds no key.
- The tracking item. The key `repo.tracker` accepts only the kind `issues`.
- The conversion of a workspace that was set up as a repo. Such a file becomes a repo file here.
- The kit's own `i2c.yaml`. It keeps the old form while this change is built, because the released plugin builds and verifies the change. Setup migrates it after the release is installed.
- The change `runbook-road`, which is written and not built. Its spec names a key of the old form, and its own Idea phase corrects it.
- A stage word such as alpha or beta in the version, and the release number of the plugin as the version.

## Impact

- **Every repo that is set up.** After the plugin update, each step command stops there and names setup. One run of setup migrates the repo.
- **Programs:** `skills/setup/check_config.py`, the new `skills/setup/migrate_config.py`, `skills/ledger/ledger.py` (the print command of the autonomy) and `hooks/compaction.py`.
- **Skill text:** every skill that reads a key, with `skills/setup/SKILL.md`, `skills/setup/CONFIG.md`, `skills/setup/CONVERT.md` and the new `skills/setup/MIGRATE.md`.
- **The kit's own checks:** `maintainer/check_tree.py` and the tests under `maintainer/` that name a key or run one of the four programs.
- **Docs and examples:** `examples/i2c.yaml`, `docs/reference/`, `README.md` and `profiles/TEMPLATE.md`.
- **Dependencies:** none is added. The migration program needs `python3` and the YAML parser that the check script needs today.
