# Design

## Context

See `proposal.md` for the reason of the change. This section holds only what shapes the approach.

- **Four programs read `i2c.yaml`.** The check script `skills/setup/check_config.py`, the ledger tool for the autonomy, the compaction hook for its switch, and the tree check of the kit for its fixed sentences. Each must learn the new form.
- **The kit names the keys about 680 times in 57 files.** The count is in `evidence/01-key-inventory/`: 277 in 23 skill files, 212 in 11 tests and scripts of the kit, 104 in 8 specs, and the rest in the reference, the profile template, the README and the examples.
- **The released plugin builds this change.** A session loads only the released plugin, version 0.7.0. Each of its step commands runs its own check script on the `i2c.yaml` of the repo first, and that script reads only the old form.
- **A second run of setup has three gaps today.** `evidence/04-versioned-setup/facts.md` holds the lookups. An absent key keeps its default and the file holds no version, so a new choice is not seen. Setup copies the example OpenSpec config once, so a copy goes stale: two repos still hold two lines that release 0.7.0 changed. And the session rewrites old keys by hand.
- **The YAML parser of the kit cannot write the file.** It drops every comment and writes `on` as `true`. Two real config files hold comments of their own.

The words of this design: a **repo file** is the `i2c.yaml` of a repo, and a **workspace file** is the `i2c.yaml` in the folder that holds the main checkout of a repo, when it holds the block `workspace`. A **migration** is the move of a repo from the version it holds to the current one.

## Goals / Non-Goals

**Goals:**

- A file whose kind and whose parts a reader sees from its keys.
- A repo that is set up breaks once: the file of a repo is final after this change.
- Setup can run again at any time, and a run right after another changes nothing.
- Every move that is the same in each repo is done by a program with tests. The session asks only what the program cannot know.
- A later change cannot touch a key and forget the migration.

**Non-Goals:**

- Any key of the `workspace` block, the setup of a workspace, and the routing of work from one.
- The tracking item. `repo.tracker` holds only the kind `issues`.
- A file that an older plugin can still read. The old plugin stops on the new form, and the new plugin stops on the old one.
- Keeping the owner's comments in place by a program.

## Decisions

Each decision says whose it is: the owner's answer, or an assumption of this design that the plan gate can overrule.

### A file holds a version, the block `global` and one kind block

The owner's answer. `i2c.yaml` holds the key `version`, the block `global`, and exactly one of the blocks `repo` and `workspace`. The block says the kind of the folder. The check script refuses a file with both blocks, with neither, or with any other top-level key.

Why: the switch `parts.many_repos` told a workspace from a repo, and a workspace file could hold every key of a repo. With one kind block, a workspace can later hold only what belongs to a workspace.

Not chosen: to keep the six blocks and the switch, and to add the keys of a workspace to the `workspace` block.

### Each key stands with its subject

The owner's answer: the full layout, in this change. The block `parts` goes. A repo file has this form, with example values:

```yaml
version: 1

global:
  plannotator: on
  compaction_hooks: on          # may be absent, and then means on
  autonomy: step                # step | run | chief
  models:
    small: haiku
    medium: sonnet
    large: opus

repo:
  # What the repo keeps
  specs: on
  glossary: "GLOSSARY.md"
  adr_folder: "adr/"
  openspec_store: "platform-enhancements"
  tracker:
    kind: issues
    place: "example-org/.github"

  # How a run goes
  side_steps: on
  gates:
    plan: on
    result: on

  # The commands of the repo
  commands:
    check: "make check"
    test: "make test"
    test_files: ["**/*_test.go"]
    slice_check: "make slice-check"
    test_check: "make test-check"

  # The rules of the repo
  rules:
    commit: { subject: "..." }
    release: { releases: "..." }
    pull_request: { word_cap: 250 }
    merge: "The owner merges."
    decision_records: { decision_home: "..." }
    written_standards: []
    own: {}
```

A workspace file of this change:

```yaml
version: 1
global:
  plannotator: on
workspace: {}
```

Why the full layout now: the owner chose a change of its own for the new form so that a repo breaks once. A layout in two parts would rename the keys of the glossary, the store and the tracker a second time.

