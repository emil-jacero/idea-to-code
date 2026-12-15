---
name: debt
description: Work on the debt log of the project. The owner invokes it, with /idea-to-code:debt or in words, to pick up debt entries; no session starts it.
---

# Debt

The debt log holds the debt that the flow found and did not fix, one entry for each problem. The debt tool, `<folder of the slice-build skill>/debt.py`, writes it. The folder of the slice-build skill is the `slice-build` folder beside the folder of this skill. Run every command from the root of the repo.

The skill runs only when the owner invokes it. No session runs it at the start, and no hook or first act of a worker names an entry of the log.

## The log

The skill works on the log of the repo that it runs in, in a linked worktree too: `python3 <folder of the slice-build skill>/debt.py path` prints its path, and every worktree of a repo shares one log. Read and write the log only through the debt tool. An entry is `open`, `picked`, `fixed` or `dropped`; `list` shows the open entries and leaves a picked entry out.

## The thread

Each run of the skill has its own thread. Read the switch `global.plannotator` as the `idea-to-code:inbox` skill says.

- With Plannotator on: before anything else, ask the name question of the Idea phase in the chat, as Start the run of the `idea-to-code:idea` skill says: three names drawn from the work, each checked with `ledger.py name --title "<title>" --new --root <root of the repo>` of the `idea-to-code:ledger` skill. Create the thread of the picked name with the Inbox tool. Send every proposal, pick and report of the run to that thread, in the question block of the `idea-to-code:inbox` skill.
- With Plannotator off: ask no name question, send no Inbox message, and put every proposal, pick and report to the owner in the chat, with lettered options as the `idea-to-code:grilling` skill says.

Below, "ask" and "report" mean the place that the switch names.

## Tidy

Tidy closes the entries that the owner confirms, and no others. Run it when the owner asks for it, and before a sort or a pick-up when the owner asks for the log to be cleaned first.

1. Run `git fetch` for the default branch of the repo.
2. Run `python3 <folder of the slice-build skill>/debt.py picked`. Each line is `<id>  <branch>  <state>  <proposal>  <link or ->`. A proposal `fixed` is a close of that entry as `fixed`, with its link as the why; `release` is a release of it back to open; `keep` is no proposal.
3. Start one reader of the size `large` (the sizes and their models are in the `MODELS.md` of the `idea-to-code:grilling` skill; name no model). Its whole prompt is `TIDY.md` in the folder of this skill, with the output of `debt.py list` and the default branch filled in. Its reply is the list of the proposed closes of the open entries.
4. Put all the proposed closes, the reader's and those of step 2, to the owner as one question with one box per close, each naming the entry, the state (`fixed`, `dropped` or `release`) and the why. With Plannotator on, it is one `:::question-multi` block, in the form that `plannotator inbox --help` gives (the `idea-to-code:inbox` skill says that guide holds every form it does not repeat), with one choice per close. With Plannotator off, it is one chat question that lists each close with a letter, and the owner answers with the letters of the closes to make.
5. For each ticked box run `python3 <folder of the slice-build skill>/debt.py close <id> --as <fixed|dropped> --why "<why>"`, or `python3 <folder of the slice-build skill>/debt.py release <id>` for a release. An unticked box changes nothing: its entry stays in the log as it was.

Done when each ticked box has run its command and each empty box is untouched. Report the closed ids.

## Sort

When the owner asks what to work on, run `python3 <folder of the slice-build skill>/debt.py list --sorted` and show its groups in their order: the group `security` first, then one group for each file. Each group is one group to pick from. Store no order and no priority: the call writes nothing, and the log is as it was.

## Pick up

A pick marks the entries that one branch is working on, so no other run takes them. Pick up the entries that the owner chose from the sorted list.

1. Choose the road by the rule of size. The pick is small when its entries stand in at most two files and its fix changes no spec, no command or file format and no reference doc: the road is a fix outside a change. Any other pick is the idea of a new run.
2. Propose that one road and wait for the owner's yes, which covers the push and the draft pull request of a fix. With no yes, or a no, pick nothing: every entry stays open.
3. On the yes, fix one title of the work, which names the branch, the run and the thread alike. With Plannotator on, it is the title of this run's thread, picked at the start; with Plannotator off, take a title of at most 3 words. Check it with `ledger.py name --title "<title>" --new --root <root of the repo>`. A refusal means asking the owner for another title, checked again; with Plannotator on the thread keeps its name, and the run takes the new title and its own thread.
4. Run `python3 <folder of the slice-build skill>/debt.py pick <id> [<id> ...] --branch <name>`, with `<name>` the kebab form that the check printed. It prints `<id> picked <branch>` for each entry; a refusal (exit 2) names the entry or the branch and writes nothing.
5. Start the road.
   - A fix outside a change: make a new branch of the picked name from the fresh default branch, and make the fix there. Code goes test first, as the `idea-to-code:tdd` skill says; a doc is a plain edit. Commit with the `idea-to-code:commit` skill, push, and open a draft pull request with the `idea-to-code:pr` skill. Run no verify and merge nothing: the owner merges. The entries stay `picked` until tidy proposes their close.
   - A new run: start the `idea-to-code:idea` skill with the picked entries as the idea and the words `call it <title>`, with `<title>` the title of step 3. The Idea phase then asks no name question and takes the thread of this run.
6. To free entries whose work did not go on, run `python3 <folder of the slice-build skill>/debt.py release <id> [<id> ...]`.

Done when each picked entry printed its `picked` line and the road has started, or when the owner declined and no entry was picked.

## Issue

Open an issue only when the owner asks for one entry. Run `python3 <folder of the slice-build skill>/debt.py issue <id>` and report the link it prints. The entry stays in the log with the link. A run that only tidies, sorts and picks opens no issue.
