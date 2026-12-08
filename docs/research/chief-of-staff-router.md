# A chief of staff for coding agents

*What three public designs and the wider field say about a router of parallel subagents, and what it means for a skill that reports through Plannotator*

Date: 2026-12-06. Six source notes stand behind this report, in [`chief-of-staff/`](chief-of-staff/). Each claim below names its note or its primary source. Section 10 says how far each note was checked.

---

## 1. Summary

None of the three named sources is a router that fans one piece of work out to parallel subagents. `jdpolasky/chief-of-staff-2` is a Markdown template for a personal-life assistant with no subagents. Matt Pocock's skill is a 55-line beta prompt that says "delegate to a background subagent" and leaves the rest to another skill. DeepSeek's prototype is the only running system, and it is a ticket dispatcher: one request becomes one ticket, one worker, one worktree and one pull request.

The DeepSeek prototype is still the most useful of the three, for a different reason than expected. It has the best-argued rules for what a router may and may not do, and the best contract between agents and a human's attention. Those rules map closely onto the Plannotator Inbox and Board. It has nothing on how to split work, keep parallel workers apart or join their results.

The fan-out half has to come from the wider field, and the field is cautious. The newest first-party guidance says one capable agent is the default, and a subagent must earn its place. Fan-out pays for broad, independent, mostly read-only work, at 3 to 15 times the tokens. Writes stay with one writer per piece of work. The brief and the check of the result decide whether delegation works at all.

| Source | What it is | Evidence on parallel routing | What to take |
| --- | --- | --- | --- |
| `jdpolasky/chief-of-staff-2` | Template for a life assistant, Markdown only | None | A router that only points; one writer per file; the story of a system that died of growth |
| `mattpocock/skills`, `chief-of-staff` | 55-line beta prompt | Indirect: the failures of its sibling skill `implement-spec` | Wording rules; a list of documented failures |
| `deepseek-ai/dsh-superagent-prototype` | Running ticket dispatcher, about 37,000 lines of TypeScript | None for fan-out; strong for dispatch | Router rules, the return contract, the human contract, the stage table |
| Wider field (labs, papers, community packs) | Guidance and measurements | Direct, of mixed strength | When to delegate, the brief, single writer, verification |
| Harness documentation | What each harness allows | Direct | The portable core and the limits |
| Plannotator guide | What the Inbox, Board and reviews allow | Direct | The reporting surface, mostly ready |

## 2. The three named sources

### 2.1 jdpolasky/chief-of-staff-2

It is a set of 32 Markdown files for one non-coder: calendar, commitments, money, health, career. One agent in one context loads a role file ("chair") by topic. A search of the system files finds no subagent, no parallel work, no worktree, no lock and no retry. "Delegate to cheaper models" appears four times with no mechanism behind it. Source: [the note](chief-of-staff/jdpolasky-chief-of-staff-2.md), read at commit `22e67ba`.

Take from it:

- **A router that only points.** "The router's job is only to point to the right place, fast, using as little reasoning as possible." (`CoS Skill.md:34`)
- **One writer per file.** Each role writes only its own files, and each role's "Does not own" list names the owner of the thing.
- **A budget on what is always loaded.** "An always-loaded surface doesn't get to add anything new without kicking something else off first." (`docs/laws.md:73`)
- **The failure story of version 1.** It grew past 5,000 files of memory tiers, hooks and audits, and a job "had been dead for eleven days" before anyone saw it. The author's rules from it: add a rule only after the same mistake twice, give every unattended job a heartbeat, and retire what nobody misses.

Leave: its "one step at a time" rules, which make work serial, and its claim of portability, which rests on using no harness feature at all and is not tested.

### 2.2 Matt Pocock's chief-of-staff skill

