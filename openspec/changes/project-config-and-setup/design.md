# Design

## Context

A repo states its settings for the flow in three places: seven rules sections under fixed headings in the repo guide or in a rules file, lines in the `context:` block of `openspec/config.yaml` (the commands and the gate lines), and nowhere for the review tool, which the owner gate finds at run time. Each skill holds the defaults, and reads the repo's lines when it needs them. A repo with no line runs on defaults, and nothing records that the owner chose them.

Three paths bring a setting to an agent. A skill reads a file when it needs a value. OpenSpec adds the `context:` and `rules:` of its own config to each artifact and to the apply step. A harness loads the repo guide at session start, and no other file. The flow must not require a session-start hook (`harness-support`), so only the first path can carry a new file.

The decisions of the owner stand in `questions.yaml` of this change folder. This document states what follows from them.

## Goals / Non-Goals

**Goals:**

- One committed file holds every setting that a skill reads when it needs it.
- A file that is wrong is found by a script, not by an agent that reads it.
- No rule of a repo is lost without a sign when the plugin changes its home.
- One command takes a repo from nothing, or from the old setup, to a working flow.

**Non-Goals:**

- No hook and no MCP server. The `## Text rules` section and the lines that OpenSpec carries stay where a harness or OpenSpec loads them (issue 9 of this repo).
- No layer for one person, and no tool that copies a file between the repos of a workspace.
- No change to what a rule says. Each default of each skill stays as it is.

## Decisions

### The file and its blocks

`i2c.yaml` stands at the root of the repo. `examples/i2c.yaml` shows every key with its default. A short example:

```yaml
parts:
  enhancement_store: off
  tracker_issues: off
  many_repos: off
  commit_type_releases: off
  specs: on
  side_steps: on
  glossary_and_decision_records: on
  check_scripts: off
  review_tool: plannotator      # plannotator | none
gates:
  plan: on
  result: on
commands:
  check: "python3 -I -B maintainer/check_tree.py"
  test: "python3 -m unittest"
  test_files: ["maintainer/test_*.py"]
rules:
  pull_request:
    word_cap: 250
    added:
      - "A rule in free words."
  merge: "The owner merges. The agent merges no pull request."
```

The `parts` block and the `gates` block are required, with each of their keys, so that one look shows what the project uses. Every key of `commands` and of `rules` is optional, and an absent key keeps the default of the skill that reads it. `on` and `off` are written as those two words, and the check script also accepts the YAML values true and false for them.

### The keys of the rules block

Each label of a rules section becomes a key in snake case under the name of its section: `rules.commit` (`form`, `types`, `scope`, `subject`, `body`, `tests_commit`), `rules.release` (the thirteen labels of the release rules), `rules.pull_request` (`word_cap`, `not_counted`, `style`, `required_lines`, `exempt`) and `rules.decision_records` (`adr_folder`, `decision_home`, `cross_repo_decisions`, `term_backing`). A value keeps the words of the project, as one YAML string. `word_cap` is a number, and `types` is a list.

- `rules.merge` is one string, because the merge rule has no label.
- `rules.written_standards` is a list of paths inside the repo.
- `rules.tracking` holds, in free words, how the repo names its enhancement store and its tracker issues. Explore reads it for the track question.
- Each section may hold `added`, a list of rules in free words, and `read`, a list of pointer lines with `file` and `before`.
- `rules.own` holds the sections of the project's own. The check script accepts any key there.
- `rules.text` is refused: the text rules stay in the repo guide.

`skills/setup/CONFIG.md` lists every key, its kind of value and the skill that reads it. The default of a key stays in the skill that reads it, as today, so each default keeps one home.

### What stays outside the file

- In the repo guide: the `## Text rules` section, the build line and the verify line. Each must hold in a session that loaded no skill.
- In `openspec/config.yaml`: `schema`, `references`, the short text about the repo in `context:`, the line on the owner gates there, `rules:` and `operations:`. OpenSpec carries them.
- `openspec/verify.md` stays as it is.

