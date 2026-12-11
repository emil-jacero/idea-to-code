# The conversion of the old places

Before `i2c.yaml`, a repo held its rules, its commands and its gate lines in other files. The conversion moves each of these values into `i2c.yaml`, in the words of the project, at its key of the current version, and removes the old lines. Idea and setup load this file when the repo holds an old place. `CONFIG.md` in this folder lists every key of `i2c.yaml`.

## What an old place is

- A rules section of the six, in the repo guide (`AGENTS.md`, else `CLAUDE.md`) or in its rules file: `## Commit rules`, `## Release rules`, `## Pull request rules`, `## Merge rule`, `## Decision records` and `## Written standards`. A heading that differs only in letter case is the section.
- The `Rules file:` line of the repo guide, which names one rules file inside the repo.
- A command line or a gate line, in the `context:` block of `openspec/config.yaml` or in the repo guide. A command line starts with `Checks before a commit:`, `Tests:`, `Test files:`, `Slice check:` or `Test check:`. A gate line is `Plan gate: off.` or `Result gate: off.`, also as a list item.

The `## Text rules` section is no old place: it stays in the repo guide. Every other line of the repo guide and of `openspec/config.yaml` stays too.

## How each old line moves

Move each value word for word, as one YAML string in double quotes. Change no word, also when the value equals the default of a skill. A command line is the one exception: the value of a command line is the command, without its code-span marks and its closing period. ``Tests: `make test`.`` becomes `repo.commands.test: "make test"`.

| Old line | Key in `i2c.yaml` |
|---|---|
| a point of `## Commit rules` | `repo.rules.commit.<label>` |
| a point of `## Release rules` | `repo.rules.release.<label>` |
| a point of `## Pull request rules` | `repo.rules.pull_request.<label>` |
| the text of `## Merge rule` | `repo.rules.merge`, one string |
| a point of `## Decision records` | `repo.rules.decision_records.<label>` |
| a line of `## Written standards` | one item of the list `repo.rules.written_standards`: the path |
| `Checks before a commit:` | `repo.commands.check` |
| `Tests:` | `repo.commands.test` |
| `Test files:` | `repo.commands.test_files`, one item for each pattern |
| `Slice check:` | `repo.commands.slice_check` |
| `Test check:` | `repo.commands.test_check` |
| `Plan gate: off.` | `repo.gates.plan: off` |
| `Result gate: off.` | `repo.gates.result: off` |

- A point is a line or a list item that starts with a label and a colon. `<label>` is the label in snake case, under its section: the `Tests commit:` of `## Commit rules` is the key `tests_commit` of `repo.rules.commit`. `CONFIG.md` lists the key of each label. The value of `Word cap:` becomes a number, and the value of `Types:` becomes a list with one item for each type.
- Each other line of a section with labels is an added rule: it becomes one item of the list `added` of its section, as written.
- A pointer line, ``Read `<path>` before you <task>.``, becomes one item of the list `read` of its section, with `file: "<path>"` and `before: "<task>"`.
- A section of the rules file under any other heading is a section of the project's own. It goes under `repo.rules.own`: the key is its heading in snake case, and the value is the list of its lines, as written.
- A `## Text rules` section in the rules file moves, word for word, into the repo guide. `i2c.yaml` holds no text rules, and the check script refuses `repo.rules.text`.
- A note between `<!--` and `-->` is no rule. It moves nowhere.

## The steps

1. Find each old place. Read `i2c.yaml` when it exists. Done when each item of What an old place is has its answer for each file that it names: present, with its lines, or absent.
2. Compare each value that moves with the key in `i2c.yaml`. When the key stands in both places with two values, put it to the owner as one question in the form of the `idea-to-code:grilling` skill, one key per question. The options: keep the value of `i2c.yaml`, or take the old value. Ask every such question before the first write, and change neither value before the answer. When both values are the same, keep the key as it is. Done when each key that stands in both places with two values has the owner's answer.
3. Write `i2c.yaml` at the root of the repo, with each value that moves. Put `version: 2` as the first line of a file that you create. When a key that the check script requires is missing, write the required switches with their defaults: the values of `examples/i2c.yaml` of the plugin. A gate line that moves sets its key to `off`. Done when `i2c.yaml` holds the key of each old line, with the value that How each old line moves or the owner's answer gives it, each required switch, and `version: 2` as its first line.
4. Remove each old line: each heading of the six with all its lines, the `Rules file:` line, each command line and each gate line. Remove a rules file that is then empty, or that holds only its title, notes and blank lines. When the file that a `Rules file:` line names is not in the repo, remove the line, and name the missing file in the notice. Done when a second look, as in step 1, finds no old place in the repo.
5. Run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. When it does not exit 0, show the messages of the script and stop. Done when the script exits 0.
6. Give the notice. It names each file that changed, also a file that the conversion removed, and says that the conversion made no commit, so that `git diff` shows the whole move. It shows each line of the check script on a key of a part that is off: that value has no effect until the owner turns the part on. When the repo guide held a `Rules file:` line, the notice also says: a project that copies one rules file into several repos converts the file that it copies from too, or its task that copies the file writes the old file back. Done when the notice holds each file that the conversion changed or removed, and each line that the check script printed in step 5.

Make no commit. The owner reads the diff and commits the changed files.
