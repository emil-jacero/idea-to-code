---
name: ship
description: "Ship a verified OpenSpec change in the current repo: the final review, the push and the checks of the host, the archive, and the pull request ready for the owner to merge. Use it whenever the user asks to ship a change, after verify has passed."
argument-hint: "[change-name]"
---

Run the ship step of the Idea to Code flow in the current repo. A line of the check script that starts with `news:` is shown in the first answer, and the command goes on.

The input of this command is the text that the owner typed after the command, if any. Claude Code also shows that text on an `ARGUMENTS:` line. For this command, the input is a change name.

Where this command asks the owner or reports, follow the `idea-to-code:inbox` skill: it says where each goes and in what form, and "the session" is the agent that starts the sub-agents.

Where the folder that the session starts in is a workspace (its `i2c.yaml` holds the block `workspace`), read `WORKSPACE.md` of the `idea-to-code:grilling` skill first, before the checks of the start. It names the repo that holds the change, and the checks of the start and every command then run at the root of that repo.

Make the three checks of the start before any other write, in this order:

- **Old places.** Look for an old place. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section before you look, and read that section only. When the repo holds one, do not convert: write nothing, stop and name `/idea-to-code:setup`, which converts the repo. Then the owner starts this command again.
- **The file.** With no `i2c.yaml` at the root of the repo, write nothing, stop and name `/idea-to-code:setup`.
- **The check script.** Run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. The folder of the setup skill is the `setup` folder beside the folder of this skill. When the script does not exit 0, write nothing else: show the messages of the script and stop.

Done when the repo holds no old place and the check script exits 0.

Select the change first. When the input holds a name, use it. When there is no input, use the change that this conversation names. With none named, run `openspec list --json` and use the only active change. With several active changes, ask the owner which one, as one question in the form of the `idea-to-code:grilling` skill. With no active change, say so and stop: there is nothing to ship. Say which change you use.

Then start the run, with the change name as its `<name>`. Read the `RUN.md` of the `idea-to-code:grilling` skill, and find the run folder with the command it gives. Check A run in work as that file says, and run `ledger.py event` of the `idea-to-code:ledger` skill for the event `started`, with `--step ship`.

Run `ledger.py autonomy show` for the run before your first answer, and name the autonomy of the run and its place in that answer.

Find the default branch, once, with the lines of Default branch in the `CHECKS.md` of the `idea-to-code:slice-build` skill, and keep the name: it is `Base`.

Ship runs in four stages, in this order: Final review, Push and checks, Archive, and Ready and merge. A stage starts only when the stage before it is done.

## Final review

1. Ask whether verify passed on the head: run `python3 <folder of the slice-build skill>/ship.py verified --change <name>`, from the repo root. On exit 0, the line `verified: pass <n>` says that the change holds a pass with no open finding and no code commit after it, and the stage goes on. On exit 1, show the line of the tool, name `/idea-to-code:verify <name>`, which runs the checks again, and run `ledger.py event` with `--step ship --event stopped`, with a note that holds the line. Then stop: apply no gate and push nothing.
