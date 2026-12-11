# The layout of a repo file, with the `parts` block gone

A proposal for the first question of the run. Nothing here is built. Comment on any line.

**Names:** the names of the owner's other projects are replaced in this copy: `repo-a`, `repo-b`, `folder-c`, `folder-d` and `example-platform` stand for them.

## 1. Three rules that the layout follows

They are your words from the design thread, turned into rules:

1. **A key stands with its subject.** No block is a bag of unrelated switches.
2. **A present key is the switch, where a value can say it.** A key that names a file, a folder, a command or a store needs no second key that says "on". An absent key means: none.
3. **One name for one thing in both kinds of file.** `glossary`, `adr_folder`, `openspec_store` and `tracker` mean the same in a repo file and in a workspace file.

## 2. The file of a repo

The values are examples.

```yaml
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
  specs: on                     # a change carries spec deltas, and a build writes the tests first
  glossary: "GLOSSARY.md"       # the file of the terms of this repo
  adr_folder: "adr/"            # the folder of the decision records of this repo
  openspec_store: platform-enhancements   # the id of the OpenSpec store that holds its enhancements
  tracker:                      # where work that spans repos is tracked
    kind: issues
    place: "example-org/.github"

  # How a run goes
  side_steps: on                # a grill may start research runs and prototypes
  gates:
    plan: on
    result: on

  # The commands of the repo
  commands:
    check: "make check"
    test: "make test"
    test_files: ["**/*_test.go"]
    slice_check: "make slice-check"   # present: the flow runs it. Absent: the session checks by hand
    test_check: "make test-check"

  # The rules of the repo
  rules:
    commit: { subject: "..." }
    release: { releases: "..." }      # `releases` present: a commit type cuts a release
    pull_request: { word_cap: 250 }
    merge: "The owner merges."
    decision_records: { decision_home: "..." }
    written_standards: []
    own: {}
```

Four switches are left in the `repo` block: `specs`, `side_steps`, `gates.plan` and `gates.result`. Each one turns a behaviour on or off, and no value could say it.

## 3. Every key of today, and where it goes

| Key of today | New home | What changes |
|---|---|---|
| `parts.plannotator` | `global.plannotator` | Only the name. |
| `parts.compaction_hooks` | `global.compaction_hooks` | Only the name. |
| `agents.autonomy` | `global.autonomy` | Only the name. |
| `agents.models.*` | `global.models.*` | Only the name. |
| `workspace.plannotator` | `global.plannotator` of the workspace file | Only the name. |
| `gates.*` | `repo.gates.*` | Only the name. |
| `commands.*` | `repo.commands.*` | Only the name. |
| `rules.commit`, `rules.pull_request`, `rules.merge`, `rules.written_standards`, `rules.own` | `repo.rules.*` | Only the name. |
| `parts.specs` | `repo.specs` | Only the name. |
| `parts.side_steps` | `repo.side_steps` | Only the name. |
| `parts.many_repos` | gone | The kind of the file says it. You decided this. |
| `parts.check_scripts` | gone | `repo.commands.slice_check` and `repo.commands.test_check` do its job: a present key runs the script. |
| `parts.commit_type_releases` | gone | `repo.rules.release.releases` does its job: a present key means that a commit type cuts a release. |
| `parts.glossary_and_decision_records` | gone | `repo.glossary` and `repo.adr_folder` do its job: the grill offers to write a term or a decision where the key names a place. |
| `rules.decision_records.adr_folder` | `repo.adr_folder` | It becomes a path. Today it is a sentence, such as "`adr/` where it exists." |
| the other keys of `rules.decision_records` | `repo.rules.decision_records.*` | Only the name. |
| `parts.enhancement_store` | `repo.openspec_store` | It holds the id of the store. A present key asks the question on the store. |
| `parts.tracker_issues` | `repo.tracker` | It holds the kind and the place. A present key asks the question on the tracker. Only the kind `issues` is accepted until the tracking item is built. |
| `rules.tracking` | gone | It held one sentence on the store and the tracker. The two keys above now name both. |

## 4. Why two switches can go with no loss

I checked the skills for both:

- **Check scripts.** With the switch on and no command named, the build checks by hand. That is what it does with the switch off (`skills/slice-build/SKILL.md`, line 61).
- **Releases from commit types.** With the switch on and no `releases` rule, the commit type follows the kind of edit. That is what it does with the switch off (`skills/commit/SKILL.md`, line 60).

So each of the two switches says a second time what a present key already says.

## 5. What is lost

- **A switch that is off and a value beside it.** Today a repo can keep a command or a rule in the file and turn its part off. In the new form, the owner removes the key or turns it into a comment.
- **A glossary with no offers.** Today a repo can keep a glossary and switch off the offers to write a term. In the new form, a repo that names a glossary gets the offers.
- **The sentence of `rules.tracking`.** A project that needs its own words on tracking writes them under `repo.rules.own`.

## 6. What the mend of an old file must ask

Most keys move with no question. The mend asks only in a repo that has one of these parts on:

| The old file holds | The mend |
|---|---|
| `parts.check_scripts: off` and a script command | removes the command, and names it in its report |
| `parts.commit_type_releases: off` and a `releases` rule | removes the rule, and names it in its report |
| `parts.glossary_and_decision_records: on` | writes `repo.glossary` when the repo holds a `GLOSSARY.md`, and asks for the folder when the old sentence names none that exists |
| `parts.enhancement_store: on` | takes the id from the `references:` list of `openspec/config.yaml` when it holds one store, else asks |
| `parts.tracker_issues: on` | asks for the place |

## 7. The three depths

The question in the thread asks how far the first change goes:

1. **The full layout now.** All of the above. The file of a repo is final after this change.
2. **Two steps.** Now: each key moves to its subject, and the two switches of section 4 go. The four places (`glossary`, `adr_folder`, `openspec_store`, `tracker`) stay switches under new names, and become places with the workspace changes.
3. **Move only.** Every switch stays a switch, under the block of its subject. No behaviour changes.
