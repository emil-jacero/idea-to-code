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
the whole file or nothing, and changes nothing on a second run. For a file of version 1, 2 or 3 whose keys
already have the form of version 4 (the steps to versions 2, 3 and 4 change no key of a file that exists) it changes only the
number on the line of the version. It exits 0 when the file is current or migrated, 1 when
it cannot migrate the file (no valid YAML, a file ahead of the plugin, a key that the old form did
not know, an old file that misses a switch of `parts`, a given value of the wrong kind, a new file
that would fail the check script, or a wrong call), 2 when the folder holds no `i2c.yaml`, and 3
when it needs a value that only the owner knows: it writes nothing and prints each key that it
needs, and the session asks and runs it again with the answers. It prints each old key with its new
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
remove the old lines, make no commit, and name each changed file. Build, verify and a method
skill that runs outside a step command stop there, and name the setup command.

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
design rule on the Slices section and the tasks rule on a change with no Slices section).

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
  [autonomy](../../skills/grilling/AUTONOMY.md) and the models. The block `repo` holds the choices
  of one repo: the specs and side-step switches, the places (glossary, ADR folder, OpenSpec store,
  tracker), the owner gates (`repo.gates`), the commands (`repo.commands`) and the rules of the
  project (`repo.rules`: commit, release, pull request, merge, decision records, written
  standards). A file holds exactly one of `repo` and `workspace`. The block `workspace` is for the
  folder that holds the main checkouts of several repos
  ([Many repos in one workspace](optional-parts.md#many-repos-in-one-workspace)). A key that names
  a place or a command is the switch of its part: a present key means that the repo has the part,
  and an absent key means that it has none. An absent key of any other kind uses the skill
  default. Example with every key: [`examples/i2c.yaml`](../../examples/i2c.yaml);
- the `## Text rules` section of the repo guide (`Attribution:`, `Mentions:`), which stays there
  because a harness loads only the repo guide at session start. The value `none` is refused on
  `Mentions:`, `repo.rules.release.tags` and `repo.rules.release.publishing` (their defaults are bans), and
  the owner is asked to write a rule, remove the point, or stop. Template:
  [`examples/project-rules.md`](../../examples/project-rules.md);
- written standards ([The verify rules file](verify.md#the-verify-rules-file));
- a *check command* (`repo.commands.check`, run by `commit` before every commit that is not a tests
  commit) and a test command (`repo.commands.test`);
- where used, a glossary and an ADR folder or a decision home
  ([Glossary and decision records](idea.md#glossary-and-decision-records)).

### The kit

The *kit* is what a repo carries or names so that the whole flow runs in a lone clone:

- the kit skills ([The skills](#the-skills)), the three step commands and the setup command,
  installed through the `idea-to-code` plugin
  ([Install, repo setup and update](#install-repo-setup-and-update));
- `openspec/verify.md` with the verify guard line ([Steering verify](#steering-verify)), and the
  build guard line ([Steering the build](#steering-the-build));
- the config check script ([OpenSpec](#openspec)), plus optional check scripts
  ([Stage 3: Tests first](build.md#stage-3-tests-first)) and an optional *text hook* that blocks
  commit or pull request text that breaks a rule.

Each step command adds what the flow needs at its phase. The three step commands and the setup command ship in the plugin: `/idea-to-code:idea`, `/idea-to-code:build`,
`/idea-to-code:verify` and `/idea-to-code:setup`. A repo carries no command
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
| `domain-modeling` | Writes a term or a decision record, on the owner's yes. | idea | adapted |
| `codebase-design` | A reference: the words for deep modules and seams; loaded before the first block of the interface sheet. | idea, build | adapted |
| `slice-build` | Builds a change slice by slice, tests first; runs the fix round. | build, verify | own |
| `tdd` | The rules for good tests and the red-green loop. | build, outside a change | adapted |
| `diagnosing-bugs` | A diagnosis loop for hard bugs and performance regressions. | build, a bug | adapted |
| `commit` | The rules for every commit. | every commit | own |
| `code-review` | Reviews the diff against written standards and smells. | verify, outside a change | adapted |
| `pr` | Writes the pull request body and the breaking footer. | ship | adapted |
| `owner-gate` | Applies the two owner gates, and records the outcome. | idea to ship, with owner gates | own |
| `library-check` | Fetches the public facts of a library and writes its library sheet. | idea, side step | own |
| `improve-codebase-architecture` | Finds modules to deepen. | before idea | upstream, not shipped |
| The three step commands | Start idea, build and verify. | idea to verify | own |
| `worker` | Rules of a worker session. | idea to verify | own |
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

The plugin `idea-to-code` holds fifteen method skills, three step commands and the setup command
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
