# Design

## Context

See proposal.md for why. Facts that shape the approach, from prototypes run on 2026-12-01 with `agy` 1.5.21 and Claude Code 2.1.333:

- `agy plugin install <GitHub URL or folder>` converts a Claude Code plugin. It writes its own `plugin.json` and copies the skill files byte for byte. The install is global (`.gemini/config/plugins/` in the home folder): `agy plugin` has no per-repo scope.
- The `agy` command picker lists plugin skills as `/idea-to-code:<skill>`, as Claude Code does. (The install output prints bare names; the picker is what a person types.)
- `agy plugin validate --strict` on the tree, with only `.antigravity-plugin/plugin.json` added, reports one warning per step command: "no name in the frontmatter". Without that manifest it fails: "This looks like a Claude Code plugin: `plugin install` converts it, but it doesn't load as is".
- `agy` does not fill in `$ARGUMENTS`. A probe skill run as `/argprobe hello-world` printed `RAW=[$ARGUMENTS]` and `USER-TEXT=[hello-world]`: the agent sees the typed text. Claude Code fills in `$ARGUMENTS`, and adds an `ARGUMENTS:` line when the skill has no placeholder.
- An `agy` SessionStart hook gets no env-file mechanism. Its stdin has `cwd`, `workspacePaths` and `transcriptPath`, and it runs with `.agents/` as its working folder. Only `{"injectSteps":[{"userMessage":"..."}]}` reaches the agent; other shapes are dropped without an error.
- An `export` in one `agy` shell call is gone in the next. A PATH set before `agy` starts is kept by every shell call, so direnv works.
- `maintainer/check_tree.py` check 10 forbids a `name:` line in a step command and requires `$ARGUMENTS` in its body. Both rules change here.

## Goals / Non-Goals

**Goals:**
- One text of each skill, correct in both harnesses.
- A tree check that catches drift between the two manifests and a harness tool name that stands alone.

**Non-Goals:**
- A listing in the Antigravity marketplace. Its catalogs are Google's; there is no user marketplace.
- A per-repo enable in `agy`. The tool has none.
- Generated copies of the skills per harness.
- An `agy` hook of any kind.

## Decisions

**Skill names stay `idea-to-code:<skill>`.** Both pickers show that form. Alternatives: an `i2c-` folder prefix (Claude Code then shows `/idea-to-code:i2c-build`), or a plugin rename to `i2c` (Claude Code shows `/i2c:i2c-build`; a `name:` with a colon is not valid in `agy`). Both were tried on a scratch copy and add nothing.

**One neutral text, not a build step per harness.** The differences are few: `$ARGUMENTS` in five skills, and the names of three tools. A role name with each harness's tool in parentheses covers them; `grilling` already does it for `AskUserQuestion`. A generator would add a build step to a repo that has none.

**Step command input is "the text typed after the command".** The line `Change: $ARGUMENTS` becomes a sentence that tells the agent to use the text the person typed after the command, if any. Both harnesses show that text to the agent. The fallback rules that follow stay as they are. Check 10 then requires that sentence (a new fixed phrase in `P`) and forbids `$ARGUMENTS`.

**Step commands get `name: <folder>`.** A `name` equal to the folder name keeps the Claude Code command as it is (`name` sets the last part of the command; the prefix stays). It clears the four strict-mode warnings of `agy`. Check 10 then requires `name: <folder>` in place of forbidding the line. Alternative: run `validate` without `--strict`. Rejected, because it would hide real warnings.

**The Antigravity manifest is written by hand, and the tree check compares it.** `.antigravity-plugin/plugin.json` holds `name`, `description`, `version`, `author`, `homepage`, `repository`, `license`. Check b gets a rule: each of those fields equals the Claude Code manifest's. Alternative: generate it from the Claude manifest. Rejected: seven fields, and a check is cheaper than a generator.

