---
name: debt
description: Work on the debt log of the project. The owner invokes it, with /idea-to-code:debt or in words, to pick up debt entries; no session starts it.
---

# Debt

The debt log holds the debt that the flow found and did not fix, one entry for each problem. The debt tool, `<folder of the slice-build skill>/debt.py`, writes it. The folder of the slice-build skill is the `slice-build` folder beside the folder of this skill. Run every command from the root of the repo.

The skill runs only when the owner invokes it. No session runs it at the start, and no hook or first act of a worker names an entry of the log.

## The log

The skill works on the log of the repo that it runs in, in a linked worktree too: `python3 <folder of the slice-build skill>/debt.py path` prints its path, and every worktree of a repo shares one log. Read and write the log only through the debt tool. An entry is `open`, `picked`, `fixed` or `dropped`; `list` shows the open entries and leaves a picked entry out.

## Pick

A pick marks the entries that one branch is working on, so no other run takes them.

1. Name the entries with `python3 <folder of the slice-build skill>/debt.py list`, then take the ids that the owner chose.
2. Run `python3 <folder of the slice-build skill>/debt.py pick <id> [<id> ...] --branch <name>`. It prints `<id> picked <branch>` for each entry; a refusal (exit 2) names the entry or the branch and writes nothing.
3. To free entries whose work did not go on, run `python3 <folder of the slice-build skill>/debt.py release <id> [<id> ...]`.

Done when each chosen entry prints its `picked` line.
