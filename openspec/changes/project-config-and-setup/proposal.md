# Proposal

## Why

A repo tells the flow its settings in three places today: seven rules sections in the repo guide or in a rules file, command lines and gate lines in the `context:` block of `openspec/config.yaml`, and nothing at all for a tool choice such as Plannotator. A repo with no rules runs on the defaults of the skills, and no file records that the owner chose them. The last verify of this repo showed the cost: the build wrote an attribution line on eleven commits, because no file stated the owner's choice. The setup of a repo is seven steps by hand.

The owner wants one committed file that holds the settings of a project, and one command that walks the owner through every choice.

## What Changes

- A project config file, `i2c.yaml`, stands at the root of a repo, and a commit carries it. It has five blocks: `parts`, `gates`, `commands`, `rules` and `workspace`. It holds the choices of the project, the same for every person and agent.
- **BREAKING** Six rules sections move into the `rules` block: the commit rules, the release rules, the pull request rules, the merge rule, the rules on decision records and the written standards. No skill reads the six headings or the `Rules file:` line any more. The `## Text rules` section stays in the repo guide, because a harness loads only the repo guide at session start.
- **BREAKING** The commands (check, test, test files, slice check, test check) and the two gate lines move into the `commands` and `gates` blocks. No skill reads them from the `context:` block of `openspec/config.yaml` or from the repo guide any more.
- The `parts` block holds one switch for each optional part of the flow, and the review tool of the owner gates, `plannotator` or `none`. A switch that is off wins over a value of its part.
- The plugin ships a check script for the file. Setup runs it after each write, and each step command runs it at its start. It makes `python3` with a YAML parser a stated need of the flow.
- **BREAKING** The four step commands stop in a repo with no `i2c.yaml`, and name the setup command. A method skill that runs alone, such as `commit`, goes on with its defaults.
- In a repo that still holds rules, commands or gate lines in the old places, explore, propose and setup convert them: they move each value into `i2c.yaml`, remove the old lines, and tell the owner what moved. Build, verify and a method skill that reads a rule (commit, pull request, code review, domain modeling) and runs alone stop and name the setup command. No conversion makes a commit.
- A new command, `/idea-to-code:setup`, does the whole setup of a repo: the steps of the README that an agent can run, every choice of the project as one question per message, and the move of a repo that is set up the old way. It asks before a step that changes the machine, and it commits nothing.
- A repo in a workspace of many repos: the `i2c.yaml` in the folder that holds the main checkout of the repo may hold a `workspace` block that overrides the review tool, and only the review tool. The file of the repo stays complete, so a lone clone runs.
- `README.md`, `WORKFLOW.md`, `workflow.html`, `examples/`, `profiles/TEMPLATE.md` and both manifests follow. The plugin then holds twelve method skills, four step commands and the setup command.

Out of scope:

- The move of the remaining context into `i2c.yaml`: the `## Text rules` section, and the lines that OpenSpec carries. It needs a hook or a custom tool, and it is issue 9 of this repo.
- A layer for the choices of one person.
- A tool of the plugin that copies a file into the repos of a workspace. A project keeps the files of its repos alike with a task of its own.

## Capabilities

### New Capabilities

- `project-config`: the config file of a project, what it holds, how the skills read it, the check script, what a step command does without the file, the conversion of the old places, and the override of a workspace.
- `setup-command`: the command that sets up a repo and writes the choices of the owner.

### Modified Capabilities

None. The search found no requirement that this change makes false (`design.md`, The specs that the search found).

## Impact

- Files added: `skills/setup/SKILL.md`, `skills/setup/CONFIG.md` (the keys of the file), `skills/setup/CONVERT.md` (the conversion), `skills/setup/check_config.py`, `maintainer/test_check_config.py` with its fixtures, `examples/i2c.yaml`.
- Files changed: `skills/commit/SKILL.md`, `skills/pr/SKILL.md`, `skills/code-review/SKILL.md`, `skills/domain-modeling/SKILL.md`, `skills/owner-gate/SKILL.md`, `skills/explore/SKILL.md`, `skills/propose/SKILL.md`, `skills/build/SKILL.md`, `skills/verify/SKILL.md`, `skills/slice-build/` (`SKILL.md`, `CHECKS.md`, `NO-SPECS.md`), `skills/CREDITS.md`, `maintainer/check_tree.py`, `examples/openspec-config.yaml`, `examples/project-rules.md`, `profiles/TEMPLATE.md`, `README.md`, `WORKFLOW.md`, `workflow.html`, `.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json`.
- A repo that is set up today breaks until its rules, commands and gate lines stand in `i2c.yaml`. Explore, propose or setup does that move.
- A new stated need: `python3` with a YAML parser, on each machine that runs a step command or setup.
- Another open change of this repo removes `WORKFLOW.md` and adds `docs/reference/`. The change that is built second moves its edits of the docs (`design.md`, Risks).