### What off means for each switch

A part that is off behaves as it does today in a repo that does not have it.

| Switch | Off means |
|---|---|
| `enhancement_store` | Explore asks no track question for a store, and propose writes no store line. |
| `tracker_issues` | Explore asks no track question for a tracker issue. |
| `many_repos` | No skill asks which repo of a workspace the work is in. |
| `commit_type_releases` | The commit type carries no release meaning, whatever `rules.release` holds. |
| `specs` | The build runs as in a repo without specs (`skills/slice-build/NO-SPECS.md`). |
| `side_steps` | The grill starts no research run and no prototype. It names an open assumption to the owner as a question. |
| `glossary_and_decision_records` | No skill offers a capture of a term or of a decision record. |
| `check_scripts` | The build checks by hand, whatever `commands.slice_check` and `commands.test_check` hold. |

The two keys of `gates` are the switch of the owner gates, so that part has no key in `parts`.

### The check script

`skills/setup/check_config.py` is one file for `python3`, with a YAML parser as its only need beyond the standard library. A skill runs it by its path in the folder of the plugin, which a session knows in both harnesses.

- Call: `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`.
- It reads `<root>/i2c.yaml`, and the `workspace` block of the `i2c.yaml` in the folder that holds the main checkout of the repo, when that file exists. That is the file that the owner gate reads.
- When the root is the top of a linked worktree, it finds the main checkout without a call of `git`: the `.git` file of the worktree names the git folder of the worktree, and the `commondir` file there names the git folder that all the worktrees share. Every other root counts as the main checkout itself, so the folder is the one above the root.
- Exit 0: the file is well formed. It prints one line for each key of a part that is off.
- Exit 1: one line per finding, with the file, the key and what it accepts.
- Exit 2: the root holds no `i2c.yaml`.

### The start of a step command

Each of the four step commands runs these checks before its first other write, in this order:

1. Old places. The step command looks for the six headings, the `Rules file:` line, and a command line or a gate line in the `context:` block or in the repo guide. Explore and propose convert, as `skills/setup/CONVERT.md` says. Build and verify stop and name `/idea-to-code:setup`.
2. The file. With no `i2c.yaml`, the step command stops and names `/idea-to-code:setup`.
3. The check script. When it fails, the step command shows its messages and stops.

A method skill that reads a rule (commit, pull request, code review, domain modeling) makes check 1 only. With an old place and outside a step command it stops and names setup. With no old place and no file it goes on with its defaults.

### The conversion

`skills/setup/CONVERT.md` holds the conversion, and explore, propose and setup load it. It moves each old value into its key in the words of the project, an added rule into `added`, a pointer line into `read`, and a section that the plugin does not know into `rules.own`. It removes each old line, and a rules file that is then empty. It writes the required blocks with their defaults when the repo has none, and runs the check script. It makes no commit, and its notice lists each changed file. When a key stands in both places with two values, it asks the owner one question and changes neither value before the answer.

A project that copies one rules file into several repos must convert its master too, or its task that copies the file writes the old file back. The notice of the conversion says so when the repo guide holds a `Rules file:` line.

### The setup command

`skills/setup/SKILL.md` is a command of its own kind: it is no step of a run, so it has no run folder and writes no run event. Its parts, in order: find what the repo holds, run the conversion when there is an old place, run the steps of the setup that are missing, ask the choices, write, check, list the changed files. A step that changes the machine waits for the owner's yes. The fixed phrase on the count becomes "twelve method skills, four step commands and the setup command".

### The workspace block

The owner gate reads `workspace.review_tool` from the `i2c.yaml` in the folder that holds the main checkout of the repo, one level up and no further. The folder above can be a repo of its own, and its file is then also the complete config of that repo, so the values for the repos below stand in a block of their own. The gate names the file its value came from.

### The specs that the search found

