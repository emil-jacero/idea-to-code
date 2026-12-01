# Tasks

## 1. Antigravity manifest and validation

- [x] 1.1 Add to check b a rule that `.antigravity-plugin/plugin.json` exists and that its `name`, `description`, `version`, `author`, `homepage`, `repository` and `license` equal the Claude Code manifest's; replace the rule that forbids a `version` with one that requires it in each `plugin.json`; set `version` `0.1.0` in both manifests; verify a scratch copy with a changed `version` in one manifest fails check b
- [x] 1.2 Add check d: run `agy plugin validate --strict --json` on the tree when `agy` is on the PATH, else print SKIP; verify it reports SKIP with a PATH that holds no `agy`
- [x] 1.3 Add `.antigravity-plugin/plugin.json` and `name: <folder>` to the four step commands, and change check 10 to require `name: <folder>`; verify `agy plugin validate --strict` reports no error and no warning, and the tree check passes
- [x] 1.4 Describe checks b and d in the docstring of `check_tree.py` and in `maintainer/README.md`; verify both name every check the script runs

## 2. Step command input without substitution

- [x] 2.1 Add the fixed phrase for "the text typed after the command" to `P`, and change check 10 to require it and to forbid `$ARGUMENTS`; verify a scratch copy that keeps `$ARGUMENTS` in a step command fails check 10
- [x] 2.2 Replace the `$ARGUMENTS` line in `build`, `explore`, `propose` and `verify` with that phrase, keeping each fallback rule as it is; verify check 10 passes
- [x] 2.3 Replace `$ARGUMENTS` in `commit` with the same idea for its caller hint; verify `grep -rn '\$ARGUMENTS' skills` finds nothing

## 3. Harness-neutral tool names

- [x] 3.1 Add check e: a line in `skills/` that names `AskUserQuestion`, the Agent tool or the Skill tool also names the matching `agy` tool, and the other way round; verify a scratch copy with a lone `AskUserQuestion` fails check e with the file and the line
- [x] 3.2 Reword the lines in `slice-build`, `grilling`, `tdd`, `propose`, `explore` and `verify` that name a tool: role first, each harness's tool in parentheses; verify check e passes
- [x] 3.3 Update `skills/CREDITS.md` where it describes a changed line; verify the tree check passes

## 4. Repo setup and docs for both harnesses

- [ ] 4.1 Remove the SessionStart hook from `.claude/settings.json` and keep the `OPENSPEC_VERSION` pin; verify the file parses and holds no `hooks` key
- [ ] 4.2 In `WORKFLOW.md` ("What a repo needs", OpenSpec), name direnv as the way to put the pin on the PATH and say that no session-start hook is part of the flow; verify `check_tree.py` passes
- [ ] 4.3 In `README.md`, add the `agy` install, the global-only scope, the update, and the setup steps that differ (repo guide, plugin naming); name `agy` 1.5.21 as checked; replace the status line "no version number" with the release rule (a release changes `version` in both manifests); verify check c passes
- [ ] 4.4 Add the matching question to `profiles/TEMPLATE.md` (how the pin reaches the PATH, which harnesses the project uses); verify check c passes
- [ ] 4.5 Make the same changes by hand in `workflow.html`; verify `python3 -I maintainer/check_page.py` passes

## 5. Trial in both harnesses

- [ ] 5.1 Set up a trial repo from the README with an `.envrc` pin, start interactive `agy` from it, and run `openspec --version` in a shell call; verify it prints the pin, and record the result in `evidence/trial.md`
- [ ] 5.2 Run a small trial change through explore, propose, build and verify in interactive `agy`; record each step's result and every place the agent left the flow in `evidence/trial.md`
- [ ] 5.3 Start each step command in Claude Code on the same trial repo, with and without text after the command; verify each one selects the change as before, and record it in `evidence/trial.md`

## Workflow follow-up

- Run the result gate with `idea-to-code:owner-gate` after verify.
- Archive the change after the pull request merges.
