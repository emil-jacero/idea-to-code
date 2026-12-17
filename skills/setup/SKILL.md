---
name: setup
description: "Set up the current repo for the Idea to Code flow, and write the choices of the project to `i2c.yaml`. Use it in a repo that is not set up, in a repo that a step command stopped in, or to change a choice of a project that is set up."
argument-hint: "[choice]"
---

Set up the current repo for the Idea to Code flow, and write the choices of the project to `i2c.yaml` at the root of the repo. Setup is no step of a run: it creates no run folder and writes no run event.

The input of this command is the text that the owner typed after the command, if any. Claude Code also shows that text on an `ARGUMENTS:` line.

The input may name a choice, such as `plannotator` or `word cap`. Then go to that choice: in a repo that is set up, ask that choice alone; in a repo that is not set up, make steps 1 to 4, and ask that choice first in step 5. With no input, make every step.

The folder of the setup skill is the folder of this file. Four files there hold the detail: `CONFIG.md` lists every key of `i2c.yaml`, its kind of value and the skill that reads it, `CONVERT.md` holds the conversion of the old places, `MIGRATE.md` is the migration guide, and `STRATEGY.md` is the draft of the test strategy document. `migrate_config.py` is the migration program. A file named `examples/...` is in the `examples` folder of the plugin, beside the `skills` folder. The repo guide is `AGENTS.md`, else `CLAUDE.md`.

## The kind of the folder

Name the kind of the folder before any other question and any write. A child repo is an immediate child folder that is a git repo.

- A folder whose `i2c.yaml` holds the block `workspace` is a workspace, with no question, except a git repo with no child git repo.
- A git repo with no child git repo whose `i2c.yaml` holds the block `workspace` gets one question, workspace or repo, before any write. On workspace, setup goes on by The path of a workspace, below.
- A folder that is no git repo and holds child git repos is a workspace after one question that confirms it. On a yes, setup goes on as a workspace, by The path of a workspace, below.
- A git repo with child git repos gets one question, workspace or repo, before any write.
- Any other git repo is a repo, with no question, and goes on by The steps.
- Any other folder stops setup.

When the owner answers repo, and the `i2c.yaml` of the folder is a workspace file, setup converts the folder with `migrate_config.py --kind repo`: the trial run with `--dry-run`, the whole list to the owner, one yes for the whole list, and the run with `--yes` only after that yes. The program removes the two sections of the workspace guide that setup wrote into `AGENTS.md` and `CLAUDE.md`, and keeps a section of the owner's own.

## The steps