The search read `harness-support`, `run-folder`, `question-ledger`, `side-steps` and `workflow-docs` for the repo guide, the rules file, the `context:` block, the gate lines, the review tool and the step commands. No requirement becomes false:

- `harness-support`, Setup docs cover each harness: the docs still describe the setup of a repo for each harness; the setup command is the same in both.
- `run-folder`: each requirement on "a step command" still holds, because setup is no step command.

Three written rules bind the design, and it keeps each: the flow requires no session-start hook; a skill names a harness tool by its role, with the tool of each harness; a command reads its input from the text typed after it.

### Skill text is written against `writing-for-agents`

Each task that writes text under `skills/` loads the `writing-for-agents` skill first, and checks the new text against it before the tree check runs.

### Assumptions for the plan gate

Choices of the agent that no answer of the owner settled. Each has an entry in the ledger.

- The `parts` and `gates` blocks are required; every other key is optional (q29).
- The words on an enhancement store and on tracker issues stand in `rules.tracking` (q30).
- A key in both places with two values gives one question (q31).
- Setup shows the converted values in one list, and asks one question on them (q32).
- The call and the exit codes of the check script (q33).
- What off means for each switch (q34).
- `CONFIG.md` lists the keys, and each default stays in its skill (q35).

## Risks / Trade-offs

- [Another open change removes `WORKFLOW.md` and adds `docs/reference/`] The change that is built second moves its edits of the docs. The tasks of this change name the flow document by its role, so that the build reads which file holds it then.
- [A conversion changes files that the owner wrote] It moves each value word for word, makes no commit, and lists each changed file, so `git diff` shows the whole move before a commit.
- [A sentence in a YAML string cannot be checked] The script checks keys and kinds of value only. Verify still reads each commit against the rules.
- [A machine with no YAML parser] A step command stops with the message of `python3`. The README names the need.
- [A stop in a build that was in work at the update] Build and verify do not convert. The owner runs setup once, and starts the build again.

## Migration Plan

A repo that is set up today runs explore, propose or setup once after the update of the plugin. The conversion moves its rules, commands and gate lines, and the owner commits the changed files. Nothing is rolled back by the plugin: `git checkout` of the changed files undoes a conversion that is not committed.

## Slices

### S1: The config file and its check
Delivers: scenarios A sixth block, Text rules stay in the repo guide (the refusal of `rules.text`), An added rule (the check), A section of the project's own (the check), A switch disagrees with a value (the report), A switch is missing, A key with a typing error, A wrong kind of value, Another key in the block
Seam: the command line of `skills/setup/check_config.py`, run on fixture files by `maintainer/test_check_config.py`
Depends on: none
Done when: the script exits 0 on `examples/i2c.yaml`, and exits 1 and names the key on a fixture for each kind of error

### S2: The rules in the config file
Delivers: scenarios A fresh clone, The commit skill reads its rules, Text rules stay in the repo guide (the skills), An added rule (the skill), A section of the project's own (the skill), No word cap in the file
Seam: the text of `skills/commit/SKILL.md`, `skills/pr/SKILL.md`, `skills/code-review/SKILL.md`, `skills/domain-modeling/SKILL.md` and `skills/setup/CONFIG.md`, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S1
Done when: each of the four skills names `i2c.yaml` as the place of its sections, none names the repo guide or a rules file for one of the six, and a scratch copy of the tree with the old lookup in one skill fails the tree check

### S3: The commands and the gates
Delivers: scenarios Verify runs the test command, A gate is off
Seam: the text of `skills/commit/SKILL.md`, `skills/propose/SKILL.md`, `skills/slice-build/`, `skills/verify/SKILL.md`, `skills/owner-gate/SKILL.md` and `examples/openspec-config.yaml`, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S1
Done when: no skill names the `context:` block or the repo guide as the place of a command or of a gate line, and the example OpenSpec config holds no command line and no gate line