Not chosen: to move each key under its subject and keep every switch, and to take the places in a later change.

### A key that names a place or a command is its own switch

The owner's answer. Seven keys are the switch of their part: `repo.glossary`, `repo.adr_folder`, `repo.openspec_store`, `repo.tracker`, `repo.commands.slice_check`, `repo.commands.test_check` and `repo.rules.release.releases`. A present key means that the repo has the part. An absent key means that it has none. Five switches of `parts` go. Four switches stay under `repo`, because no value could say them: `specs`, `side_steps`, `gates.plan` and `gates.result`.

Why: two of the old switches said nothing. With the switch of the check scripts on and no command named, the build checked by hand, as with the switch off. With the switch of the releases on and no rule named, the commit type followed the kind of the edit, as with the switch off.

What is lost, and accepted by the owner:

- A repo can no longer keep a command or a rule in the file and turn its part off. The owner removes the key or turns it into a comment.
- A repo that names a glossary gets the offers to write a term.
- The sentence of `rules.tracking` has no key of its own.

Not chosen: a switch beside each place.

### The offers to write a term or a decision follow the places

An assumption of this design. The grill offers to write a settled term when the repo names `repo.glossary`. It offers to record a decision when the repo names `repo.adr_folder` or the rule `repo.rules.decision_records.decision_home`. The six skills that read the folder of the decision records read `repo.adr_folder`.

Why: the old switch turned both offers on or off at once. In the new layout a place is its own switch, and the decision home is a place too. This repo keeps its decisions in a decision home and has no ADR folder, so the home must turn the offer on.

Not chosen: one key, `repo.glossary`, that turns both offers on. It would tie the record of a decision to the glossary, which names no place for a decision.

### The workspace file wins for each key of `global`

The owner's answer, with two points that are assumptions of this design.

- A key of `global` that the workspace file states wins over the same key of the repo file. A key that it leaves out leaves the value of the repo.
- Assumption: the file in the folder above the main checkout counts only when it holds the block `workspace`. A file above that holds the block `repo` is another repo, and its `global` block is its own.
- Assumption: on a pass, the check script prints one line for each key of `global` that the workspace file states, with the key, its value and the file. The list of the keys, `skills/setup/CONFIG.md`, states the rule once, and each skill that reads such a key points at it. The ledger tool and the compaction hook are programs, and read both files themselves.

Why the printed line: four keys and about ten skills read the `global` block. One line from the script that each step command runs first gives every skill the same answer.

Not chosen: each skill reads both files itself.

The autonomy of a run comes, in this order, from: the run file, a run that the owner started as a new Inbox thread, `global.autonomy` of the workspace file, `global.autonomy` of the repo file, and `step`. This is the order of today with the workspace file put before the repo file.

### The keys that a file must state

By the rules of today's spec. A repo file must state the five switches: `global.plannotator`, `repo.specs`, `repo.side_steps`, `repo.gates.plan` and `repo.gates.result`. Each other key is optional. In a workspace file each key of `global` is optional, because it only overrides the repo files below. The block `workspace` holds no key in this change.

### The version is a whole number of its own, from 1

The owner's answers. `version` is a whole number. The form of this change is version 1, and a file with no `version` is a file from before the version. Each later change to what setup writes into a repo raises the number by one: a key of `i2c.yaml`, and also a file that setup copies, such as the OpenSpec config.

Why not the release number of the plugin: the release tool sets it when a release is cut, so a change cannot name its own release number in the program, the guide and the tests.

Why no stage word such as alpha: a Kubernetes-style name is the version of a schema. There a new optional field keeps the name. This number also moves for one changed line in a copied file, so the name would say more than is true. `evidence/05-version-name/` holds the sources. The reference says that the form is not final.

Setup and the migration program write `version` as the first line of the file.

### What the check script says about the version

| The file | The check script | A step command |
|---|---|---|
| Current | exit 0 | goes on |
| From before the version, or of a version that no longer works | exit 1, one finding that names `/idea-to-code:setup` | stops |
| Behind, and a file of that version still works | exit 0, one line that starts with `news:` and names setup | shows the line in its first answer and goes on |
| Ahead of the plugin | exit 1, names the update of the plugin | stops |