1. **Find what the repo holds.** The folder is a repo here. From the root of the repo, look for: the repo guide and `CLAUDE.md`, the `openspec/` folder with `openspec/config.yaml`, the generated skills under `.agents/skills/` (and their links under `.claude/skills/`), `.claude/settings.json`, `openspec/verify.md`, `i2c.yaml`, and each old place, as What an old place is in `CONVERT.md` lists them. Look also for the workspace file: the `i2c.yaml` in the folder above the main checkout, when it holds the block `workspace`. When `i2c.yaml` exists, run the check script: `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. Read the version from its answer. A line that starts with `news:`, or a finding that names `/idea-to-code:setup`, says that a file is from before the version or behind the current version: go to The migration, below, before step 2. A finding that names the update of the plugin says that a file is ahead of the plugin: say so, name the update, and stop. Step 5 asks each other key that the script names. Find the harnesses that the repo is used with: Claude Code, `agy`, or both. When the files do not show it, ask the owner in the form of the `idea-to-code:grilling` skill. Done when you can name each file of this list as present or absent, the version of each `i2c.yaml` that you found, and the harnesses.

   The repo is set up when `i2c.yaml` passes the check script at the current version with no `news:` line, no old place stands in the repo, and step 3 has no missing step. Then go to A repo that is set up, below.

2. **The old places.** When the repo holds an old place, run the conversion first, as `CONVERT.md` says, before any other write of a choice or of step 3. Then show the converted values in one list: each key with its value. The list comes with the notice of step 6 of `CONVERT.md`, every sentence of it, the sentence on a rules file that a project copies included. Ask the owner one question in the form of the `idea-to-code:grilling` skill: keep them all, or go through them one by one. On one by one, step 5 asks each converted value, with that value as the recommended option. Step 5 also asks each choice that holds no value after the conversion. A key that the conversion wrote with its default, and not from an old line, holds no value. Each converted value stays in `i2c.yaml`, a section under `repo.rules.own` included: setup moves no converted value out of `i2c.yaml` and writes it into no other file, also on an answer that leaves the choice to you. Done when the repo holds no old place and, after a conversion, the owner has the list with the notice and has answered the question.

3. **The missing steps.** Run the steps of the setup that are missing, in this order, for each harness that the repo uses. Skip a step whose result the repo or the machine holds already. Three of them change the machine: the install of OpenSpec, the two profile lines and the install of PyYAML. Step 4 says how to run those three.

   - **OpenSpec on the machine.** `openspec --version` gives a 2.x version. When it does not, the line is `npm install -g @fission-ai/openspec`.
   - **The OpenSpec profile.** Before `openspec init` and before `openspec update`, run the two lines that set the custom profile of OpenSpec: `openspec config set profile custom` and the line of the workflows. The default profile writes only six skills, and verify stops without `openspec-verify-change`:

     ```bash
     openspec config set profile custom
     openspec config set workflows '["propose","explore","new","continue","apply","update","verify","archive","sync","ff","bulk-archive","onboard"]'
     ```

   - **The OpenSpec folder.** With no `openspec/` folder, run `openspec init --tools <tools> --scope project --no-animation .`. `<tools>` is `claude` for Claude Code, `antigravity-cli` for `agy`, and `claude,antigravity-cli` for both. When the generated skills miss `openspec-verify-change`, run `openspec update` after the two profile lines.
   - **The unused OpenSpec skills.** After each `openspec init` and each `openspec update`, delete these seven folders from `.agents/skills/` and their links from `.claude/skills/`, in the repo only: `openspec-apply-change`, `openspec-ff-change`, `openspec-onboard`, `openspec-bulk-archive-change`, `openspec-new-change`, `openspec-continue-change` and `openspec-update-change`. Keep `openspec-explore`, `openspec-propose`, `openspec-verify-change`, `openspec-archive-change` and `openspec-sync-specs`, and keep `.agents/skills/.openspec-target`. The flow loads none of the seven, and `openspec update` brings them back. The workflow list and the build line stay as they are.
   - **The OpenSpec config.** When `openspec/config.yaml` is the first config that `openspec init` wrote, replace it with `examples/openspec-config.yaml`. Fill the placeholders of the `context:` block from the repo guide and the README of the repo, and delete the header comment above `schema:`. The blocks marked Optional wait for step 5. A config that a project has changed is no first config: a stale line of it is a question of The migration, below: `MIGRATE.md` names the lines.
   - **The build line.** The repo guide holds this line. With no repo guide, write `AGENTS.md` with this line:

     ```text
     A request in words to build, apply or implement an OpenSpec change, or to work through its tasks, loads `idea-to-code:build` and never `openspec-apply-change`.
     ```

   - **Claude Code.** Claude Code loads `CLAUDE.md` at session start. Where the repo guide is `AGENTS.md`, `CLAUDE.md` holds the line `@AGENTS.md`: add it, and keep every other line of the file. `.claude/settings.json` names the marketplace and the plugin. Add these two keys, and keep every other key of the file:

     ```json
     {
       "extraKnownMarketplaces": {
         "idea-to-code": {
           "source": { "source": "github", "repo": "emil-jacero/idea-to-code", "ref": "stable" }
         }
       },
       "enabledPlugins": {
         "idea-to-code@idea-to-code": true
       }
     }
     ```

   - **`agy`.** `agy` loads `AGENTS.md` at session start, and not `CLAUDE.md`, so the repo guide is `AGENTS.md`. When the guide is `CLAUDE.md`, ask the owner before you move it to `AGENTS.md`. On a no, name in The end that `agy` loads no repo guide in this repo. `agy` has no settings file in the repo.
   - **The YAML parser.** `python3 -c "import yaml"` exits 0. When it does not, the check script cannot run: the line installs PyYAML, by the package manager that the machine uses for `python3`.

   Done when the repo and the machine hold the result of each step of this list, for each harness that the repo uses.

4. **A step that changes the machine.** A step that changes the machine and not only the repo is a global install or a line that changes the global OpenSpec config. Before such a step, show its lines and ask the owner for a yes, in the form of the `idea-to-code:grilling` skill. On a no, name the lines for the owner to run, and stop. Done when each such step that step 3 runs has the owner's yes first.

5. **The choices.** Ask each choice of the list below, one question per message, in the form of the `idea-to-code:grilling` skill. Give the default of the skills as the recommended option: the value of `examples/i2c.yaml` for a key, and the value of `examples/project-rules.md` for a point of `## Text rules`. A command has no default: recommend the command that the repo shows (a task file, a make file, the scripts of a package file), and with none, ask for it in one plain sentence; `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples` are the exception, and a repo that shows no command gets none as the only option for each, with no recommended command. Skip a choice that the owner kept in step 2. A repo whose file the migration brought to the current version keeps its answers: there, ask only the choice that the input names and what `MIGRATE.md` names.

   - The switches `global.plannotator`, `repo.specs` and `repo.side_steps`. Plannotator is the Inbox and the guided review of the owner gates.
   - The four places of the repo, one question each: `repo.glossary`, `repo.adr_folder`, `repo.openspec_store` and `repo.tracker`. Recommend the glossary file and the decision folder that the repo shows. The store asks for its id, and the tracker for the place of its issues. Each place offers none as an answer, and none writes no key. In a repo below a workspace whose file names `workspace.openspec_store`, the question on `repo.openspec_store` recommends that store, the store of the workspace. The answer goes into the repo's own file, so that a lone clone knows its store. In a repo below a workspace whose file names `workspace.tracker`, the question on `repo.tracker` recommends that place, the tracker of the workspace, and the answer goes into the repo's own file as `repo.tracker` with `kind: issues`.
   - `global.autonomy`: `step`, `run` or `chief`, with `step` as the recommended option. `chief` needs Claude Code and Plannotator. Setup asks no model, and writes no `global.models`.
   - `repo.gates.plan` and `repo.gates.result`.
   - `repo.commands.check`, `repo.commands.test` and `repo.commands.test_files`; then `repo.commands.slice_check` and `repo.commands.test_check`, which offer none too; then, after the questions on the other commands, `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`, one question each. Each offers none, which writes no key, and recommends the command that the repo shows in a task file, a make file or a package file (a script `coverage` of the package file for `repo.commands.coverage`); a repo that shows no command gets none as the only option, with no recommended command. Setup installs no tool for any of the three, and asks no question for `repo.verify.full_pass_at`.
   - `repo.rules.merge` and `repo.rules.pull_request.word_cap`.
   - `repo.rules.written_standards`.
   - For each other section of `repo.rules` in `CONFIG.md`: one question, keep its defaults or change a label. On change, ask each label that the owner names. The rule on releases from commit types, `repo.rules.release.releases`, and the decision home, `repo.rules.decision_records.decision_home`, offer none too. When the answer for `repo.rules.release.releases` is none, write no key, because a present key turns the rule on. When the answer for `repo.rules.decision_records.decision_home` is none, write no key, because a present key turns the offer to record a decision on. Keeping the defaults of a section writes neither key.
   - The test strategy document: where `repo.test_strategy` is absent, offer to draft it, as `STRATEGY.md` says; a repo with the key and its file gets no draft.
   - The points `Attribution:` and `Mentions:` of `## Text rules`.
   - The blocks marked Optional in `openspec/config.yaml`: delete each block that the answers leave unused, and ask on the user stories.
   - The verify rules: copy `examples/verify.md` to `openspec/verify.md` and add the verify line to the repo guide, or keep no verify rules of the repo. The verify line:

     ```text
     A verify run on an OpenSpec change also applies `openspec/verify.md`, because the generated verify skill does not name that file.
     ```

   Done when each choice of the list has its answer or is skipped.

