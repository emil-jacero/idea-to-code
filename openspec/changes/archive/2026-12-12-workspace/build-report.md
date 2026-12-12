# Build report: workspace

Base: origin/main

The local `main` ref was behind the remote (`ee0eb69` against `98992e8`), so the build compared against `origin/main`, the newest ref of the default branch.

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1 A workspace file names its store at version 4 | `da5cee0` test(setup): cover the store key and the step to version 4 | `c99bfeb` feat(setup): name the store of a workspace at config version 4 |
| S2 The two kinds of the migration program | `d3a8742` test(setup): cover the workspace cleanup and the kinds of the program | `f1dfc78` feat(setup): convert a folder to its kind and clean what setup left |
| S3 Setup in a workspace | `fc82fa5` test(setup): cover setup in a workspace and the repo-kind guide cleanup | `2350db7` feat(setup): set up a workspace and undo a wrong kind with one yes |
| S4 The routing from a workspace | `b4d7e81` test(grilling): cover the routing of a step command from a workspace | `fc35f44` feat(grilling): route a step command that starts in a workspace |
| S5 The store of the workspace for a cross-repo decision | `1db5097` test(domain-modeling): cover the workspace store for a cross-repo decision | `443656d` feat(domain-modeling): name the workspace store for a cross-repo decision |

Plan commits made during the build: `60b9a2b` docs(openspec): move the repo-kind guide cleanup to S3 and `b882e0b` docs(openspec): name task 3.4 in the repo-kind note of task 2.2 (both with `Refine-Of: S2`), and `e98de54` docs(openspec): record the plan gate of the refine.

Docs commit: `2dcb0ec` docs(reference): describe the workspace path, its store and routing. It changed `README.md`, `docs/reference/setup.md`, `docs/reference/idea.md`, `docs/reference/build.md` and `docs/reference/optional-parts.md`.

## Stops

- **Design flaw at S2.** The first S2 test writer found that `--kind repo` removes the two workspace guide sections "as setup wrote them", while their template, `examples/workspace-guide.md`, is written in S3, after S2. It wrote no test. The build stopped; the flaw went into the ledger as an open entry, and the refine ran in this session at autonomy `run`. The owner chose to move that removal and its scenario to S3, matched by the two headings and the fixed lines of the template. The refine replaced the slice cut, rewrote the S2 and S3 blocks and tasks, and passed its plan gate (approve, build). The build resumed at S2 with a fresh test writer. S1 kept its commits.

## Assumptions of the writers

