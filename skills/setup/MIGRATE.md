# The migration guide

A migration takes a repo from the version that its `i2c.yaml` holds to the current version. The program `migrate_config.py` in this folder moves each key that is the same in every repo. This guide holds the rest: what needs a question to the owner, and what needs a judgement. Setup loads it when a file is from before the version or behind the current version. It has one section for each version, `## Version <n>`, in order. Read the section of each version above the version of the file, up to the current version: a file of version 1 reads the sections of versions 2 to the current version, and a file of the version before the current one reads the last section only. A file with no version is a file from before the version: read from the section of version 1.

## Run the program

```text
python3 <folder of the setup skill>/migrate_config.py --root <folder> [--kind workspace|repo] [--keep-openspec] [--dry-run] [--yes] [--set <key>=<value> ...]
```

`<folder>` holds the `i2c.yaml`: the root of the repo, or the folder above the main checkout for a workspace file. The program applies one step for each version up to the current one. It writes the whole file or nothing, and the new file passes the check script.

The options after the folder:

- `--kind workspace` or `--kind repo` turns the file into the kind of its folder. Without it the file keeps its kind and the program lists nothing. `--kind workspace` also lists what an earlier setup wrote into the folder as a repo, as Version 4 says.
- `--keep-openspec` leaves `openspec/` out of the list of `--kind workspace`.
- `--yes` removes the items of the list. A list that is not empty is removed only with it.
- `--dry-run` prints the moves and the list and writes nothing.

| Exit | Meaning |
|---|---|
| 0 | The run succeeded. A run without `--dry-run` leaves the file current: it was current, or the program migrated it, and the list is empty or removed. A dry run leaves the file as it was, even an older one. With `--dry-run` it printed its moves and its list and wrote nothing. A run whose list is empty needs no `--yes`. |
| 1 | The file cannot be migrated, and the program wrote nothing. The causes: no valid YAML, a file ahead of the plugin, a key that the old form did not know, an old file that misses a switch of `parts` (the message names each as `parts.<switch>`), a given value of the wrong kind, a new file that would fail the check script, an `openspec/` folder that holds a change or a spec when `--kind workspace` runs without `--keep-openspec` (the message names each change and each spec), or a wrong call. Show the message to the owner and stop. For a missing switch, run the program again when the owner has added each named switch to `parts`. |
| 2 | The folder holds no `i2c.yaml`. |
| 3 | A value is needed, or the list is not empty and `--yes` is missing. The program wrote nothing. For a value it printed each key that it needs: ask, then run again with `--set`. For a list it printed the list and the line `needs: --yes`: show the owner the whole list, and run again with `--yes` after the yes. A `--dry-run` without `--yes` on a list that is not empty exits 3 too, with the list printed: that is how the trial run shows the list. |

A second run on a current file changes no byte.

## Read its output

Each line of the output is one of these:

- `old -> new`: the key moved and keeps its value. Ask no question.
- `old -> new: <value>`: the program made the value from the old one. For `rules.decision_records.adr_folder -> repo.adr_folder: <folder>`, compare the folder with the old text, and tell the owner when the old text named something else.
- `old: removed (reason). Value: <value>`: the old key has no home. The value is printed in full, and the new file does not hold it. A removed value is shown to the owner. The section of the version says what to do with it.
- `needs: <key> ...`: a value that only the owner knows. The program exits 3 and writes nothing.
- `cleanup: N items to remove`, then one line `remove: <path>` for each item: the list of the cleanup. A folder or a link ends in a slash. A line `remove: <guide>: the build line, line N` is a line of `AGENTS.md` or `CLAUDE.md`. Show the owner every `remove:` line.
- `needs: --yes`: the list is not empty and the call did not give `--yes`. The program exits 3 and writes nothing.
- `note: ...`: a fact that the owner may want to know. Put it in your last answer.
- `comment: line N, at <old key>: <text>`: a comment of the old file that the program did not keep. Put it back at the new key of that old key. A comment on the line of a key goes on the line of the new key. A note between two blocks goes above the new key. When the old key is removed, the comment has no new key: name it in your last answer with its text.
- `N comment lines at the top of the old file stay below the version`: the program kept them. Do nothing.
- `migrated: <file> is at version <n>`: the program wrote the file. For a file of version 1 or above it is the only line, apart from a `note:` line for a value given with `--set`, because the program changes the number of the version and keeps each other byte, each comment included. It then prints no `comment:` line.

