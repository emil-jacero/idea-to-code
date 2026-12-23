---
name: build
description: "Build an OpenSpec change slice by slice, tests first, in the current repo. Use it when the Idea phase has written the change folder, or to resume a build that stopped. Load it also when the user asks in words to build, apply or implement an OpenSpec change, or to work through its tasks, or says yes after you named this command."
argument-hint: "[change-name]"
---

Run the build step of the Idea to Code flow in the current repo. A line of the check script that starts with `news:` is shown in the first answer, and the command goes on.

The input of this command is the text that the owner typed after the command, if any. Claude Code also shows that text on an `ARGUMENTS:` line. For this command, the input is a change name.

Where this command asks the owner, reports a slice or hands over, follow the `idea-to-code:inbox` skill, which says where each goes and in what form, and the `idea-to-code:writing-for-owner` skill, which says how it is worded; and "the session" is the agent that starts the sub-agents.

Where the folder that the session starts in is a workspace (its `i2c.yaml` holds the block `workspace`), read `WORKSPACE.md` of the `idea-to-code:grilling` skill first, before the checks of the start. It names the repo that holds the change, and the checks of the start and every command then run at the root of that repo.

Make the three checks of the start before any other write, in this order:

- **Old places.** Look for an old place. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section before you look, and read that section only. When the repo holds one, do not convert: write nothing, stop and name `/idea-to-code:setup`, which converts the repo. Then the owner starts this command again.
- **The file.** With no `i2c.yaml` at the root of the repo, write nothing, stop and name `/idea-to-code:setup`.
- **The check script.** Run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. The folder of the setup skill is the `setup` folder beside the folder of this skill. When the script does not exit 0, write nothing else: show the messages of the script and stop.

Done when the repo holds no old place and the check script exits 0.

Select the change first. When the input holds a name, use it. When there is no input, use the change that this conversation names. With none named, run `openspec list --json` and use the only active change. With several active changes, ask the owner which one, as one question in the form of the `idea-to-code:grilling` skill. With no active change, say so, name `/idea-to-code:idea`, and stop. Say which change you use.

Then start the run, with the change name as its `<name>`. Read the `RUN.md` of the `idea-to-code:grilling` skill, and find the run folder with the command it gives. Check A run in work as that file says, and run `context-record add event --kind started --step build --run <run folder>` of the `idea-to-code:context` skill. The build ends with one more event: `ended` in step 6, or `stopped` with a note when it ends before step 6: a blocked state, a gate that waits, a disputed test or any other stop of the build.

Run `context-print autonomy --run <run folder>` for the run before your first answer, and name the autonomy of the run and its place in that answer.

1. Work from the repo root. Read the repo guide (`AGENTS.md`, else `CLAUDE.md`), the files it names and `openspec/config.yaml`.
2. Read the state of the change: `openspec status --change <name> --json` and `openspec instructions apply --change <name> --json`. Keep `context`, `contextFiles` and `operationGuidance` from the apply instructions: the build gives the first two to each writer and the session keeps the third. When the state is blocked, show what is missing and stop. When every task is complete and `openspec/changes/<name>/build-report.md` is committed, the change is built: report that and end the command. When every task is complete and that file is missing or not committed, load the `idea-to-code:slice-build` skill and run only its After the last slice in `AFTER-LAST-SLICE.md`: the report counts this run as a resume.
3. Load the `idea-to-code:slice-build` skill and follow it, from `BEFORE-FIRST-SLICE.md` to `AFTER-LAST-SLICE.md`, both in its folder. One run builds every slice, in six stages: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off. A failed step takes the branch Trouble, which the skill holds in its `FAILURES.md`. The skill says who writes the tests and the code, which checks run, and when each commit is made. Every command of `repo.commands` runs through the runner of that skill, `python3 <folder of that skill>/runner.py run <key>`, with `--run <run folder>`.
4. Never load the repo's `openspec-apply-change` skill, also not on a request in words to apply the change. Its task loop lets the session write the code and tick a box after each task, and the steps of the `idea-to-code:slice-build` skill take the place of that loop. The two commands of step 2 give all that the build needs from OpenSpec.
5. Give the final report as that skill describes it.
6. Run `context-record add event --kind ended --step build --run <run folder>`. End as `AFTER-LAST-SLICE.md` of that skill says.

End as the `AUTONOMY.md` of the `idea-to-code:grilling` skill says: it says who starts the next command, `/idea-to-code:verify <name>`.
