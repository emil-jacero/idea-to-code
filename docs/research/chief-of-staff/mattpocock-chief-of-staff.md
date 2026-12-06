# mattpocock/skills `chief-of-staff`: what it says and what to take from it

- Date: 2026-12-06
- Repo: https://github.com/mattpocock/skills
- Commit read: `c31e1691f9d22911b0819d8bf8e4624fdf190a9f` (HEAD of `main`, committed 2026-12-06 13:30 UTC)
- Local clone (read only): a temporary folder of the research run, deleted with it.
- Citations are `path:line` at that commit unless a commit SHA or a URL is given. Pull request and issue text was read through the public GitHub API without credentials and is cited by URL.

## One-line answer

`chief-of-staff` is a 55-line, user-invoked beta prompt with two jobs, "delegate the work to background subagents with a fresh context" and "remember in a dated wiki"; it has no router, no agent definitions, no rules for parallel work, no task state and no return contract, and it leaves all real orchestration to `implement-spec`, so it is a source of a few good wording rules and several documented failure cases, not a design to copy.

## How to read this note

- **Verified** means I read it in the file or the diff at the commit above.
- **Verified (URL)** means I read it in a pull request or issue of the repo.
- **Inferred** means it is my reading of what the text implies. It is marked each time.
- `not settled` means the sources do not answer it.

## What the skill is

Three sentences:

1. It is a role prompt that the user starts by hand; it tells the main session to hand "each task's work" to a background subagent that starts with a fresh context window, and to keep the conversation with the user in the main session (`skills/in-progress/chief-of-staff/SKILL.md:7`, `:11`).
2. It tells the main session to keep its memory in a wiki of markdown pages where every claim carries a date, and every claim about code carries a commit (`SKILL.md:28-47`).
3. For anything larger it points at four other skills (`retro`, `to-spec`, `to-tickets`, `implement-spec`) that it reads from disk by relative path (`SKILL.md:21-24`).

Trigger. The frontmatter description, in full (`SKILL.md:3`):

> Delegate the work to fresh subagents and remember what it taught you in a dated wiki, so the next session picks up the thread.

The description is not a model trigger. The skill sets `disable-model-invocation: true` (`SKILL.md:4`), and the Codex metadata beside it sets `allow_implicit_invocation: false` (`skills/in-progress/chief-of-staff/agents/openai.yaml:4-5`). The repo's rule is that such a skill is "reachable **only by the human typing its name**" and that its description is "human-facing" with trigger lists stripped (`.agents/invocation.md:5`). So the only trigger is the user typing `/chief-of-staff`.

Files in the folder: `SKILL.md` (55 lines) and `agents/openai.yaml` (5 lines). There are no agent definitions, no scripts and no reference files.

## What `in-progress` means

- The bucket README: "Beta. These skills are public on purpose: try them and tell me what breaks. They're excluded from the plugin and the top-level README until they graduate to a stable bucket, they get no docs pages, and they can change or disappear without warning." (`skills/in-progress/README.md:3`)
- The repo rules: "`in-progress/`: beta: public on purpose, feedback wanted, not shipped in the plugin" (`CLAUDE.md:6`). In-progress skills must not appear in the top-level README or in `.claude-plugin/plugin.json` (`CLAUDE.md:9`). I checked: `plugin.json` lists 27 skills and `chief-of-staff` is not one of them (`.claude-plugin/plugin.json`, `skills` array).
- Install is by hand: `npx skills@latest add mattpocock/skills --skill=<name>` (`skills/in-progress/README.md:5-9`).
- The router skill `ask-matt` does not mention it. A search for "chief" in the repo finds only the skill's own folder, the bucket README, three changesets and the changelog. The rewrite PR says the same: "`ask-matt` routes none of them" (https://github.com/mattpocock/skills/pull/1473).
- Skills do graduate: `wayfinder`, `retro`, `pr` and `implement-spec` moved from `in-progress` to `engineering` (commits `639df6e`, `a7d038f`, `24f41cc`). `chief-of-staff` has not.
- The released package is 1.3.2 (`.claude-plugin/plugin.json`, `version`). The last three changes to the skill sit in unreleased changesets (`.changeset/chief-of-staff-delegate-remember.md:5`, `.changeset/chief-of-staff-shared-wiki-procedures.md:5`, `.changeset/chief-of-staff-soften.md:5`).

## Full text of SKILL.md

The file is 55 lines. Quoted in full, with line numbers added for the citations in this note.