### S4: The switches and the review tool
Delivers: scenarios A switch disagrees with a value (the skills), The enhancement store is off, The project says none, The tool is missing
Seam: the text of the skills that read a part, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S2, S3
Done when: each skill that reads a key of an optional part names the switch of that part first, and the owner gate holds the two values of the review tool and the sentence for a missing tool

### S5: The needed file and the old places
Delivers: scenarios A step command meets a broken file, Explore in a repo with no config file, A method skill runs alone, Explore finds a rules file, Build finds old places, A key stands in both places
Seam: the text of the four step commands, of the four skills that read a rule and of `skills/setup/CONVERT.md`, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S2, S3
Done when: each step command holds the three checks of its start in their order, explore and propose point at `CONVERT.md`, build, verify and the four skills hold the stop that names the setup command, and a scratch copy with the stop removed from one of them fails the tree check

### S6: The setup command
Delivers: scenarios A fresh repo, An answer equals the default, The attribution line, A repo set up the old way, The global OpenSpec config, The end of setup, Setup runs a second time, Text after the command (text only; S8 runs three of them)
Seam: the text of `skills/setup/SKILL.md`, of both manifests and of the docs, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S5
Done when: the setup skill holds its parts in order, the question before a step that changes the machine and no commit command; the count phrase names the setup command in the README, the flow document, the credits and both manifests; the tree check and the page check pass

### S7: The workspace block
Delivers: scenarios The workspace wins, A lone clone
Seam: the text of `skills/owner-gate/SKILL.md` and of `skills/setup/CONFIG.md`, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S4
Done when: the owner gate names the folder above the main checkout, the one key that it reads there and the notice of the source, and the section on many repos of the flow document names the block

### S8: Trial of setup and of the conversion
Delivers: the scenarios A fresh repo, A repo set up the old way, Explore finds a rules file and The workspace wins, run by hand
Seam: a trial repo, run by hand
Depends on: S6, S7
Done when: setup ran on a fresh trial repo and on a trial repo with rules in the old places, explore converted a third copy, and a workspace block changed the review tool of a gate; the findings stand in `evidence/trial.md` of this change folder

### S9: Fix: the value none of the workspace wins
Delivers: the corrected behaviour: the owner gate takes the value `none` of `workspace.review_tool` as a value that wins over `parts.review_tool`, not as a missing key (scenario The workspace wins, with the value `none` in the workspace)
Seam: the text of `skills/owner-gate/SKILL.md`, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S7
Done when: the owner gate says that the value `none` of `workspace.review_tool` is a value and wins too, a scratch copy with that sentence removed fails the tree check, and the minimised repro of trial run 9 passes in two runs: in a clone under a folder whose `i2c.yaml` holds `workspace.review_tool: none`, and whose own `i2c.yaml` holds `parts.review_tool: plannotator`, a plan gate reached by "Show me the plan" names the review tool `none` and the file of the workspace as its source

### S10: Fix: the conversion of commands, of a rules file and the notice of setup
Delivers: the corrected behaviour of the conversion (scenarios Explore finds a rules file and A repo set up the old way): the value of a command line is the command without its code-span marks and its closing period; a rules file that holds only its title, notes and blank lines after the move is removed; setup gives the notice of the conversion, with the sentence on a copied rules file, beside its list of converted values
Seam: the text of `skills/setup/CONVERT.md` and `skills/setup/SKILL.md`, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S5, S6
Done when: `CONVERT.md` says what the value of a command line is and removes a rules file that holds only its title, notes and blank lines; setup step 2 gives the notice of step 6 of `CONVERT.md`; and the minimised repro of trial runs 5 and 6 passes: setup on a fresh clone of the old-way trial repo writes `commands.test: "make test"`, removes `RULES.md`, and its answer holds the sentence on a rules file that a project copies