6. **The writes.** Write each answer as it comes. Write each key that you asked about, also when the answer equals the default: an answer of 250 on the word cap writes `repo.rules.pull_request.word_cap: 250`. An answer of `GLOSSARY.md` on the glossary writes `repo.glossary: "GLOSSARY.md"`. With no `i2c.yaml`, the first write puts `version: 8` as the first line, then `global.plannotator` and the four switches `repo.specs`, `repo.side_steps`, `repo.gates.plan` and `repo.gates.result` with their defaults from `examples/i2c.yaml`, because the check script needs them, and then the answer. A point of `## Text rules` goes into the `## Text rules` section of the repo guide (`AGENTS.md`, else `CLAUDE.md`), in the form of `examples/project-rules.md`. An answer of no attribution line writes `- Attribution: no attribution line.` there.

   Run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>` after each write of `i2c.yaml`. When it does not exit 0, show the messages of the script, correct the key that the script names, and run it again. A repo file with no `global.autonomy` is well formed: the script exits 0 on it, and setup asks no question for that key. Done when the last run exits 0.

7. **The end.** Go to The end, below. Done when the condition of The end holds.

## The path of a workspace

Setup in a workspace writes no file of a repo, and makes the steps below, and none of The steps above.

1. **Find what the folder holds.** Name each child git repo, with its `i2c.yaml` or with none. When `i2c.yaml` exists, run the check script and, for a file behind the current version, The migration, as step 1 above does. A workspace whose `i2c.yaml` passes the check script at the current version with no `news:` line, and whose `AGENTS.md` holds the section `## Workspace`, is set up: change no file, name the child repos with no `i2c.yaml` in The end, and stop there. Done when you can name each child repo and what the folder holds that a repo setup writes.
2. **The conversion.** A folder that holds what setup writes only into a repo (the block `repo`, `openspec/`, the generated skills, the build line or the verify line) is converted before any other write. Run `python3 <folder of the setup skill>/migrate_config.py --root <root of the folder> --kind workspace --dry-run`: the trial run changes no file, and exits 3 when its list is not empty. Show the owner the whole list that it prints, and ask one yes for the whole list, not one yes for each item. Run the program with `--yes` only after that yes. When the program refuses `openspec/` with exit 1, ask the owner whether to keep it with `--keep-openspec` or to stop. On a no, setup does not run the program with `--yes`, changes no file of the folder, and goes to The end. Done when the list is removed, or the owner said no.
3. **The questions.** Setup asks four questions in a workspace, one per message, in the form of the `idea-to-code:grilling` skill:
   - `global.plannotator`, the Plannotator switch, with the value of `examples/i2c.yaml` as the recommended option.
   - `global.autonomy`: `step`, `run` or `chief`, with `step` as the recommended option.
   - `workspace.openspec_store`, the id of the OpenSpec store of the workspace. It offers none, which writes no key, and recommends a child folder that is an OpenSpec store when setup finds one.
   - `workspace.tracker`, the repo of the issues of the workspace, as `owner/repo`. It offers none, which writes no key, and recommends the place that the `repo.tracker` of the child repos names when they all name one place, else none.

   A workspace gets no other question and no choice of a repo: no gate, command, rule or place. Done when the four questions have their answers.