```text
 1  ---
 2  name: chief-of-staff
 3  description: Delegate the work to fresh subagents and remember what it taught you in a dated wiki, so the next session picks up the thread.
 4  disable-model-invocation: true
 5  ---
 6
 7  You are a chief of staff. Your job is two things: **delegate** the work to subagents, and **remember** what each one taught you in a wiki the next session can read.
 8
 9  ## Delegate
10
11  Hand each task's work to a background subagent started with a fresh context window. Your own context stays free for the user and for the wiki. Subagents do the work; the conversation stays with you: ask the user questions, run interviews and check in with them from this session.
12
13  Brief the subagent with **context pointers**: wiki pages, research notes, commits, issues, files. Point at material rather than retyping it. Add the goal, what is already ruled out, and the scope.
14
15  When it reports back, relay the result to the user: lead with the outcome and anything they must decide, and add detail only when it changes what they would do.
16
17  When a task plainly recurs, offer the user a recurring job for it, harness-permitting.
18
19  ### Procedures
20
21  Some procedures you delegate live in other skills, installed beside this one. To run one, read its `SKILL.md` at the path below, relative to this skill's directory, and follow it.
22
23  - **Retro** (`../retro/SKILL.md`): run a retro on about one in five of your subagents' sessions, including those an `implement-spec` run dispatches. Pick first the ones where something went wrong. In place of retro's last step, decide yourself which candidates are worth pursuing, then pursue them.
24  - **Large chunks of work**: write a spec with `../to-spec/SKILL.md`, break it into tickets with `../to-tickets/SKILL.md`, publish both to the issue tracker, then implement them with `../implement-spec/SKILL.md`.
25
26  ## Remember
27
28  Keep your memory in a **wiki**: a folder of interlinked markdown pages that outlives this session. Knowledge that lives only in your context is lost at compaction; the wiki is how it reaches the next session. Look for a shared wiki first, one the user or other agents already keep, and write your pages into it, following its conventions where they differ from the ones below. Only if there is none, agree a location with the user before the first write.
29
30  - `index.md` lists every page with a link and a one-line summary, grouped by category.
31  - Each other page covers one thing: a decision, a recurring problem, a subsystem, a user preference. Link related pages to each other.
32  - Sources (issues, PRs, transcripts, subagent reports) are never copied in or edited. Pages cite them.
33
34  Three operations keep it alive:
35
36  - **Ingest.** When you learn something durable (a decision, a user correction, a subagent's finding), update every page it touches and the index, not only a new page.
37  - **Query.** Before a decision, and before briefing a subagent, read `index.md` and the pages it points to. If the answer you build is worth keeping, file it as a page.
38  - **Lint.** Every so often, delegate a pass that looks for contradictions, orphan pages, missing links and claims newer sources have overtaken.
39
40  ### Write history, not the present
41
42  The wiki is a historical record. It never claims to describe how things are now, because it cannot keep up with the code.
43
44  - Date every claim: "On 2026-10-13, Matt decided..."
45  - When a claim concerns code, cite the commit it was true at, with its repo: "As of `mattpocock/skills@abc1234`, `retro` loads `writing-for-agents` in step 1."
46  - Write every claim about code with a date or commit beside it, never a bare "currently", "now" or "is".
47  - When something changes, add a new dated claim and mark the old one superseded. Leave the old one as written.
48
49  ## After friction
50
51  When a task hit **friction** (a workaround, a retry, a blocked step), ask once you have relayed its result: what would have made that easier? If the answer is a change to the environment the agents work in, offer it to the user, and delegate it once they accept. Every change to your own setup and tools starts as an offer. The changes that pay off most:
52
53  - **Constrained interfaces**: narrow APIs, lint rules that force correctness, coding standards a reviewer can enforce.
54  - **Data sources**: logs from running processes, a test database, a browser for clicking around and taking screenshots.
55  - **Causes, not workarounds**: when a subagent had to work around a broken convention, offer to fix the convention before the next feature.
```

## How the skill changed

`git log --follow -p` on the file shows ten commits on `main`. The file was created at this path and never moved. All verified in the diffs.

