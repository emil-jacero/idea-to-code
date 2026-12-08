---
name: setup
description: "Set up the current repo for the Idea to Code flow, and write the choices of the project to `i2c.yaml`. Use it in a repo that is not set up, in a repo that a step command stopped in, or to change a choice of a project that is set up."
argument-hint: "[choice]"
---

Set up the current repo for the Idea to Code flow, and write the choices of the project to `i2c.yaml` at the root of the repo. Setup is no step of a run: it creates no run folder and writes no run event.

The input of this command is the text that the owner typed after the command, if any. Claude Code also shows that text on an `ARGUMENTS:` line.

The input may name a choice, such as `plannotator` or `word cap`. Then go to that choice: in a repo that is set up, ask that choice alone; in a repo that is not set up, make steps 1 to 4, and ask that choice first in step 5. With no input, make every step.

The folder of the setup skill is the folder of this file. Two files there hold the detail: `CONFIG.md` lists every key of `i2c.yaml`, its kind of value and the skill that reads it, and `CONVERT.md` holds the conversion of the old places. A file named `examples/...` is in the `examples` folder of the plugin, beside the `skills` folder. The repo guide is `AGENTS.md`, else `CLAUDE.md`.

## The steps

1. **Find what the repo holds.** When the folder is not a git repo, say so and stop. From the root of the repo, look for: the repo guide and `CLAUDE.md`, the `openspec/` folder with `openspec/config.yaml`, the generated skills under `.agents/skills/` (and their links under `.claude/skills/`), `.claude/settings.json`, `openspec/verify.md`, `i2c.yaml`, and each old place, as What an old place is in `CONVERT.md` lists them. When `i2c.yaml` exists, run the check script: `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. When it exits 1, mend each old key that it names as Mend the old keys, below says, and step 5 asks each other key that it names. Find the harnesses that the repo is used with: Claude Code, `agy`, or both. When the files do not show it, ask the owner in the form of the `idea-to-code:grilling` skill. Done when you can name each file of this list as present or absent, and the harnesses.

   The repo is set up when `i2c.yaml` passes the check script, no old place stands in the repo, and step 3 has no missing step. Then go to A repo that is set up, below.

2. **The old places.** When the repo holds an old place, run the conversion first, as `CONVERT.md` says, before any other write. Then show the converted values in one list: each key with its value. The list comes with the notice of step 6 of `CONVERT.md`, every sentence of it, the sentence on a rules file that a project copies included. Ask the owner one question in the form of the `idea-to-code:grilling` skill: keep them all, or go through them one by one. On one by one, step 5 asks each converted value, with that value as the recommended option. Step 5 also asks each choice that holds no value after the conversion. A key that the conversion wrote with its default, and not from an old line, holds no value. Each converted value stays in `i2c.yaml`, a section under `rules.own` included: setup moves no converted value out of `i2c.yaml` and writes it into no other file, also on an answer that leaves the choice to you. Done when the repo holds no old place and, after a conversion, the owner has the list with the notice and has answered the question.

3. **The missing steps.** Run the steps of the setup that are missing, in this order, for each harness that the repo uses. Skip a step whose result the repo or the machine holds already. Three of them change the machine: the install of OpenSpec, the two profile lines and the install of PyYAML. Step 4 says how to run those three.

   - **OpenSpec on the machine.** `openspec --version` gives a 2.x version. When it does not, the line is `npm install -g @fission-ai/openspec`.
   - **The OpenSpec profile.** Before `openspec init` and before `openspec update`, run the two lines that set the custom profile of OpenSpec: `openspec config set profile custom` and the line of the workflows. The default profile writes only six skills, and verify stops without `openspec-verify-change`:

     ```bash
     openspec config set profile custom
     openspec config set workflows '["propose","explore","new","continue","apply","update","verify","archive","sync","ff","bulk-archive","onboard"]'
     ```

   - **The OpenSpec folder.** With no `openspec/` folder, run `openspec init --tools <tools> --scope project --no-animation .`. `<tools>` is `claude` for Claude Code, `antigravity-cli` for `agy`, and `claude,antigravity-cli` for both. When the generated skills miss `openspec-verify-change`, run `openspec update` after the two profile lines.
   - **The unused OpenSpec skills.** After each `openspec init` and each `openspec update`, delete these seven folders from `.agents/skills/` and their links from `.claude/skills/`, in the repo only: `openspec-apply-change`, `openspec-ff-change`, `openspec-onboard`, `openspec-bulk-archive-change`, `openspec-new-change`, `openspec-continue-change` and `openspec-update-change`. Keep `openspec-explore`, `openspec-propose`, `openspec-verify-change`, `openspec-archive-change` and `openspec-sync-specs`, and keep `.agents/skills/.openspec-target`. The flow loads none of the seven, and `openspec update` brings them back. The workflow list and the build line stay as they are.
   - **The OpenSpec config.** When `openspec/config.yaml` is the first config that `openspec init` wrote, replace it with `examples/openspec-config.yaml`. Fill the placeholders of the `context:` block from the repo guide and the README of the repo, and delete the header comment above `schema:`. The blocks marked Optional wait for step 5.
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

5. **The choices.** Ask each choice of the list below, one question per message, in the form of the `idea-to-code:grilling` skill. Give the default of the skills as the recommended option: the value of `examples/i2c.yaml` for a key, and the value of `examples/project-rules.md` for a point of `## Text rules`. A command has no default: recommend the command that the repo shows (a task file, a make file, the scripts of a package file), and with none, ask for it in one plain sentence. Skip a choice whose part is off, and a key that the conversion moved and the owner kept.

   - Each switch of `parts`, then `parts.plannotator`: Plannotator is the Inbox and the guided review of the owner gates.
   - `agents.autonomy`: `step`, `run` or `chief`. Recommend `step`. `chief` needs Claude Code and Plannotator. Setup does not ask for a model: it asks no model, and writes no `agents.models`.
   - `gates.plan` and `gates.result`.
   - `commands.check`, `commands.test` and `commands.test_files`; with `parts.check_scripts` on, also `commands.slice_check` and `commands.test_check`.
   - With `parts.enhancement_store` or `parts.tracker_issues` on, `rules.tracking`.
   - With `parts.glossary_and_decision_records` on, `rules.decision_records.adr_folder`.
   - `rules.merge` and `rules.pull_request.word_cap`.
   - `rules.written_standards`.
   - For each other section of `rules` in `CONFIG.md`: one question, keep its defaults or change a label. On change, ask each label that the owner names.
   - The points `Attribution:` and `Mentions:` of `## Text rules`.
   - The blocks marked Optional in `openspec/config.yaml`: delete each block whose part is off, and ask on the user stories.
   - The verify rules: copy `examples/verify.md` to `openspec/verify.md` and add the verify line to the repo guide, or keep no verify rules of the repo. The verify line:

     ```text
     A verify run on an OpenSpec change also applies `openspec/verify.md`, because the generated verify skill does not name that file.
     ```

   Done when each choice of the list has its answer or is skipped by its part.