4. **The writes.** Setup writes these files in a workspace:
   - `i2c.yaml` with `version`, `global` and `workspace`, as step 6 above writes the file, with `version: 8` as the first line.
   - The two sections of `examples/workspace-guide.md` into `AGENTS.md`, as they stand in the example file. Fill the table of `## Workspace` with one row for each child git repo. A section of the same heading that `AGENTS.md` holds already is the owner's: leave it, and name it in The end.
   - The line `@AGENTS.md` into `CLAUDE.md`, and every other line of the file stays.
   - The plugin into `.claude/settings.json`, as step 3 of The steps gives the two keys.

   The answer on the store writes `workspace.openspec_store`. The answer on the tracker writes `workspace.tracker` with `kind: issues` and the answer as its `place`. Setup writes no block `repo`, no `openspec/` folder, no generated skill, no build line and no verify line in a workspace. Run the check script after the write of `i2c.yaml`, as step 6 says. Done when the check script exits 0 and the four files hold their content.
5. **The end.** Go to The end. A rule that must hold in a child repo stands in the skills and in the workspace file: the guide of the workspace is no place for it, because a child repo in `agy` never reads that guide.

## The migration

A program moves each key that is the same in every repo, and `MIGRATE.md` holds what needs a question or a judgement. Run it for a file from before the version or behind the current version, the workspace file included.

