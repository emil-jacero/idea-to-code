# Idea to Code

Idea to Code takes an idea to merged code with a coding agent in five phases. The flow, its
twelve method skills and four step commands ship as one plugin, `idea-to-code`, for Claude Code
and for the Google Antigravity CLI (`agy`).

![The five-phase path from an idea to main](diagrams/the-path-overview.svg)

*Solid `OWNER` chips mark routine owner phases; dashed `OWNER` chips mark conditional involvement (gates when criteria trigger, phase start, or exception stops).*

**Core rules.**

- **The owner decides.** Explore asks one question per message and writes no change. The owner
  reviews the plan gate after propose and the result gate after verify when their criteria trigger
  (unless turned off).
- **Thin slices, tests first and locked.** Build delivers one vertical slice at a time, commits
  failing tests first, and locks every test file against edits outside a tests commit.
- **Fresh-session verify.** Verify runs in a fresh session without the context that wrote the
  code, checks the spec, tests, test lock and code review, and allows one fix round before the
  pull request.

**Read the flow.**

| Document | What it is |
| --- | --- |
| [workflow.html](workflow.html) | Interactive visual guide to the flow. GitHub shows it as source: download the file or clone this repo, then open it in a browser. It loads fonts from Google Fonts and falls back to system fonts when offline. |
| [docs/reference/README.md](docs/reference/README.md) | Full normative reference in plain Markdown: the overview and its reading map, then one document per phase and one per other topic. Every rule lives there. |

Start each phase with its command: `/idea-to-code:explore`, `/idea-to-code:propose`,
`/idea-to-code:build`, `/idea-to-code:verify`.

## Set up

**What it needs.** Claude Code with plugin support (checked on Claude Code 2.1.331) or `agy`
(checked on `agy` 1.5.24), OpenSpec 2.x (checked on OpenSpec 2.1.1) and git (checked on git
2.56.0).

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

Set up each repo in this order:

1. Install OpenSpec 2.x, the npm package `@fission-ai/openspec`:

   ```bash
   npm install -g @fission-ai/openspec
   ```

   <details>
   <summary>Telemetry opt-out and pinned OpenSpec versions</summary>

   OpenSpec prints a note that it collects anonymous usage stats. To opt out, set
   `OPENSPEC_TELEMETRY=0`. Where the repo pins a version, put the pinned binary on the PATH with
   direnv ([OpenSpec](docs/reference/setup.md#openspec) in the flow), and start the agent tool from a shell
   where direnv has loaded it.

   </details>

2. In the repo root, set OpenSpec's custom profile and run `openspec init`. The line below is for
   Claude Code. For `agy`, write `--tools antigravity-cli`, and for both tools,
   `--tools claude,antigravity-cli`:

   ```bash
   openspec config set profile custom
   openspec config set workflows '["propose","explore","new","continue","apply","update","verify","archive","sync","ff","bulk-archive","onboard"]'
   openspec init --tools claude --scope project --no-animation .
   ```

   <details>
   <summary>Why the custom profile is needed and what init writes</summary>

   The first two lines are needed because OpenSpec's default profile writes only six skills. It
   leaves out `openspec-new-change`, `openspec-continue-change` and `openspec-verify-change`, and
   verify stops without the last one. The two `config` lines change the global config of OpenSpec
   on this machine, not only this repo. They are set once, and they apply to every repo you init
   there. The init writes twelve generated skills under `.agents/skills/`, with links under
   `.claude/skills/` when Claude Code is enabled, and a first `openspec/config.yaml` (checked on
   OpenSpec 2.1.1). Everyone who runs `openspec init` or `openspec update` in the repo sets the
   same two `config` lines first: a machine whose profile is `core` deletes the verify skill on
   `openspec update` (checked on OpenSpec 2.1.1). Without `--no-copilot-cloud`, the init is the
   same: that flag only prints a warning when `--tools` is `claude`.

   </details>

3. Copy `examples/openspec-config.yaml` over `openspec/config.yaml`. Fill `context:` (including
   `Checks before a commit:`, `Tests:` and `Test files:`), remove any unused Optional parts, and
   delete the header comment above `schema:`.

   <details>
   <summary>Placeholders, optional parts and gate lines</summary>

   Read the header comment of `examples/openspec-config.yaml`, then replace the placeholders of
   the `context:` block, of the Optional parts above `rules:` and of the example design rule.
   Every other form in angle brackets under `rules:`, such as `S<n>`, `<name>`, `<actor>` and
   `<entry>`, stays: the flow fills it. To turn an owner gate off, add its gate line
   (`Plan gate: off.` or `Result gate: off.`) at the end of the `context:` block, indented as the
   lines above it, or put the line in the repo guide.

   </details>

4. Add the build line to the repo guide (`AGENTS.md`, else `CLAUDE.md`):

   ```text
   A request in words to build, apply or implement an OpenSpec change, or to work through its tasks, loads `idea-to-code:build` and never `openspec-apply-change`.
   ```

   Optionally, copy `examples/verify.md` to `openspec/verify.md`, edit it to fit the repo, delete
   its comments, and add the verify line to the repo guide:

   ```text
   A verify run on an OpenSpec change also applies `openspec/verify.md`, because the generated verify skill does not name that file.
   ```

   A repo that wants no verify rules of its own skips the copy and the verify line; verify then
   checks by hand. Every repo adds the build line.

5. Match the repo guide to the harness. Claude Code loads `CLAUDE.md` at session start. Where the
   repo guide is `AGENTS.md`, add a `CLAUDE.md` that holds the one line `@AGENTS.md`, so that the
   guide binds a session that loaded no skill. `agy` loads `AGENTS.md` at session start and not
   `CLAUDE.md`, so a repo used with `agy` keeps its repo guide in `AGENTS.md`.
6. For Claude Code, name the plugin in `.claude/settings.json`, as
   [Name the plugin in a repo](#name-the-plugin-in-a-repo) shows. `agy` has no such file. Commit
   that file where it exists, `openspec/config.yaml`, all of `.agents/skills/` (with the links
   under `.claude/skills/` when used), and the files of steps 4 and 5, so that a lone clone works.
7. Add a rules section only where the repo differs from a default (`examples/project-rules.md` is
   the template). Read [Setting up a project](docs/reference/setup.md) for the other
   parts of the kit, then copy `profiles/TEMPLATE.md` into the project's own repo to record its
   answers.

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

The plugin holds twelve method skills and four step commands. It has no agent, no hook and no MCP
server. For Claude Code, this repo is also the marketplace that lists the plugin under the same
name. Both tools list each skill as `/idea-to-code:<skill>`. A skill holds the method and no rule
of one project; it reads project rules from the repo guide (`AGENTS.md`, else `CLAUDE.md`),
`openspec/config.yaml`, or the rules file that the guide names.

### The step commands

The four step commands ship in the plugin: `/idea-to-code:explore`, `/idea-to-code:propose`,
`/idea-to-code:build` and `/idea-to-code:verify`. A repo carries no command file. A step command
is always written in full, because Claude Code has a command of its own named `verify`.

| Command | Argument | What it does |
| --- | --- | --- |
| `/idea-to-code:explore` | `[idea]` | Looks up the facts, then asks the owner one question per message. It writes no change. |
| `/idea-to-code:propose` | `[change-name or description]` | Writes the change folder, and ends with the plan gate. |
| `/idea-to-code:build` | `[change-name]` | Builds the change slice by slice, tests first. It pushes nothing. |
| `/idea-to-code:verify` | `[change-name]` | Runs the test command, the check command and the test lock, applies `openspec/verify.md`, runs OpenSpec's comparison and one fix round, and ends with the result gate. |

Type a command to start its phase. A request in words to build a change, or a yes after the
session named the build command, also loads `/idea-to-code:build`. Run `/idea-to-code:verify` in
a fresh session, so that verify reads the work without the context that wrote it.

The step commands keep the working files of each run in `.i2c/`, at the root of the main checkout
of the repo. That folder holds its own `.gitignore`, so a repo adds no line for it, and no step
command removes a run's folder ([The run folder](docs/reference/README.md#the-run-folder)). A ledger that an
earlier version of the plugin left at `openspec/explore/<name>/` moves into its run folder with
one line, run at the root of the main checkout:

```sh
mkdir -p .i2c/runs/<name> && mv openspec/explore/<name>/questions.yaml .i2c/runs/<name>/
```

The next step command then writes `run.yaml` and `.i2c/.gitignore`.

<details>
<summary>The twelve method skills</summary>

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
| `idea-to-code:domain-modeling` | Writes a term or a decision record, on the owner's yes. |
| `idea-to-code:codebase-design` | A reference: the words for deep modules and seams. |
| `idea-to-code:slice-build` | Builds a change slice by slice, tests first; runs the fix round. |
| `idea-to-code:tdd` | The rules for good tests and the red-green loop. |
| `idea-to-code:diagnosing-bugs` | A diagnosis loop for hard bugs and performance regressions. |
| `idea-to-code:commit` | The rules for every commit. |
| `idea-to-code:code-review` | Reviews the diff against written standards and smells. |
| `idea-to-code:pr` | Writes the pull request body and the breaking footer. |
| `idea-to-code:owner-gate` | Applies the two owner gates, and records the outcome. |

</details>

<details>
<summary>What stays in the repo</summary>

The plugin holds the skills and the four step commands of the [kit](docs/reference/setup.md#the-kit): what a
repo carries, or names, so that the whole flow runs in a lone clone. A repo carries no command
file. The other parts of the kit stay as files in the repo:

- the build line in the repo guide;
- the verify rules file, `openspec/verify.md`, with the verify line in the repo guide;
- the config check script;
- where the project uses them, the check scripts and the text hook.

The plugin ships no check script. A repo that uses check scripts writes its own, and names each
one in the `context:` block of its `openspec/config.yaml`: the slice check script after
`Slice check:`, and the test check script after `Test check:`.

The plugin ships no config check script either. A repo writes its own and runs it from its check
command: it refuses the three things that [OpenSpec](docs/reference/setup.md#openspec) names.

The repo's own rules stay in the repo too. `examples/project-rules.md` is the template of the
rules sections.

</details>

<details>
<summary>Status, glossary and repo files</summary>

**Status:** version 0.1.0. A release changes the `version` in both plugin manifests, and only
then does an update install it. Each release is listed in `CHANGELOG.md` and on the
[releases](https://github.com/emil-jacero/idea-to-code/releases) page of GitHub; `stable` moves
to the newest release. The flow is new. It was tried only in toy repos: a toy trial ran
explore to verify, end to end, on 2026-11-24. No real change has gone through it yet.
[The overview of the flow](docs/reference/README.md) has an "as of" line that says how far it was used.

**Words used here.**

- The *owner* is the person who runs the flow and answers its questions.
- An *owner gate* is a stop where the owner reviews the work when its criteria trigger: the plan
  gate after propose, and the result gate after a passed verify.
- The *test lock* is the check at verify that only a tests commit changes a test file: no other
  commit on the branch, and no uncommitted change, adds, changes, deletes or renames one.
- A *profile* is one project's answers to the questions in `profiles/TEMPLATE.md`, a plan for
  building the flow into that project.
- The *repo guide* is the file with a repo's rules for an agent: `AGENTS.md`, else `CLAUDE.md`.

**Repo files.**

| File | What it is |
| --- | --- |
| `docs/reference/` | The flow, in full, in nine documents: the overview (`README.md`), one document per phase and one per other topic. Every rule lives there. |
| `workflow.html` | The page: the same flow as an interactive picture, written by hand. |
| `diagrams/` | The figures of the flow, one hand-written SVG file each. |
| `skills/` | The skills and the four step commands that run the flow, with their credits and licence. |
| `examples/` | Example files for a new repo. `openspec-config.yaml` is an OpenSpec config with the flow's lines marked. `project-rules.md` is the template of a repo's rules sections. `verify.md` is an example of a repo's verify rules file. `questions.yaml` is an example of a question ledger, the file that the agent writes in explore and propose: a repo copies nothing from it. |
| `profiles/TEMPLATE.md` | The questions that a project answers to adopt the flow. |
| `.claude-plugin/` | The Claude Code plugin manifest and the marketplace file. |
| `.antigravity-plugin/` | The `agy` plugin manifest. Its shared fields equal those of the Claude Code manifest. |
| `LICENSE` | The MIT licence. The adapted skills keep their upstream MIT licence, in `skills/LICENSE-mattpocock-skills.txt`. The show-me part of the `pr` skill keeps its own MIT licence, in `skills/LICENSE-humanlayer-skills.txt`. |

</details>

## Edit this repo

**Edit the flow.** Change the document of `docs/reference/` that holds the rule first. Each rule has one home: other sections link to it.
Never write an em-dash or an en-dash. Then make the same change by hand in `workflow.html`, and
commit both together.
The scripts `maintainer/check_tree.py` and `maintainer/check_page.py`, plus `python3 -m unittest`,
check the repo and the page.

The page has five tabs: Flow, Who and how, Roads, Parts, Set up. It orders its
sections by its tabs; the documents of `docs/reference/` keep the order of the phases.

The page follows five rules:

- It says nothing that the documents of `docs/reference/` do not say.
- It stays under 4,900 words outside its figures.
- Each section names the document and the heading that hold the full text, as a pointer
  `<document>#<anchor>` (for example `build#stage-3-tests-first`), and at least one pointer names
  each document of `docs/reference/`.
- Secondary details use native HTML disclosure: `<details>` blocks with a `<summary>` child for
  callouts, exception stops and `If` branch cards, and native `popover` tooltips
  (`<button popovertarget="...">` pointing to an existing element `id` with a `popover`
  attribute) for inline terms and micro-rules.
- It works without its script. A single inline `<script>` under 120 lines (with no network or
  storage calls) shows one tab at a time, marks where you read, adds `Expand all / Collapse all`,
  and auto-opens folded `<details>` ancestors on `#hash` navigation. Without it the page is one
  scroll, in the order of the tabs, with `<details>` disclosure still readable.

**Edit a figure.** Change the SVG file in `diagrams/`. The documents of `docs/reference/` place each
workflow figure once, as an image with a `*Figure:*` caption under it. Inline figure parity in
`workflow.html` is scoped to the figures referenced in those documents: the page holds a copy of each such file's text
without its `<style>` element. After a change, copy the file's text into the page again; never
edit the copy. Standalone figures used only by `README.md` (such as
`diagrams/the-path-overview.svg`) stay outside `workflow.html`.

## Credits

The flow is built on OpenSpec and on skills adapted from Matt Pocock's AI Hero skills
([github.com/mattpocock/skills](https://github.com/mattpocock/skills), MIT licence). The `pr` skill also carries text from the `show-me` skill by Dex Horthy
([github.com/humanlayer/skills](https://github.com/humanlayer/skills), MIT licence, Copyright (c) 2026 HumanLayer). The flow's
[Credit and licence duties](docs/reference/setup.md#credit-and-licence-duties) name both, and say what a copy
must keep. `skills/CREDITS.md` records every local change to an upstream skill.

The figures follow the method of the diagram-design skills
([github.com/cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design), MIT
licence). They are drawn for this flow, and nothing is copied from that repo.
