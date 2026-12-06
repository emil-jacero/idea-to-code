# jdpolasky/chief-of-staff-2: what it implements, and what a parallel-subagent router can take from it

- Date: 2026-12-06
- Repo: https://github.com/jdpolasky/chief-of-staff-2
- Commit read: `22e67ba2f2c9945c36189fa99f6aba4da2144564` (branch `main`, 2026-12-02; tags `v2.0`, `v2.1`)
- Method: full read of all 35 tracked files (32 Markdown, `llms.txt`, `LICENSE`, `.gitignore`) and of the 38 commits on `main`. The three other branches were fetched and compared. Nothing in the clone was run.
- Citations are `path:line` at the commit above unless a different commit is named.

## One-line answer

It is a Markdown-only template for a personal-life assistant (calendar, commitments, money, health, career) for one person with ADHD; it has no subagents, no parallelism, no hooks, no commands and no code, so it gives no evidence on parallel routing, but it gives well-argued patterns for a thin router, lazy loading, single-writer state files, harness-neutral canon, and a first-hand account of how an agent system dies of growth.

## What it is and who it is for

- A folder of Markdown notes that lives in an Obsidian vault. An AI coding CLI reads the notes at session start, picks one "chair" (a role such as Planner or Money), works in that role, and writes state back at session end (`README.md:3`, `ARCHITECTURE.md:15`).
- It is for one non-coder with ADHD: "Built as an ADHD prosthetic by a non-coder with ADHD, for anyone whose reasoning is fine but whose working memory and follow-through aren't." (`README.md:3`). The jobs it lists are personal: calendar, inbox (email), open loops, deadlines, re-entry after time away (`vault-template/Chief of Staff/CoS Core.md:42-51`).
- It is **not** a coding orchestrator and **not** a subagent router. The words subagent, parallel, worktree, kanban, lock and retry do not occur in the system files (checked with a search over all `.md` and `.txt` files; the only near hit is "pre-compaction" in the story of the old build, `ARCHITECTURE.md:23`). "Inbox" means the person's email (`CoS Core.md:42`).
- The repo is the public template. The author's own daily build is private and not in the repo (`ARCHITECTURE.md:21`, `c-suite/README.md:11`). So the repo shows the design, not a system observed at work.

## File layout and harness features

Layout (35 files):

| Path | Role |
|---|---|
| `vault-template/Chief of Staff/CoS Core.md` | "Register": user profile, 10 standing rules, 10 jobs. Read every session. |
| `vault-template/Chief of Staff/CoS Skill.md` | The router. Read every session. |
| `vault-template/Chief of Staff/CoS Source.md` | Top-level state: dated standing rulings and one "next move" line. |
| `vault-template/Chief of Staff/Universal Skills/` | Catalog note plus `Morning.md`, `Log.md`, `End.md`. |
| `c-suite/<Chair>/<Chair> Skill.md` and `<Chair> Source.md` | Five example chairs: Career Coach, Planner, Health, Money, Physical Plant. |
| `bindings/claude-code/CLAUDE.md`, `bindings/agents-md/AGENTS.md` | 22-line adapter per harness. The two files are the same text apart from the title line. |
| `docs/laws.md`, `docs/anatomy.md` | 13 design laws with the mistake behind each; the four parts of a chair. |
| `SETUP-AI.md`, `SETUP-HUMANS.md`, `obsidian-setup.md` | Install scripts for the agent and for the person; optional MCP wiring. |
| `ARCHITECTURE.md`, `OVERVIEW.md`, `README.md`, `llms.txt`, `CHANGELOG.md` | Explanation. |
| `docs/notion-vs-obsidian*.md` | Product comparison. Not relevant to routing. |

Harness features used:

| Feature | Used? | Evidence |
|---|---|---|
| `CLAUDE.md` / `AGENTS.md` | Yes, as a pointer only | `bindings/claude-code/CLAUDE.md:9-14` |
| Skills in the harness sense (`.claude/skills/*/SKILL.md` with frontmatter triggers) | No. "Skill" here means a plain note that the model is told to open. | `CoS Skill.md:18`; no `.claude/` folder in the tree |
| Subagent definitions | No | no `agents/` folder; file-type count is 32 `.md`, 1 `.txt` |
| Slash commands | No | same |
| Hooks | No, on purpose | `ARCHITECTURE.md:23`, `ARCHITECTURE.md:147` |
| Settings / permissions | No file shipped. The launch line `claude --add-dir "<vault path>"` is the only permission step. | `SETUP-HUMANS.md:68-71` |
| MCP servers | Optional Obsidian server, set up by hand; calendar and mail are assumed "if connected" | `obsidian-setup.md:7`, `obsidian-setup.md:52`, `Morning.md:15` |
| Harness memory | Forbidden | `CoS Core.md:35`, `bindings/claude-code/CLAUDE.md:20` |
| Scheduled jobs | None shipped, on purpose | `ARCHITECTURE.md:163` |