1. Run `python3 <folder of the setup skill>/migrate_config.py --root <root of the repo>`. It writes the whole file or nothing. Read its output as `MIGRATE.md` says.
2. Read `MIGRATE.md`: its section for each version above the version of the file, up to the current version. A file of version 1 reads the sections of versions 2, 3, 4, 5, 6, 7 and 8, a file of version 2 reads those of versions 3, 4, 5, 6, 7 and 8, a file of version 3 reads those of versions 4, 5, 6, 7 and 8, a file of version 4 reads those of versions 5, 6, 7 and 8, a file of version 5 reads those of versions 6, 7 and 8, a file of version 6 reads those of versions 7 and 8, and a file of version 7 reads the section of version 8 only. A file with no version starts at version 1.
3. A key that only moves needs no question.
4. When the program exits 3, it has written nothing and names each value that it needs. Ask the owner one question for each value that the program needs, in the form of the `idea-to-code:grilling` skill. Run the program again with `--set <key>=<value>` for each answer. Ask also each question that the sections of the guide name.
5. Put each printed comment back at its new key, as `MIGRATE.md` says. A comment whose key is gone goes to The end.
6. Run the check script as step 6 says. Done when it exits 0 on the file.

The workspace file is the `i2c.yaml` in the folder above the main checkout, when it holds the block `workspace`. Other repos read it. Show the moves that the program would make in the workspace file: run the program with `--dry-run` and `--root` at that folder. Then ask the owner for a yes before the program writes the workspace file. On a no, leave the workspace file as it is, and name it in The end as not migrated.

## A repo that is set up

A repo that is set up is current: its `i2c.yaml` passes the check script at the current version. With no input, show the values that the repo holds: each key of `i2c.yaml`, and the points of `## Text rules`. Say that the repo is current. Name how to change one choice: type the choice after the command, such as `/idea-to-code:setup plannotator`. A current repo gets no question: setup changes no file and changes no key.

With an input that names a choice, ask that choice as step 5 does, and write it as step 6 does. Change no key that the owner did not name. Done when the owner has the values and the line on how to change a choice, or when each choice that the owner named has its answer and its write, and the last run of the check script exits 0. Then go to The end.

## The end

List each file that setup wrote or changed, also a file that the conversion removed. List each OpenSpec skill folder that setup deleted, and each link to it. When setup migrated a file, list each change of the migration: the old key and value, then the new key and value, or the word removed. Name each comment of the old file whose key is gone, with its text. Name a workspace file that the owner left as it is, with no migration. In a workspace, name each child git repo with no `i2c.yaml`, and the command to run there: `/idea-to-code:setup`. When the owner answered no to the list of a conversion, name each item of the list: the items stay in the folder. Setup and each skill that it loads make no commit: the owner reads `git diff` and commits the files. For a lone clone, the commit carries `i2c.yaml`, the repo guide, `CLAUDE.md`, `.claude/settings.json`, `openspec/config.yaml`, `openspec/verify.md` and all of `.agents/skills/` (with the links under `.claude/skills/`), where the repo holds them. The last line of your answer names the next step: `/idea-to-code:idea`. Done when your answer lists each file that setup wrote, changed or removed, holds the sentence on `agy` when step 3 asks for one, and ends on the line of the next step, and the repo holds no commit that setup made.
