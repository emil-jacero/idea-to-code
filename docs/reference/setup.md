# Setting up a project

A project sets up each repo once, before the repo's first change, and answers its profile.

## What a repo needs before its first change

The repo's own files must be enough to run the whole flow in a *lone clone*.

### The setup command

The setup command, `/idea-to-code:setup`, sets up a repo. It runs each
step of the setup that an agent can run, asks each choice of the project as one question per
message, and writes the answers to `i2c.yaml` at the root of the repo
([The repo's own files](#the-repos-own-files)). It asks before a step that changes the machine,
migrates an `i2c.yaml` of an older version, and makes no commit.

Setup can run again at any time. A run in a current repo changes nothing: it shows the values
that the repo holds, and it changes a choice only when the owner names it. The form of `i2c.yaml`
is not final: a new version may stop the step commands until setup has run.

`i2c.yaml` holds a `version`, a whole number that starts at 1. Each later change to what setup
writes into a repo raises it. A file with no version is the form from before. At the start of each
step command, the check script reads the version:

- A file from before the version, or one that is too old to work, stops the step command with one
  finding that names the setup command.
- A file that is behind the plugin and still works gives one line that starts with `news:`, and the
  step command goes on. The line names the setup command, which migrates the file.
- A file that is ahead of the plugin stops the step command, and the finding names the update of
  the plugin. No key is checked.

A *migration* takes a repo from the version that its `i2c.yaml` holds to the current version. The
setup command runs the migration program, `skills/setup/migrate_config.py`, and follows the
migration guide, [`skills/setup/MIGRATE.md`](../../skills/setup/MIGRATE.md). The program moves each
key that is the same in every repo, applies one step for each version up to the current one, writes
the whole file or nothing, and changes nothing on a second run. For a file of version 1, 2, 3, 4, 5, 6 or 7 whose keys
already have the form of version 8 (the steps to versions 2 to 8 change no key of a file that exists) it changes only the
number on the line of the version. It exits 0 when the file is current or migrated, 1 when
it cannot migrate the file (no valid YAML, a file ahead of the plugin, a key that the old form did
not know, an old file that misses a switch of `parts`, a given value of the wrong kind, a new file
that would fail the check script, an `openspec/` folder that holds a change or a spec when
`--kind workspace` runs without `--keep-openspec`, or a wrong call), 2 when the folder holds no
`i2c.yaml`, and 3 when it needs a value that only the owner knows, or when the cleanup list is not
empty and `--yes` is missing (`needs: --yes`): it writes nothing and prints each key or the list
that it needs, and the session asks and runs it again with the answers. It prints each old key with its new
key, each value that has no new home, and each comment that it did not keep. The guide holds one
section for each version: why the version exists, what the program does, what the session asks the
owner, and what the session changes in the other files that setup wrote, such as the copy of the
example OpenSpec config. The session asks only what the program cannot know.

A step command stops in a repo with no `i2c.yaml`, and names the setup command. The flow needs
`python3` with the YAML parser PyYAML, because each step command runs the check script of
`i2c.yaml` at its start.

A repo set up before `i2c.yaml` holds rules, commands and gate lines in the *old places*: rules
sections in the repo guide or in a rules file, and lines in the `context:` of
`openspec/config.yaml`. Setup and the idea command convert such a repo
([`skills/setup/CONVERT.md`](../../skills/setup/CONVERT.md)): they move each value into `i2c.yaml`,
remove the old lines, make no commit, and name each changed file. Build, verify, ship and a method
skill that runs outside a step command stop there, and name the setup command.

### Setting up a workspace

A *workspace* is a folder that holds the checkouts of several repos, each with its own git history,
and no product code of its own. It may be a git repo or a plain folder. A git repo with no child repo
whose `i2c.yaml` holds the block `workspace` stays a workspace when the owner answers workspace to
the question on its kind. Setup names the kind of a folder first, before any question and any write;
a *child repo* is an immediate child folder that is a git repo. The kind of a folder is named in
[`SKILL.md`](../../skills/setup/SKILL.md) of the setup skill, by these rules:

- A folder whose `i2c.yaml` holds the block `workspace` is a workspace, with no question, except a
  git repo with no child repo: that folder gets one question, workspace or repo, before any write,
  and on repo, setup converts it with `--kind repo` (below).
- A folder that is no git repo and holds child repos is a workspace after one question that
  confirms it. A folder that is no git repo and holds none stops setup.
- A git repo with child repos gets one question, workspace or repo, before any write.
- Any other git repo is a repo, with no question.

The steps of a setup in a workspace, the path of a workspace, stand in
[`WORKSPACE.md`](../../skills/setup/WORKSPACE.md) of the setup skill.

In a workspace, setup asks four questions in place of the questions of a repo: Plannotator
(`global.plannotator`), the autonomy (`global.autonomy`), the OpenSpec store
(`workspace.openspec_store`, which offers none and recommends a child folder that is an OpenSpec
store when it finds one) and the tracker (`workspace.tracker`, the repo of the issues as
`owner/repo`, which offers none and recommends the place that the `repo.tracker` of the child repos
names when they all name one place, else none; an answer writes `kind: issues` and the `place`). A workspace gets no gate, command, rule or place of a repo. Setup writes
only these files there, and makes no commit:

- `i2c.yaml` with `version`, `global` and `workspace`, and no `repo`;
- the two sections of [`examples/workspace-guide.md`](../../examples/workspace-guide.md) in
  `AGENTS.md` (`## Workspace`, with a table that holds one row for each child repo, and
  `## Shared terms and decisions`); a section of the same heading that the guide holds already is
  the owner's and stays;
- the line `@AGENTS.md` in `CLAUDE.md`;
- the plugin in `.claude/settings.json`.

Setup writes no block `repo`, no `openspec/` folder, no generated OpenSpec skill, and no build line
or verify line in a workspace. At its end it names each child repo that holds no `i2c.yaml` and the
command to run there, `/idea-to-code:setup`. A repo below a workspace that names a store gets that
store as the recommended answer of its own question on `repo.openspec_store`, and the answer goes
into the repo's own file, so that a lone clone knows its store. Its question on `repo.tracker` likewise recommends the `workspace.tracker` of the workspace. A rule that must hold in a child
repo stands in the skills and in the config files, not only in the workspace guide, because a child
repo in `agy` never reads a guide above its git root.

An earlier setup treated a workspace as one repo and wrote into it what a repo needs: the block
`repo`, `openspec/`, the generated OpenSpec skills with their links, and the build line and the
verify line of the guide. Setup converts such a folder, with one list and one yes, by the migration
program with `--kind workspace`: `--dry-run` lists each item and changes no byte, and nothing goes
without `--yes`. The program leaves `.claude/settings.json`, the line `@AGENTS.md` and the section
`## Text rules` as they are. An `openspec/` folder that holds a change or a spec is refused with
exit 1 unless `--keep-openspec` keeps it. The mirror is `--kind repo`, for a folder that setup set
up as a workspace and that is a repo (setup asks the kind of such a folder, then runs the trial
run, shows the whole list, asks one yes, and runs with `--yes` only after it): it turns the
workspace file into a repo file with the switches of a repo at the defaults of `examples/i2c.yaml`
(and `workspace.openspec_store` becomes `repo.openspec_store`, `workspace.tracker` becomes `repo.tracker`), and lists the two sections of the
workspace guide for removal; a section of the same heading that lacks a line of the example file is
the owner's and stays.

### Install, repo setup and update

Each harness gets the plugin and the repo files in its own way. People install from the branch
`stable`, which holds only released versions; a tester installs from `main`. The step-by-step
commands are in the root [`README.md`](../../README.md#set-up).

| | Claude Code | `agy` |
| --- | --- | --- |
| Install | Each person installs the plugin once, with `/plugin` in a session or `claude plugin` in a shell, from the marketplace `emil-jacero/idea-to-code#stable`. | Each person installs the plugin once with `agy plugin install` of the `/tree/stable` URL. The install is global, for every repo. |
| Repo setup | Each repo names the plugin in `.claude/settings.json`, with the `ref` `stable`. Where the repo guide is `AGENTS.md`, a `CLAUDE.md` holds the one line `@AGENTS.md`. | A repo names nothing and has no per-repo file; `agy` reads `AGENTS.md` directly. |
| Update | `claude plugin update` gets the newest release on `stable`. To move from an install made before `stable`, remove the marketplace and add it again with `#stable`. | Uninstall the plugin and install it again from `stable`. To move from an earlier install, uninstall it and install from the `/tree/stable` URL. |

### OpenSpec

The repo pins one OpenSpec version and fails its check command if the installed version differs.
Outside CI, `openspec update` prints an upgrade command (OpenSpec 2.1.0) that agents never run.
The pinned binary reaches the shell through direnv (`.envrc` with `PATH_add`): starting Claude
Code or `agy` from a direnv-loaded shell puts the pin on the PATH in both tools, with no
session-start hook.

`openspec/config.yaml` holds the schema, `references:` (with an enhancement store), `context:`,
artifact `rules:` (`design` asks for `## Slices`, `tasks` asks for one task section per slice,
`proposal` asks for `## User stories` where used), and `operations:` guidance (worded so that it
does not clash with slice commits). Config text points only inside the repo; see
[`examples/openspec-config.yaml`](../../examples/openspec-config.yaml).

A repo that was set up before the seam map existed gets the four sections of a design with no
change of its config: the write stage writes the Seam map, the Interface sheet, the Libraries and
the Docs before `## Slices` in every repo, whatever its `design` rule says
([The four sections of a design](idea.md#the-four-sections-of-a-design)). The migration of
that repo's `i2c.yaml` to version 2 shows the owner the four changed rules of the copied OpenSpec
config, and the migration to version 3 shows the two rules that name the field `Evidence:` (the
design rule on the Slices section and the tasks rule on a change with no Slices section). The
migration to version 4 changes no key of a file that exists; its only other work is the cleanup of
a folder that an earlier setup set up as the wrong kind
([Setting up a workspace](#setting-up-a-workspace)). The migration to version 5 changes no key of a
file that exists: it adds none of the four keys of version 5, and the owner adds one where the repo
has the part. The migration to version 6 changes no key of a file that exists either: it adds no
`workspace.tracker`, and the owner adds one where the workspace has a tracker. The migration to version 7 changes no key of a file that exists either: it adds none of
the four keys of verify, and the session asks the owner three questions, one for each of the three new commands, with
none as an answer, and writes a key only for a command that the owner names (it recommends a command that the repo
already shows); the session removes from `openspec/verify.md` the
two checks that the older template wrote, the code review and the check for unasked work, because verify runs both with
readers of their own. With `--kind
workspace` it moves a `repo.tracker` to `workspace.tracker`, and with `--kind repo` the reverse. The migration to version 8 changes no key of a file that exists
either: it adds no `global.capture`, and the owner adds it where a proposal should not wait for a confirmation.

A *config check* in the repo's [check command](#the-repos-own-files) refuses an unparseable
config, an unknown artifact key under `rules`, or a rule that is not plain text (`openspec
validate` does not replace it).

Three OpenSpec tool facts govern the setup:

- `operations` accepts only `apply` and `archive` (`operations.verify` is dropped; OpenSpec 1.17.0
  and 2.1.0).
- `openspec instructions apply --json` carries `context`, `contextFiles` and the apply guidance
  (generated verify runs it too; the build gives `context` and `contextFiles` to each writer); `rules` reach only each artifact's own instructions (OpenSpec 1.17.0 and 2.1.0).
- `openspec update` writes the generated skills under `.agents/skills/` and links them into the
  agent's skill folder, wiping hand edits (OpenSpec 2.1.0). Never hand-edit a generated skill;
  commit `.agents/skills/` and its links so that a lone clone works.

### Steering verify

The repo owns `openspec/verify.md` ([The verify rules file](verify.md#the-verify-rules-file);
example in [`examples/verify.md`](../../examples/verify.md)). Because OpenSpec's generated verify
skill does not name it (and `context:` can be truncated), the repo guide holds this fixed guard
line:

```text
A verify run on an OpenSpec change also applies `openspec/verify.md`, because the generated verify skill does not name that file.
```

> [!NOTE]
> **Open:** OpenSpec's workflow list is set per machine. On a machine whose list lacks verify,
> `openspec update` deletes the verify skill (OpenSpec 2.1.0), and the verify command stops.
> Until decided, the profile records how the project manages the workflow list.

OpenSpec's default `core` profile writes only six skills (it leaves out `openspec-new-change`,
`openspec-continue-change` and `openspec-verify-change`); the root
[`README.md`](../../README.md#set-up) sets the custom profile with all twelve workflows before
`openspec init` (checked on OpenSpec 2.1.1).

### Steering the build

`/idea-to-code:build <change>` (typed, or loaded on a request in words or a go-ahead) runs the
choice of the change, the plan gate and the branch pick-up before `slice-build`. No step command is
locked. Setup deletes `openspec-apply-change`, which runs a task loop without tests first, from
the repo; as a backup, the repo guide holds this fixed guard line (mirrored in `operations.apply`):

```text
A request in words to build, apply or implement an OpenSpec change, or to work through its tasks, loads `idea-to-code:build` and never `openspec-apply-change`.
```

### The repo's own files

The repo also carries:

- the repo guide (`AGENTS.md`, else `CLAUDE.md`; for Claude Code, add a `CLAUDE.md` with the one
  line `@AGENTS.md` when the guide is `AGENTS.md`, while `agy` reads `AGENTS.md` directly);
- `i2c.yaml`, the *project config*: a `version` and two kinds of block. The block `global` holds
  the choices that a workspace file may state for each repo: Plannotator, the compaction hooks, the
  [autonomy](../../skills/grilling/AUTONOMY.md), the models and what the capture of the log does
  with a proposal ([The capture key](#the-capture-key)). The block `repo` holds the choices
  of one repo: the specs and side-step switches, the places (glossary, ADR folder, OpenSpec store,
  tracker), the owner gates (`repo.gates`), the commands (`repo.commands`), the settings of verify
  (`repo.verify`) and the rules of the
  project (`repo.rules`: commit, release, pull request, merge, decision records, written
  standards). A file holds exactly one of `repo` and `workspace`. The block `workspace` is for the
  folder that holds the main checkouts of several repos, and holds two optional keys,
  `workspace.openspec_store` and `workspace.tracker`
  ([Many repos in one workspace](optional-parts.md#many-repos-in-one-workspace)). A key that names
  a place or a command is the switch of its part: a present key means that the repo has the part,
  and an absent key means that it has none. An absent key of any other kind uses the skill
  default. Example with every key: [`examples/i2c.yaml`](../../examples/i2c.yaml);
- the `## Text rules` section of the repo guide (`Attribution:`, `Mentions:`), which stays there
  because a harness loads only the repo guide at session start. The value `none` is refused on
  `Mentions:`, `repo.rules.release.tags` and `repo.rules.release.publishing` (their defaults are bans), and
  the owner is asked to write a rule, remove the point, or stop. Template:
  [`examples/project-rules.md`](../../examples/project-rules.md);
- written standards (read by the code review of verify, [Stage 3: Reading checks](verify.md#stage-3-reading-checks));
- a *check command* (`repo.commands.check`, run by `commit` before every commit that is not a tests
  commit) and a test command (`repo.commands.test`);
- where the repo runs the tests of a slice by their own list, `repo.commands.test_scope`: the command
  as a list of words (`command`) and how it takes a test (`each`: `path` or `folder`). Without the
  key, a slice runs the whole suite;
- where the repo has the part, the three commands of verify, each optional: `repo.commands.coverage`, a coverage
  tool, and `repo.commands.planted_bugs`, a planted-bug (mutation) tool, whose output the reader of the leads judges, and
  `repo.commands.doc_examples`, which runs the examples that the docs hold. Each is a command as text that is not
  empty, and an absent key turns its step off. The runner gives a lead tool the merge base as its last argument.
  `repo.verify.full_pass_at` is a whole number of 1 or more: a later pass of verify reads the whole diff again when the
  last full pass recorded at least that many findings of the change (3 when absent). Setup asks for the three
  commands and offers none as an answer; the owner adds `full_pass_at` when 3 does not fit
  ([Phase 3: Verify](verify.md#passes-finding-records-and-the-debt-log));
- where the repo has a property-based test tool, `repo.property_tool`, its name;
- where used, a *test strategy document* (`repo.test_strategy`, the path of the document), described
  below;
- where a topic of Program design is off, the switches of `repo.program_design`
  ([Switches for the topics of Program design](optional-parts.md#switches-for-the-topics-of-program-design));
- where used, a glossary and an ADR folder or a decision home
  ([Glossary and decision records](idea.md#glossary-and-decision-records)).

### The capture key

The key `global.capture.proposals` sets what a proposal of the log does ([The
log](README.md#the-log)). The proposer, `context-propose`, asks a model for the records that no one
wrote. It has three values:

| Value | Effect |
| --- | --- |
| `confirm` | A proposal is a `proposal` record that waits for the batch at the end of a phase, where the owner keeps it or drops it. The default, also with no key. |
| `direct` | The proposer writes the record of the proposed type itself, by `model`, and it counts at once. A candidate of the type `unsure` stays a proposal. |
| `off` | The proposer writes nothing, and the hook does not call it. |

The block is `global: capture: proposals: <value>`; it takes no other key. A workspace file may state
it for each repo, and a value in it wins over the file of the repo, as for the autonomy
([Many repos in one workspace](optional-parts.md#many-repos-in-one-workspace)). Write `off` in
quotes: an unquoted `off` is read as false by YAML. The config version that holds the key is 8: a file
of version 7 is migrated by `idea-to-code:setup`, which changes only the line of the version
([Install, repo setup and update](#install-repo-setup-and-update)).

### The test strategy document

The *test strategy document* says how the repo is tested: its kinds of test, its outside systems with
their stand-ins, what it leaves untested, and the criteria of its own for a critical behaviour (the
four sections of the template, [`examples/test-strategy.md`](../../examples/test-strategy.md)). The
setup command offers to draft it ([`skills/setup/STRATEGY.md`](../../skills/setup/STRATEGY.md)): it
names the kind of the repo from its files, reads the worked example of each kind that fits
([`examples/test-strategy/`](../../examples/test-strategy/)) and the test folders, the fakes and the
outside systems of the repo, and fills the template. Each line of the draft names its source file,
and a line with no source file stays out. The owner approves the draft, and may change its proposed
path, `docs/test-strategy.md`, or correct it. Only on the approval does setup write the document and
`repo.test_strategy` with its path. A repo whose owner declines has neither. The Idea phase and the
test writer read the document
([The gaps of the test strategy document](idea.md#the-gaps-of-the-test-strategy-document)).

### The kit

The *kit* is what a repo carries or names so that the whole flow runs in a lone clone:

- the kit skills ([The skills](#the-skills)), the four step commands and the setup command,
  installed through the `idea-to-code` plugin
  ([Install, repo setup and update](#install-repo-setup-and-update));
- `openspec/verify.md` with the verify guard line ([Steering verify](#steering-verify)), and the
  build guard line ([Steering the build](#steering-the-build));
- the config check script ([OpenSpec](#openspec)), plus optional check scripts
  ([Stage 3: Tests first](build.md#stage-3-tests-first)) and an optional *text hook* that blocks
  commit or pull request text that breaks a rule.

Each step command adds what the flow needs at its phase. The four step commands and the setup command ship in the plugin: `/idea-to-code:idea`, `/idea-to-code:build`,
`/idea-to-code:verify`, `/idea-to-code:ship` and `/idea-to-code:setup`. A repo carries no command
file. A step command is always written in full, because Claude Code has a command of its own named
`verify`.

## The skills

The skills hold the exact rules that agents run (the method and the defaults). In the Origin column: *adapted* means adapted from Matt Pocock's AI Hero skills; *own*
means written for this flow; *OpenSpec* means generated by OpenSpec; *upstream, not shipped* means
installed from
[upstream](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/improve-codebase-architecture).

| Skill | Job | Phase | Origin |
| --- | --- | --- | --- |
| `grilling` | Runs the grill; holds the question form. | idea, every stop | adapted |
| `research` | Settles a fact from primary sources, in a cited note. | idea, side step | adapted |
| `prototype` | Settles a design question with throwaway code. | idea, side step | adapted |
| `domain-modeling` | Writes a term or a decision record, from a ticked box of a card in the Idea phase and on the owner's yes elsewhere. | idea | adapted |
| `codebase-design` | A reference: the words for deep modules and seams; loaded before the first block of the interface sheet. | idea, build | adapted |
| `slice-build` | Builds a change slice by slice, tests first; runs the fix round, which Ship also runs for a finding of the check `host_check`, and the merge round for a finding of the check `merge`; holds the ship tool. | build, verify, ship | own |
| `tdd` | The rules for good tests and the red-green loop. | build, outside a change | adapted |
| `diagnosing-bugs` | A diagnosis loop for hard bugs and performance regressions. | build, a bug | adapted |
| `commit` | The rules for every commit. | every commit | own |
| `code-review` | Reviews the diff against written standards and smells. | verify, outside a change | adapted |
| `pr` | Writes the pull request body and the breaking footer. | ship | adapted |
| `owner-gate` | Applies the two owner gates, and records the outcome. | idea to ship, with owner gates | own |
| `context` | Records the questions, decisions, answers and events of a run in its log, and turns the old ledger of a run at work into a log. | idea to ship | own |
| `library-check` | Fetches the public facts of a library and writes its library sheet. | idea, side step | own |
| `improve-codebase-architecture` | Finds modules to deepen. | before idea | upstream, not shipped |
| The four step commands | Start idea, build, verify and ship. | idea to ship | own |
| `worker` | Rules of a worker session. | idea to ship | own |
| `chief-of-staff` | Starts a worker session for each request it hands out. | before idea | own |
| The setup command | Sets up a repo, and writes the choices of the project to `i2c.yaml`. | before idea | own |
| OpenSpec's generated skills | Explore; write, check and archive the change files. | idea, verify, ship | OpenSpec |

OpenSpec's generated skills on the path are `openspec-explore`, `openspec-propose`,
`openspec-verify-change`, `openspec-archive-change` and `openspec-sync-specs`. Setup deletes the
seven other generated skills from the repo (`openspec-apply-change`, `openspec-ff-change`,
`openspec-onboard`, `openspec-bulk-archive-change`, `openspec-new-change`,
`openspec-continue-change`, `openspec-update-change`) after each `openspec init` and `openspec
update`, and lists them at its end. `check_config.py` warns, and still passes, when one is back.

The kit skills are `slice-build` and the skills it loads (`tdd`, `grilling`, `commit`,
`diagnosing-bugs`, `codebase-design`, `owner-gate`, `code-review`, `domain-modeling`, `pr`,
`prototype`, `research`). `improve-codebase-architecture` is installed from upstream if wanted.

The plugin `idea-to-code` holds seventeen method skills, four step commands and the setup command
([The kit](#the-kit), [The kit in every repo](optional-parts.md#the-kit-in-every-repo)). In the
plugin, a skill's full name starts with the plugin's name, for example `idea-to-code:commit`. These
documents use the short names. With the plugin, a short skill name in prose means the plugin's
skill. An instruction to load a skill then uses the full name, `idea-to-code:<skill>`. Claude Code
ships a skill of its own named `code-review`, so the short name `code-review` loads that skill and
not the plugin's. Claude Code also ships skills of its own named `verify`, `commit` and `pr`
(checked on Claude Code 2.1.331), so those short names load Claude Code's skill in the same way.

Local replacements for upstream skills: `implement` becomes `slice-build`; `grill-with-docs`
becomes `grilling` and `domain-modeling`; `wayfinder` becomes an enhancement store entry where
used; `triage` is removed; `retro` is not part of the path.

### Credit and licence duties

Most skills come from Matt Pocock's AI Hero skills,
[github.com/mattpocock/skills](https://github.com/mattpocock/skills). OpenSpec is the npm package
`@fission-ai/openspec`. The plugin (and any manual copy of the skill files) keeps three duties:

- keep the full upstream MIT licence text in the licence file;
- name the upstream source and commit in [`skills/CREDITS.md`](../../skills/CREDITS.md);
- record every local change in the credits table, so that upstream updates can be merged by hand.

Any skill that copies a third-party part carries its own credits file and licence (`pr` carries the
HumanLayer MIT licence beside the upstream licence).

## The project's profile

A profile holds one project's answers while it adopts the flow: the chosen optional parts, names,
commands, paths, the merge rule, the handling of Open points, the build state, and a decision log.
A new project copies [the profile template](../../profiles/TEMPLATE.md) into its repo and answers
it.

A profile is a temporary plan, not a lasting file: every answer goes into the repo files that
skills read (`i2c.yaml`, the repo guide, the OpenSpec config), no skill reads the profile, and
the project deletes it once the adoption is complete.