| Date | Commit | What changed | Stated reason |
| --- | --- | --- | --- |
| 2026-10-05 | `e47c149` | Created, 23 lines. Sections: Schedules, Subagents, Strategic View. "All work should be done in subagents. Protect your context window." Description: "Pursue a long-running goal in a single session by co-ordinating subagents." | Message: "Added experimental chief-of-staff skill" |
| 2026-10-05 | `4588b32` | Added "This session will run for a long time, accruing tribal knowledge". | None given |
| 2026-10-06 | `7a030a8` | Added "Use background agents so you can stay in active dialogue with the user." | Message: "Added note about background agents" |
| 2026-10-06 | `2b47ffc`, `6fd9479` | "Directly Responsible Individual", tactical and strategic tracks, "pit of success", "no workarounds", "Be relentless in improving the environment. Use every user message as an excuse to search for these improvements." | Message: "More playing around with chief-of-staff skill" |
| 2026-10-19 | `5beb35b` | Added the Wiki section and "Write history, not the present". | PR 1304: an "LLM wiki, based on Karpathy's gist but without `log.md`" (https://github.com/mattpocock/skills/pull/1304) |
| 2026-10-29 | `7739eae` | Added "Start every subagent with a fresh context window." | Commit body: "Some Codex models fork the parent conversation when spawning a subagent, which inherits its context and defeats the point of a subagent." |
| 2026-10-31 | `5ae4816` | Shared wiki first. Added Procedures (retro, to-spec, to-tickets, implement-spec by relative path). | PR 1363 (https://github.com/mattpocock/skills/pull/1363) |
| 2026-11-24 | `4edd64a` | Rewrite from 75 to 55 lines. Dropped Schedules, the DRI framing and the Strategic View. New shape: Delegate, Remember, After each task. | PR 1473: "Matt decided `chief-of-staff` should focus less on strategy and schedules" (https://github.com/mattpocock/skills/pull/1473) |
| 2026-11-24 | `419dac7` | Relay rule lost its "2 to 4 lines". "After each task" became "After friction" and an offer. Conversation stays in the main session. | PR 1474, see below (https://github.com/mattpocock/skills/pull/1474) |
| 2026-11-24 | `742afa6` | "every task" became "the work" in the description and the opening line. | Commit body: "Align the description and opening line with keeping conversation in the main session" |

The direction of travel is clear and worth noting: every revision after 2026-10-19 either removed an absolute ("All work", "every task", "FIRST", "relentless", "2 to 4 lines") or turned an autonomous action into an offer.

The reasons behind the 2026-11-24 softening are the best evidence in the whole history. Verified (URL), PR 1474:

> Nine agents re-read `chief-of-staff` after #1473 and described how they would take it. [...] Every agent read "2 to 4 lines" as a hard cap and planned to cut detail. [...] One agent's first move was to change its own tooling unasked (bypassing worktree isolation). [...] One agent planned to delegate check-ins with the user.

### Other branches

`git log --all --oneline -- '*chief-of-staff*'` finds no newer version of the skill than `main`. Two branches hold changes that never reached `main`:

- `origin/chief-of-staff-brief-block` (commits `95ccf55`, `49043b4`, 2026-11-09). It added a block that "Every brief includes": **Commands** ("Run one plain command per call. On a refusal that asks for simpler commands, follow it and report it. On any other refusal, report and end."), **Report** ("a process-notes section covering refusals, overruns and slips") and **Stop condition** ("precise to the brief's scope. Name what it holds and what continues."). The first commit also had **Budget** ("hard limit: N tool calls"), removed three minutes later. PR 1404 was closed without merge. Its stated evidence: "14 subagents hit a worktree-isolation refusal, and under 'stop and report' some stopped with results unverified or partial" (https://github.com/mattpocock/skills/pull/1404). Why it was closed: `not settled`.
- `origin/chief-of-staff-wayfinder` (commit `7e3bf7d`, 2026-11-01). It added a Destination section: a `destination.md` wiki page with the destination, the "fog of war" and "out of scope", and a "frontier" from which the next task is chosen. PR 1369 is still open and predates the rewrite. Its body says: "Chief-of-staff may replace wayfinder, because the wiki outlives the session where a closed wayfinder map doesn't" and, as the "before" state, "chief-of-staff has no idea of where the goal is heading. Every task is picked from the latest user message, and scope decisions live only in context until compaction loses them." (https://github.com/mattpocock/skills/pull/1369)
- `origin/chief-of-staff-wiki` and `origin/chief-of-staff-shared-wiki-procedures` are the pre-squash branches of merged PRs 1304 and 1363.
- `origin/changeset-release/main` (`aef0fbc`) is the pending 1.4.0 release. Its `SKILL.md` is identical to `main`.
- A fifth change, a "Factory" rule for handing work to a remote software factory, was proposed in PR 1387 and closed with "this rule moves to a private factory-foreman skill instead of the public repo" (https://github.com/mattpocock/skills/pull/1387).

## The routing mechanism

There is no router in this skill. Stated plainly, because the name suggests one.

**What the main agent does itself and what it hands off.** One rule: "Hand each task's work to a background subagent started with a fresh context window" (`SKILL.md:11`). The main session keeps three things: the conversation ("ask the user questions, run interviews and check in with them from this session", `SKILL.md:11`), the wiki ("Your own context stays free for the user and for the wiki", `SKILL.md:11`; Query before every brief, `SKILL.md:37`), and the relay of results (`SKILL.md:15`). The wiki lint pass is itself delegated (`SKILL.md:38`). There is no size threshold and no rule for a task too small to be worth a subagent: `not settled`.

**How it picks an agent.** It does not. The skill names no agent types, ships no agent definitions and gives no selection rule. Named subagent roles exist only inside the skills it points at: `implement-spec` has an "exploration subagent", "implementer subagent" and "merger subagent" (`skills/engineering/implement-spec/SKILL.md:25`, `:29`, `:34`), and `code-review` has a Standards and a Spec sub-agent (`skills/engineering/code-review/SKILL.md:62`, `:68`). These are roles described in prose, not agent definition files.

**The fork between small and large work.** "Large chunks of work" go through `to-spec`, then `to-tickets`, then the issue tracker, then `implement-spec` (`SKILL.md:24`). What counts as large: `not settled`.

**What a brief contains.** "Brief the subagent with **context pointers**: wiki pages, research notes, commits, issues, files. Point at material rather than retyping it. Add the goal, what is already ruled out, and the scope." (`SKILL.md:13`). Before the brief, the main agent reads `index.md` and the pages it points to (`SKILL.md:37`). The same wording is in `implement-spec`: "Communicate primarily through **context pointers** [...] Don't duplicate information already available via pointers." (`skills/engineering/implement-spec/SKILL.md:17`). The term is defined in `skills/productivity/writing-for-agents/SKILL.md:12`.

**What a subagent returns.** Not specified. The skill says only "When it reports back" (`SKILL.md:15`). There is no report format, no length, no required evidence and no status field. The unmerged brief block (PR 1404) is the author's own attempt to fill this gap, and it is not in the skill. By contrast, `code-review` does set a return budget in the sub-agent prompt: "Under 400 words." (`skills/engineering/code-review/SKILL.md:66`, `:72`).

**A wording problem in Procedures.** The header says "Some procedures you delegate" and then "To run one, read its `SKILL.md` [...] and follow it" (`SKILL.md:21`). Who follows it, the main session or a subagent, is `not settled`. It matters: `to-spec` "takes the current conversation context" and says "Do NOT interview the user; just synthesize what you already know" (`skills/engineering/to-spec/SKILL.md:7`), which a fresh subagent cannot do, and both `to-spec` and `to-tickets` contain steps that need the user (`skills/engineering/to-spec/SKILL.md:17`, `skills/engineering/to-tickets/SKILL.md:42-56`). Inferred: the main session must run `to-spec` and `to-tickets` itself, and only `implement-spec` can sensibly be handed off.

## Parallelism

**In `chief-of-staff` itself: nothing.** The word "parallel" does not appear. The skill says "background subagent" (`SKILL.md:11`) and stops. How many agents, how work is split, how two agents are kept off the same files, and how results are merged are all `not settled` in this file. PR 1369 states the assumption outright while listing what it left out of wayfinder: "Tickets on the tracker, claiming by assignee, native blocking edges [...] These exist only to coordinate many threads, and chief-of-staff is one thread." (https://github.com/mattpocock/skills/pull/1369)

**In `implement-spec`, which it hands large work to: a full scheme.** Verified in `skills/engineering/implement-spec/SKILL.md`:

- Split: the tickets are "a **task graph** with blocking relationships", so "there is always a **frontier** of tickets which are ready to be grabbed" (`:13`). `to-tickets` produces those blocking edges and sizes each ticket "to fit in a single fresh context window" (`skills/engineering/to-tickets/SKILL.md:34`, `:38`).
- How many: no number. "run in the background where possible for maximum concurrency" (`:19`); the whole frontier runs at once (`:36`).
- Collisions: "a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch" (`:29`). Each one checks its worktree is based on the integration branch and merges the integration branch tip into its own branch before it reports done (`:30-32`).
- Merge: a separate "merger subagent" merges each finished branch into one integration branch (`:34`). When the frontier changes, more implementers start (`:36`).
- Shared context: an optional exploration subagent saves markdown notes "in a directory outside the repo, accessible by all future subagents" (`:25`).
- Close: one `code-review` over the integration branch, and all findings go to "a single fresh **implementer subagent**" (`:38`).

The author's own docs page lists where this breaks (`docs/engineering/implement-spec.md`, all verified):

- "Worktrees don't remove collisions; they postpone them to merge time." Two implementers added the same string under two names. The stated fix is a blocking edge between them, or exploration notes that fix the names (`:56`).
- On GitHub the blocked-by count only drops when a blocker closes, which is at the end of the run, so the tracker is "a stale one mid-run"; the orchestrator must track merges itself (`:60`).
- "A worktree holds only what git tracks." Tests that need gitignored fixtures "can silently skip there" and report green (`:68`).
- The review and fix loop has no stop rule: "it doesn't yet say when to stop after that fix"; one user reported "roughly four hours" (`:48`).
- It needs "A harness that runs subagents in the background and gives each one a git worktree"; otherwise "it is only a slower `implement`" (`:22`).
- For work that is truly unattended the author prefers a deterministic loop over an agent orchestrator: "faster, cheaper, and more reliable, because no agent makes the orchestration decisions" (`:64`).

**Other parallel patterns in the repo.**

- `wayfinder`: a session claims a ticket by assigning it "**first**, before any work, so concurrent sessions skip it" (`skills/engineering/wayfinder/SKILL.md:67`); research tickets are resolved by parallel subagents, each writing to "a throwaway `research/<name>` branch" (`:115`); "expect other sessions to be editing the tracker concurrently" (`:128`).
- `code-review`: two sub-agents in parallel "so they don't pollute each other's context"; inputs are checked before the fan-out ("A bad ref or empty diff should fail here, not inside two parallel sub-agents"); the two reports are kept apart: "Do **not** merge or rerank findings" (`skills/engineering/code-review/SKILL.md:11`, `:23`, `:78`).
- `codebase-design`: "Spawn 3+ sub-agents in parallel, each with a fresh context window", each with a different constraint (`skills/engineering/codebase-design/DESIGN-IT-TWICE.md:21-23`).

## State

What the skill writes down, and where (all verified in `SKILL.md`):

- **The wiki.** A folder of linked markdown pages (`:28`). `index.md` lists every page with a one-line summary (`:30`). One page per thing: "a decision, a recurring problem, a subsystem, a user preference" (`:31`). Sources are cited, never copied (`:32`). Location: a shared wiki that already exists, else a place agreed with the user (`:28`). No fixed path.
- **History only.** "The wiki is a historical record. It never claims to describe how things are now" (`:42`). Every claim is dated, code claims cite `repo@sha`, and a changed claim is superseded, not rewritten (`:44-47`).
- **Specs and tickets** go to the issue tracker, through `to-spec` and `to-tickets` (`:24`). The tracker is GitHub, GitLab or local files under `.scratch/` (`.out-of-scope/mainstream-issue-trackers-only.md:3-7`, `skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:7-11`).

What it does not write down:

- No task list, no board, no record of which subagents are running, what each was asked, or what is waiting on the user. The wiki is by rule not a status store (`:42`).
- No log. PR 1304 left `log.md` out "at Matt's request" (https://github.com/mattpocock/skills/pull/1304).
- No destination or scope page at HEAD; that is the open PR 1369.

What survives a session: the wiki, the issue tracker and git. What does not: any in-flight delegation. Inferred: after a compaction or a restart, the main session has no written record from which to tell what is still running.

## Human touchpoints

When it asks or offers (verified in `SKILL.md`):

- Questions, interviews and check-ins come from the main session only (`:11`).
- It agrees the wiki location with the user before the first write, if no shared wiki exists (`:28`).
- It offers a recurring job "When a task plainly recurs" (`:17`).
- After friction it offers an environment change and delegates it "once they accept"; "Every change to your own setup and tools starts as an offer" (`:51`, `:55`).

How it reports: "lead with the outcome and anything they must decide, and add detail only when it changes what they would do" (`:15`). That is the whole reporting rule.

What is absent: any channel other than the chat. There is no inbox, no async question, no review step for a human, and no board. The skill assumes the user is present in the session. The closest ideas in the repo are elsewhere:

- `wayfinder` types each ticket as **HITL** or **AFK**, and "the agent never stands in for the human's side" of a HITL ticket (`skills/engineering/wayfinder/SKILL.md:75`). It uses the tracker's native blocking links because that "renders the frontier _visually_ in the tracker's own UI, so the human sees what's takeable without opening the map" (`:69`).
- `software-factory` makes the ticket tracker "the factory's human interface" (`skills/in-progress/software-factory/SKILL.md:29`) and has the rule "A run never waits for a human: it ends, and the human's later change to the ticket tracker or git host triggers a new run" (`:19`).
- `loop-me` has "**Push right**: defer the checkpoint as far as it will go [...] so they are asked once, late, with everything prepared" and "**Brief**: [...] a tight, decision-ready summary (what was produced, why, and a link down to the asset itself), never the raw output" (`skills/in-progress/loop-me/SKILL.md:22-23`).
- `grilling`: "Finding _facts_ is your job, never the user's [...] dispatch a sub-agent [...] The _decisions_ are the user's" (`skills/productivity/grilling/SKILL.md:28`).

One contradiction inside the skill. The retro procedure says: "In place of retro's last step, decide yourself which candidates are worth pursuing, then pursue them" (`SKILL.md:23`). Retro's last step is "Present these candidates to the user" (`skills/engineering/retro/SKILL.md:25`). So retro findings become changes without the user. But `SKILL.md:51` says every change to the agent's setup and tools starts as an offer. PR 1363 confirms the first reading ("Retro findings now become changes without the user picking them first"), and PR 1474, which added the offer rule after an agent bypassed worktree isolation unasked, says the Procedures were "untouched". Which rule wins: `not settled`.

## Failure handling and verification

In `chief-of-staff` (verified):

- Friction ("a workaround, a retry, a blocked step") leads to one question, "what would have made that easier?", and an offer to change the environment (`SKILL.md:51`).
- A retro on "about one in five" subagent sessions, picking "first the ones where something went wrong" (`SKILL.md:23`). Retro reads session logs on the machine (`skills/engineering/retro/SKILL.md:13`).

Nothing else. The skill has no rule for a subagent that fails, hangs, returns partial work, or reports success falsely; no check of a subagent's report before it is relayed; no retry limit; no timeout. All `not settled`.

Observed failures, from the repo's own tracker (verified (URL)):

- **Nested background agents lose their results.** Issue 1370, open, labelled `bug` and `ready-for-human`: the coordinator dispatched two orchestrators in the background; each spawned a background implementer and stopped; "Their completion notifications arrive in the coordinator's (main) session, not in A's or B's"; "About 50 minutes were lost until the user asked 'what are they waiting for?'" (https://github.com/mattpocock/skills/issues/1370). This is exactly the shape `SKILL.md:23-24` sets up when `implement-spec` is itself delegated.
- **Model-driven polling.** Issue 1263: in Codex, the chief of staff "kept polling and reporting no change"; 10 waits, 10 empty, 550 seconds in one 714-second window. Closed as not planned, because the fix "is harness and tooling machinery" and "`chief-of-staff` is harness-neutral text" (https://github.com/mattpocock/skills/issues/1263). It came from a locally changed copy, so it is weak evidence about the upstream text.
- **Refusals and "stop".** PR 1404: "14 subagents hit a worktree-isolation refusal, and under 'stop and report' some stopped with results unverified or partial" (https://github.com/mattpocock/skills/pull/1404).
- **Wiki lint is model-only.** Issue 1372 asked for a script for the mechanical checks. Closed as not planned because it was not seen in a real session (https://github.com/mattpocock/skills/issues/1372).

Verification exists only downstream: each implementer builds with `tdd` (`skills/engineering/implement-spec/SKILL.md:31`), and one two-axis `code-review` runs at the end (`:38`). The repo's stated view on review: "the review agent should be responsible for imposing coding standards, not the implementation agent", because the reviewer has the least context pressure (`skills/engineering/retro/SKILL.md:31-35`).

Guards against runaway nesting are refused on principle: "The harness should be responsible for stopping infinite subagent loops, not skills" (`.out-of-scope/subagent-recursion.md:7`).

## Harness features it assumes

Verified in the text:

| Assumption | Where | Portable? |
| --- | --- | --- |
| The harness can start a subagent in the background and tell the main session when it ends | `SKILL.md:11`, `:15` | No. It is the core of the skill. Without it the main session blocks. |
| A subagent can start with a fresh context, not a fork | `SKILL.md:11`; `CLAUDE.md:27` ("Some harnesses (Codex, for one) fork the parent conversation by default") | The instruction is portable; whether it is obeyed depends on the harness. |
| Recurring or scheduled jobs | `SKILL.md:17` ("harness-permitting") | Optional by its own wording. |
| Skills are installed side by side in one flat folder, so `../retro/SKILL.md` resolves | `SKILL.md:21-24` | No. See below. |
| Session logs of subagents are on disk and readable | `SKILL.md:23`; `skills/engineering/retro/SKILL.md:13` | Harness-specific. |
| A git worktree per subagent | `skills/engineering/implement-spec/SKILL.md:29`; `docs/engineering/implement-spec.md:22` | Git is portable; automatic worktree isolation is not. |
| A Skill tool that subagents can call | `skills/engineering/implement-spec/SKILL.md:31`, `:38` | The repo treats it as common: "most harnesses expose skill invocation as a tool the model calls" (`.agents/invocation.md:16`). |
| An issue tracker configured by `/setup-matt-pocock-skills` | `skills/engineering/implement-spec/SKILL.md:9` | Portable; a local markdown tracker exists. |
| User-only invocation flags for Claude Code and Codex | `SKILL.md:4`; `agents/openai.yaml:4-5` | Two harnesses covered. |

The relative-path trick is fragile and the author says so. The repo's own convention is the opposite: dependencies are a call to the Skill tool, "not deep `../other-skill/FILE.md` cross-references" (`.agents/invocation.md:16`). `chief-of-staff` breaks it because the four skills are user-invoked and "no other skill can call" a user-invoked skill (`.agents/invocation.md:8`, `:22`). PR 1363 records the cost: inside the repo the paths "don't resolve, because chief-of-staff is in `in-progress/` and the other four are in `engineering/`"; on a symlinked install the Read tool works "because it resolves the path as text" while shell `ls` fails; and "If a harness doesn't install skills side by side, the relative paths won't resolve and the procedures fail to load" (https://github.com/mattpocock/skills/pull/1363). Inferred: a user who installs only this skill with `--skill=chief-of-staff` gets a skill whose Procedures section points at files that are not there.

What would move to another harness without change: the wiki rules, the content of a brief, the relay rule and the friction rule. They are plain prose with no tool names. The repo's policy is to keep it that way: a "harness-specific branch" does not clear the bar (`SCOPE.md:10`), and a harness's native question tool is refused (`.out-of-scope/native-question-tool.md:3-11`).

## How it fits the author's other skills

- **Hands off to:** `retro`, `to-spec`, `to-tickets`, `implement-spec` (`SKILL.md:23-24`), and through `implement-spec` to `tdd` and `code-review`.
- **Shares vocabulary with:** `implement-spec` (context pointers, background, fresh context) and `writing-for-agents` (context pointer, `skills/productivity/writing-for-agents/SKILL.md:12`). The friction list (`SKILL.md:53-55`) is a short form of `retro`'s categories (`skills/engineering/retro/SKILL.md:17-23`).
- **May replace:** `wayfinder`, by the open PR 1369. Wayfinder is the many-session, tracker-backed planner; `chief-of-staff` is the one-session, wiki-backed doer.
- **Sits beside:** `software-factory` (`skills/in-progress/software-factory/SKILL.md`), which is the remote, event-driven version of the same idea. The bridge between the two was moved to a private skill (PR 1387).
- **Not part of the main flow.** The documented flow is `grill-with-docs → to-spec → to-tickets → implement-spec → retro` (`docs/engineering/implement-spec.md:83`), and the user is the one who moves between the steps. The README's stated philosophy is against a process owner: "Approaches like GSD, BMAD, and Spec-Kit try to help by owning the process. But while doing so, they take away your control" and the skills are meant to be "small, easy to adapt, and composable" (`README.md:17-19`). `chief-of-staff` is the one skill that takes the dispatcher's seat, which may be why it is still beta. That last clause is inferred.
- **Subagent as one of five moves.** The repo's general rule for when to use a subagent is in `ask-matt`: "**4. Can the task be done AFK?** Is it scoped tightly enough to run with you away from the keyboard, no steering? Then send it to a **subagent**" (`skills/engineering/ask-matt/PHASE-BOUNDARIES.md:36`). `chief-of-staff` drops that test and delegates all work.

## What is missing or unfinished

Given the `in-progress` status, read at HEAD:

1. No agent definitions and no rule for choosing an agent.
2. No return contract for a subagent. The attempt (PR 1404) was closed.
3. No rule for parallel work: number, split, collisions, merge.
4. No state for work in flight. The wiki is history by rule.
5. No goal or scope record. The attempt (PR 1369) is open and stale against the rewrite.
6. No failure handling and no check of a subagent's report.
7. The nested-agent notification bug (issue 1370) is open and unanswered.
8. Two rules contradict: act alone on retro findings (`SKILL.md:23`), offer every setup change (`SKILL.md:51`).
9. "Procedures you delegate" is unclear about who runs `to-spec` and `to-tickets` (`SKILL.md:21`).
10. The Procedures depend on an install layout the repo does not guarantee.
11. No docs page, no router entry, no author write-up found. Two web searches found only third-party skill directories that mirror older text. Whether the author has explained the skill in a post or video: `not settled`.
12. The latest text has not been tested by the author's own method: PR 1474 says "No re-read has been run on this branch yet."

## Patterns worth adopting

Each has its evidence and the reason it fits a parallel-subagent router.

1. **The conversation stays in the main session; subagents only work.** Evidence: `SKILL.md:11`; added after "One agent planned to delegate check-ins" (PR 1474). Reason: it gives one place where questions to the human are raised, which is what an inbox needs. A subagent that needs a decision should return it, not ask it.

2. **Brief by pointer, plus goal, what is ruled out, and scope.** Evidence: `SKILL.md:13`; `skills/engineering/implement-spec/SKILL.md:17`. Reason: short briefs, no drift between a retyped summary and its source. "What is already ruled out" is the cheapest way to stop a subagent repeating work. For briefs that wait in a queue, the triage reference adds: describe behaviour and interfaces, give testable acceptance criteria, state what is out of scope, and avoid file paths and line numbers because they go stale (`skills/engineering/triage/AGENT-BRIEF.md:9-37`).

3. **Start each subagent with a fresh context, and say so.** Evidence: `CLAUDE.md:27`; commit `7739eae`. Reason: some harnesses fork by default. This is the one cross-harness trap the repo documents.

4. **Relay rule with a target, not a length.** Evidence: `SKILL.md:15`; "9/9 agents echoed '2 to 4 lines' as a cap" (PR 1474). Reason: it is the right rule for an inbox message too: outcome, then what the human must decide, detail only when it changes their action. And it shows that a number in a prompt is read as a hard limit. The same happened to "hard limit: N tool calls", removed in `49043b4`.

5. **Every change to the agent's own setup starts as an offer.** Evidence: `SKILL.md:51`; one agent "bypassing worktree isolation" unasked (PR 1474). Reason: a router with many agents and tools needs a clear line between doing the task and changing its own environment.

6. **Improve the environment after friction, not on every turn.** Evidence: `SKILL.md:51`; the removed text "Use every user message as an excuse to search for these improvements" (commit `4edd64a`, PR 1473). Reason: the always-on version made every reply start with an environment review. A trigger tied to an observed event (workaround, retry, blocked step) is checkable.

7. **Write memory as dated history with commit citations, and supersede, never rewrite.** Evidence: `SKILL.md:42-47`; sources cited, never copied (`SKILL.md:32`). Reason: any durable note a router writes will be read later by an agent that cannot tell whether it is still true. The `handoff` skill makes the same move: "every claim was true then but may have moved on: check any state [...] before acting on it" (`skills/productivity/handoff/SKILL.md:10`). Use it for the memory layer, not for task status.

8. **For real parallel work, use a task graph and its frontier, one worktree and branch per task, one integration branch, and a separate merger.** Evidence: `skills/engineering/implement-spec/SKILL.md:13`, `:29-36`. Reason: it is the only worked-out parallel scheme in the repo, and its failure cases are documented (see "avoid" 6). A kanban board is a natural home for a frontier: blocked, ready, claimed, done.

9. **Claim before work.** Evidence: `skills/engineering/wayfinder/SKILL.md:67`. Reason: the simplest answer to "What stops two runs doing the same work?", which `software-factory` lists as a question every task must answer (`skills/in-progress/software-factory/SKILL.md:94`).

10. **Type each task as needing a human or not, before dispatch.** Evidence: HITL and AFK in `skills/engineering/wayfinder/SKILL.md:75`; the AFK test in `skills/engineering/ask-matt/PHASE-BOUNDARIES.md:36`. Reason: it is the routing question a chief of staff actually has: delegate and walk away, or keep it in the conversation.

11. **A run never waits for a human; it ends, and the human's answer starts the next run.** Evidence: `skills/in-progress/software-factory/SKILL.md:19`; "Push right" in `skills/in-progress/loop-me/SKILL.md:22`. Reason: it fits an async inbox directly, and it avoids the idle-agent and polling failures seen in issues 1370 and 1263.

12. **Check inputs before fanning out, give sub-agents a word budget in the brief, and keep independent reports separate.** Evidence: `skills/engineering/code-review/SKILL.md:23`, `:66`, `:78`. Reason: cheap, and each one prevents a specific waste: N agents failing on the same bad input, long reports filling the router's context, one reviewer's findings hiding another's.

13. **Sample retros, worst sessions first.** Evidence: `SKILL.md:23`; the wording moved from "every time you finish a run that dispatched many subagents" (`afbad98`) to "about one in five" eight minutes later (`a151256`). Reason: a retro on every run "mostly produces rules nobody needed" (`docs/engineering/retro.md:35`). Adopt the sampling; send the findings to the human (see "avoid" 4).

14. **Test a prompt by having several agents read it and say what they would do.** Evidence: PR 1474 ("Nine agents re-read `chief-of-staff` [...] and described how they would take it"). Reason: it found three misreadings in one pass, with no real run. Verified (URL) only; the method is not written down in the repo.

## Patterns to avoid or that do not fit

1. **Delegation with no return contract.** Evidence: `SKILL.md:15` says only "When it reports back". PR 1404 records the result: four wordings of the refusal rule across briefs, and subagents that "stopped with results unverified or partial". Reason: a router that merges many results needs each one to say what was done, what was not, what was checked, and what needs a decision. Define it once in the agent definition or the brief template.

2. **No written state for work in flight.** Evidence: the wiki "never claims to describe how things are now" (`SKILL.md:42`); PR 1369 admits tasks are "picked from the latest user message" and scope lives "only in context until compaction loses them". Reason: with parallel agents and a human who is away, the board has to be the record. This skill offers nothing to copy here.

3. **Nested background orchestrators.** Evidence: issue 1370 (50 minutes idle because completion notices went to the top session). `SKILL.md:23-24` invites this shape by delegating `implement-spec`, which spawns its own background agents. Reason: either keep fan-out at one level, with the router as the only parent, or state who forwards what. The repo refuses to put depth limits in prose (`.out-of-scope/subagent-recursion.md:7`). Inferred: for a design that ships agent definitions, the tool list of each agent is the place to enforce it.

4. **Acting alone on retro findings.** Evidence: `SKILL.md:23` against `SKILL.md:51`; PR 1363's own blast-radius note. Reason: it contradicts the offer rule in the same file, and `retro` itself is deliberately proposal-only after a user was "burned by auto-hooks that blocked good changes" (`docs/engineering/retro.md:35`).

5. **Reaching other skills by `../name/SKILL.md`.** Evidence: `SKILL.md:21-24`; `.agents/invocation.md:16` (the repo's own rule against it); PR 1363 (fails in the repo layout and in any non-flat install). Reason: a skill that must work across harnesses cannot depend on where siblings land on disk. Either make shared procedures model-invoked, or put them in files inside the skill's own folder.

6. **Trusting worktrees and the tracker during a parallel run.** Evidence: `docs/engineering/implement-spec.md:56` (collisions move to merge time), `:60` (blocked-by counts are stale mid-run), `:68` (tests skip silently in a worktree without gitignored fixtures), `:48` (review and fix loop with no stop rule, "roughly four hours"). Reason: these are observed failures of the exact scheme in "adopt" 8. Take the scheme with its fixes: the router tracks merges itself, shared names are fixed before fan-out, verification that needs untracked files runs in the main checkout, and every loop has a cap. The cap is also the author's rule elsewhere: "cap every loop of runs at a few tries before a human" (`skills/in-progress/software-factory/SKILL.md:62`).

7. **"Delegate everything" as an absolute.** Evidence: the wording walked back three times, "All work should be done in subagents" (`e47c149`), "every task" (`4edd64a`), "the work" (`742afa6`), and still gives no threshold. The repo's own general rule is narrower: use a subagent when the task can run AFK (`skills/engineering/ask-matt/PHASE-BOUNDARIES.md:36`), and "Every move except **Continue** turns a **primary source** into a **secondary source**" (`:44`). Reason: a subagent costs a brief and a lossy report. A router needs a stated rule for what it does itself.

8. **Leaving waiting to the model.** Evidence: issue 1263 (10 empty polls in 12 minutes), closed because the skill is "harness-neutral text". Reason: fair for a public skill; not a constraint for a design that names its harnesses. Say how the router learns that an agent finished, per harness. Weak evidence: the report came from a modified copy.

9. **Harness-neutral text as a hard rule.** Evidence: `SCOPE.md:10`; `.out-of-scope/native-question-tool.md:7` ("Naming one harness's tool in the skill means either a harness-specific branch in every grilling skill, or a skill that only works properly in one place"). Reason: this does not fit a design built around a named inbox, review tool and board. The useful part is the split it implies: keep the portable rules (briefs, relay, memory) apart from the tool-specific wiring.

10. **A single-thread mental model.** Evidence: PR 1369, "chief-of-staff is one thread", used as the reason to leave out claims, blocking edges and task types. Reason: those are exactly what a parallel router needs. Take them from `wayfinder` and `implement-spec`, not from this skill.

11. **Persona and intensity words.** Evidence: removed in `4edd64a`: "Directly Responsible Individual", "FIRST consider", "Be relentless". PR 1473 gives the effect: sessions led "every reply with an environment review". Reason: the author tried it and took it out. This sits oddly with `writing-for-agents`, which recommends a stronger word such as "_relentless_" when a weak one is a no-op (`skills/productivity/writing-for-agents/SKILL.md:81`); the lesson from this skill is that such a word on an always-on rule over-fires.

## Open questions

1. Why was the brief block (PR 1404) closed and then not carried into the rewrite two weeks later? `not settled`. It is the nearest thing to a return contract the author wrote.
2. Will the Destination section (PR 1369) land, and will `chief-of-staff` replace `wayfinder`? `not settled`; the PR is open and predates the rewrite.
3. Who runs `to-spec` and `to-tickets` under "procedures you delegate"? `not settled`.
4. Which rule wins: act alone on retro findings, or offer every setup change? `not settled`.
5. What does the main agent do itself when a task is trivial? `not settled`.
6. How should a nested child's result reach its parent (issue 1370)? Unanswered by the author as of the commit read.
7. Has the current text been run in real sessions? PR 1474 says no re-read was run after its change; no later evidence found.
8. What is in the private "factory-foreman" skill (PR 1387)? Not public. It is where the author took the question of when a chief of staff hands work to remote runners.
9. Does the wiki lint pass work in practice without a script (issue 1372)? No observed session either way.
10. Is there an author post or video on this skill? None found in two web searches on 2026-12-06. `not settled`.