The third row is the owner's answer: a build that is half way must not stop for an update that breaks nothing. The fourth row is an assumption of this design: a file of a higher version may hold keys that this plugin does not know.

The check script holds two numbers: the current version, and the oldest version whose file still works. In this change both are 1, so no real file is behind and still works. The test of that row runs a copy of the check script in which only the current version is raised. Not chosen: an option that sets the version, which would let the script lie about a real repo.

On a file from before the version, the check script gives one finding for the file and checks no key of the old form.

### A program migrates the file, and a guide holds the rest

The owner's answer. `skills/setup/migrate_config.py` holds each move that is the same in every repo, with tests. `skills/setup/MIGRATE.md` holds what needs a question or a judgement, one section per version. Setup runs the program, reads the sections for the versions in between, asks, and runs the program again.

Why both: nothing checks a text that a session reads, so the moves do not belong in the guide. And a program cannot know the id of a store or judge a line of a copied file, so those do not belong in the program.

Not chosen: the session rewrites the file by a table in the text of setup, as today.

The command line of the program:

```text
python3 migrate_config.py --root <folder> [--set <key>=<value> ...] [--dry-run]
```

| Exit | Meaning |
|---|---|
| 0 | The file is current: it was current, or the program migrated it. With `--dry-run`: the moves are printed and nothing is written |
| 1 | The file cannot be migrated: it is no valid YAML, it is ahead of the plugin, or a given value is of the wrong kind |
| 2 | The folder holds no `i2c.yaml` |
| 3 | A value is needed. Nothing is written |

### The program writes the whole file or nothing

An assumption of this design. When a step needs a value that the old file does not hold, the program writes nothing, prints each key that it needs, and exits 3. A call that gives each value with `--set` writes the whole file once.

Why: a file that is half migrated passes neither the old check nor the new one. A run that breaks off leaves the old file.

Not chosen: to write what can move, and to leave the file at the old version.

### The program writes the text itself, and lists the comments

An assumption of this design. The program reads the old file with the loader of the check script and writes the new file with a writer of its own: the keys in the fixed order of the layout above, each text in double quotes, each switch as `on` or `off`. `evidence/06-emitter-check/` holds a runnable check: such a writer gave YAML that reads back to the same values, on four real config files and on a mapping of hard cases.

The comment lines above the first key of the old file stay, below the version. The program prints each other comment with its line and the old key that it stood at, and the session puts it back by the guide.

Why: the library that keeps comments is not on the machine, so it would be a new dependency for every user. In two real files, two of the three kinds of comment stand at no key that survives, so a person must place them in any case.

Not chosen: a library that keeps comments, and a rewrite of the file line by line.

### What the first step does with each key

The step to version 1. A key that only moves keeps its value.