- S1, tests: the check-config fixtures at version 3 move to version 4 in the tests commit, as the version 3 precedent did. Q: should they? A: yes.
- S1, tests: "the check script passes on a workspace file" means `--root` on the folder that holds that file, and also the same file above a repo. Q: what does it mean? A: both.
- S1, tests: the "why" part of the section of version 4 names the key. Q: what must it name? A: `workspace.openspec_store`.
- S1, code: the key `workspace.openspec_store` had no reading skill in S1. Q: its Read by entry? A: "no skill yet", corrected in S5 to `idea-to-code:domain-modeling`.
- S1, code: the cleanup of task 2.3 got a placeholder in `MIGRATE.md`. Q: leave a place? A: yes, as an HTML comment, filled in S2.
- S2, tests: the twelve `openspec-*` folders of the fixture hold a `README.md`, not a `SKILL.md`. Q: what does each hold? A: a README, so that no harness finds stand-in skills.
- S2, tests: a line of `AGENTS.md` that holds the build line and more words is not the build line. Q: what is word for word? A: the exact line.
- S2, code: `--dry-run` with a list that is not empty exits 3 without `--yes`. Q: 0 or 3? A: 3, as the interface sheet says for a missing `--yes`.
- S2, code: the block `repo` is an item of the cleanup list, so a repo file in a workspace folder needs `--yes`. Q: is it an item? A: yes, the design lists it.
- S2, code: `--kind repo` writes `global.plannotator: on` when it is missing, the default of `examples/i2c.yaml`. Q: what does the repo kind write? A: the defaults of a repo, printed.
- S2, code: only folders and links to folders under `.agents/skills/` and `.claude/skills/` whose name starts with `openspec-` count. Q: which entries? A: those.
- S2, code: a change is a folder under `openspec/changes/` other than `archive`, a spec a folder under `openspec/specs/`. Q: what is work in `openspec/`? A: those, with no `.gitkeep`.
- S3, tests: a new test file `maintainer/test_setup_workspace.py`. Q: where? A: its own file, which task 3.1 allows.
- S3, tests: a fixed line of a template section is each non-blank line that is no data row of the table. Q: what is a fixed line? A: that.
- S3, tests: `file_hashes()` of `maintainer/test_setup_version.py` skips a copied file that does not exist yet. Q: how does the record test wait for 3.2? A: it skips the missing file, and a new test owes the hash.
- S3, code: the second guide section is `## Shared terms and decisions`. Q: its heading? A: that.
- S3, code: the program reads the template from the plugin root, `examples/workspace-guide.md`. Q: where from? A: the plugin root, which ships `examples/`.
- S3, code: a workspace that is set up already changes nothing and names its child repos with no `i2c.yaml`. Q: what does setup do there? A: that.
- S3, code: an owner's section with the same heading in `AGENTS.md` stays, and setup names it in The end. Q: how is it treated? A: that.
- S4, tests: in each step skill, `WORKSPACE.md` stands before the three fixed phrases of the checks of the start. Q: what is before the checks? A: that.
- S4, tests: the thread name and the run's own folder, ledger and thread may stand in `WORKSPACE.md` or `RUN.md`. Q: where? A: either.
- S4, code: a run of the workspace finds its run folder with no git by `M=$(pwd -P)`. Q: how, with no git? A: a one-line variant in `RUN.md`.
- S4, code: the pointer in `skills/slice-build/SKILL.md` uses the short wording "In a workspace, `WORKSPACE.md` names it." Q: which words? A: the short form, because the longer one put that file 31 bytes over the body limit of `agy`.
- S5, tests: the tests read the section that holds the first line on a decision that binds more than one repo. Q: which place? A: that section, heading to heading.
- S5, code: the workspace file is named as the `i2c.yaml` in the folder that holds the primary checkout, as `CONFIG.md` defines it. Q: how is it named? A: that.
- Docs: the workspace in the Idea phase and the build goes into the steps of `idea.md` and `build.md` that already named many repos. Q: where? A: there, with no new heading.

## Bugs, fix slices and leads

- Bugs fixed: none. Bugs left: none. Fix slices: none.
- Lead: `skills/slice-build/SKILL.md` is at the body limit of `agy` (24000 bytes); the next text added to it fails check d of the tree check.
- Lead: the match rule of a guide section leaves a section whose fixed line the owner edited; the owner removes it by hand.
- Lead: the spec leaves open what happens to blank lines around a removed guide line; the code drops the blank lines it leaves.

## Disputed tests

None.

## Guard tests

- S1: the scenarios of the first step that stay (the keys of a session, the older keys, a workspace file with an agents block, a file set up for many repos), no config file, a file that is ahead, the check script on a file from before the version, and a file of version 1 or 2 before its migration.
- S2: without `--kind`, the kind of the file stays and nothing else changes (requirement "The program turns a file into the kind of its folder").
- S3: the check script passes on a workspace file with a store (scenario "A workspace with a store").
- S4: no step skill and not `WRITE.md` names `workspace.openspec_store` (requirement "A step command started in a workspace names where the work goes": the rules stand in one file).
- S5: the skill has a place for a decision that binds more than one repo (scenario "The store is the default"), and the default of today names an open next step and writes nothing here (scenario "A lone clone").

## Base failures, checkout failures and failed checks

- The test command and the check command passed before the first writer (2207 tests).
- No red check, test lock, test command or check command failed. No command ran in a changed form.

## Rules and commands

Project rules: i2c.yaml repo.rules.pull_request, repo.rules.release, repo.rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, before each code commit, also with the private words list of the primary checkout.

## Fix round

Base: origin/main. Verify pass 1 found 11 findings and seven leads; the owner answered seven questions in one Inbox message.

