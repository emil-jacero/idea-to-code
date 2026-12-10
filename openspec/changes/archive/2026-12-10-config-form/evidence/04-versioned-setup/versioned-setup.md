# Setup that can run again

A proposal for the first change, `config-form`. It answers your note of 2026-12-10. The three cards in the thread ask what is open.

**Names:** the names of the owner's other projects are replaced in this copy: `repo-a`, `repo-b`, `folder-c`, `folder-d` and `example-platform` stand for them.

## How I read you

1. A person can run setup again at any time, for example after a plugin update.
2. A second run brings the repo to what the installed plugin expects. When the repo is there already, it changes nothing. This is what "idempotent" means here.
3. The config says which version it has, so setup knows what is left to do.
4. The plugin keeps a migration guide. The session that runs setup reads it to learn what to change, what to ask and how to migrate.

## What a second run does today

Works today:

- **The steps on the machine and the repo.** Setup skips each step whose result is there.
- **The three old keys.** The check script names them, and setup rewrites them by a list in its text.
- **A change of one choice.** Setup shows the values and asks which choice to change.

Missing today:

1. **A new choice is not seen.** An absent key keeps its default, and the file holds no version. So setup cannot tell a choice that you never saw from one that you left at its default. In the full layout that you chose, an absent key also means "this part is off". So the gap grows with this change.
2. **A copied file goes stale.** Setup copies the example OpenSpec config into a repo once. Release 0.7.0 removed one guidance line from that example and changed another. Two repos that were set up before that release both still hold the two old lines, and a second run of setup does not find them.
3. **The rewrite is by hand.** The session edits the file line by line. You settled this one: a program does it.

## The proposal: four parts

| Part | What it is | Where |
|---|---|---|
| The version number | A whole number on the first line of `i2c.yaml`: `version: 2`. A file with no number has version 1, the form of today | each `i2c.yaml` |
| The migration program | A script that takes a file from its version to the current one, one step per version | `skills/setup/migrate_config.py` |
| The migration guide | One section per version: what changed, what the program does, what the session asks | `skills/setup/MIGRATE.md` |
| The check script | It reads the number, and says when a file is behind or ahead | `skills/setup/check_config.py` |

The program holds what is the same in every repo: the moves, the renames and the removals. Tests prove them. The guide holds what needs a question or a judgement. So the guide stays short, and the session reads only the sections between the version of the file and the current one.

## A second run of setup, step by step

1. Setup looks at the machine and the repo, as today, and repairs what is missing.
2. Setup runs the migration program on `i2c.yaml`. On a current file the program prints "current" and writes nothing.
3. On a file that is behind, the program prints each move that it will make, and each value that it needs and cannot know. Setup reads the guide sections for the versions in between, and asks you those values.
4. Setup runs the program again with your answers. The program writes the whole file once, with the new number.
5. The check script passes, and setup lists each change. A run right after it changes nothing and asks nothing.

## What the program prints

An example. The build fixes the exact words.

```text
$ python3 migrate_config.py --root .
i2c.yaml: version 1, current is 2

moves:
  parts.plannotator: on           ->  global.plannotator: on
  agents.autonomy: run            ->  global.autonomy: run
  commands.check: "make check"    ->  repo.commands.check: "make check"
  parts.many_repos: off           ->  removed
  ...                                 (each key of the file)

needs:
  repo.openspec_store    the id of the OpenSpec store of this repo
                         (guide: version 2, question 1)

comments:
  line 19  "# No commands block: the owner named no check ..."
           stood above the block `rules`

nothing written: 1 value is needed.
Run again with: --set repo.openspec_store=<id>
```

## A section of the guide

An example of the form, for the version that this change makes.

```markdown
## Version 2: the blocks `global` and `repo`

**Why:** a file says by its block that its folder is a repo or a workspace.
**Old files still work:** no. Each step command stops on a file of version 1.

### What the program does
The table of the moves: each old key, then its new key or the word removed.

### What you ask
1. `repo.openspec_store`, when `parts.enhancement_store` was `on`: the id of the store.
2. `repo.tracker.place`, when `parts.tracker_issues` was `on`: where the issues live.
3. `repo.glossary`, when its switch was `on` and the repo holds no `GLOSSARY.md`: the path.

### What you change in other files
(Only when the number covers these files: the first card.)
- `openspec/config.yaml`, block `operations.apply.guidance`: remove the line that starts
  "When this guidance is read inside OpenSpec's apply skill". In the line after it,
  "Apply pushes nothing" becomes "The build pushes nothing". Show both lines first.

### Done when
The check script exits 0, and a second run of the program prints "current".
```

## What the check script says

| The file | The check script | A step command |
|---|---|---|
| Current | exit 0 | goes on |
| Behind, and the old form no longer works | exit 1, names setup | stops |
| Behind, and the old form still works | the second card | the second card |
| Ahead of the installed plugin | exit 1, names the plugin update | stops |

## How the guide stays true

A guide that nothing checks goes stale. Three checks of the kit hold it:

1. **One number in four places.** The tree check of the kit fails when these differ: the number of the check script, the last step of the program, the last section of the guide, and the `version` of the example file.
2. **A stored list of the keys.** A test compares the keys that the check script accepts with a stored list for the current version. A change that adds, moves or removes a key and keeps the number fails that test. Its message says: raise the number, add a step, add a section.
3. **A test per step.** Each step has an old example file. The test runs the program on it, wants a pass from the check script, and wants a second run to change nothing.

## What I chose myself

Tell me when one is wrong.

1. **The program writes the whole file or nothing.** With a value missing it writes nothing. So a file is never half migrated, and a run that breaks off leaves the old file.
2. **A file with no number is version 1.** No repo needs a stamp first. The three older keys, such as `parts.review_tool`, are part of the step from 1 to 2.
3. **Your own comments are listed, not moved.** The YAML parser of the kit drops every comment. The program keeps the comment lines at the top of the file. It prints each other comment with the key that it stood at, and the session puts it back. A library that keeps comments would be a new dependency on every machine.
4. **The conversion of the old places stays as it is.** It moves rules from before `i2c.yaml` existed, and this change does not touch it.

## What it costs

- Each later change that touches a key owes three things: a step of the program, a section of the guide and a new number. The stored list of the keys enforces it.
- The first change grows by the number, the guide and the three checks. The program was in it already.

## What I did not check

- That a real session follows a guide section well. The first real run is the migration of a real repo of the owner.
- How `agy` runs the program. It runs the check script in the same way today.