## The routing mechanism

There is one agent and one context. "Routing" means: choose which role file to load.

1. The binding tells the harness to read `CoS Core.md` and `CoS Source.md` at session start and to "Route all requests through `Chief of Staff/CoS Skill.md`" (`bindings/claude-code/CLAUDE.md:9-14`).
2. The router has six steps (`CoS Skill.md:15-20`). The decision step is one sentence: "Figure out which chair the session's work belongs to." (`CoS Skill.md:17`). There are no criteria beyond a roster with one line per chair (`CoS Skill.md:26-30`).
3. The router then says: "Open that chair's Skill file and follow it. Each chair writes only to its own files." (`CoS Skill.md:18`). Work that fits no chair "stays at the Chief seat" (`CoS Skill.md:19`).
4. The router is told to be dumb: "The router's job is only to point to the right place, fast, using as little reasoning as possible. Anything that needs real judgment happens inside the chair's own Skill file, not here." (`CoS Skill.md:34`).
5. The roster in the router is "the single source of truth for what chairs currently exist" and must be edited in the same change that adds or removes a chair (`CoS Skill.md:24`, `c-suite/README.md:13-15`).

What a chair file contains (same shape in all five): a role paragraph in second person, `Owns`, `Does not own`, `Rules`, `Pointers` (`c-suite/Planner/Planner Skill.md:12-40`). The `Does not own` list names the chair that does own the thing, for example "This chair decides what's owed and when; [[Planner Skill]] handles the reminder cadence and escalation." (`c-suite/Money/Money Skill.md:24`).

Hand-off to a cheaper model is stated as policy in four places but has no mechanism:

- "Delegate routine, mechanical, and repetitive work to cheaper models whenever possible." (`CoS Core.md:27`)
- "Mechanical, repetitive work goes to cheaper models. Only architecture and review happen at the top tier." (`docs/laws.md:43`)
- "gets handed down to a cheap model or a lower-cost function" (`c-suite/Career Coach/Career Coach Skill.md:29`)
- "Config edits, file moves, and routine wiring go to a cheap model." (`c-suite/Physical Plant/Physical Plant Skill.md:28`)

How to hand down, to which agent, with what brief, and what must come back: `not settled`. The repo defines none of it.

Hand-off between chairs is also prose only. Every chair points dated items at Planner (`Planner Skill.md:39`, `Money Skill.md:39`), yet the router forbids a chair to write another chair's Source (`CoS Skill.md:18`). The only stated answer is in the End skill: "If a session touched more than one chair, update each chair's own Source with its own piece. Don't cross-write." (`End.md:24`). So the one agent changes role and writes each file in that role. A message format between chairs: `not settled`.

## Parallelism

None. One session, one agent, one chair at a time. No worktrees, no locks, no merge step. The only collision rule is ownership of files by role (`CoS Skill.md:18`, `End.md:24`) and "Every fact has one home" (`docs/laws.md:23-25`). These rules were written for one agent that changes role, not for agents that run at the same time. Whether they hold under real concurrency: `not settled` (inferred: single-writer files would hold; the shared `CoS Source.md` and the router roster would be contended).

## State and memory

Everything that persists is a Markdown file in the vault. Harness memory is to stay empty (`CoS Core.md:35`, `ARCHITECTURE.md:45`).

| File | Content | Write rule |
|---|---|---|
| `CoS Core.md` | Profile, rules, jobs | Rarely changes (`CoS Core.md:11`) |
| `CoS Source.md` | "Standing rulings", dated, newest on top; one "Next move" line | Rulings are appended; next move is overwritten: "Overwrite it as it changes; don't stack a list here." (`CoS Source.md:15`, `CoS Source.md:23`) |
| `<Chair> Source.md` | "Where things stand" paragraph, a typed list (open loops, deadlines), dated `Log` | "Updated by dated entry, newest first. Older entries stay in place as history; add new ones rather than editing past entries." (`c-suite/Planner/Planner Source.md:12`) |
| `<Chair> Archive/YYYY-MM-DD Title.md` | Verbatim transcript of a session | Write-once (`Log.md:16-19`, `Log.md:24`) |
| `<Chair> Research/` or `Parts/` | Working material | Read on demand, never on load (`ARCHITECTURE.md:87`) |

