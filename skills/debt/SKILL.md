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

- With Plannotator on: before anything else, ask the name question of the Idea phase in the chat, as Start the run of the `idea-to-code:idea` skill says: three names drawn from the work. First list every open thread of the project with the Inbox tool: `read_thread` with no id, `asked_by` set to `anyone` and `limit` set to 100 (a call returns only the 20 threads of newest activity unless `limit` says more, and 100 is its most). The first line of the result gives the count of the open threads and the count it shows (`6 threads in idea-to-code, showing 6`), and the list takes no `before` or `after`. When it shows fewer than the count, the list is cut: tell the owner that the check saw only the newest 100 open threads, and take a name only when the owner confirms that no open thread holds it. A name counts as taken when an open thread already holds it, compared without case or spacing as the Inbox compares names, or when `context-print name --title '<title>' --new --root <root of the repo>` of the `idea-to-code:context` skill refuses it: that check reads branches, change folders and run folders, and a run that only tidied, sorted or opened an issue leaves none of them, so only the list shows its thread. Propose no taken name. Create the thread of the picked name with the Inbox tool. Send every proposal, pick and report of the run to that thread, in the question block of the `idea-to-code:inbox` skill.
- With Plannotator off: ask no name question, send no Inbox message, and put every proposal, pick and report to the owner in the chat, with lettered options as the `idea-to-code:grilling` skill says.

Below, "ask" and "report" mean the place that the switch names.

A command below passes text that comes from the log, a reader or the owner. The session passes each such value in single quotes, with each `'` inside it written as `'\''`, and never in double quotes: inside double quotes a shell still runs backticks and `$(...)`. The commands are written with `'<title>'`, `'<why>'`, `'<default ref>'` and `'<thread title>'` for this.

A line that proposes a close or a release is checked before any command runs: its id is `D` followed by digits, and its state or proposal is `fixed` or `dropped` for a line of a reader's reply, and `fixed` or `release` for the `<proposal>` cell of a line of `debt.py picked`. A line with `keep`, a reader's `no close` reply and the other cells of a `picked` line (the branch, the `<state>` cell, the link) propose nothing and are not checked. A line that proposes a close and fails its check is dropped and reported to the owner with the reason, and never run. Every free text goes in single quotes as above. The why of a `fixed` close that the reader proposes names the default commit, as the reader's reply does; the why of a close of Tidy step 2 is the link of the pull request.

## Tidy

Tidy closes the entries that the owner confirms, and no others. Run it when the owner asks for it, and before a sort or a pick-up when the owner asks for the log to be tidied first.

1. Run `git fetch --all --prune` from the root of the repo: it brings every remote with its branches up to date, so a picked branch that the remote still holds reads as held, and it drops the remote-tracking ref of a branch that the remote deleted. Name the default ref, `<remote>/<default branch>` (for example `origin/main`), the remote ref of the default branch, and the default commit, the output of `git rev-parse --short '<default ref>'`.
2. Run `python3 <folder of the slice-build skill>/debt.py picked`. Each line is `<id>  <branch>  <state>  <proposal>  <link or ->`. A proposal `fixed` is a close of that entry as `fixed`, with its link as the why; `release` is a release of it back to open; `keep` is no proposal.
3. Start one reader of the size `large` (the sizes and their models are in the `MODELS.md` of the `idea-to-code:grilling` skill; name no model). Its whole prompt is `TIDY.md` in the folder of this skill, with every placeholder filled: `<root>` the root of the repo, `<default ref>` the default ref of step 1, `<default commit>` the default commit of step 1 (the reader reads the files at that commit of the fetched ref, never on a local branch), and `<output of debt.py list>` the output of `debt.py list`. Its reply is the list of the proposed closes of the open entries.
   With more than 40 open entries, start more than one reader instead, each of the size `large` with the same brief: split the entries by the file of their place, keep each file with one reader so that the duplicates of one file meet in one reader, and give each reader about the same number of entries as its share, whole file groups only. The duplicate rule then reads only within the entries of one reader: two entries of different files that a split put with two readers are not compared. Merge the replies of the readers into the one list of closes.