| Finding | Route | Outcome |
|---|---|---|
| D1 `docs/reference/setup.md`: exit 3 `needs: --yes` and the refused `openspec/` | Fix | fixed in `bdacd72` |
| D2 `docs/reference/optional-parts.md`: work that spans repos | Fix | fixed in `bdacd72` |
| D3 `skills/setup/CONFIG.md`: the readers of `workspace.openspec_store` | Fix | fixed in `bdacd72` |
| D4 `skills/setup/SKILL.md`: "A workspace holds no repo." | Fix | fixed in `bdacd72` |
| D5 `docs/decisions.md:81`: the forecast of the keys of a workspace file | Owner | kept as written: a decision record keeps the view of its time |
| W1 setup cannot reach `--kind repo` | Owner, then Test first | spec changed: one question for a git repo with no child git repo whose file is a workspace file; tests `233256d`, fix `bdacd72` |
| W2 a dangling `openspec-*` link is not listed | Test first | tests `233256d`, fix `bdacd72` (`Cleanup.find` counts links) |
| U1 a set-up workspace changes no file and stops | Owner | kept; requirement "Setup leaves a workspace that is set up" added, guard test in `233256d` |
| U2 setup leaves the owner's same-heading section | Owner | kept; requirement "Setup leaves a section of the owner in the guide of a workspace" added, guard test in `233256d` |
| P1 `443656d` title is 73 characters | Past commit | owner: keep |
| P2 `1db5097` title is 74 characters | Past commit | owner: keep |

The owner asked for all seven leads. Six are fixed in `bdacd72`: the exit-0 row of `MIGRATE.md`, "on a no" in step 2 of the path of a workspace, `--keep-openspec` on a later run, the child repos' own commits in `WORKSPACE.md`, the run folder path in `docs/reference/idea.md`, and four terms in `GLOSSARY.md`. The lead on `migrate_config.py` (`if others or not repo:`) is not changed: the branch `not repo` reports an empty `repo` block, which no other line reports, so the condition is needed.

No answer changed what an entry of the ledger settled, so the ledger has no new entry.

Commits of the round:
- `233256d` test(setup): cover the kind question of a repo and a dangling link (`Tests-For: verify`, with the spec edits)
- `bdacd72` fix(setup): ask the kind of a repo set up as a workspace

Tests: 7 new tests red for the right reason before the code (5 for W1, 2 for W2); 2 guard tests (U1, U2) passed their break checks. The test writer corrected three existing tests whose matching the new kind rule would break: `test_a_folder_with_the_block_workspace_is_a_workspace_with_no_question` (it now needs the exception), `TestSetupConvertsAFolderOfTheWrongKind.test_the_trial_run_comes_before_the_run_with_yes` and `test_setup_choices.test_the_dry_run_comes_before_the_yes` (each scoped to its section), and deleted `test_a_repo_whose_file_is_a_workspace_file_is_converted_with_kind_repo`, which the W1 tests replace. The test lock held after the code writer. The full suite passed: 2363 tests, OK, 8 skipped.

Assumptions of the writers: the W1 question stands in the section on the kind, above step 1; the W2 rule "folder or link" holds for `.claude/skills/` only, as the spec writes it; the "Avoid" words of the four glossary terms are the code writer's choice.

Bugs fixed: W2. Bugs left: none. Disputed tests: none.

Project rules: i2c.yaml repo.rules.commit (absent, defaults), repo.rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks), with the private words list of the primary checkout.

### Answers

- Answer: past | 443656dee5e58d563287994079a7d0d122633715 | keep | P1: title of 73 characters, over the 72 of the Subject rule | 2026-12-12T09:11:00Z
- Answer: past | 1db509748347297ae41c4b953b9ea2c0a9c0d9b4 | keep | P2: title of 74 characters, over the 72 of the Subject rule | 2026-12-12T09:11:00Z

## Fix round

Base: origin/main. A second round, which the owner's answers to verify pass 2 started. Pass 2 found two findings, both made by the first round, and five leads; the owner answered three questions in one Inbox message.

| Finding | Route | Outcome |
|---|---|---|
| F1 the cleanup lists an `openspec-*` link under `.agents/skills/`, which the spec does not ask for | Owner, then Test first | owner: limit the link rule to `.claude/skills/`, as the spec says; tests `8366e6c`, fix `596b433` |
| F2 the exit-0 row of `skills/setup/MIGRATE.md` says a run with an empty list writes nothing | Fix | rewritten in `596b433` with the owner's text |

The owner asked for all five leads:
- A stricter test of the kind rule: corrected in `8366e6c`. It passes on the text and fails on a vague exception.
- No kind question for a workspace that is set up: a spec change (the requirement "Setup asks the kind of a repo with a workspace file" and the scenario "A repo with a workspace file that is set up"), tests in `8366e6c`, fix in `596b433`.
- A git repo with no child repo can stay a workspace: said in `GLOSSARY.md`, `README.md` and `docs/reference/setup.md`, in `596b433`.
- A missing comma in `docs/reference/setup.md`: fixed in `596b433`.
- `design.md` (S3 Delivers) and `tasks.md` (3.1) name the requirements and scenarios that the fix rounds added: in `8366e6c`.

