# Tasks

## 1. Pick and release, with the skill folder

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 1.1 Add tests at the command line of `debt.py`, in a temporary repo with a temporary home, for the scenarios Two entries are picked, An entry that is picked already, An id that is not in the log, A pick with no branch, A pick and an add at the same time, A picked entry is released, An open entry is released, The same debt as a picked entry, A picked entry is fixed and A picked entry is not listed.
- [x] 1.2 Add `pick` and `release` to `skills/slice-build/debt.py`, the state `picked` with `picked: { at, branch }`, the refusal of the same debt as a picked entry, the close of a picked entry and the list that leaves a picked entry out, as the block The debt tool of the interface sheet says; the tests of 1.1 pass.
- [x] 1.3 Write `skills/debt/SKILL.md` with its front matter (`name: debt` and a description that says the owner invokes it), the rule that it runs only when the owner invokes it, the log that it works on, and the pick step with `debt.py pick` (scenarios A session starts and The owner invokes the skill).
- [x] 1.4 Add `debt` to the list of skill folders of `maintainer/check_tree.py` and raise the count of its folders in its docstring and its message; the check command passes.
- [x] 1.5 Add tests for the scenarios A pick names the thread that works on it and A pick with no thread, and give `pick` the options `--thread-id` and `--thread-name`, which it writes to `picked: { at, branch, thread_id, thread_name }`, each `null` when the call gives none.

## 2. The sorted list

- [x] 2.1 Add tests at the command line of `debt.py` for the scenarios Security comes first, The file with the most entries comes first, The oldest entry comes first in its group, A picked entry is not sorted and A long text is cut.
- [x] 2.2 Add `list --sorted` to `debt.py`, with the groups, the order and the cut at 100 characters that the interface sheet gives; the tests of 2.1 pass.

## 3. An issue from an entry

- [x] 3.1 Add tests at the command line of `debt.py`, with a stand-in `gh` first on the path that records its arguments and the body file and prints a set link, for the scenarios An issue from an entry, The issue holds no thread, An entry with an issue, An issue for an id that is not in the log and The host fails.
- [x] 3.2 Add `issue` to `debt.py`: `gh issue create` with a list of arguments and no shell, the body in a temporary file outside the repo, the title and the body that the block The host calls of the debt tool gives, the link written into the entry under the lock; the tests of 3.1 pass.

## 4. The proposals of the picked entries

- [x] 4.1 Add tests at the command line of `debt.py`, with a stand-in `gh` first on the path that prints a set list of pull requests per branch, for the scenarios A merged pull request, An open pull request, A pull request closed unmerged, No pull request and no branch, No pull request and a local branch and The host fails on a lookup.
- [x] 4.2 Add `picked` to `debt.py`: `gh pr list --head <branch> --state all --json number,state,url` with a list of arguments and no shell, the state and the proposal that the interface sheet maps, and the lookup of the local and the remote-tracking branch; the tests of 4.1 pass.

## 5. Tidy, sort, pick up and issue in the skill

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 5.1 In `skills/debt/SKILL.md`, write the thread of each run with Plannotator on and the chat with it off (scenarios A run with Plannotator on and A run with Plannotator off).
- [x] 5.2 Write tidy: the fetch of every remote, `debt.py picked`, one reader of the size `large` with the brief `skills/debt/TIDY.md` (more than one past 40 open entries, each with whole file groups), one question with one box per proposed close, and `debt.py close` or `debt.py release` for each ticked box (scenarios A picked entry whose work merged, A picked entry whose work stopped and The owner leaves a box empty).
- [x] 5.3 Write `skills/debt/TIDY.md`, the brief of the tidy reader: the entries by file group, the file on the default branch, the rules of a duplicate, of a gone file and of a fixed problem, and the form of each proposal with its state and its why (scenarios Two entries name one problem, A file moved into the archive of a change and A problem that a later change fixed).
- [x] 5.4 Write the sort with `debt.py list --sorted` (scenario The owner asks what to work on).
- [x] 5.5 Write the pick-up: the rule of size, the road proposed and the owner's yes, the name check, `debt.py pick`, the fix outside a change with the tdd, commit and pr skills, and a new run started with the picked entries and the name of the thread (scenarios A pick in one file, A pick that changes a spec, The owner declines the road, A small fix is done and A pick becomes a run).
- [x] 5.6 Write the issue on the owner's word with `debt.py issue` (scenarios The owner asks for an issue and No issue without an ask); the check command passes.
- [x] 5.7 In the pick-up, pass the thread of the run to `debt.py pick` with `--thread-id` and `--thread-name`, and no thread with Plannotator off (scenario A pick names the thread that works on it).
- [x] 5.8 In the thread of each run, count a name that an open thread of the project holds as taken (scenario A name that an open thread holds), and keep one pick-up per run with Plannotator on and another title with it off (scenarios A second pick-up in one run, A title that the name check refuses and A refused title with Plannotator off).

## 6. The thread of the debt skill in the inbox skill

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 6.1 In `skills/inbox/SKILL.md`, beside the rule that setup, which is no run, asks in the chat, write that the debt skill talks in a thread of its own, started after the name question in the chat, and that a run that its pick-up starts joins that thread (scenarios The debt skill starts a thread, A pick-up joins the thread and Setup still asks in the chat); the check command passes.
