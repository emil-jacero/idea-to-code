# Build report: pr-rewrite

Base: main

## Slices

- **S1: A run takes a short name and records its thread**
  - `91d3a66` test(ledger): cover the name check and the thread record
  - `92137c5` test(inbox): drop the word tests of the retired thread names
  - `f205c88` feat(ledger): check a short run name and record the run's thread
- **S2: The box at the top of a pull request and the thread's list**
  - `8936db1` test(ledger): cover the box of a run's pull request
  - `f2c77ae` feat(pr): start each run's pull request with its thread box
- **S3: The change takes the run name, and a part names its place**
  - `2a05a29` test(ledger): cover the part record and the part line of the box
  - `86bba68` feat(idea): give the change the run name and record each part
- **S4: A worker takes a short name**
  - `1ace9c6` test(chief-of-staff): cover the short run name of a worker
  - `bc19336` feat(chief-of-staff): give each worker a short run name

## Docs

- `07659b4` docs(reference): describe the run name and the pull request box. It covers `docs/reference/README.md` (the run folder, its thread and part, the four ledger commands), `docs/reference/idea.md` (the run name at Intake, no rename at Write) and `docs/reference/ship.md` (the box at Ship).

## Assumptions of the writers

- Which limit does `name` name first, for a title that breaks both? The word limit, as the interface sheet lists it first.
- Does a remote branch `origin/x` count as the name `x`? Yes.
- When is the thread recorded? After the event `started`, because `ledger.py thread` needs `run.yaml`.
- Does the thread name keep the owner's case? Yes. Only the folder, the change and the branch take the kebab form.
- What happens when the Inbox refuses the thread name? The Idea skill asks the name question again.
- Does a `thread` block with an empty or null name count as a thread? No. `block` then prints the run line.
- What does `block` do with no thread name and no `name` in `run.yaml`? It refuses with exit 1.
- Does an empty or blank `--after` count as given? No. A part above 1 with a blank `--after` exits 1.
- What type does `--after-pr` take? An integer. A non-number exits 2 through argparse.
- Which pull requests does the pr skill search for the part before? `gh pr list --head <after> --state all`, because the part before may be merged already.
- Where does `start_worker.py` print a refusal of the name? It prints the line of `ledger.py name` to stderr and exits 2.
- What name goes on the start line of a worker? The name as given, not its kebab form, because a session name may hold a space (evidence 04).
- Where in the docs is the list of the ledger commands? `docs/reference/README.md`, section The ledger, since the file has no command list of its own.
- Where does the box go in `ship.md`? Step 4 of the stage Pull request, where Ship updates the body.

## Bugs, fix slices and leads

None. No writer listed a bug as fixed or left, and the build added no fix slice.

## Disputed tests

The first S1 code writer disputed five word tests that asserted the retired thread names. A fresh test writer ruled on each from the spec: the spec backs the code writer on all five, and it deleted each one in the further tests commit `92137c5`.

- `maintainer/test_inbox_skill.py`, `test_thread_is_named_project_slash_run`. plannotator-inbox, "One name for a run's thread, folder and card": the thread carries the run name, a short title with no project part.
- `maintainer/test_inbox_skill.py`, `test_owner_started_thread_is_named_on_the_first_reply`. The same requirement: a thread that the owner started keeps a name that passes the name check.
- `maintainer/test_inbox_skill.py`, `test_rename_in_the_write_stage_renames_thread_and_card`. The same requirement: the thread keeps its name when the write stage writes the change.
- `maintainer/test_workspace_routing.py`, `test_the_thread_is_named_workspace_slash_name`. run-folder, "A run of the workspace has its run folder": its thread carries the run name, with no workspace part.
- `maintainer/test_workspace_routing.py`, `test_workspace_is_the_folder_name_of_the_workspace`. The same requirement. Its class was left empty and was removed.

## Guard tests

None.

## Base failures and checkout failures

None. Before the first slice, the whole suite passed (2741 tests, 8 skipped), and so did the tree check (19 checks). After the docs commit, the whole suite passed again (2774 tests, 8 skipped).

## Failed checks

None. Each red check, test lock, run of the whole suite and tree check passed on its first run.

## Stops

None. The disputed tests of S1 set the code aside once, as the rule for disputed tests says. The build did not stop.

## Lines

- Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
- Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks, 0 failed) before each code commit and before the docs commit