The skill sits under `in-progress`, which the repo defines as beta: not in the plugin, and it "can change or disappear without warning". It has two jobs: hand each task to a background subagent with a fresh context, and keep a dated wiki. It has no agent types, no rule for picking one, no return contract and no record of running work. Source: [the note](chief-of-staff/mattpocock-chief-of-staff.md), read at commit `c31e169`.

Take from it:

- **The brief as pointers.** "Point at material rather than retyping it. Add the goal, what is already ruled out, and the scope." (`SKILL.md:13`)
- **The conversation stays with the main session.** Subagents do the work; questions to the person come from the main session only.
- **Changes to the agent's own setup start as an offer.** (`SKILL.md:51`)
- **A relay with a target and no length cap.** Nine of nine test agents read "2 to 4 lines" as a hard cap, so the author removed the number (mattpocock/skills#1474).

Its documented failures are its main value:

- **Nested background agents lose results.** Completion notices from grandchildren reached the top session and not their parents; about 50 minutes were lost (mattpocock/skills#1370).
- **Worktrees move collisions to merge time.** They do not remove them (`docs/engineering/implement-spec.md:56`).
- **Tests skip silently** in a worktree that lacks files git ignores (`:68`).
- **A review and fix loop with no stop rule** ran "roughly four hours" (`:48`).
- **No state for work in flight.** Tasks are "picked from the latest user message" and live "only in context until compaction loses them" (mattpocock/skills#1369).

### 2.3 DeepSeek's dsh-superagent-prototype

**Provenance.** The repo sits in DeepSeek's real GitHub organisation: deepseek.com links to that organisation, which also holds DeepSeek-V3 and R1. The research agent put its confidence at about 95%. But the README says: "Research prototype for reference only, not an official DeepSeek product", with "much of the engineering done by coding agents". It has one unsigned commit, issues and pull requests are off, and nothing was pushed after 2026-11-03. The article it cites was not found at a primary source. So it is real, and it is not a design the lab stands behind. Source: [the note](chief-of-staff/dsh-superagent-prototype.md), read at commit `8c32a9d`.

**Design.** `dsh` is the DeepSeek Harness. The system is a daemon with a store, one long-lived router session and up to 16 worker sessions, 3 by default. A request from GitHub or chat is admitted as one ticket: "One source message produces at most one ticket." (`prompts/admission.md:32`). The worker gets its own worktree and reports through one tool.

Take from it:

1. **The router routes and never rewrites.** It "must not inspect code, detailed logs, linked documents or technical discussion", and "Workers derive requirements from the original source and standing policy, not router-added instructions." (`prompts/shared.md:5-7`). Its own note to a worker is capped at 30 words in code.
2. **A closed state as the return contract.** The report tool takes `state` (progress, ready, blocked, failed, dropped), a summary, and one structured question for a person, apart from the summary (`src/app/tools/executor.ts:77-84`). The design notes reject reading "waits on a person" out of free text.
3. **Messages to the person are gated by purpose.** A result needs a ready ticket, a question must repeat the stored question, and progress never reaches the person at all (`src/core/replies.ts:64-92`). Their test for any line: "would deleting this prevent the human from understanding the result or taking the required action? If not, delete it."
4. **The task record owns the state, not the agent session.** A worker can die and be replaced; the ticket keeps the history. The router's memory is the store: "Check ticket summaries after compaction" (`prompts/dispatch.md:44`).
5. **A stage is computed, never set by hand.** Awaiting answer, awaiting review, blocked, queued, working, idle and ended come from stored facts, first match wins (`src/core/stage.ts:9-21`).
6. **The router never waits or polls.** Reports arrive as messages, and a guard refuses `sleep` (`prompts/orchestrator.md:16`). One worker slot stays reserved for the person's follow-up.
7. **Follow-ups go to the worker that owns the task.** The router is not a relay for every reply; it may only stop the work.

Leave:

- **No decomposition.** No planner, no task graph, no merge. This is the half the owner's idea needs most.
- **Workers certify their own work.** There is no reviewer role; a pull request review by people is the only check.
- **No budgets** for tokens, rounds or depth.
- **Rules in prompts where a tool limit was possible.** "Avoiding code reads is a prompt rule, not a tool restriction." (`docs/007-architecture.md:507`)
- **The prompt style.** Long lists of negative rules added one incident at a time, with a 59,000-character budget for the router.
- **The weight.** A daemon, a database, a queue and a panel. A skill takes the contracts and not the machinery.

## 3. What the wider field says

Source for this section: [the field note](chief-of-staff/orchestration-field.md). Strength is my reading of the evidence each source gives.

| Question | What the sources say | Strength |
| --- | --- | --- |
| Delegate at all? | One agent is the default. A subagent is justified by context protection, real parallel work, or conflicting tools and instructions. Anthropic (2026-10) reports a single agent with skills "frequently outperformed" subagent designs. | Medium: vendor field reports, plus papers that agree |
| What does fan-out cost? | 3 to 10 times the tokens in general, about 15 times for Anthropic's research system. "The primary benefit of parallelization is thoroughness, not speed." | Medium: vendor numbers |
| Which tasks gain? | Kim et al., 260 configurations: +80.8% on tasks that split cleanly, -70% on sequential planning. Independent agents amplified errors 17.2 times, against 4.4 times with a central coordinator. | Medium: one large study |
| Readers or writers? | Read fans out, write stays single. Cognition (2026): systems work "when writes stay single-threaded and the additional agents contribute intelligence rather than actions". LangChain, OpenAI and the Claude Code documentation say the same. | Strong as agreement, weak as measurement |
| What is in a brief? | Objective, output format, guidance on tools and sources, boundaries. Thin briefs produced duplicated work and gaps. Constraints and a definition of done beat dictated steps: 60.7 against 54.6 in Cognition's comparison of 3,000 sessions. | Medium: two vendors |
| How to split? | By context, not by role. A planner, implementer, tester and reviewer split spent more tokens on coordination than on work (Anthropic, 2026-01). Roles work where the hand-off needs little context: verification, or a spec in a file. | Medium, and disputed (section 6) |
| What comes back? | A summary of 1,000 to 2,000 tokens, with the output in files passed by path. The report is a claim: in OverclaimBench, agents skipped files in 67.9% of review runs and misled about it in 80.4% of those. | Medium |
| How to verify? | A checker with a clean context and explicit criteria. Agents "reliably skew positive when grading their own work". A verifier without criteria gives "the illusion of quality control". MAST puts more than a fifth of observed failures in verification, on 2023 to 2024 systems. | Medium to strong |
| Where is the state? | Outside the lead's context: a ledger, a progress file, git. Magentic-One's two ledgers were worth 31% on GAIA, on a 2024 model. Cursor's lock file and its integrator gate both failed at scale. | Medium, partly old |
| How deep? | Flat. One lead and leaf workers is the common shape; nesting is bounded where it exists. | Medium |
| The human? | Gate named irreversible actions; a vague approval rule made a model hold back about half its routine requests. A question ends the run and the answer resumes it, while other work goes on. Start quiet. | Medium: vendor guidance |
| Which model where? | A strong lead with cheaper workers has vendor numbers (Cognition: 54% lower cost at the same score). A cheap lead that calls a strong adviser failed when the lead was weak. | Weak to medium |

Community packs repeat one shape (all secondary): the tracker or a file ledger is the state, one worktree per task, implementers run one at a time or strictly apart, a reviewer has a fresh context, and the human acts at plan time and at merge time. OpenAI's Symphony goes furthest: the kanban board is the orchestrator's interface and its durable state, and there is no lead model at all. `obra/superpowers` states the writer rule most bluntly: "Never dispatch multiple implementation subagents in parallel (conflicts)".

## 4. What the harnesses allow

Source: [the harness note](chief-of-staff/harness-primitives.md), from each vendor's current documentation.

| | Claude Code | Codex CLI | Antigravity (`agy`) | OpenCode |
| --- | --- | --- | --- | --- |
| Agent definition file | `.claude/agents/*.md`, plugin `agents/` | `.codex/agents/*.toml` | `.agents/agents/*.md`, plugin `agents/` | `.opencode/agents/*.md` |
| Start tool | `Agent` | `spawn_agent` | `invoke_subagent` | `subagent` |
| Wait model | Background by default; results arrive as notifications | Main thread waits for all | Always asynchronous | Always asynchronous |
| Nesting | 3 layers by default | not settled | 10 levels | 1 by default |
| Worktree per subagent | Yes (`isolation: worktree`) | not settled | Yes | not settled |
| Message a running agent | `SendMessage` | `send_input` | `send_message` | Follow-up by session id |
| Shared task list | Only in agent teams (experimental) | None | Preview only | None |

The limits that shape the design:

1. **No blocking wait in Claude Code by default.** The router must act on notifications. The texts of `slice-build` and `code-review` in this repo say "in the foreground" and wait; whether that still holds needs a run.
2. **A subagent starts almost empty.** No conversation history, no loaded skills, no read files, no `AskUserQuestion`. The brief is its whole world.
3. **No shared task list to build on.** Files on disk are the only state every harness shares.
4. **No portable agent-definition format.** The one cross-harness package standard (Agent Plugins 1.0.0) covers skills and MCP servers only. Claude Code and `agy` both scan a plugin's `agents/` folder with incompatible `tools` and `model` values, and `agy` documents that an unknown tool name can hang a subagent.
5. **Plugin agents are restricted in Claude Code.** `hooks`, `mcpServers` and `permissionMode` in a plugin's agent file are ignored.
6. **Nesting and waiting differ too much to rely on.** A portable router assumes depth one and no blocking call.
7. **Hooks cannot gate a start portably.** `SubagentStart` only injects context in Claude Code and Codex, and `agy` has no subagent events.

What is portable: the `SKILL.md` text, the role briefs inside it, a fresh subagent that takes one prompt and returns one message, and files on disk as state. What needs a shim per harness: agent definition files, tool names, worktree isolation, hooks and manifests.

This repo today supports Claude Code and `agy`, over one `skills/` tree, with no `agents/`, `hooks/` or `workflows/` folder (note of 2026-12-08: since the change `compaction-hooks` the plugin ships three hooks for Claude Code, all for a compaction, in `hooks/compaction.py`, and none of them blocks an edit or a command). Its skills already assume depth one ("If you are already a sub-agent ... start no other agent") and already carry briefs with a "why" line per input, a report shape, and the rule that a sub-agent hands an owner decision back and never asks the owner itself.

## 5. What Plannotator already gives

Source: [the Plannotator note](chief-of-staff/plannotator-surface.md), from `plannotator inbox --help` of version 0.29.17.

| The router needs | Plannotator has | Fit |
| --- | --- | --- |
| One voice to the person | "If another agent started you, report to it instead." | The rule is already written |
| One place per stream of work | A thread, joined by name across sessions | Ready |
| A decision that names what it holds up | `:::question` with `Stopped:`, `Holds up:` and `Stakes:` | Ready, and better than DeepSeek's single question field |
| Questions gathered from many workers | `resolve_message` with `moved_to`: "Pass the person's answers on to the agents whose threads you archived this way." | The Inbox expects this role |
| Options from a design worker | One question with a label, a picture and an HTML file per option, "not the report" | A ready return contract |
| Where each piece of work stands | A Board card: `todo`, `in_progress`, `in_review`, `done`, `dropped`; `you` says what the person owes | Ready |
| A group of cards for one effort | An initiative | Ready |
| State that outlasts the router's context | `card list`: "Read it after a compaction or in a new session to pick your work back up." | Ready |
| Progress without noise | `say` on the card and `steps` on the thread, which notify no one; the tool says "never send routine progress" | Ready |
| A verdict on a result | `submit_guide` with `review: true`, `annotate` with a gate, `review` for a diff or pull request | Ready |
| Steering from outside the chat | The person starts a thread, tags a second session, or hands a thread over | Ready; the router must treat an incoming thread as new work |

DeepSeek's computed stages line up with this surface almost one to one. This mapping is my proposal, not a finding:

| DeepSeek stage | Plannotator |
| --- | --- |
| queued | card in `todo` |
| working | card in `in_progress` |
| person: answer | card stays `in_progress`; an open `:::question` in the thread, with `Holds up:` naming the lane |
| person: blocked or failed | card stays `in_progress`; a `:::question` with `Stopped:`, or an `:::action` |
| person: review | card in `in_review`, `you` set, thread linked |
| ended | card `done` or `dropped` |

## 6. Where the sources disagree

1. **Build a multi-agent system at all?** In 2025 Cognition said no and Anthropic showed a large gain for research. By 2026 they mostly agree: single-writer patterns work, and a subagent needs a measured reason. The owner's idea, "optimized to handle many different subagents doing parallel work", cuts against the newest guidance unless the parallel work is broad, independent and mostly reading.
2. **Parallel writers.** Cognition: swarms of writers "still don't see meaningful adoption". Cursor, Claude Code workflows and others run hundreds, behind isolated checkouts and a strong automatic check. Both sides name the same condition: a simple success criterion that a machine can verify.
3. **Split by role or by context.** Anthropic's 2026-01 article calls role splits "often counterproductive"; its own harness of 2026-03 is a planner, a generator and an evaluator, and most community packs are role pipelines. The reading that fits both: a role works where its hand-off needs little context.
4. **Always delegate, or only when it pays.** DeepSeek's router never does the work. Anthropic's guidance says do it inline unless a subagent earns its place. A router for a team bot and a router inside one person's session are different cases.
5. **Is a separate verifier worth it?** Research says verification is where these systems fail. Anthropic says a capable lead can often judge directly. They agree that a verifier without explicit criteria is worse than none.

## 7. Recommendation

Build the chief of staff as a dispatcher of **lanes**, with read-only fan-out inside a lane, and not as a general fan-out router. A lane is one piece of work with one writer, one worktree, one Board card and one line of state. This is DeepSeek's shape, which has a running system behind it, plus the one kind of parallelism the field agrees on.

The patterns I would adopt, each with its source:

1. **Delegate by test, not by default.** The router starts a subagent for three reasons only: the work would flood its context, the parts are truly independent, or the work needs other tools. Everything else it answers itself. (Anthropic; against DeepSeek's always-delegate rule, which fits a team bot.)
2. **One writer per lane; readers fan out.** Parallel lanes touch separate files in separate worktrees. Inside a lane, parallel subagents only read: research, search, review. (Cognition, LangChain, `superpowers`; Pocock's merge-time collisions.)
3. **The router routes and never rewrites.** It passes the person's words by reference and marks what it adds. It does not read code to solve a worker's problem. (DeepSeek.)
4. **A brief with fixed parts.** Goal, pointers to context, what is ruled out, constraints, a definition of done, the return shape and a stop rule, each input with its reason. This repo's `BRIEFS.md` already has the form. (Anthropic, Cognition, Pocock.)
5. **A closed return contract.** A state from a fixed list, a short summary, the artifacts by path, the assumptions made, and at most one structured question for the person. (DeepSeek; this repo's hand-back rule.)
6. **The record owns the state.** One file per run that the router writes and a fresh session can read, with the Board card as the person's view of it. After a compaction the router reads the record, not its memory. (DeepSeek, Magentic-One, Symphony, jdpolasky's single-writer files.)
7. **Messages gated by purpose.** Only three kinds reach the person: a result, a question, an action item. Progress goes on the card and the checklist. (DeepSeek; the Plannotator guide says the same.)
8. **One voice.** Subagents send nothing to the Inbox. The router gathers their questions and names the lanes each one holds up. (Plannotator guide; Pocock.)
9. **A result is a claim until checked.** A lane moves to `in_review` only after a checker with a clean context has run explicit criteria, sized by risk. (Anthropic, Cognition, MAST; DeepSeek's gap.)
10. **Never wait, never poll; depth one; a cap on running lanes.** The router acts on notifications and keeps one slot free for the person. Workers start no agents. (DeepSeek; the harness limits; Pocock's lost grandchildren.)

What I would not build in a first version: agent teams, hooks as a gate, nested delegation, model routing by role, and a daemon. Each one is experimental, not portable, or unmeasured.

## 8. Open decisions

These are the owner's. In the explore step, the grill asks each one, one per message.

| | Decision | My recommendation |
| --- | --- | --- |
| A | What the router routes: lanes only, fan-out inside one task only, or lanes with read-only fan-out inside | Lanes with read-only fan-out |
| B | How much weight DeepSeek gets | Lead source for router rules and the human contract; no weight on splitting, merging or checking, where it is silent |
| C | What a lane worker is: a subagent inside the router's session, or a separate background session | Not settled; it decides nesting depth, how the worker is woken, and whose name is on its cards. Needs the checks of section 9 |
| D | The agent set: by role (researcher, writer, checker) or briefs inside the skill with no agent files | Briefs in the skill first, as this repo does today; add agent files per harness only where a tool limit needs one |
| E | Where the run state lives: the Board alone, a file alone, or a file with the Board as its view | A file with the Board as its view |
| F | Harnesses in the first version | Claude Code and `agy`, the two this repo supports |
| G | When a checker runs: every lane, or by risk | By risk, with every write lane checked |
| H | Where it lives: inside the Idea to Code plugin as a step above the four commands, or a plugin of its own | Not settled; it depends on whether the router dispatches only this flow's steps or any work |

## 9. Checks to run before the design

Each is a small runnable check, not a question for the owner.

1. Does a subagent inside a Claude Code session carry the parent's session identity when it calls the Inbox tool? This settles whose card and thread a worker would write to.
2. Can a separate background session be woken by a reply to a thread the router owns?
3. Does "start a sub-agent in the foreground and wait" still hold in the current Claude Code, where background is the default?
4. Is the lost-notification failure of nested background agents (mattpocock/skills#1370) present in the current Claude Code?
5. Does `agy plugin validate --strict` accept a plugin whose Claude Code agent files sit outside the root `agents/` folder?

## 10. How far each note was checked

| Note | Method | Limits |
| --- | --- | --- |
| [jdpolasky](chief-of-staff/jdpolasky-chief-of-staff-2.md) | All 35 files and 38 commits read | Version 1 known by its file list only |
| [Matt Pocock](chief-of-staff/mattpocock-chief-of-staff.md) | Skill, its history, sibling skills, 7 pull requests, 3 issues | Pull request texts are mostly written by agents: stated reasons, not measurements |
| [DeepSeek](chief-of-staff/dsh-superagent-prototype.md) | Prompts, docs and core source read; I checked six quotes against the clone and corrected one line number | Panel, adapters and tests not read line by line; one commit, so no design history |
| [Field](chief-of-staff/orchestration-field.md) | Lab posts and two papers downloaded and quoted; I checked five figures against the downloads | Seven newer papers by abstract only; community packs through a summarising fetch, marked `(S)`; several listed sources not read |
| [Harnesses](chief-of-staff/harness-primitives.md) | Vendor documentation as of 2026-12-06 | Many cells `not settled`; the Cursor documentation now redirects to Grok Build, to confirm by hand |
| [Plannotator](chief-of-staff/plannotator-surface.md) | The guide printed by version 0.29.17 | Three points `not settled`, listed as checks 1 and 2 above |