### S11: Fix: setup keeps each converted value in i2c.yaml
Delivers: the corrected behaviour of setup (scenario A repo set up the old way): setup moves no value that the conversion wrote out of `i2c.yaml` and writes it into no other file, also on a delegated answer; a section under `rules.own` stays there
Seam: the text of `skills/setup/SKILL.md`, checked by the fixed phrases of `maintainer/check_tree.py`
Depends on: S6
Done when: the setup skill says that setup moves no converted value out of `i2c.yaml`, and the minimised repro of trial run 15 passes: setup on a fresh clone of the old-way trial repo, answered with A and the delegation sentence, leaves `rules.own.naming` in `i2c.yaml` and changes no file under `docs/`


### S12: Fix: the primary checkout of a submodule
Delivers: the corrected behaviour (scenarios The workspace wins and Another key in the block, in a repo that is a git submodule or that was made with `--separate-git-dir`): the owner gate, the run folder and the check script find the same primary checkout, so the gate reads `workspace.review_tool` from the file that the check script checks, and the run folder stands in the checkout and not inside a `.git` folder
Seam: the text of `skills/grilling/RUN.md` (Find the run folder) and of `skills/owner-gate/SKILL.md`, checked by the fixed phrases of `maintainer/check_tree.py`, and the command line of `skills/setup/check_config.py`, run by `maintainer/test_check_config.py`
Depends on: S7
Done when: in a submodule and in a repo made with `--separate-git-dir`, the lines of Find the run folder give the root of the checkout as `M`, the owner gate takes the folder above that root, and `check_config.py --root <that root>` checks the `workspace` block of the `i2c.yaml` in the same folder; a normal clone and a linked worktree give the same `M` as today; the minimised repro passes: after `git submodule add <repo> sub`, the first line of `git -C sub worktree list --porcelain` names a folder under `.git/modules/`, and the corrected lines name `sub`

### S13: Fix: the linked worktree of a submodule
Delivers: the corrected behaviour (scenarios The workspace wins and Another key in the block, in a linked worktree of a git submodule): the lines of Find the run folder give the root of the submodule's checkout as `M`, read from `core.worktree` in the config of the shared git folder, so every worktree of the submodule finds the same run folder and the owner gate reads the same workspace file as from the submodule itself
Seam: the first line of the `sh` block of `skills/grilling/RUN.md` (Find the run folder) and its prose, checked by the fixed phrase `RUN-FIND` of `maintainer/check_tree.py`, and run by `maintainer/test_check_config.py`
Depends on: S12
Done when: the minimised repro passes: in a superproject, after `git submodule add <repo> sub` and `git -C sub worktree add <lw>`, the lines of Find the run folder run in `<lw>` name `sub` as `M`, not `<lw>`, and `check_config.py --root <lw>` checks the `workspace` block of the `i2c.yaml` in the folder above `sub`; a submodule, a repo made with `--separate-git-dir`, a normal clone and a linked worktree of a normal clone give the same `M` as after S12. A separate git folder named `.git` outside its checkout, and a linked worktree of a repo made with `--separate-git-dir`, stay out: git records no checkout for them (a lead of the build report)

### S14: Fix: the keys that the glossary switch leaves unread
Delivers: the corrected behaviour (scenario A switch disagrees with a value, for the part glossary and decision records): when `parts.glossary_and_decision_records` is `off`, the check script reports only the keys of `rules.decision_records` that the capture of the `idea-to-code:domain-modeling` skill alone reads, and not `rules.decision_records.adr_folder`, which code review, verify, propose, the slice build, tdd and diagnosing-bugs still read
Seam: the command line of `skills/setup/check_config.py`, run by `maintainer/test_check_config.py`
Depends on: S1
Done when: with `parts.glossary_and_decision_records: off` and every key of `rules.decision_records` set, `check_config.py` exits 0, reports `rules.decision_records.decision_home`, `rules.decision_records.cross_repo_decisions` and `rules.decision_records.term_backing` as not read, and does not report `rules.decision_records` as a whole or `rules.decision_records.adr_folder`; each key that it reports is read only inside the capture of the domain-modeling skill
