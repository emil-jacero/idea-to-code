## The path of a workspace

Setup in a workspace writes no file of a repo, and makes the steps below, and none of The steps of [`SKILL.md`](SKILL.md).

1. **Find what the folder holds.** Name each child git repo, with its `i2c.yaml` or with none. When `i2c.yaml` exists, run the check script and, for a file behind the current version, The migration of [`SKILL.md`](SKILL.md), as step 1 of The steps there does. A workspace whose `i2c.yaml` passes the check script at the current version with no `news:` line, and whose `AGENTS.md` holds the section `## Workspace`, is set up: change no file, name the child repos with no `i2c.yaml` in The end of [`SKILL.md`](SKILL.md), and stop there. Done when you can name each child repo and what the folder holds that a repo setup writes.
2. **The conversion.** A folder that holds what setup writes only into a repo (the block `repo`, `openspec/`, the generated skills, the build line or the verify line) is converted before any other write. Run `python3 <folder of the setup skill>/migrate_config.py --root <root of the folder> --kind workspace --dry-run`: the trial run changes no file, and exits 3 when its list is not empty. Show the owner the whole list that it prints, and ask one yes for the whole list, not one yes for each item. Run the program with `--yes` only after that yes. When the program refuses `openspec/` with exit 1, ask the owner whether to keep it with `--keep-openspec` or to stop. On a no, setup does not run the program with `--yes`, changes no file of the folder, and goes to The end of [`SKILL.md`](SKILL.md). Done when the list is removed, or the owner said no.
3. **The questions.** Setup asks four questions in a workspace, one per message, in the form of the `idea-to-code:grilling` skill:
   - `global.plannotator`, the Plannotator switch, with the value of `examples/i2c.yaml` as the recommended option.
   - `global.autonomy`: `step`, `run` or `chief`, with `step` as the recommended option.
   - `workspace.openspec_store`, the id of the OpenSpec store of the workspace. It offers none, which writes no key, and recommends a child folder that is an OpenSpec store when setup finds one.
   - `workspace.tracker`, the repo of the issues of the workspace, as `owner/repo`. It offers none, which writes no key, and recommends the place that the `repo.tracker` of the child repos names when they all name one place, else none.

   A workspace gets no other question and no choice of a repo: no gate, command, rule or place. Done when the four questions have their answers.
4. **The writes.** Setup writes these files in a workspace:
   - `i2c.yaml` with `version`, `global` and `workspace`, as step 6 of The steps of [`SKILL.md`](SKILL.md) writes the file, with `version: 8` as the first line.
   - The two sections of `examples/workspace-guide.md` into `AGENTS.md`, as they stand in the example file. Fill the table of `## Workspace` with one row for each child git repo. A section of the same heading that `AGENTS.md` holds already is the owner's: leave it, and name it in The end of [`SKILL.md`](SKILL.md).
   - The line `@AGENTS.md` into `CLAUDE.md`, and every other line of the file stays.
   - The plugin into `.claude/settings.json`, as step 3 of The steps of [`SKILL.md`](SKILL.md) gives the two keys.

   The answer on the store writes `workspace.openspec_store`. The answer on the tracker writes `workspace.tracker` with `kind: issues` and the answer as its `place`. Setup writes no block `repo`, no `openspec/` folder, no generated skill, no build line and no verify line in a workspace. Run the check script after the write of `i2c.yaml`, as step 6 of The steps of [`SKILL.md`](SKILL.md) says. Done when the check script exits 0 and the four files hold their content.
5. **The end.** Go to The end of [`SKILL.md`](SKILL.md). A rule that must hold in a child repo stands in the skills and in the workspace file: the guide of the workspace is no place for it, because a child repo in `agy` never reads that guide.
