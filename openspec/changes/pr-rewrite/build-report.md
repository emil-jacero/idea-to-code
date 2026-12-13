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

## Fix round

Base: main. The first verify pass reported 5 findings and 8 leads.

### Findings

1. `ledger.py block` refuses a run with no thread and no name, which nothing asked for. Route: Owner. The owner chose to keep it and write it into the spec: the box requirement of the ledger-tool delta now names the refusal, with the scenario No name for the box. Closed.
2. The Idea skill asks the name question again when the Inbox refuses a thread name as taken, which only a risk line asked for. Route: Owner. The owner chose to keep it and write it into the spec: the run-name requirement of the idea-phase delta now names it, with the scenario The thread name is taken. Closed.
3. `skills/inbox/SKILL.md` sends every question of a run to its thread, but the name question comes before the thread. Route: Fix. The section on where a run talks now sends the name question, and the question asked again on a taken name, to the chat.
4. `docs/reference/idea.md`, the Intake row Stops for the owner, did not name the name question. Route: Fix. It now names it, and the question asked again on a taken name.
5. `docs/reference/ship.md`, the Checks row, did not name the check of the box. Route: Fix. It now says that `pr` checks that the body of a run's pull request starts with the box of `ledger.py block`.

### Commits

- `530b47b` fix(inbox): send the name question to the chat and keep two rules. It also carries the two spec edits of the owner's answers.

### Questions to the owner

- Should the box command keep its refusal for a run record with no names? Answer: keep it and write it into the spec.
- Should the Idea phase ask the name question again when Plannotator refuses the thread name as taken? Answer: keep it and write it into the spec.

### Leads

- `ask --via inbox` defaults its thread to the base name of the run folder, not to `thread.name` of `run.yaml`, so a question sent that way would open a second thread in kebab form.
- `name --title "Archive" --new` is refused, because the folder `openspec/changes/archive` counts as an active change.
- `kebab` drops a character that does not fold to ASCII instead of turning it into a dash: a title with a long dash between two words loses the dash, and the two words run together.
- `start_worker.py` passes the name as the word after `--title`, so a name that starts with `-` gets the usage error of argparse, not a limit line.
- The build report's `Project rules:` line names `repo.rules.commit`, which `i2c.yaml` does not hold. The commit skill ran on its defaults.
- "Run name" is a new domain term with no entry in `GLOSSARY.md`. The owner chose no glossary entry for this change.
- `cmd_thread` and `cmd_part` each check for `run.yaml`, and `write_block` checks again (a possible Duplicated Code smell).
- Each caller of `write_block` builds one block twice, as YAML text and as a dict.

### Lines

- Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules (no repo.rules.commit: the defaults of the commit skill)
- Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks, 0 failed)
- The whole suite passed before the fix commit: 2774 tests, 8 skipped.

## Fix round

Base: main. The second verify pass reported 5 findings and 9 leads. The owner's answers started this round, and chose a third pass limited to the commits of this round, with the whole suite and the test lock.

### Findings

1. `skills/ledger/SKILL.md`, the line of `block`, named only one of its two exit-1 cases. Route: Fix, by the owner's answer. It now names the run with no thread and no name too.
2. The scenario No name for the box had no test. Route: Test first, by the owner's answer. A guard test now covers it: `TestBlockCommand.test_a_run_with_no_thread_and_no_name_exits_1_and_prints_nothing`. It passed at once, because the code already refused. Its break check (a run that holds a name) failed as it should.
3. The Errors line of the interface sheet The PR box in `design.md` missed the same refusal. Route: Fix, by the owner's answer. It now names it.
4. After the archive, the main Inbox requirement With Plannotator on a run talks to the owner in the Inbox would still send every question to the thread, against the name question in the chat. Route: Owner. The owner chose a modified block of that requirement in the plannotator-inbox delta. It now sends the name question to the chat, with the scenario The name question. Closed.
5. The Idea phase made the run folder before the thread, so a name picked again after a taken thread name left the folder with the old name. Route: Owner. The owner chose to create the thread before the run folder. The plannotator-inbox requirement One name for a run's thread, folder and card and the idea-phase scenario The thread name is taken now say so. Start the run in `skills/idea/SKILL.md`, The thread in `skills/inbox/SKILL.md` and `skills/grilling/RUN.md` follow that order.

### Commits

- `4dfa2d7` test(ledger): guard the box refusal of a run with no name. It also carries the two spec edits of the owner's answers.
- `7c03cf2` fix(idea): create the thread before the run folder

### Questions to the owner

- Which of the findings on the skill line, the missing test, the Errors line and the Inbox spec should a second fix round correct? Answer: all four.
- What should happen to the run folder when the name question is asked again after a taken thread name? Answer: create the thread before the run folder.
- How wide should the third verify pass be? Answer: only the new fix commits, with the whole suite and the test lock.

### Guard tests

- `TestBlockCommand.test_a_run_with_no_thread_and_no_name_exits_1_and_prints_nothing` guards the scenario No name for the box.

### Leads

- The seven open leads of the first round stay open: the thread of `ask --via inbox`, a run named `Archive`, characters that do not fold to ASCII, a worker name that starts with `-`, no glossary entry for "run name", and the two smells around `write_block`.
- Commit `530b47b` carries fixes of a skill, two docs and two spec edits under the scope `inbox`, a judgement call against one commit per logical change. No code can fix it, because the flow never amends.

### Lines

- Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules (no repo.rules.commit: the defaults of the commit skill)
- Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks, 0 failed)
- The whole suite passed before the fix commit: 2775 tests, 8 skipped.
