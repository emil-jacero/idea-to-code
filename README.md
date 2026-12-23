# Idea to Code

Idea to Code takes an idea to merged code with a coding agent in four phases. The flow, its
eighteen method skills, four step commands and the setup command ship as one plugin,
`idea-to-code`, for Claude Code and for the Google Antigravity CLI (`agy`).

![The four-phase path from an idea to main](diagrams/the-path-overview.svg)

*Solid `OWNER` chips mark routine owner phases; dashed `OWNER` chips mark conditional involvement (gates when criteria trigger, phase start, or exception stops).*

**Core rules.**

- **The owner decides.** The Idea phase asks the owner its questions ([how it asks](docs/reference/README.md#how-the-agent-asks-a-question)) and writes no change until its grill ends. The owner
  reviews the plan gate after the Idea phase when its criteria trigger, and the result gate at the
  final review of Ship, for every change (unless turned off).
- **Thin slices, tests first and locked.** Build delivers one vertical slice at a time, commits
  failing tests first, and locks every test file against edits outside a tests commit.
- **Fresh-session verify.** Verify runs without the context that wrote the code: the session that runs it starts sub-agents that run the checks, in a fresh session at `step` and in the session that built at `run`.
  It runs mechanical checks and reading checks in sub-agents, records each finding, and allows up to three fix rounds before
  Ship.

**Read the flow.**

| Document | What it is |
| --- | --- |
| [workflow.html](workflow.html) | A walkthrough of one change, phase by phase, as an interactive page. Read it on the site, `https://emil-jacero.github.io/idea-to-code/`, or open the file in a browser. It loads fonts from Google Fonts and falls back to system fonts when offline. |
| [docs/reference/README.md](docs/reference/README.md) | Full normative reference in plain Markdown: the overview and its reading map, then one document per phase and one per other topic. Every rule lives there. |

Set up a repo once with `/idea-to-code:setup`. Then start each phase with its command:
`/idea-to-code:idea`, `/idea-to-code:build`, `/idea-to-code:verify`, `/idea-to-code:ship`.

## Set up

**What it needs.** Claude Code with plugin support (checked on Claude Code 2.1.331) or `agy`
(checked on `agy` 1.5.24), OpenSpec 2.x (checked on OpenSpec 2.1.1), git (checked on git
2.56.0), and `python3` with the YAML parser PyYAML, which the check script of `i2c.yaml` needs.

Plannotator is a choice of setup (`/idea-to-code:setup plannotator`), not a requirement of the plugin. The hosted platform below runs a pinned Plannotator in its images and needs more tools: see [platform/README.md](platform/README.md).

### Run it hosted

idea-to-code can run hosted on Kubernetes, as one person's install: one gVisor sandbox per run on
Substrate, a hub Plannotator Inbox that shows the threads of every run, and a management UI that
starts runs. Everything a person reaches is reached only over your own tailnet; each sandbox's start server is reached only by Substrate's router inside the cluster. It runs on Hetzner Cloud with
Talos, from this repo, one config file and one secrets file. [platform/README.md](platform/README.md) tells how to
deploy an install.

### Install the plugin

Each person installs the plugin by hand, once. Install from the branch `stable`: it holds only
released versions. The branch `main` holds work in progress; a tester installs from it, with
`emil-jacero/idea-to-code#main` in Claude Code or `https://github.com/emil-jacero/idea-to-code/tree/main`
in `agy`.

In **Claude Code**, add the marketplace and install the plugin from a session:

```text
/plugin marketplace add emil-jacero/idea-to-code#stable
/plugin install idea-to-code@idea-to-code
```

Or from a shell, with no session open:

```bash
claude plugin marketplace add emil-jacero/idea-to-code#stable
claude plugin install idea-to-code@idea-to-code
```

After the install, start a new session or run `/reload-plugins`.

<details>
<summary>Claude Code install scopes</summary>

In a session, `/plugin install` opens the plugin details so you can choose a scope: for you in
every project, for this repo, or for you in this repo only. From a shell, the install is for you
in every project unless you pass `--scope project` or `--scope local`.

</details>

In **`agy`**, install the plugin from a shell:

```bash
agy plugin install https://github.com/emil-jacero/idea-to-code/tree/stable
```

The install is global: it covers every repo, and `agy` has no per-repo scope. `agy plugin list`
shows `idea-to-code` as enabled. Start a new session to see the skills.

### Set up a repo

Set up each repo with the setup command, the same in both harnesses. Open a session in the repo
root and run:

```text
/idea-to-code:setup
```

Setup finds what the repo holds and runs each step that is missing: `openspec init` with the
tools of the harness (`claude`, `antigravity-cli` or both), `openspec/config.yaml` from
[`examples/openspec-config.yaml`](examples/openspec-config.yaml), the build line in the repo
guide, and for Claude Code the `.claude/settings.json` of
[Name the plugin in a repo](#name-the-plugin-in-a-repo). It then asks each choice of the project,
one question per message, and writes the answers to `i2c.yaml` at the root of the repo. Setup
makes no commit: at its end it lists each file that it wrote or changed, and you commit them, so
that a lone clone works. Run it again to change one choice: `/idea-to-code:setup plannotator`
goes to that choice. Setup also migrates an `i2c.yaml` of an older version to the current form: it moves each old key to its place, and asks about a value that it cannot move. In a workspace, a folder that holds the checkouts of several repos (or a git repo with no child repo whose workspace file the owner confirms), setup asks four questions (Plannotator, the autonomy, the OpenSpec store and the tracker) and writes only the workspace file, two sections of the guide, the `CLAUDE.md` line and the plugin; it also removes, after one yes, what an earlier setup wrote there as if the folder were one repo ([Setting up a workspace](docs/reference/setup.md#setting-up-a-workspace)).

<details>
<summary>What setup asks before it changes the machine</summary>

Three steps change the machine, and not only the repo. Setup shows their lines and waits for your
yes. On a no, it names the lines for you to run, and stops:

- the install of OpenSpec 2.x, the npm package `@fission-ai/openspec`
  (`npm install -g @fission-ai/openspec`);
- the two lines that set OpenSpec's custom profile, `openspec config set profile custom` and the
  line of the workflows. OpenSpec's default profile writes only six skills, and verify stops
  without `openspec-verify-change`. The lines change the global config of OpenSpec on this
  machine, and a machine whose profile is `core` deletes the verify skill on `openspec update`
  (checked on OpenSpec 2.1.1);
- the install of PyYAML, the YAML parser of the check script.

OpenSpec prints a note that it collects anonymous usage stats. To opt out, set
`OPENSPEC_TELEMETRY=0`. Where the repo pins a version, put the pinned binary on the PATH with
direnv ([OpenSpec](docs/reference/setup.md#openspec) in the flow), and start the agent tool from a shell
where direnv has loaded it.

</details>

<details>
<summary>What the repo holds after setup</summary>

- `i2c.yaml`: the choices of the project: `global` (Plannotator, the autonomy, the models) and
  `repo` (the places, the owner gates, the commands and the rules of the project). [`examples/i2c.yaml`](examples/i2c.yaml) shows every key with its
  default. A step command stops in a repo with no `i2c.yaml`, and names `/idea-to-code:setup`.
- The `## Text rules` section of the repo guide, with the `Attribution:` and `Mentions:` points
  ([`examples/project-rules.md`](examples/project-rules.md)).
- The build line in the repo guide (`AGENTS.md`, else `CLAUDE.md`):

  ```text
  A request in words to build, apply or implement an OpenSpec change, or to work through its tasks, loads `idea-to-code:build` and never `openspec-apply-change`.
  ```

- Where the repo keeps verify rules, `openspec/verify.md` from
  [`examples/verify.md`](examples/verify.md), and the verify line in the repo guide:

  ```text
  A verify run on an OpenSpec change also applies `openspec/verify.md`, because the generated verify skill does not name that file.
  ```

  A repo that wants no verify rules of its own has neither; verify then runs its other checks with the readers, on every pass.
- The repo guide that the harness loads. Claude Code loads `CLAUDE.md` at session start. Where the
  repo guide is `AGENTS.md`, add a `CLAUDE.md` that holds the one line `@AGENTS.md`, so that the
  guide binds a session that loaded no skill. `agy` loads `AGENTS.md` at session start and not
  `CLAUDE.md`, so a repo used with `agy` keeps its repo guide in `AGENTS.md`.
- The five generated OpenSpec skills that the flow loads (`openspec-explore`, `openspec-propose`,
  `openspec-verify-change`, `openspec-archive-change`, `openspec-sync-specs`) under
  `.agents/skills/`, with links under `.claude/skills/` when Claude Code is enabled. Setup deletes
  the other seven in the repo, after each `openspec init` and `openspec update`; other repos and
  the global workflow list stay as they are. `check_config.py` warns when one is back.

A repo set up before `i2c.yaml` holds its rules, commands and gate lines in the old places: rules
sections in the repo guide or a rules file, and lines in the `context:` block of
`openspec/config.yaml`. Setup and idea move each value into `i2c.yaml`, remove the
old lines and make no commit. Build, verify and ship stop there and name `/idea-to-code:setup`.

</details>

Read [Setting up a project](docs/reference/setup.md) for the other parts of the kit, then copy
`profiles/TEMPLATE.md` into the project's own repo to record its answers.

### Name the plugin in a repo

In Claude Code, each repo names the marketplace and the plugin in its `.claude/settings.json`,
and commits that file. `agy` has no per-repo setting, so a repo names nothing for it:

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

Claude Code registers the marketplace after a person trusts the repo folder. The file turns the
plugin on, but it does not install it. Each person still installs the plugin by hand, once in
each clone (or once globally with `--scope user`):

```bash
claude plugin install idea-to-code@idea-to-code --scope project
```

Repo files that tell an agent to load a skill (`openspec/config.yaml` and `openspec/verify.md`)
use the full name of the skill.

### Update the plugin

In **Claude Code**, auto-update is off for this marketplace until a person turns it on. Run the
first command in a session or the second in a shell, then start a new session or run
`/reload-plugins`:

```text
/plugin marketplace update idea-to-code
claude plugin update idea-to-code@idea-to-code
```

<details>
<summary>Auto-update and version bumps</summary>

To turn auto-update on in Claude Code, run `/plugin`, go to the Marketplaces tab, select
`idea-to-code` and turn auto-update on. A person gets a new copy only when the `version` in
`.claude-plugin/plugin.json` changes. Each release of this repo changes that string in both
plugin manifests.

</details>

**`agy`** 1.5.24 has no update command. To get a new version, uninstall the plugin and install it
again:

```bash
agy plugin uninstall idea-to-code
agy plugin install https://github.com/emil-jacero/idea-to-code/tree/stable
```

**Move to `stable`.** A person who added the marketplace or installed the plugin before `stable`
existed still gets `main`. In Claude Code, remove the marketplace, add it again from `stable` and
install the plugin again:

```bash
claude plugin marketplace remove idea-to-code
claude plugin marketplace add emil-jacero/idea-to-code#stable
claude plugin install idea-to-code@idea-to-code
```

In `agy`, uninstall the plugin and install it from `stable`:

```bash
agy plugin uninstall idea-to-code
agy plugin install https://github.com/emil-jacero/idea-to-code/tree/stable
```

A repo whose `.claude/settings.json` names the marketplace with no `ref` adds `"ref": "stable"`, as
[Name the plugin in a repo](#name-the-plugin-in-a-repo) shows.

## The plugin

The plugin holds eighteen method skills, four step commands and the setup command. It has no
agent and no MCP server. Its hooks run in Claude Code only. Three are the compaction hooks: one
makes the summary of a compaction start with the state of the session, one tells the session after a
compaction to read that state and the run files, and one saves each summary as a file in the run
folder under your home folder, readable by you only. The switch `global.compaction_hooks` turns them
off, in `i2c.yaml` of the repo or in the workspace file. The other hooks are the capture hooks of
the context system: they copy the Inbox into the run's context log and propose records for what the
owner said (see [Optional parts](docs/reference/optional-parts.md#context-capture)); that switch does
not turn them off.
For Claude Code, this repo is also the marketplace that lists the plugin under the same name. Both
tools list each skill as `/idea-to-code:<skill>`. A skill holds the method and no rule of one
project; it reads the choices of the project from `i2c.yaml` at the root of the repo, and the text
rules from the repo guide (`AGENTS.md`, else `CLAUDE.md`).

### The step commands

The four step commands and the setup command ship in the plugin: `/idea-to-code:idea`, `/idea-to-code:build`,
`/idea-to-code:verify`, `/idea-to-code:ship` and `/idea-to-code:setup`. A repo carries no command file. A step command is always written in full, because Claude Code has
a command of its own named `verify`.

| Command | Argument | What it does |
| --- | --- | --- |
| `/idea-to-code:idea` | `[idea or run name]` | Looks up the facts, asks the owner its questions ([how it asks](docs/reference/README.md#how-the-agent-asks-a-question)), then writes the change folder in the same session and ends with the plan gate. |
| `/idea-to-code:build` | `[change-name]` | Builds the change slice by slice, tests first. It pushes nothing. |
| `/idea-to-code:verify` | `[change-name]` | Runs the test command, the check command and the test lock, applies `openspec/verify.md`, runs the code review, the smell check and OpenSpec's comparison, runs up to three fix rounds, and ends with its verdict. It applies no owner gate. |
| `/idea-to-code:ship` | `[change-name]` | Takes a verified change to a pull request that is ready: the final review (the result gate), the push and the checks of the host, the archive, and the draft marked ready. The owner merges under the default merge rule. |
| `/idea-to-code:setup` | `[choice]` | Sets up the repo and writes the choices of the project to `i2c.yaml`. On a repo that is set up, it changes one choice. It is no phase of a run, and it makes no commit. |

Type a command to start its phase. A request in words to build a change, or a yes after the
session named the build command, also loads `/idea-to-code:build`. Run `/idea-to-code:verify` in
a fresh session, so that verify reads the work without the context that wrote it. At `run`, the session that built starts the sub-agents of the first pass, one mechanical sub-agent and one reader for each reading check.

The step commands keep the working files of each run in your home folder, under
`$HOME/.i2c/runs/<project>/<name>/`. `<project>` is the full path of the main checkout with each `/`
turned into `-`. The folder stands outside the repo, so a repo adds no line for it, and no step
command removes a run's folder ([The run folder](docs/reference/README.md#the-run-folder)). A run
folder that an earlier version of the plugin kept at `.i2c/runs/<name>/` under the main checkout
is brought over by the next step command of that run, which names both paths. A run that an
earlier version of the plugin left with its question file at `openspec/explore/<name>/` turns into a
log with `context-convert`: name that file with `--ledger <file>` and the run folder with `--run`
([`skills/context/SKILL.md`](skills/context/SKILL.md)). The run folder holds the log, `log.jsonl`, from
the first record of a run to the last.

<details>
<summary>The eighteen method skills</summary>

Every skill of the plugin has the plugin name as a prefix: `idea-to-code:<skill>`. A person types
`/idea-to-code:grilling`. With the plugin, a short skill name in prose means the plugin's skill.
An instruction to load a skill then uses the full name, `idea-to-code:<skill>`. Claude Code ships
a skill of its own named `code-review`, so the short name `code-review` loads that skill and not
the plugin's. Claude Code also ships skills of its own named `verify`, `commit` and `pr` (checked
on Claude Code 2.1.331), so those short names load Claude Code's skill in the same way.

| Skill | Job |
| --- | --- |
| `idea-to-code:grilling` | Runs the grill; holds the question form. |
| `idea-to-code:research` | Settles a fact from primary sources, in a cited note. |
| `idea-to-code:prototype` | Settles a design question with throwaway code. |
| `idea-to-code:domain-modeling` | Writes a term or a decision record, from a ticked box of a card in the Idea phase and on the owner's yes elsewhere. |
| `idea-to-code:codebase-design` | A reference: the words for deep modules and seams. |
| `idea-to-code:slice-build` | Builds a change slice by slice, tests first; runs the fix round, which Ship also runs for a finding of the host checks, and the merge round; holds the ship tool. |
| `idea-to-code:tdd` | The rules for good tests and the red-green loop. |
| `idea-to-code:diagnosing-bugs` | A diagnosis loop for hard bugs and performance regressions. |
| `idea-to-code:commit` | The rules for every commit. |
| `idea-to-code:code-review` | Reviews the diff against written standards and smells. |
| `idea-to-code:pr` | Writes the pull request body and the breaking footer. |
| `idea-to-code:owner-gate` | Applies the two owner gates, and records the outcome. |
| `idea-to-code:context` | Records the questions, decisions, answers and events of a run in its log, and converts the old ledger of a run at work. |
| `idea-to-code:inbox` | Holds every rule of Plannotator: the thread, the question block, the cards and the messages of a run. |
| `idea-to-code:writing-for-owner` | Holds how an agent writes to the owner: the reader, the level of a phase, when to draw, and the four tests of a question. |
| `idea-to-code:library-check` | Fetches the public facts of a library and writes its library sheet. |
| `idea-to-code:tracking` | Finds the open tracking items and picks the next step of one; holds the form of an item. |
| `idea-to-code:debt` | Tidies, sorts, picks up and issues the entries of the debt log, when the owner invokes it. |

The skill `idea-to-code:worker` holds the rules of a worker session that the chief of staff started. It is a role skill, not a method skill, so it has no row and no place in the count.

The skill `idea-to-code:chief-of-staff` makes one session the chief of staff of the project: it names the kind of each request, answers small things itself and starts one named worker session for the rest. It is a role skill too. It needs Claude Code. It works only with `global.autonomy: chief` in `i2c.yaml`, and `chief` acts as `run` in agy.

</details>

<details>
<summary>What stays in the repo</summary>

The plugin holds the skills, the four step commands and the setup command of the
[kit](docs/reference/setup.md#the-kit): what a repo carries, or names, so that the whole flow
runs in a lone clone. A repo carries no command file. The other parts of the kit stay as files in
the repo:

- the build line in the repo guide;
- the verify rules file, `openspec/verify.md`, with the verify line in the repo guide;
- the config check script;
- where the project uses them, the check scripts and the text hook.

The plugin ships one check script, the check script of `i2c.yaml`. A repo that uses check scripts
writes its own, and names each one under `repo.commands` in its `i2c.yaml`: the slice check
script as `repo.commands.slice_check`, and the test check script as `repo.commands.test_check`. A
present key means that the repo has the script.

The config check script, which checks `openspec/config.yaml`, is the repo's own too. A repo
writes it and runs it from its check command: it refuses the three things that
[OpenSpec](docs/reference/setup.md#openspec) names.

The repo's own rules stay in the repo too, under `repo.rules` in its `i2c.yaml`:
`examples/i2c.yaml` shows every key with its default. The text rules stay in the repo guide, and
`examples/project-rules.md` is the template of the `## Text rules` section only.

</details>

<details>
<summary>Status, glossary and repo files</summary>

**Status:** version 0.1.0. A release changes the `version` in both plugin manifests, and only
then does an update install it. Each release is listed in `CHANGELOG.md` and on the
[releases](https://github.com/emil-jacero/idea-to-code/releases) page of GitHub; `stable` moves
to the newest release. The flow is new. It was tried only in toy repos: a toy trial ran
the flow from the first question to verify, end to end, on 2026-11-24. No real change has gone through it yet.
[The overview of the flow](docs/reference/README.md) has an "as of" line that says how far it was used.

**Words used here.**

- The *owner* is the person who runs the flow and answers its questions.
- An *owner gate* is a stop where the owner reviews the work: the plan gate after the Idea phase, when
  its criteria trigger, and the result gate at the final review of Ship, for every change while the
  gate is on.
- The *test lock* is the check at verify that only a tests commit (or the one commit of a text-only slice) changes a test file: no other
  commit on the branch, and no uncommitted change, adds, changes, deletes or renames one.
- A *profile* is one project's answers to the questions in `profiles/TEMPLATE.md`, a plan for
  building the flow into that project.
- The *repo guide* is the file with a repo's rules for an agent: `AGENTS.md`, else `CLAUDE.md`.

**Repo files.**

| File | What it is |
| --- | --- |
| `docs/reference/` | The flow, in full, in eight documents: the overview (`README.md`), one document per phase and one per other topic. Every rule lives there. |
| `workflow.html` | The page: a walkthrough of one change through the four phases, written by hand. |
| `diagrams/` | The figures of the flow, one hand-written SVG file each. |
| `skills/` | The skills, the four step commands and the setup command that run the flow, with their credits and licence. `skills/context/` holds the commands of the context system, which keep the log of each run (its design is `docs/design/context-system.md`, its reference `skills/context/REFERENCE.md`); the skills call them, and the capture hooks of the plugin call them in a run whose log names the session. |
| `examples/` | Example files for a new repo. `i2c.yaml` is a project config that shows every key with its default. `openspec-config.yaml` is an OpenSpec config with the flow's lines marked. `project-rules.md` is the template of the `## Text rules` section of a repo guide. `verify.md` is an example of a repo's verify rules file.  |
| `profiles/TEMPLATE.md` | The questions that a project answers to adopt the flow. |
| `.claude-plugin/` | The Claude Code plugin manifest and the marketplace file. |
| `.antigravity-plugin/` | The `agy` plugin manifest. Its shared fields equal those of the Claude Code manifest. |
| `LICENSE` | The MIT licence. The adapted skills keep their upstream MIT licence, in `skills/LICENSE-mattpocock-skills.txt`. The show-me part of the `pr` skill keeps its own MIT licence, in `skills/LICENSE-humanlayer-skills.txt`. |

</details>

## Edit this repo

**Edit the flow.** Change the document of `docs/reference/` that holds the rule. Each rule has one
home: other sections link to it. Never write an em-dash or an en-dash.
The scripts `maintainer/check_tree.py` and `maintainer/check_page.py` check the repo and the
page. `python3 maintainer/run_tests.py` runs the suite. The tree check reads the files that git
would commit, and it keeps only checks that a tool, a link or a leak guard relies on; it checks no
wording.

**Edit the page.** `workflow.html` walks through one change: a first screen, one screen per
phase, and a closing screen that links to the setup and to `docs/reference/`. It is not a copy
of the reference, and a change of a rule does not need a change of the page. The page may leave
out and simplify what the reference says, but it must not contradict it. When a change makes a
screen of the page untrue, correct that screen in the same commit. `maintainer/check_page.py`
checks the form of the page; review checks that it does not contradict the reference.

**Edit a figure.** Change the SVG file in `diagrams/`. The documents of `docs/reference/` place each
workflow figure once, as an image with a `*Figure:*` caption under it. The page draws its own
small loop diagrams and holds no copy of a file of `diagrams/`.

## Credits

The flow is built on OpenSpec and on skills adapted from Matt Pocock's AI Hero skills
([github.com/mattpocock/skills](https://github.com/mattpocock/skills), MIT licence). The `pr` skill also carries text from the `show-me` skill by Dex Horthy
([github.com/humanlayer/skills](https://github.com/humanlayer/skills), MIT licence, Copyright (c) 2026 HumanLayer). The flow's
[Credit and licence duties](docs/reference/setup.md#credit-and-licence-duties) name both, and say what a copy
must keep. `skills/CREDITS.md` records every local change to an upstream skill.

The figures follow the method of the diagram-design skills
([github.com/cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design), MIT
licence). They are drawn for this flow, and nothing is copied from that repo.