A dry run prints the same lines, apart from the `migrated:` line. In its place it prints a last line that says the file would be at the version and that nothing is written.

## Version 1

### Why version 1 exists

The file `i2c.yaml` had six blocks and five switches that said nothing without a value. Version 1 gives it a `version`, the block `global` and one kind block, `repo` or `workspace`. A key that names a place or a command is now the switch of its part. A later version may change the form again, and a new version may stop the step commands until setup has run.

### Does a file of the version before still work

No. A file from before the version holds the old blocks, and the check script refuses it with one finding that names setup. There is no version before 1.

### What the program does in version 1

- It writes the file anew with `version: 3` as the first line, because the steps to versions 2 and 3 follow this one, and moves each key of `parts`, `agents`, `gates`, `commands` and `rules` under `global` or `repo`.
- It turns `parts.review_tool` and `parts.chief_of_staff` into `global.plannotator` and `global.autonomy`.
- It refuses an old file that misses a switch of `parts` that every release required: exit 1, nothing written, each missing switch named.
- A switch that was on gives the key of its part: `repo.glossary: "GLOSSARY.md"`, and `repo.adr_folder` when the repo holds a folder that the old rule names. The program takes a name in backticks, else the whole text of the rule, else a word that holds a slash. A plain word of a sentence never counts. With no rule, the old default is the folder `adr`, where it exists.
- A switch that was off gives no key, and its values are removed and printed. The one exception is the ADR folder: the program writes `repo.adr_folder` when the repo holds the folder of the old rule, also when `parts.glossary_and_decision_records` was off, because the old form read that folder whatever the switch said. The output then has a note that the offer to record a decision is now on.
- It moves `rules.tracking` to `repo.rules.own.tracking` when the switch of the store or of the tracker was on. It removes and prints it when both were off, or when the old file holds a `rules.own.tracking` of its own, which keeps its value. It removes `parts.many_repos`.
- It turns a file that holds the block `workspace` and no block of a repo into a workspace file: `workspace.plannotator` becomes `global.plannotator`, and a block `agents` is removed and printed, because the old form did not read it there.
- It exits 3 when the old file says the part is on and holds no value for it.

### What the session asks the owner in version 1

- `repo.openspec_store`: when the old file had `parts.enhancement_store: on`, the program needs the id of the store. Look first in `openspec/config.yaml`, the repo guide (`AGENTS.md`, else `CLAUDE.md`) and the README for a store id. Recommend what you find, and ask one question. Give the answer with `--set repo.openspec_store=<id>`.
- `repo.tracker.place`: when the old file had `parts.tracker_issues: on`, the program needs the place of the issues, such as `example-org/.github`. Ask one question, and give the answer with `--set repo.tracker.place=<place>`. `repo.tracker.kind` is `issues`.
- A removed value: when the output says `removed` for a command or a rule whose switch was off, show the value to the owner. Ask whether to keep it. On a yes, add the key by hand, such as `repo.commands.slice_check`, and run the check script. A key that names a place or a command is its own switch, so adding the key turns the part on. The rules of the old switches `parts.glossary_and_decision_records` and `parts.commit_type_releases` are removed values too: `rules.decision_records.decision_home`, `cross_repo_decisions`, `term_backing`, and `rules.release.releases`, `title_check`, `typing`. A `repo.rules.decision_records.decision_home` that the owner adds turns the offer to record a decision on. Two more removed values follow the same point. A removed `rules.tracking` is a sentence on tracking from a file whose store and tracker were both off: put back as `repo.rules.own.tracking`, it is read as the words of the track question once a store or a tracker exists. A removed `agents.autonomy` or `agents.models` comes from a workspace file: put back as `global.autonomy` or `global.models`, it sets the autonomy or the models of each repo below, because a `global.autonomy` in a workspace file wins over each repo below it. Tell the owner that when you ask.
- A removed `rules.decision_records.adr_folder`: the repo holds no folder that the old text names in backticks, as a word that holds a slash, or as its whole text. Show the removed text to the owner. Ask the owner for the folder, or for none. Write a folder that the repo holds as `repo.adr_folder`, and write no key for none.
- The line `note: the offer to record a decision is off`: the old switch of the glossary was on, and the new file holds neither `repo.adr_folder` nor `repo.rules.decision_records.decision_home`. Tell the owner that the offer, which was on before, is now off. Ask whether to turn it on. On a yes, ask for the folder and write `repo.adr_folder`, or ask for the file and write `repo.rules.decision_records.decision_home`. On a no, write neither.
- The line `note: the track question now reads repo.rules.own.tracking`: the old file holds a `rules.own.tracking` of the project's own, and the track question of the flow now reads it. Show the owner its value, and ask whether it holds the words of the track question. On a no, ask for a new name for that section, rename it, and change each `read` list that names it. The text of a removed `rules.tracking` can then go to `repo.rules.own.tracking`, if the owner wants it.
- A glossary at another path: when the repo guide names a glossary that is not `GLOSSARY.md`, ask the owner for the path, and write it as `repo.glossary`.
- A decision folder with the glossary off: when the output has the note `repo.adr_folder is written although the old switch of the glossary ... was off`, tell the owner that the offer to record a decision is now on. Ask nothing.
- A decision folder of the old default: when the output has the note `repo.adr_folder is written: the old file gave no rule on the ADR folder`, tell the owner which folder the program took. The offer to record a decision was on before, with the old switch on. Ask nothing.
- A value that the call did not need: when the output has the note `--set <key> is not needed by this file: ignored`, tell the owner that the given value is not in the new file.
- A text that says there is none: when the old switch of its part was on (`parts.glossary_and_decision_records` for the decision home, `parts.commit_type_releases` for the releases), the program moves `repo.rules.decision_records.decision_home` and `repo.rules.release.releases` as they stand, and a present key turns its part on. When the moved `repo.rules.decision_records.decision_home` says `No decision home.` or the like, the offer to record a decision was on before, because the old switch was on, and the key keeps it on though it names no place. Show the owner the text. Deleting the key turns the offer to record a decision off, unless the new file holds `repo.adr_folder`. Ask whether to delete the key. On a yes, delete it. On a no, keep it. When the moved `releases` says `Types carry no release meaning, so the type follows the kind of edit.` or the like, it acts as an absent key does: ask whether to delete the key, and delete it on a yes.
- A comment of the old file: see Read its output. Put each printed comment back at its new key, and name each comment whose key is gone.