**Both manifests carry the same `version`, changed on each release.** `agy plugin validate --strict` warns when the manifest has no `version` ("the plugin marketplace in Antigravity doesn't list a plugin without one"), found when the build started. Check b forbade a `version` in the Claude Code manifest, so that each commit reached users as an update. That rule goes: both manifests start at `0.1.0`, and a release changes the version in both. Claude Code then updates only when the version changes, as the README already says. Alternatives: a `version` in the Antigravity manifest only (the manifests then differ in one field), or one strict warning accepted. The owner chose one version in both.

**The tree check runs `agy plugin validate --strict` when `agy` is on the PATH.** A new check d. Without `agy` it prints `SKIP check d (agy is not on the PATH)` and does not fail, so a clone without `agy` still runs every other check.

**A new check e: a harness tool name never stands alone.** In `skills/`, a line that names `AskUserQuestion`, `the Agent tool` or `the Skill tool` names the matching `agy` tool (`ask_question`, `invoke_subagent`, or loading the skill by its name) on the same line, and the other way round.

**The flow names direnv and no session-start hook.** `WORKFLOW.md` ("What a repo needs", OpenSpec) and `profiles/TEMPLATE.md` say: put the pin on the PATH with an `.envrc` (`PATH_add <folder of the pinned binary>`), and start the harness from a shell where direnv has loaded it. The version check stays in the check command. A hook was rejected: it duplicates the check command, and each harness needs its own copy with its own format.

## Risks / Trade-offs

- [The skills were written and tried with Claude. Gemini may not follow the slice-build briefs, keep one question per message, or stop at the owner gates.] → The last slice is a trial change run end to end in `agy`. What fails there is a finding for a follow-up change, not a fix inside this one.
- [A text that names two tools is longer and may read worse.] → Only the lines that name a tool change; the role comes first, the tool names in parentheses.
- [The `agy` docs and the binary change fast. `agy` 1.5.21 is the version checked.] → The README names the version checked, as it does for Claude Code.
- [Interactive `agy` may run its shell through a daemon started from another folder, with another PATH. The PATH prototype ran in print mode only.] → The trial runs interactive `agy` and checks `openspec --version` in a shell call.

## Migration Plan

A person on Claude Code changes nothing: names, install and commands stay. A repo that used a SessionStart hook to put OpenSpec on the PATH may keep it; the flow no longer asks for one. Rollback is a revert of the change's commits.

## Slices

### S1: Antigravity manifest and validation
Delivers: scenarios Strict validation passes, Manifests drift apart
Seam: `maintainer/check_tree.py`, its report and exit code
Depends on: none
Done when: the tree check passes on the tree, check d reports PASS with `agy` on the PATH and SKIP without it, and a scratch copy with a changed `version` in one manifest fails check b

### S2: Step command input without substitution
Delivers: scenarios Change named after the command, No text after the command
Seam: the step command text, checked by `maintainer/check_tree.py` check 10
Depends on: S1
Done when: no skill holds `$ARGUMENTS`, check 10 passes with the new rules, and a scratch copy that keeps `$ARGUMENTS` in a step command fails check 10

### S3: Harness-neutral tool names
Delivers: scenario Tree check finds a lone harness tool name
Seam: `maintainer/check_tree.py` check e
Depends on: none
Done when: check e passes on the tree, and a scratch copy with a lone `AskUserQuestion` fails it with the file and the line

### S4: Repo setup and docs for both harnesses
Delivers: scenarios Wrong version installed, A person on agy follows the README (text only; S5 runs it)
Seam: `README.md`, `WORKFLOW.md`, `workflow.html`, `profiles/TEMPLATE.md`, checked by `check_tree.py` check c and `check_page.py`
Depends on: S1
Done when: the docs name the install, the repo setup and the update for each harness, the SessionStart hook is gone from `.claude/settings.json`, and both maintainer checks pass

### S5: Trial in both harnesses
Delivers: scenarios Install in Claude Code, Install in Antigravity, Session started from a direnv shell, A person on agy follows the README
Seam: a trial repo, run by hand
Depends on: S1, S2, S3, S4
Done when: a trial change runs explore, propose, build and verify in interactive `agy`, and the same commands start in Claude Code; the findings are written to `evidence/trial.md` in this change folder