4. Check each line that proposes a close or a release, as The thread says: on a reader's line the id and the state (`fixed` or `dropped`), on a line of step 2 the id and the `<proposal>` cell (`fixed` or `release`). A line that fails its check is dropped and reported with the reason, and gets no box; a `keep` line and a `no close` reply get no check and no box. Put all the other proposed closes, the reader's and those of step 2, to the owner as one question with one box per close, each naming the entry, the state (`fixed`, `dropped` or `release`) and the why. With Plannotator on, it is one `:::question-multi` block, in the form that `plannotator inbox --help` gives (the `idea-to-code:inbox` skill says that guide holds every form it does not repeat), with one choice per close. With Plannotator off, it is one chat question that lists each close with a letter, and the owner answers with the letters of the closes to make.
5. For each ticked box, whose id and state passed the check of step 4, run `python3 <folder of the slice-build skill>/debt.py close <id> --as <fixed|dropped> --why '<why>'`, or `python3 <folder of the slice-build skill>/debt.py release <id>` for a release. An unticked box changes nothing: its entry stays in the log as it was.

Done when each ticked box has run its command and each empty box is untouched. Report the closed ids.

## Sort

When the owner asks what to work on, run `python3 <folder of the slice-build skill>/debt.py list --sorted` and show its groups in their order: the group `security` first, then one group for each file. Each group is one group to pick from. Store no order and no priority: the call writes nothing, and the log is as it was.

## Pick up

A pick marks the entries that one branch is working on, so no other run takes them. Pick up the entries that the owner chose from the sorted list.

1. Choose the road by the rule of size. The pick is small when its entries stand in at most two files and its fix changes no spec, no command or file format and no reference doc: the road is a fix outside a change. Any other pick is the idea of a new run.
2. Show the whole text of each chosen entry (`debt.py list` prints the whole text; the sorted list cuts it at 100 characters), then propose that one road and wait for the owner's yes, which covers the push and the draft pull request of a fix. With no yes, or a no, pick nothing: every entry stays open.
3. On the yes, fix one title of the work, which names the branch, the run and the thread alike. Check the title with `context-print name --title '<title>' --new --root <root of the repo>`.
   - With Plannotator on, the title is the title of this run's thread, picked at the start, and one run makes at most one pick-up under the name of its thread: a second pick-up is a new run of the skill, with a name of its own. When the owner chooses more entries after a pick-up, pick nothing more and tell the owner that a second pick-up is a new run. When the check refuses the title, pick nothing: tell the owner that the name is taken, end the run with every entry open, and the owner invokes the skill again for a new name.
   - With Plannotator off, take a title of at most 3 words. When the check refuses it, ask the owner for another title and check that one. A run may make another pick-up after the first, each with a title of its own.
4. Run `python3 <folder of the slice-build skill>/debt.py pick <id> [<id> ...] --branch <name>`, with `<name>` the kebab form that the check printed. With Plannotator on, add `--thread-id <thread id> --thread-name '<thread title>'` with the id of this run's thread and its title as the Inbox holds it, with its case and not the kebab form (the title in single quotes, as The thread says); with Plannotator off, pass neither. It prints `<id> picked <branch>` for each entry; a refusal (exit 2) names the entry or the branch and writes nothing.
5. Start the road.
   - A fix outside a change: make a new branch of the picked name from the fresh default branch, and make the fix there. Code goes test first, as the `idea-to-code:tdd` skill says; a doc is a plain edit. Commit with the `idea-to-code:commit` skill, push, and open a draft pull request with the `idea-to-code:pr` skill. Run no verify and merge nothing: the owner merges. The entries stay `picked` until tidy proposes their close.
   - A new run: start the `idea-to-code:idea` skill with the picked entries as the idea and the words `call it <title>`, with `<title>` the title of step 3. The Idea phase then asks no name question and takes the thread of this run.

Done when each picked entry printed its `picked` line and the road has started, or when the owner declined, or, with Plannotator on, the name was taken, and no entry was picked.

## Issue

Open an issue only when the owner asks for one entry. Run `python3 <folder of the slice-build skill>/debt.py issue <id>` and report the link it prints. The entry stays in the log with the link. A run that only tidies, sorts and picks opens no issue.