| Key of the old form | In the new file |
|---|---|
| `parts.plannotator` | `global.plannotator` |
| `parts.review_tool: plannotator`, `none` | `global.plannotator: on`, `off` |
| `parts.compaction_hooks` | `global.compaction_hooks` |
| `agents.autonomy`, `agents.models.*` | `global.autonomy`, `global.models.*` |
| `parts.chief_of_staff: on` | `global.autonomy: chief`. `off` is removed |
| `parts.specs`, `parts.side_steps` | `repo.specs`, `repo.side_steps` |
| `gates.*`, `commands.*` | `repo.gates.*`, `repo.commands.*` |
| `rules.*`, apart from the three rows below | `repo.rules.*` |
| `rules.decision_records.adr_folder` | `repo.adr_folder`, as the path of the folder that the old sentence names, when the repo holds that folder. Else no key. The step takes a folder only as a name in backticks, as a word that holds a slash, or as the whole text of the rule: never a part of a name, and never another word of a sentence. Its line of the output shows the folder that it took. With no such key in the old file, the old default holds: the folder `adr/`, when the repo holds it |
| `rules.tracking` | `repo.rules.own.tracking`, with its text, when the store or the tracker was on. With both off, it is removed and printed. A key `rules.own.tracking` of the old file keeps its value: the sentence is then removed and printed, and a line says that the track question now reads `repo.rules.own.tracking` |
| `parts.glossary_and_decision_records: on` | `repo.glossary: "GLOSSARY.md"`. `off`: no key, and `rules.decision_records.decision_home`, `rules.decision_records.cross_repo_decisions` and `rules.decision_records.term_backing` are removed and printed |
| `parts.enhancement_store: on` | `repo.openspec_store`, a needed value. `off`: no key |
| `parts.tracker_issues: on` | `repo.tracker.kind: issues` and `repo.tracker.place`, a needed value. `off`: no key |
| `parts.check_scripts: off` | `commands.slice_check` and `commands.test_check` are removed and printed. `on`: they move |
| `parts.commit_type_releases: off` | `rules.release.releases`, `rules.release.title_check` and `rules.release.typing` are removed and printed. `on`: they move |
| `parts.many_repos` | removed and printed |
| a file with the block `workspace` and no block of a repo | a workspace file: `workspace.plannotator` becomes `global.plannotator`, and `workspace` holds no key. A block `agents` in such a file is removed and printed: the old form did not read it there |
| a file from before the version that misses a switch of `parts` which every release of the old form required: one of the eight switches of the parts, or the switch of Plannotator (`plannotator`, or the older `review_tool`) | refused: exit 1, and each missing switch is named |
| the block `workspace` beside the blocks of a repo | removed and printed. The file is a repo file |

Three rows are assumptions of this design:

- **The store and the tracker are asked.** The old file holds a switch and one sentence, and no id. Where the OpenSpec config of a repo names a store was not checked, so the program does not read it. The guide tells the session where to look.
- **The sentence on tracking moves to the rules of the project's own.** The check script accepts any key there, so the words stay in the file. The owner narrowed this in the third fix round: with the store and the tracker both off, the old form did not read the sentence, so it is removed and printed.
- **A file that was set up for many repos becomes a repo file.** The conversion of a workspace that was set up as a repo belongs to the workspace change, by the settled design in `evidence/02-settled-design/`.

With the old switch of the glossary off, the migration still writes `repo.adr_folder` when the folder exists, because six skills read it. The report then says that the offer of a decision is now on. With the old switch of the glossary on and no place for a decision in the new file, neither an ADR folder nor a decision home, the report says that the offer to record a decision is off.

### The migration guide and its section of version 1

The owner asked for the guide. Its form is an assumption of this design. Each section holds six parts: why the version exists, whether a file of the version before still works, what the program does, what the session asks, what the session changes in other files, and when the migration is done.

The section of version 1 names:

- the values that the program can need: `repo.openspec_store` and `repo.tracker.place`;
- what to do with a value that was removed because its switch was off, and with each printed comment;
- a glossary that the repo guide names at another path than `GLOSSARY.md`;
- the two lines of `openspec/config.yaml` that release 0.7.0 changed in the example: the line on OpenSpec's apply skill goes, and "Apply pushes nothing" becomes "The build pushes nothing". The session shows each line that differs from the example and is not the project's own, and asks before it changes one.

### Three checks keep the version, the program and the guide in step

An assumption of this design.

- **One number in four places.** The tree check fails when the current version differs between the check script, the last step of the program, the last section of the guide and `examples/i2c.yaml`.
- **A stored record of the version.** The check script prints each key that it accepts, with the option `--keys`. A test compares that list, and a hash of `examples/openspec-config.yaml` and of `examples/verify.md`, with a record stored for the current version. When one differs, the test fails and names what the change owes: a new version, a step and a section.
- **A test per step.** Each step has an old example file. The test runs the program on it, wants a pass of the check script, and wants a second run to change no byte.

One rule in `AGENTS.md` says the same to a session that plans a later change. Other writes of setup, such as the build line of the repo guide, are held by that rule alone.

Not chosen: the rule alone, with no check.

### Setup runs again, and asks nothing in a current repo

The owner's requirement, with one assumption. A run of setup repairs each missing step, migrates a file that is behind, and lists each change at its end. Assumption: in a repo that is set up and current, setup with no input shows the values, says that the repo is current, names how to change one choice, and asks no question. Today it asks which choice to change.