### What the session changes in the other files in version 1

The OpenSpec config that setup copied into `openspec/config.yaml` goes stale, because setup copies it once. Compare it with `examples/openspec-config.yaml`. Release 0.7.0 changed two lines, and release 0.8.0 changed one rule more:

- The line that starts `When this guidance is read inside OpenSpec's apply skill` goes. Release 0.7.0 removed it from the block `operations.apply.guidance`.
- In the same block, `Apply pushes nothing` became `The build pushes nothing`.
- In `rules.design`, the rule on the `## Slices` section now says `exactly five fields`, not four, and names the field `May affect:` between `Seam:` and `Depends on:`. It is the paths of the existing test files that the slice may break, or `none`. Release 0.8.0 added it.

Show the owner each line that differs from the example and is not a line of the project's own, and ask before you change one. A line that the project wrote for itself stays. On a yes, change each such line to the words of the example. On a no, leave it.

Change no other file of the repo in this migration.

### When the migration of version 1 is done

- The program exited 0 on the file, and the check script passes on it with no `news:` line.
- `i2c.yaml` holds no key of the old form and no block `parts`, `agents`, `gates`, `commands` or `rules` at the top.
- Each value that the output removed was shown to the owner, and each comment is back at its new key or named.
- Each stale line of `openspec/config.yaml` was shown to the owner, and the owner's answer is carried out.
- A second run of the program says that the file is current.

## Version 2

### Why version 2 exists

The example OpenSpec config, `examples/openspec-config.yaml`, changed four rules, and setup copies that file once, so a repo that is set up holds the old rules. Version 2 changes no key of `i2c.yaml`.

### Does a file of the version before still work

Yes. A file of version 1 still works: it passes the check script, which prints a line of news, and the step commands go on.

### What the program does in version 2

- It writes `version: 2` on the line of the version, and keeps each other byte of the file, each comment included.
- The program needs no value for this step, so it never exits 3 for it.
- A file from before the version goes through the step to version 1 first, and ends at `version: 2`.

### What the session asks the owner in version 2

No value. The session asks only before it changes a rule of the copied OpenSpec config, as the next part says.

### What the session changes in the other files in version 2

The OpenSpec config that setup copied into `openspec/config.yaml` holds the old form of four rules. Compare it with `examples/openspec-config.yaml`:

- In `rules.design`, the rule on the `## Slices` section: the field `Seam:` was the public interface where its tests go. It now names each row of the seam map that its tests go through, word for word, with a semicolon between two names.
- In `rules.design`, a new rule: before the `## Slices` section stand four sections in this order, `## Seam map`, `## Interface sheet`, `## Libraries` and `## Docs`.
- In `rules.design`, the rule on a small change has a sentence more: a small change that adds a library or changes a version has a design with the Libraries section.
- In `rules.tasks`, the rule on a change with no Slices section now says `each slice's seam`, not `each slice's agreed seam`.

Show the owner each line that differs from the example and is not a line of the project's own, and ask before you change one. A line that the project wrote for itself stays. On a yes, change that line to the words of the example. On a no, leave it.

Change no other file of the repo in this migration.

### When the migration of version 2 is done

- The program exited 0 on the file, and the check script passes on it with no `news:` line.
- Each stale rule of `openspec/config.yaml` was shown to the owner, and the owner's answer is carried out.
- A second run of the program says that the file is current.

## Version 3

### Why version 3 exists

The example OpenSpec config, `examples/openspec-config.yaml`, changed two rules for the field `Evidence:`, and setup copies that file once, so a repo that is set up holds the old rules. Version 3 changes no key of `i2c.yaml`.

### Does a file of the version before still work

Yes. A file of version 1 or 2 still works: it passes the check script, which prints a line of news, and the step commands go on.

### What the program does in version 3

- It writes `version: 3` on the line of the version, and keeps each other byte of the file, each comment included.
- The program needs no value for this step, so it never exits 3 for it.
- A file from before the version goes through the steps to versions 1 and 2 first, and ends at `version: 3`.

### What the session asks the owner in version 3

No value. The session asks only before it changes a rule of the copied OpenSpec config, as the next part says.

### What the session changes in the other files in version 3

The OpenSpec config that setup copied into `openspec/config.yaml` holds the old form of two rules. Compare it with `examples/openspec-config.yaml`:

- In `rules.design`, the rule on the `## Slices` section: it named five fields, and now names six, with `Evidence:` last. The field holds each evidence file that the slice rests on, as a path inside the change folder with what it settles and the words `outside tool` where it fits, or `none`.
- In `rules.tasks`, a new rule: in a change with no Slices section, the `Evidence:` line of each slice stands directly under its `## N.` heading, after the `Seam:` line.

Show the owner each line that differs from the example and is not a line of the project's own, and ask before you change one. A line that the project wrote for itself stays. On a yes, change that line to the words of the example. On a no, leave it.

Change no other file of the repo in this migration.

### When the migration of version 3 is done

- The program exited 0 on the file, and the check script passes on it with no `news:` line.
- Each stale rule of `openspec/config.yaml` was shown to the owner, and the owner's answer is carried out.
- A second run of the program says that the file is current.

## Version 4

### Why version 4 exists

The block `workspace` of the `i2c.yaml` of a workspace gained one optional key, `workspace.openspec_store`: the id of the OpenSpec store of the workspace, as text. Version 4 changes no key and no value of a file that exists.

### Does a file of the version before still work

Yes. A file of version 1, 2 or 3 still works: it passes the check script, which prints a line of news, and the step commands go on.

### What the program does in version 4

- It writes `version: 4` on the line of the version, and keeps each other byte of the file, each comment included.
- The program needs no value for this step, so it never exits 3 for it. A workspace file gets no `openspec_store`: the owner adds the key when the workspace has a store.
- A file from before the version goes through the steps to versions 1, 2 and 3 first, and ends at `version: 4`.

### What the session asks the owner in version 4

No value.

### What the session changes in the other files in version 4

The session changes no other file for the step to version 4. The cleanup below is the one exception, and the program does it.

The cleanup of a workspace set up as a repo. An earlier setup treated a folder that holds the checkouts of several repos as one repo, and wrote into it what a repo needs: the block `repo`, `openspec/`, the folders `openspec-*` and the file `.openspec-target` under `.agents/skills/`, the folders or links `openspec-*` under `.claude/skills/`, and the build line and the verify line in `AGENTS.md` and `CLAUDE.md`.

