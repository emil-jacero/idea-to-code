# Facts behind the versioned setup

Looked up on 2026-12-10, in the checkout at commit `2d11299` (release 0.7.0). `<repo A>` and `<repo B>` stand for two other repos of the owner that are set up: their names are left out.

## 1. A copied file goes stale: a real case

Release 0.7.0 (commit `456779d`) changed the block `operations.apply.guidance` of `examples/openspec-config.yaml`:

- It removed the line that starts `When this guidance is read inside OpenSpec's apply skill`.
- It changed `Apply pushes nothing` to `The build pushes nothing`.

The command `grep -rn "inside OpenSpec's apply skill\|Apply pushes nothing"` on the OpenSpec config of two repos that were set up before that release:

```text
<repo A>/openspec/config.yaml:65:      - "When this guidance is read inside OpenSpec's apply skill, build nothing: load
<repo A>/openspec/config.yaml:68:      - "Commit only on the working branch, never on the default branch. Apply pushes nothing
<repo B>/openspec/config.yaml:177:      - "When this guidance is read inside OpenSpec's apply skill, build nothing: load
<repo B>/openspec/config.yaml:180:      - "Commit only on the working branch, never on the default branch. Apply pushes nothing
```

Both repos hold the old lines. Setup replaces `openspec/config.yaml` only when it is the first config that `openspec init` wrote (`skills/setup/SKILL.md:35`), so a second run of setup does not find them.

## 2. The YAML parser drops comments

The command:

```text
python3 -c "import yaml; print(yaml.safe_dump(yaml.safe_load('# own note\nparts:\n  specs: on   # why\n'), sort_keys=False))"
```

Its output:

```text
parts:
  specs: true
```

Both comments are gone, and `on` became `true`. So a program that writes the file with the parser loses each comment and changes the words `on` and `off`.

`python3 -c "import ruamel.yaml"` fails on this machine: the library that keeps comments is not installed.

## 3. Real files hold comments of their own

`grep -n "#"` on the config files of the same two repos finds nine comment lines. Their words belong to those repos and are not copied here. Where they stand:

| Repo | Lines | Where the comment stands |
|---|---|---|
| A | 1 and 2 | at the top of the file, above the first key |
| A | 19 and 20 | between the block `gates` and the block `rules`, as a note on why the file holds no `commands` block |
| B | 1 and 2 | at the top of the file, above the first key |
| B | 5 | on the line of the key `parts.enhancement_store`, which is off |
| B | 19 and 20 | between the block `gates` and the block `rules`, as a note on why the file holds no `commands` block |

Three kinds: lines at the top of the file, a comment on the line of a key, and a note between two blocks about a block that is absent. Only the second kind stands at a key, and that key goes in the new form.

## 4. The release number is not known when a change is written

`release-please-config.json` holds `"release-type": "simple"` and `"bump-minor-pre-major": true`. Release-please reads the commit types on the default branch and sets the number when the release is cut. It writes the number into `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json`, and into no file of the setup skill.

## 5. What a second run of setup does today

- It skips each step whose result the repo or the machine holds (`skills/setup/SKILL.md:23`).
- In a repo that is set up, it shows the values and asks which choice to change (`skills/setup/SKILL.md:109`, and the scenario "Setup runs a second time" in `openspec/specs/setup-command/spec.md:54`).
- An absent key keeps its default (`openspec/specs/project-config/spec.md:59`), and the check script knows no version key (`skills/setup/check_config.py:50`). So a second run cannot tell a choice that the owner never saw from a choice left at its default.

## 6. What the check script prints on a pass

On exit 0 it prints its reports and its warnings (`skills/setup/check_config.py:558`). The step commands show the lines of the script only when it does not exit 0 (`skills/idea/SKILL.md:29`, `skills/build/SKILL.md:17`, `skills/verify/SKILL.md:17`).