Every note has the same frontmatter: `title`, `created`, `type` (register, skill, source, catalog), `owner`, `tags` (`CoS Skill.md:1-7`).

Resume: a new session reads Core, Source and the router, then the chair's Skill and Source (`CoS Skill.md:15-18`). The End skill writes the pick-up point: "Record any open loops in that chair's Source, in its next-move line. Be specific enough that picking it back up later doesn't require re-reading the whole session." (`End.md:18`). Archives are "Never auto-loaded" (`docs/anatomy.md:13`, `docs/anatomy.md:21`).

A contradiction in the repo: the architecture text says Source files "stay short" and that old entries "move to the archive" (`ARCHITECTURE.md:71`, `ARCHITECTURE.md:85`), but each chair Source says older entries "stay in place as history" (`Planner Source.md:12`). The same file is both the current state and an append-only log. Who trims it and when: `not settled`. Also, `End.md:18` names a "next-move line" in the chair's Source, but only `CoS Source.md` has that heading; the chair templates have "Open loops" or a log (`Planner Source.md:18-26`).

## Human touchpoints

When it stops for the human:

- "Diagnose, propose, stop. ... Do not act in the same turn. Act only after being told to go. A clarifying question is not consent." (`CoS Core.md:31`)
- "One step at a time. Confirm a step landed before starting the next one." (`CoS Core.md:33`)
- "Hold the scope. ... Propose additions if you see them; do not ship them unprompted." (`CoS Core.md:34`)
- "Never draft or send anything as {{user}} without {{user}}'s review. This chair proposes; {{user}} approves." (`Career Coach Skill.md:31`)

When it must not stop:

- The Log skill: "Ask nothing. Do not confirm the chair, the filename, or whether to proceed. Just do it." (`Log.md:20`)
- "When the work is done, stop. No trailing offers" (`CoS Core.md:32`)
- Law 13: "Never park a finished piece of work waiting on review that never comes. If a step genuinely needs the human, package it as a single paste-and-run action, and keep re-raising it until it actually closes." Origin: "a task sat 'waiting for approval' for months" (`docs/laws.md:77-81`)

How it reports: the Morning brief has a fixed shape (Today, This week, The big picture, one next physical action), "read in under a minute" (`Morning.md:17-21`, `Morning.md:29`). Deadlines get louder as they near: "three weeks out gets a quiet mention ... three days out gets flagged every time this chair speaks ... today gets said first" (`Planner Skill.md:29`). The End skill reports real wins and records an empty session as empty (`End.md:15`, `End.md:23-25`).

There is no message queue, review tool or board. All contact is the live chat.

## Failure handling

- Verification is a rule, with no mechanism: "Verify before claiming it works. Run the test, read the output ... If a check failed or was skipped, say so plainly, with the evidence." (`CoS Core.md:30`); "Done means saved, wired, and tested" (`docs/laws.md:35-37`).
- One concrete self-check exists, in setup: after replacing placeholders, "search the vault's `Chief of Staff` folder for `{{`. The only matches left should be those templates" (`SETUP-AI.md:58`). Setup also ends by running the real morning brief as proof (`SETUP-AI.md:72`).
- Silent failure of timed jobs: "Every recurring job carries a heartbeat ... A missing heartbeat is itself an alarm" (`docs/laws.md:29-33`). The repo ships no jobs, so no heartbeat exists to read (`ARCHITECTURE.md:163`).
- "Retire it instead of watching it": a part that breaks and is not missed is moved to the archive, not monitored (`docs/laws.md:85-89`).
- Context limits: handled only by loading less. One index line per part, body on demand (`docs/laws.md:71-73`, `Universal Skills.md:19`); archives never auto-load (`docs/anatomy.md:21`).
- Retries, checking the output of a delegated model, stuck agents, compaction: `not settled`. The repo says nothing.

## What changed between version 1 and version 2

From this repo:

- Version 1 (`jdpolasky/ai-chief-of-staff`) was a public starter template. The author's private build on top of it grew to "over five thousand files" by July 2026 (`ARCHITECTURE.md:25`, `OVERVIEW.md:33`).
- How it grew: memory "became tiers, with an index, with decay rules, with a firings log, with an audit command to read the firings log"; hooks became "a dozen scripts hanging off session start, session end, pre-compaction, and every tool call in between"; then scheduled jobs, dashboards, unread logs (`ARCHITECTURE.md:23`).
- How it failed: "A job would fail, and nothing announced it, and it stayed failed. I found one that had been dead for eleven days." (`ARCHITECTURE.md:27`). The owner spent mornings "fixing the machine" (`ARCHITECTURE.md:29`). He could not answer "if I delete this, what stops working?" (`ARCHITECTURE.md:25`).
- Root cause the author names: coupling to one product. "Version one was built into a specific AI product, using that product's memory, that product's hooks, that product's scheduler. That coupling produced most of the machinery that later had to be torn out." (`ARCHITECTURE.md:147`)
- What was kept: plain Markdown, the session loop (start, work, write state back), and three rules (propose before acting, read the source before stating a fact, no shame) (`ARCHITECTURE.md:13-17`, `ARCHITECTURE.md:175`).
- What version 2 added: the router and per-role files, because before "one enormous instruction set tried to cover career, money, health, and machinery at once" (`ARCHITECTURE.md:65`); the register moved out of `CLAUDE.md` into the vault (`ARCHITECTURE.md:59`); a separate inward-facing chair for the machinery (`ARCHITECTURE.md:77`).