The session also shortened the requirement "Setup names the kind of a folder first", which `233256d` had taken over the 500 characters that `openspec validate --strict` allows; the change is valid again (in `8366e6c`). It also put the new sentence of the glossary entry Workspace after the base rule.

No answer changed what an entry of the ledger settled, so the ledger has no new entry.

Commits of the round:
- `8366e6c` test(setup): cover the set-up kind question and links of agents (`Tests-For: verify`, with the spec, design and tasks edits)
- `596b433` fix(setup): skip the kind question in a set-up workspace

Tests: 3 new tests red for the right reason before the code (1 for F1, 2 for the skipped kind question). The test lock held after the code writer. The full suite passed: 2366 tests, OK, 8 skipped.

Assumptions of the writers: `.claude/skills/` is the only folder where a link counts; a rule of the kind section is checked per bullet; lead 3 takes one sentence in the glossary and the setup reference, and a parenthesis in the README.

Bugs fixed: F1. Bugs left: none. Disputed tests: none.

Project rules: i2c.yaml repo.rules.commit (absent, defaults), repo.rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks), with the private words list of the primary checkout.

## Fix round

Base: origin/main. A third round, which the owner's answers to verify pass 3 started. Pass 3 found seven findings and four leads; the owner answered four questions in one Inbox message.

The main finding came from the second round. The session had recommended the lead "skip the kind question in a set-up workspace", and the owner took it. The skip took away setup's only route to `--kind repo` for a repo set up fully as a workspace by mistake, the case of W1. It caused O2, O3, D1 and D2.

| Finding | Route | Outcome |
|---|---|---|
| O3 the skip takes away the route to `--kind repo` (design: a wrong kind can be undone the same way) | Owner | owner: undo the skip; spec changed back ("also when it is set up"), test and fix in `d071f48` and `1f35b7c` |
| O2 two scenarios contradict each other | Owner | closed by O3: the scenario "A repo with a workspace file that is set up" is removed, and "A repo with a workspace file" says "set up or not" (`d071f48`) |
| D1, D2 `docs/reference/setup.md` says the folder gets the question | Fix | true again with the skip undone; no change needed |
| O1 `is_dir()` follows a link, so a link under `.agents/skills/` to a folder is listed | Owner, then Test first | owner: never list a link under `.agents/skills/`; new scenario "A link under the generated skills", tests `d071f48`, fix `1f35b7c` |
| D3 the second round's report says a link counts only under `.claude/skills/` | Fix | true with the fix of O1; the report stays as written |
| C1 the glossary entry Workspace has four sentences, one on what setup does | Owner | owner: take the sentence out; it stays in `docs/reference/setup.md` and `README.md` (`1f35b7c`) |

The owner asked for the three leads of pass 3 that the cards offered: the first sentence of the exit-0 row of `skills/setup/MIGRATE.md` is now true for a dry run; `docs/reference/setup.md` is rewrapped, with no word changed; and `SKILL_FOLDERS[1]` is now `CLAUDE_SKILLS`, beside `AGENTS_SKILLS`. All three are in `1f35b7c`. The lead on the definition of a workspace in `README.md` and `docs/reference/setup.md` is true again with the skip undone.

No answer changed what an entry of the ledger settled, so the ledger has no new entry.

Commits of the round:
- `d071f48` test(setup): cover the kind question when set up and agents links (`Tests-For: verify`, with the spec, design and tasks edits)
- `1f35b7c` fix(setup): ask the kind question again and keep agents links

Tests: 3 new tests red for the right reason before the code (1 for O3, 2 for O1). The 2 tests of the removed scenario are deleted. The test lock held after the code writer. The full suite passed: 2367 tests, OK, 8 skipped.

Assumptions of the writers: a sentence of the kind section exempts a folder when it holds an "unless" or "except" clause on being set up, or says that a set-up folder gets no question or stops; the `--yes` test also checks that a real folder `openspec-*` under `.agents/skills/` still goes; the exit-0 row says first that the run succeeded.

Bugs fixed: O1. Bugs left: none. Disputed tests: none.

Project rules: i2c.yaml repo.rules.commit (absent, defaults), repo.rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks), with the private words list of the primary checkout.