Why: a command that ends on a question each time is no check that a person runs freely after an update. A choice is still changed by naming it after the command.

Three rules of today stay:

- Setup asks for a yes before the program writes the workspace file, because other repos read that file. It shows the moves with `--dry-run` first.
- Setup asks no question for a key that only moves.
- The conversion of the old places keeps its steps. It writes each value at its key of the new form, and it writes the version.

Setup asks the four places of a repo, each with none as an answer, in place of the old switches.

### The compaction hook reads the old place in a file from before the version

An assumption of this design. The hook reads `global.compaction_hooks`, first in the workspace file and then in the repo file. In a file with no `version` it reads `parts.compaction_hooks`.

Why: the hooks run in every session, also before setup has migrated the repo. A switch that the owner turned off must not turn on again by a plugin update.

Not chosen: to read only the `global` block.

### The kit's own config file keeps the old form while this change is built

The owner's answer. The kit's own `i2c.yaml` is not changed here. The test that runs the check script on it is removed, and the guard against old key names leaves that file out. After the release is installed, setup migrates the file, in one more commit.

Why: the released plugin builds and verifies this change, and it stops on a file in the new form.

Not chosen: the last slice rewrites the file, and verify runs from the skills of the working tree.

### The word is migration

The owner's answer. The kit said mend for the rewrite of old keys. The skills, the specs and the docs say migration and migrate. The glossary holds the term, and the term version beside it.

### Where the tests go

The owner agreed each seam:

- The check script: its command line, on example folders.
- The migration program: its command line, on old example files.
- The autonomy: the command line of the print command of the ledger tool, on an example repo with an example folder above it.
- The compaction hook: the hook run as a program, with the input that the harness gives it.
- The text of the skills and the docs: the tree check of the kit, and the tests that read the text of a skill.

## Risks / Trade-offs

- **Every repo that is set up stops after the plugin update** → the finding of the check script names setup, and one run of setup migrates the repo.
- **The change is wide: about 680 mentions** → the slices follow the readers of the keys, each with its own tests, and the last slice adds a guard that fails on any key of the old form that is left.
- **A session may follow a section of the guide badly** → the tests hold only the form of the guide. The first real run is the migration of a real repo of the owner, after the release.
- **A value is removed because its switch was off** → the program prints it in full, and the guide tells the session to show it to the owner.
- **The default branch holds a config file that its own check script refuses, until the kit's file is migrated** → the released plugin still reads it, and the one commit after the release closes the gap.
- **The hook finds its switch by a line pattern, with no parser** → as today. The tests run the hook on each layout that the migration program writes.
- **The change `runbook-road` names a key of the old form** → it is written and not built. The guard leaves the folder of the changes out, and the Idea phase of that change corrects it.

## Migration Plan

1. The change merges as a breaking change, and a release is cut.
2. The owner updates the plugin. From then on each step command stops in a repo from before the version, and names setup.
3. In each repo, the owner runs `/idea-to-code:setup`. It migrates `i2c.yaml`, asks what it needs, and lists each change. The owner reads the diff and commits it.
4. In this repo, the same run migrates the kit's own `i2c.yaml`.

Rollback: the old plugin stops on a migrated file. To go back, install the old release and restore `i2c.yaml` from git.

## Slices

### S1: The check script reads the new form
Delivers: project-config: "A config file holds a version, the block global and one kind block", "The switches of a repo file", "The keys of the global block", "The places of a repo", "The config file holds a version", "The check script lists the keys that it accepts", "One config file at the root of a repo", "Plannotator is one switch", "The switch of the compaction hooks is optional", "A check script checks the config file", "The form of a rule in the file", the scenario "Text rules stay in the repo guide", and the scenarios "A file from before the version" and "A current file".
Seam: The command line of the check script, on example folders. The list of the keys in `skills/setup/CONFIG.md` is held by the tree check and the tests that read the text of a skill.
Depends on: none
Done when: the check script passes on `examples/i2c.yaml` in the new form, and exits 1 with one finding that names `/idea-to-code:setup` on an example file of the old form.