1. In a folder that setup names a workspace, run the program with `--kind workspace --dry-run` first.
2. Show the owner the whole list that it prints, each `remove:` line and each value that it printed as removed.
3. Ask one yes for the whole list, and not one yes for each item.
4. After the yes, run the program with `--kind workspace --yes`. The program removes exactly the list: `.claude/settings.json`, the line `@AGENTS.md`, the section `## Text rules` and every other line and file stay.
5. When the program refuses `openspec/` with exit 1 because it holds a change or a spec, ask the owner whether to keep it as the store of the work of the workspace, with `--keep-openspec`, or to stop. On a keep, run steps 1 to 4 again with `--keep-openspec` added. On a stop, change nothing. A later run with `--kind workspace` needs `--keep-openspec` again: without it the program lists `openspec/` or refuses it once more.

A folder that setup names a repo but whose `i2c.yaml` is a workspace file is the mirror: run the program with `--kind repo --dry-run`, show the owner what it prints, ask one yes, and run it with `--kind repo --yes`. The program turns the file into a repo file with the switches of a repo at the defaults of `examples/i2c.yaml`, and `workspace.openspec_store` becomes `repo.openspec_store`. Its list holds the two sections of the workspace guide that setup wrote into `AGENTS.md` and `CLAUDE.md`, as `examples/workspace-guide.md` gives them, or as its version 5 gave them, with the rows of the table of repos not compared. A section of the same heading that lacks a line of the example file is the owner's, and stays. The program removes no other file, so a call without `--yes` writes nothing when the list is not empty, and exits 3.

### When the migration of version 4 is done

- The program exited 0 on the file, and the check script passes on it with no `news:` line.
- In a workspace, the cleanup ran with the one yes of the owner, or the owner kept `openspec/`, and a second run with `--kind workspace` lists nothing.
- A second run of the program says that the file is current.

## Version 5

### Why version 5 exists

The block `repo` of the `i2c.yaml` of a repo gained four optional keys: `repo.commands.test_scope` (the command that runs the tests of a slice, as a list of words, with `each`, which is `path` or `folder`), `repo.property_tool` (the name of the property-based test tool, as text), `repo.test_strategy` (the path of the test strategy document, from the root of the repo) and `repo.program_design` (a switch for each topic of Program design: `interfaces`, `libraries`, `errors` and `layout_and_names`). Version 5 changes no key and no value of a file that exists.

### Does a file of the version before still work

Yes. A file of version 1, 2, 3 or 4 still works: it passes the check script, which prints a line of news, and the step commands go on.

### What the program does in version 5

- It writes `version: 5` on the line of the version, and keeps each other byte of the file, each comment included.
- The program needs no value for this step, so it never exits 3 for it. A file gets none of the four keys: the owner adds one when the repo has the part.
- A file from before the version goes through the steps to versions 1, 2, 3 and 4 first, and ends at `version: 5`.

### What the session asks the owner in version 5

No value.

### What the session changes in the other files in version 5

The session changes no other file for the step to version 5.

### When the migration of version 5 is done

- The program exited 0 on the file, and the check script passes on it with no `news:` line.
- A second run of the program says that the file is current.

## Version 6

### Why version 6 exists

The block `workspace` of the `i2c.yaml` of a workspace gained one optional key: `workspace.tracker`, with the keys `kind` (`issues`) and `place` (text, the place of the issues), as `repo.tracker` has them. Version 6 changes no key and no value of a file that exists.

### Does a file of the version before still work

Yes. A file of version 1 to 5 still works: it passes the check script, which prints a line of news, and the step commands go on.

### What the program does in version 6

- It writes `version: 6` on the line of the version, and keeps each other byte of the file, each comment included.
- The program needs no value for this step, so it never exits 3 for it. A file gets no `workspace.tracker`: the owner adds it when the workspace has a tracker.
- With `--kind workspace`, a `repo.tracker` becomes `workspace.tracker`, and with `--kind repo`, a `workspace.tracker` becomes `repo.tracker`; each is printed as a move.
- A file from before the version goes through the steps to versions 1, 2, 3, 4 and 5 first, and ends at `version: 6`.

### What the session asks the owner in version 6

No value.

### What the session changes in the other files in version 6

In a workspace, the sections `## Workspace` and `## Shared terms and decisions` that setup copied into `AGENTS.md` hold the old form of one line each. Compare it with `examples/workspace-guide.md`:

- In the list of the three places of the work, the third bullet, on work of several repos that is no enhancement: it ended after the repos in merge order and one idea line for each. It now adds that when `workspace.tracker` in `i2c.yaml` names a tracker, the run of the workspace also writes one tracking item there, after the owner approves the list of repos, and that each idea line ends with `Part of` and the item.
- In the section `## Shared terms and decisions`, the sentence on where a decision that binds several repos goes: it named a tracking issue. It now names a tracking item.

