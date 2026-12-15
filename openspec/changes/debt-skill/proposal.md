# Proposal

## Why

Verify writes each lead and each item outside the change into the debt log of the project. The log of this repo already holds 56 open entries from eight passes of one change. Nothing works on the log: it only grows. Some entries name one problem twice, some point at files that moved, and nothing records which entry a piece of work has taken. The owner wants one skill, invoked by hand outside the main flow, that tidies the log, sorts it, and picks up debt to work on. The raw form of every entry stays in the log, and an entry becomes a GitHub issue only on the owner's word.

Part of https://github.com/emil-jacero/idea-to-code/issues/66

## What Changes

- A new method skill, `debt`, which the owner types as `/idea-to-code:debt`. It works on the debt log of the repo that it runs in. With Plannotator on, each run of the skill proposes a thread name, as the Idea phase does, and talks to the owner in that thread.
- **Tidy:** a reader reads every open entry and its place on the default branch. It proposes to close each newer entry that repeats an older one (as dropped), each entry whose file is gone or moved into the archive of a change (as dropped), and each entry whose problem no longer stands (as fixed). The skill also asks the host about the branch of each picked entry. It proposes to close the entry as fixed when the branch's pull request merged, and to put it back to open when that pull request closed unmerged or the branch is gone. The owner confirms the closes in one answer, one box per close. Nothing leaves the log without that yes.
- **Sort:** the skill lists the open entries in the pick order. Security comes first, then one group per file with the file of the most entries first, and the oldest entry first inside a group.
- **Pick up:** the skill proposes a road by the size of the work, and the owner confirms it. A pick of entries in at most two files, whose fix changes no spec, no command or file format and no reference doc, is a fix outside a change: a test and the fix on a new branch, with one draft pull request. Any other pick is the idea of a new run, which keeps the skill's thread. A picked entry holds the state `picked` and the branch of its work until tidy closes it.
- **Issue:** on the owner's word, the skill opens a GitHub issue from an entry and writes the link of the issue into the entry, which stays in the log. The issue never carries the thread of the entry.
- The debt tool `skills/slice-build/debt.py` gains the commands `pick`, `release`, `list --sorted`, `issue` and `picked`. The two host commands call `gh` with no shell. The log holds open and picked entries. The refusal of the same debt twice covers a picked entry too.
- The inbox skill names the thread of the debt skill. The glossary gains the terms Picked entry and Tidy, and its entry Debt log is brought up to date.

Out of scope:

- The open debt entries of the debt tool and of verify's record tool, among them the text of every entry that repeats its why. The skill's first real pick-up takes them.
- A priority, a size or any other field that the sort would store in an entry.
- A command that reopens a closed entry, or that moves the place of an entry whose lines moved.
- A Board card for a run of the skill that picks nothing.

## User stories

- As the owner, I want to tidy the debt log with my yes on each close, so that duplicates and fixed debt leave the log and nothing is lost by mistake.
- As the owner, I want the open debt in an order grouped by file, so that one piece of work can close a cluster.
- As the owner, I want to pick debt and have the skill propose the road by its size, so that a small fix does not cost a whole run.
- As the owner, I want the log to show which entries a branch is working on, so that two sessions do not take the same debt.
- As the owner, I want an issue from an entry only when I ask, so that the log stays the one raw record of the debt.

## Capabilities

### New Capabilities

- `debt-skill`: the skill that the owner invokes outside the main flow to tidy, sort and pick up the debt log, and to open an issue from an entry.

### Modified Capabilities

- `debt-log`: the log holds open and picked entries; the debt tool picks and releases an entry, lists the open entries in the pick order, opens an issue from an entry and records its link, and proposes from the state of each picked branch.
- `plannotator-inbox`: the debt skill talks to the owner in a thread of its own, which a pick-up that becomes a run keeps.

## Impact

- New: `skills/debt/SKILL.md` and `skills/debt/TIDY.md`.
- Changed: `skills/slice-build/debt.py`, `skills/inbox/SKILL.md`, `maintainer/check_tree.py` (its list of skill folders and their count), `GLOSSARY.md`, `README.md`, `docs/reference/other-roads.md`, `docs/reference/verify.md`, `docs/reference/setup.md`, `skills/CREDITS.md`, `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json` (the count of the method skills).
- New tests at the command line of the debt tool, with a stand-in `gh` on the path.
- No key of `i2c.yaml` and no file that setup writes changes, so the version of the config stays as it is.