### S2: The check script reads the workspace file and acts on the version
Delivers: project-config: "The workspace file wins for each key of global" (the scenario "The file above is a repo file"), "The check script checks the workspace file", "Chief with Plannotator off is reported", and the scenarios "A file that is behind and still works" and "A file that is ahead".
Seam: The command line of the check script, on example folders.
Depends on: S1
Done when: on a repo below a workspace file that holds `global.autonomy: run`, the check script passes and prints one line that names the key, the value and the workspace file.

### S3: The migration program
Delivers: config-migration: "A migration program takes a config file to the current version", "The program writes the whole file or nothing", "A second run changes nothing", "The program can show its moves without a write", "The program reports each move", "No value is lost without a word", "The first step moves each key to its home", "The first step turns five switches into places" and "Each step of the program has a test on an old file".
Seam: The command line of the migration program, on old example files.
Depends on: S1
Done when: the program, run twice on an old example file that needs no value, leaves a file that passes the check script after the first run and changes no byte on the second.

### S4: The ledger tool reads the autonomy from the workspace file first
Delivers: run-autonomy: "Where the value of a run comes from" and "At chief the chief of staff starts the runs".
Seam: The command line of the print command of the ledger tool, on an example repo with an example folder above it.
Depends on: none
Done when: with `global.autonomy: run` in the workspace file and `global.autonomy: step` in the repo file, the print command prints `run` and names the workspace file.

### S5: The compaction hook reads its switch in the global block
Delivers: compaction-hooks: "A switch turns the hooks off".
Seam: The hook run as a program, with the input that the harness gives it.
Depends on: none
Done when: with `global.compaction_hooks: off` in the workspace file and no such key in the repo file, the hook before a compaction prints nothing.

### S6: Setup migrates, asks the places and runs again
Delivers: setup-command: "Setup migrates a repo that is behind", "Setup asks before it migrates the workspace file", "Setup can run again at any time", "Setup writes the current version", "Setup asks the places of a repo", "Setup asks each choice and writes the answer", "Setup moves the rules of the old places", "Setup is no step of a run" and "Setup asks the default autonomy". config-migration: "A migration guide holds one section per version", "The version stands in four places that agree" and "A change to what setup writes raises the version". project-config: "Idea and setup convert the old places" and "A key in both places is put to the owner".
Seam: The tree check of the kit, and the tests that read the text of a skill.
Depends on: S1, S2, S3
Done when: the tree check passes with the current version in its four places, and fails when the last section of the migration guide is removed.

### S7: The skills read the global block
Delivers: plannotator-inbox: "With Plannotator on a run talks to the owner in the Inbox" and "The owner gates are guided reviews with a verdict". chief-of-staff: "The autonomy gates the chief of staff". harness-support: "An optional part may be bound to one harness". sub-agent-models: "A size names a model in Claude Code" and "In agy a sub-agent runs on the model of the session". project-config: "A step command shows the news of the check script", the scenario "No model for a size", and the scenarios "The workspace wins", "The workspace leaves a key out" and "A lone clone".
Seam: The tree check of the kit, and the tests that read the text of a skill.
Depends on: S2, S6
Done when: the text of each of the three step commands says that a line of the check script that starts with `news:` is shown in the first answer, and no skill names `parts.plannotator`, a key of the block `agents` or `workspace.plannotator`, apart from the migration program and its guide.

### S8: The skills read the repo block
Delivers: project-config: "A key that names a place or a command is the switch of its part", "The offers to write a term or a decision follow the places", "Six rules sections stand in the config file", "The commands and the gates stand in the config file" and the scenario "No word cap in the file".
Seam: The tree check of the kit, and the tests that read the text of a skill.
Depends on: S1, S6, S7
Done when: no file under `skills/` names a key of the old form, apart from the migration program and its guide.

### S9: No file of the kit names a key of the old form
Delivers: project-config: "The kit names only keys of the current form" and "The reference says that the form is not final".
Seam: The tree check of the kit, and the tests that read the text of a skill.
Depends on: S6, S7, S8
Done when: the tree check fails on a copy of the kit in which `docs/reference/setup.md` names `parts.specs`, and passes on the kit as it is.