Show the owner each line if it differs from the example and is not a line of the project's own, and ask before you change it. A line that the project wrote for itself stays. On a yes, change each such line to the words of the example. On a no, leave it. A repo that is no workspace has no such section.

Change no other file of the repo in this migration.

### When the migration of version 6 is done

- The program exited 0 on the file, and the check script passes on it with no `news:` line.
- A second run of the program says that the file is current.

## Version 7

### Why version 7 exists

The block `repo` of the `i2c.yaml` of a repo gained four optional keys of verify: `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`, each a command as text that is not empty, and `repo.verify.full_pass_at`, a whole number of 1 or more (a later pass of verify reads the whole diff again when the last full pass recorded at least this many findings of the change; absent means 3). An absent command turns its step off. Version 7 changes no key and no value of a file that exists.

### Does a file of the version before still work

Yes. A file of version 1 to 6 still works: it passes the check script, which prints a line of news, and the step commands go on.

### What the program does in version 7

- It writes `version: 7` on the line of the version, and keeps each other byte of the file, each comment included.
- The program needs no value for this step, so it never exits 3 for it. A file gets none of the four keys: the owner adds one when the repo has the part.
- A file from before the version goes through the steps to versions 1, 2, 3, 4, 5 and 6 first, and ends at `version: 7`.

### What the session asks the owner in version 7

No value for the program. The session asks the owner three questions, one for each of `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`, in the form of the `idea-to-code:grilling` skill, after the migration and as step 5 of the setup skill says:

- Each question offers none as an answer, and none writes no key.
- Each recommends a command that the repo already shows in a task file, a make file or a package file, and with no such command recommends none.
- The session installs no tool, and asks no question for `repo.verify.full_pass_at`: the owner adds that key when the default of 3 does not fit.

### What the session changes in the other files in version 7

The session changes one other file for the step to version 7: the `openspec/verify.md` of the repo. Verify runs the code review and the check for unasked work with readers of their own, so the two checks that the template of an earlier version wrote under `## Checks` go. The session removes each where it stands as the template wrote it, word for word:

- ``1. **The code review.** Load the `idea-to-code:code-review` skill once in each verify run. It reviews the diff against the repo's written standards and a smell baseline. A breach of a written standard is a finding. A smell that cites no written rule is a lead.``
- `2. **The check for unasked work.** Read the diff that the code review read. A requirement, a scenario, a task or a Done when line must ask for each behaviour that the diff adds. Each miss is a finding.`

The session keeps each other line as it was, comments and numbers included. A check that the repo changed in any word stays in the file as it is. The session tells the owner which check it removed and which it left.

### When the migration of version 7 is done

- The program exited 0 on the file, and the check script passes on it with no `news:` line.
- A second run of the program says that the file is current.
- Each of the two checks, the code review and the check for unasked work, is gone from the `openspec/verify.md` of the repo where it stood as the template wrote it, and stays where the repo changed it; each other line of the file is as it was.

## Version 8

### Why version 8 exists

The block `global` of the `i2c.yaml` gained one optional block: `global.capture`, with the one key `proposals`, whose value is `confirm`, `direct` or `off`. It sets what a proposal of the log does: `confirm` keeps it as a record that waits for the owner, `direct` writes the proposed record at once, and `off` writes nothing. An absent key means `confirm`. Write `off` in quotes, because YAML reads a bare off as false. A workspace file may state the key, and then it wins over the repo file. Version 8 changes no key and no value of a file that exists.

### Does a file of the version before still work

Yes. A file of version 1 to 7 still works: it passes the check script, which prints a line of news, and the step commands go on.

### What the program does in version 8

- It writes `version: 8` on the line of the version, and keeps each other byte of the file, each comment included.
- The program needs no value for this step, so it never exits 3 for it. A file gets no `global.capture`: the owner adds it when a proposal should not wait for a confirmation.
- A file from before the version goes through the steps to versions 1, 2, 3, 4, 5, 6 and 7 first, and ends at `version: 8`.

### What the session asks the owner in version 8

No value, and no question: the default `confirm` fits each repo that sets no key.

### What the session changes in the other files in version 8

Nothing. Change no other file of the repo in this migration.

### When the migration of version 8 is done

- The program exited 0 on the file, and the check script passes on it with no `news:` line.
- A second run of the program says that the file is current.
- No other file of the repo changed.