6. **The writes.** Write each answer as it comes. Write each key that you asked about, also when the answer equals the default: an answer of 250 on the word cap writes `rules.pull_request.word_cap: 250`. With no `i2c.yaml`, the first write puts the `parts` block and the `gates` block with their defaults from `examples/i2c.yaml`, because the check script needs them, and then the answer. A point of `## Text rules` goes into the `## Text rules` section of the repo guide (`AGENTS.md`, else `CLAUDE.md`), in the form of `examples/project-rules.md`. An answer of no attribution line writes `- Attribution: no attribution line.` there.

   Run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>` after each write of `i2c.yaml`. When it does not exit 0, show the messages of the script, mend the key that the script names, and run it again. Done when the last run exits 0.

7. **The end.** Go to The end, below. Done when the condition of The end holds.

## Mend the old keys

An `i2c.yaml` from before the change holds old keys, and the check script refuses them. Mend each one by this map, one line each:

- `parts.review_tool: plannotator` becomes `parts.plannotator: on`.
- `parts.review_tool: none` becomes `parts.plannotator: off`.
- `parts.chief_of_staff: on` becomes `agents.autonomy: chief`.
- `parts.chief_of_staff: off` is removed, and `agents.autonomy` keeps its default.
- `workspace.review_tool` becomes `workspace.plannotator` in the same way.

Ask no question for a mapped key such as `parts.review_tool`: write the new key (`parts.plannotator`), remove the old key, and run the check script after the write (`python3 <folder of the setup skill>/check_config.py --root <root of the repo>`). A file that holds none of the old keys keeps every key as it is.

The workspace file is the `i2c.yaml` that sits outside the repo, in the folder that holds the checkouts. When it holds `workspace.review_tool`, show the owner the line `workspace.plannotator` that replaces it, and ask for a yes before the write: other repos read that file. On a no, leave the workspace file as it is, and name the old key in The end.

A repo from before the block has no `agents` block: its file is well formed, and the check script exits 0 on it. Add `agents.autonomy` only on the answer of step 5 or by the map.

## A repo that is set up

Show the values that the repo holds: each key of `i2c.yaml`, and the points of `## Text rules`. With no input, ask which choice to change, in the form of the `idea-to-code:grilling` skill. Ask the choice that the owner names as step 5 does, and write it as step 6 does. Change no key that the owner did not name. Done when each choice that the owner named has its answer and its write, and the last run of the check script exits 0. Then go to The end.

## The end

List each file that setup wrote or changed, also a file that the conversion removed. List each OpenSpec skill folder that setup deleted, and each link to it. When setup mended old keys, list each change of the mend: the old key and value, then the new key and value, or the word removed. Setup and each skill that it loads make no commit: the owner reads `git diff` and commits the files. For a lone clone, the commit carries `i2c.yaml`, the repo guide, `CLAUDE.md`, `.claude/settings.json`, `openspec/config.yaml`, `openspec/verify.md` and all of `.agents/skills/` (with the links under `.claude/skills/`), where the repo holds them. The last line of your answer names the next step: `/idea-to-code:idea`. Done when your answer lists each file that setup wrote, changed or removed, holds the sentence on `agy` when step 3 asks for one, and ends on the line of the next step, and the repo holds no commit that setup made.