From the version 1 repo (secondary; file tree read through the GitHub API on 2026-12-06, https://github.com/jdpolasky/ai-chief-of-staff): version 1 had `.claude/skills/{audit,setup,start,sync,wrap}/SKILL.md`, `.claude/memory/{MEMORY,preferences,projects,session_context,user_profile}.md`, `.claude/settings.json`, a root `CLAUDE.md` of 5.5 KB, `scripts/smart_search.py`, `scripts/hooks/`, and `vault-template/_system/{hot.md,last_session.md,memory_firings.log,Session Log.md}`. Version 2 has none of these. I read the tree only, not the file contents.

History inside version 2 (38 commits, 2026-08-07 to 2026-12-02): almost all commits edit explanation and setup text. Between the first commit `1dda29c` and `22e67ba` the system files changed in only four ways: archive folder naming in `Log.md`, a "Where things stand" heading in each chair Source, vault paths in chair pointers, and the wording of the coda in `docs/laws.md` (from `git diff 1dda29c 22e67ba -- vault-template c-suite bindings docs/laws.md docs/anatomy.md`). So the history holds no record of the router failing and being fixed. Two commits do show a rule that had to be narrowed:

- `942addb` (2026-10-14): the "diagnose, propose, stop" rule blocked the agent during setup, so it was scoped: "During setup, fixing what a step above calls for is part of that step." (`SETUP-AI.md:78`). The earlier text ended "This applies even when the fix seems obvious."
- `5ab3364` (2026-09-30): the author's personal rule "Never use em-dashes" was removed from instructions that ship to other users.

Branches: `review-fixes-2026-09-30` and `review-fixes-2026-10-14` are merged into `main`. `resume-pass-2026-10-14` (`1f042c0`) is not merged; it changes only README, explanation and the Notion documents. None of the three changes the design.

## Portability

Works in any harness that reads a start file and can read and write local files:

- The canon is plain Markdown with wiki links; the adapter is 22 lines and the two shipped adapters are the same text apart from the title (`bindings/claude-code/CLAUDE.md:1-22`, `bindings/agents-md/AGENTS.md:1-22`).
- A new adapter takes three steps: find the file the harness loads at start, point it at the three core files, forbid storage outside the vault (`bindings/README.md:14-18`).

Tied to Claude Code, or untested elsewhere:

- "Claude Code is the reference case; the other harnesses are wired up but haven't been run in full." (`README.md:38`). The claim of portability is a design claim, not a test result.
- `--add-dir` in the launch line (`SETUP-HUMANS.md:68-71`); the `claude mcp add` command (`obsidian-setup.md:52`).
- The price of portability is that the system uses no harness feature at all: no skill triggers, no subagents, no hooks. Each "skill" loads only because the start file tells the model to follow links. Whether a weaker model follows the chain (binding, then Core and Source, then router, then chair Skill, then chair Source) every time: `not settled`. The author warns "this needs a good model" (`ARCHITECTURE.md:151`).

## Patterns worth adopting

1. **A router that only points.** Evidence: `CoS Skill.md:34` ("only to point to the right place, fast, using as little reasoning as possible"); the reason given is `ARCHITECTURE.md:65` (one big instruction set made the model hold everything for every question). Reason to adopt: a parallel router has the same risk at larger scale; the top level should hold a roster and criteria, and each agent definition should hold the judgment.

2. **One roster, one line per agent, as the single source of truth, edited in the same change as the agent.** Evidence: `CoS Skill.md:24`, `c-suite/README.md:13-15`. Reason: with many agent definitions, a roster that drifts from the files is the first thing to rot.

3. **Each role states `Owns` and `Does not own`, and the second list names the owner.** Evidence: `Money Skill.md:16-25`, `Planner Skill.md:16-24`, `Career Coach Skill.md:16-25`. Reason: this is the cheapest routing aid in the repo. The negative list with a pointer tells a mis-routed agent where the work goes, which a parallel router needs for hand-back.

4. **Single-writer state files.** Evidence: "Each chair writes only to its own files" (`CoS Skill.md:18`); "Don't cross-write" (`End.md:24`); "Every fact has one home" (`docs/laws.md:23-25`). Reason: this is the one rule here that carries over to real concurrency without change: one status file per agent or per work stream, written only by its owner, and read by the router.

5. **Split instructions from state from working material from record, with a fixed load rule for each.** Evidence: `docs/anatomy.md:7-13`; "If a skill file is getting long, that is the signal it is holding state that belongs in the source file." (`ARCHITECTURE.md:83`); archives never auto-load (`docs/anatomy.md:21`). Reason: gives a clear answer to "what does a resumed session read" and keeps agent definitions stable.

6. **Lazy loading with a budget.** Evidence: "one always-visible index line, with the full body loading only when it's actually needed. An always-loaded surface doesn't get to add anything new without kicking something else off first." (`docs/laws.md:73`); the front-door catalog note (`docs/anatomy.md:25`, `Universal Skills.md:11-19`). Reason: the router's always-loaded text is the scarce resource in a system with many agents.

7. **Canon in one place, adapter per harness that holds nothing.** Evidence: `ARCHITECTURE.md:107-111`, `bindings/README.md:3`, `bindings/claude-code/CLAUDE.md:3`. Reason: fits a skill that must work in Claude Code and other harnesses. Take the split, not the extreme: see "avoid" item 1.

8. **A resume line written at the end of every unit of work.** Evidence: `End.md:18` ("specific enough that picking it back up later doesn't require re-reading the whole session"); one overwritten "Next move" line at top level (`CoS Source.md:23`). Reason: a good return field for a subagent and a good header for a board card.

9. **Human gates stated as behaviour, with an explicit rule against parking.** Evidence: `CoS Core.md:31` ("A clarifying question is not consent."); `docs/laws.md:79` ("package it as a single paste-and-run action, and keep re-raising it until it actually closes"); `Log.md:20` ("Ask nothing") for work with no decision in it. Reason: maps directly onto an inbox: a question must be one decision the human can answer in one action, open questions are raised again until closed, and routine capture never asks.

10. **Admission rules for the system itself.** Evidence: "A new rule gets added after the same mistake happens twice ... A new skill gets written after the third time something gets pasted in by hand. One rule in means looking for one rule to retire." (`docs/laws.md:19`); every law carries its origin (`docs/laws.md:9` and each law after). Reason: a set of agent definitions grows the same way the author's hooks did; an origin line per rule makes it possible to cut.

11. **Anything that runs unattended must show that it ran; anything nobody misses is removed, not monitored.** Evidence: `docs/laws.md:29-33`, `docs/laws.md:85-89`, `ARCHITECTURE.md:27`. Reason: background subagents are unattended jobs. A missing result must be an alarm for the router, and dashboards for machinery nobody uses are a known failure path (`ARCHITECTURE.md:23`).

12. **A deterministic check at the end of a scripted procedure.** Evidence: the search for `{{` after setup (`SETUP-AI.md:58`); setup ends by running the real feature (`SETUP-AI.md:72`). Reason: small, cheap, and the only verification in the repo that is more than an exhortation.

13. **Put the machinery in its own role.** Evidence: `ARCHITECTURE.md:77`, `Physical Plant Skill.md:12-24` ("If this chair is visible in {{user}}'s day-to-day attention, that is itself a sign something needs finishing"). Reason: keeps maintenance of skills and agent files out of work sessions.

## Patterns to avoid or that do not fit

1. **Using no harness features at all.** Evidence: no `.claude/` folder, no agent files; "The harness layer is disposable" (`ARCHITECTURE.md:43`); portability untested (`README.md:38`). Why it does not fit: a parallel-subagent router needs the harness's agent tool, agent definitions and background runs. The author's lesson is against product memory, hooks and schedulers that hold meaning (`ARCHITECTURE.md:147`), and it was learned on a single-agent life assistant. It should be read as "keep meaning out of the adapter", not "use no adapter".

2. **Delegation as a slogan.** Evidence: four statements of "delegate to a cheaper model" (`CoS Core.md:27`, `docs/laws.md:43`, `Career Coach Skill.md:29`, `Physical Plant Skill.md:28`) and no brief format, no named agent, no return contract, no check of the result. Why avoid: a model cannot act on it in a uniform way, and the cost claim cannot be checked. This is the gap the design in hand must fill.

3. **Routing by one sentence with no criteria.** Evidence: `CoS Skill.md:17`. Why it does not fit: fine for five life areas with one agent that can change role mid-session; too weak when a wrong pick starts a separate agent that cannot change role.

4. **One file as both current state and append-only log.** Evidence: `Planner Source.md:12` against `ARCHITECTURE.md:71` and `CoS Source.md:11` ("don't let it grow into a diary"); `End.md:18` names a "next-move line" that the chair templates do not have. Why avoid: the load cost grows each session and the trim step has no owner. Keep a short overwritten status block apart from a dated log.

5. **Verbatim transcript by the model as the record.** Evidence: "Write the full chat, verbatim ... Do not summarize, trim, or edit" (`Log.md:16-19`). Why avoid: a model cannot reproduce a long session word for word from context, and the cost is high. This also conflicts with the repo's own law 2, which sends fixed work to code (`docs/laws.md:11-13`). Harness transcripts already exist on disk.

6. **"Routine work is done with code" with no code.** Evidence: the law (`docs/laws.md:11-13`, `ARCHITECTURE.md:47`) against a tree of 32 Markdown files and no script. Why note it: the principle is sound, but the repo does not show how to apply it, so it is no evidence for where to draw the line.

7. **Blanket "one step at a time" and "do not act in the same turn".** Evidence: `CoS Core.md:31`, `CoS Core.md:33`; the rule had to be narrowed for setup (`SETUP-AI.md:78`, commit `942addb`). Why it does not fit: both rules serialise work and require the human to be present. A router whose point is parallel work with a human who answers later needs gates on named actions, not on every step. Note also the tension inside the repo between this rule and law 13 (`docs/laws.md:79`).

8. **Cross-role hand-off left to prose.** Evidence: `Planner Skill.md:39` and `Money Skill.md:39` against `CoS Skill.md:18`. Why avoid: with separate agents, "hand it to Planner" needs a place to put the item and a reader of that place.

9. **The domain content.** Tone rules, ADHD framing, life chairs, the Obsidian setup and the Notion comparison (`Morning.md:22-27`, `docs/notion-vs-obsidian.md`) have no bearing on a coding router.

## Open questions

- How does the author's private build delegate to cheaper models in practice (subagents, a second CLI, API calls)? The public template does not say. `not settled`.
- Does the load chain hold on harnesses other than Claude Code? The repo says they "haven't been run in full" (`README.md:38`). `not settled`.
- How large do Source files get in real use, and who trims them? `not settled`.
- The companion repos `jdpolasky/buildbot` ("builds the agents, skills, and tools ... blueprints on one page, builds only what you approved, proves it while you watch") and `jdpolasky/bloatbot` (`README.md:52`) may hold agent definitions and approval flows closer to the design in hand. They were outside the scope of this note and were not read.
- The version 1 repo's `docs/protocols.md`, `docs/memory.md` and `docs/feedback-loop.md` may document the memory tiers and hooks that failed. Only the file tree was read.

## What was verified and what was inferred

- Verified in files at `22e67ba`: every quoted passage and every `path:line` citation; the absence of code, hooks, commands, settings and agent definitions (file list); the absence of the words subagent, parallel, worktree, kanban, lock, retry (search); the small diff of system files since the first commit; the merge state of the three branches.
- Verified by file tree only (secondary): the list of version 1 paths.
- Inferred: that single-writer files would carry over to concurrent agents; that verbatim logging by a model is unreliable; that the load chain is fragile on weaker models; that the "no harness features" stance is a reaction to a single-agent failure and should not be applied whole to a parallel router.
