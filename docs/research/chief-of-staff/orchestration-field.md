# Orchestrating parallel LLM subagents: what the field's primary sources say

Date: 2026-12-06

Scope: the design of an orchestrator (router, lead, "chief of staff") that hands work to parallel subagents and keeps a human informed. Three repos are covered by other notes and are left out here: jdpolasky/chief-of-staff-2, deepseek-ai/dsh-superagent-prototype and the mattpocock/skills chief-of-staff.

## One-line answer

Keep one capable lead that owns the plan, the writes and the conversation with the human. Fan out only work that is broad, independent and mostly read-only, to fresh-context workers that get a brief with an objective, constraints, boundaries and a definition of done, and that return a compact report plus artifacts in files. Check results with an independent verifier that has explicit criteria. Keep state in files or a tracker, not in the lead's context. Expect 3 to 15 times the tokens of a single agent. The measured gain depends on the shape of the task, not on the number of agents, and the newest first-party guidance (Anthropic, October 2026) says to fold a subagent back into the main loop whenever an eval does not show it earns its place.

## How to read this note

- `primary` means the organisation that built or measured the thing wrote the source. `secondary` means community practice or a report about someone else's system.
- `not settled` marks a claim I could not confirm from a primary source.
- Quotes are verbatim from the fetched page unless the entry says "via summarising fetch". Partway through the work the shell was blocked, so the later sources (community repos, mostly) were read through a fetch tool that summarises pages with a small model. Quotes from those pages are flagged and should be checked against the source before they are reused.
- Vendor numbers are the vendor's own evaluations. None of them was reproduced here.
- In quotes, curly apostrophes and quotation marks are written as straight ones, and an ellipsis marks a cut. Nothing else is changed.
- Author affiliations of the research papers (the "Owner" column) are from memory, not from the fetched pages. The author names, dates and URLs are from the pages.

## Sources read

| Source | Owner | Date | Kind | URL |
|---|---|---|---|---|
| Building effective agents | Anthropic | 2024-12-19 (old, still the base vocabulary) | primary | https://www.anthropic.com/engineering/building-effective-agents |
| How we built our multi-agent research system | Anthropic | 2025-06-13 | primary | https://www.anthropic.com/engineering/multi-agent-research-system |
| Effective context engineering for AI agents | Anthropic | 2025-09-29 | primary | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents |
| Effective harnesses for long-running agents | Anthropic | 2025-11-26 | primary | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents |
| Building multi-agent systems: when and how to use them | Anthropic | 2026-01-23 | primary | https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them |
| Building a C compiler with a team of parallel Claudes | Anthropic (N. Carlini) | 2026-02-05 | primary | https://www.anthropic.com/research/building-c-compiler |
| Harness design for long-running application development | Anthropic (P. Rajasekaran) | 2026-03-24 | primary | https://www.anthropic.com/research/harness-design-long-running-apps |
| How and when to use subagents in Claude Code | Anthropic | 2026-04-07 | primary | https://claude.com/resources/articles/subagents-in-claude-code |
| Scaling Managed Agents: decoupling the brain from the hands | Anthropic | 2026-04-08 | primary | https://www.anthropic.com/research/managed-agents |
| Multi-agent coordination patterns: five approaches | Anthropic | 2026-04-10 | primary | https://claude.com/resources/articles/multi-agent-coordination-patterns |
| Agent view in Claude Code | Anthropic | 2026-05-11 | primary | https://claude.com/resources/articles/agent-view-in-claude-code |
| Introducing dynamic workflows in Claude Code | Anthropic | 2026-05-28 | primary | https://claude.com/resources/articles/introducing-dynamic-workflows-in-claude-code |
| Building effective human-agent teams | Anthropic | 2026-06-24 | primary | https://claude.com/resources/articles/building-effective-human-agent-teams |
| How Block orchestrates Claude Fable across thousands of pull requests | Anthropic (customer interview) | 2026-10-08 | secondary (practice report) | https://claude.com/resources/articles/how-block-orchestrates-claude-fable-across-thousands-of-pull-requests |
| Building agents: when to fold subagents into your main agent loop | Anthropic (D. Sarkis) | 2026-10-22 | primary | https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop |
| Building always-on agents | Anthropic (W. Hu) | 2026-11-13 | primary | https://claude.com/resources/articles/building-always-on-agents |
| Claude Code docs: run agents in parallel; agent teams; dynamic workflows; subagents; costs | Anthropic | fetched 2026-12-06 | primary | https://code.claude.com/docs/en/agents.md , https://code.claude.com/docs/en/agent-teams.md , https://code.claude.com/docs/en/workflows.md , https://code.claude.com/docs/en/sub-agents.md , https://code.claude.com/docs/en/costs.md |
| Prompting Claude Fable 5.2 | Anthropic | fetched 2026-12-06 | primary | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2 |
| Agents SDK docs: agent orchestration; handoffs; tools (agents as tools) | OpenAI | fetched 2026-12-06 from `main` | primary | https://openai.github.io/openai-agents-python/multi_agent/ , https://github.com/openai/openai-agents-python/blob/main/docs/handoffs.md , https://github.com/openai/openai-agents-python/blob/main/docs/tools.md |
| A practical guide to building agents (PDF) | OpenAI | 2025-04-07 (PDF creation date; old) | primary | https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf |
| Codex docs: Subagents; Prompting GPT-6.2 in Codex | OpenAI | fetched 2026-12-06 | primary | https://learn.chatgpt.com/docs/agent-configuration/subagents.md , https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra.md |
| ADK docs: multi-agent workflow patterns; collaborative agent teams; parallel agents | Google | collaboration page last changed 2026-10-16 | primary | https://github.com/google/adk-docs/blob/main/docs/workflows/patterns.md , https://github.com/google/adk-docs/blob/main/docs/workflows/collaboration.md , https://github.com/google/adk-docs/blob/main/docs/agents/workflow-agents/parallel-agents.md |
| Magentic-One: a generalist multi-agent system | Microsoft Research | 2024-11-07 (old; its ledger design is still shipped) | primary | https://arxiv.org/abs/2411.04468 |
| Magentic-UI: towards human-in-the-loop agentic systems | Microsoft Research | 2025-07-30 | primary | https://arxiv.org/abs/2507.22358 |
| Agent Framework: Magentic orchestration; orchestrations overview | Microsoft | updated 2026-10-06 and 2026-08-25 | primary | https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/magentic , https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/ |
| Benchmarking multi-agent architectures | LangChain | 2025-06-10 | primary | https://www.langchain.com/blog/benchmarking-multi-agent-architectures |
| How and when to build multi-agent systems | LangChain (H. Chase) | 2025-06-16 | primary for LangChain's position, secondary for the two posts it reads | https://www.langchain.com/blog/how-and-when-to-build-multi-agent-systems |
| Choosing the right multi-agent architecture | LangChain | 2026-01-14 | primary | https://www.langchain.com/blog/choosing-the-right-multi-agent-architecture |
| Don't Build Multi-Agents | Cognition (W. Yan) | 2025-06-12 | primary | https://cognition.ai/blog/dont-build-multi-agents |
| Devin can now manage Devins | Cognition | 2026-03-19 | primary | https://cognition.ai/blog/devin-can-now-manage-devins |
| Multi-Agents: What's Actually Working | Cognition (W. Yan) | 2026-04-22 | primary | https://cognition.ai/blog/multi-agents-working |
| Devin Fusion | Cognition | 2026-06-29 (data updated 2026-08-07) | primary | https://cognition.ai/blog/devin-fusion |
| Making Fable Cheaper Than Opus | Cognition | 2026-07-13 | primary | https://cognition.ai/blog/making-fable-cheaper-than-opus |
| Scaling long-running autonomous coding | Cursor | 2026-01-14 | primary | https://cursor.com/blog/scaling-agents |
| Towards self-driving codebases | Cursor | 2026-02 (the page shows Feb 5, 2026; not double-checked) | primary | https://cursor.com/blog/self-driving-codebases |
| Why Do Multi-Agent LLM Systems Fail? (MAST) | Cemri et al. (UC Berkeley-led) | 2025-03-17, v3 2025-10-26 | primary (research) | https://arxiv.org/abs/2503.13657 |
| Towards a Science of Scaling Agent Systems | Kim et al. (Google-led) | 2025-12-09, v3 2026-04-08 | primary (research) | https://arxiv.org/abs/2512.08296 |
| MAS-Orchestra / MASBENCH (abstract only) | Ke et al. (Salesforce AI Research) | 2026-01-21, v5 2026-05-21, ICML 2026 | primary (research) | https://arxiv.org/abs/2601.14652 |
| DecisionBench (abstract only) | Gao et al. | 2026-05-18 | primary (research) | https://arxiv.org/abs/2605.19099 |
| SearchSwarm (abstract only) | Lan et al. | 2026-06-08 | primary (research) | https://arxiv.org/abs/2606.09730 |
| Quantifying Overclaiming Propensity in Frontier LLM Agents (abstract only) | Smyth et al. | 2026-09-17 | primary (research) | https://arxiv.org/abs/2609.20812 |
| MS-Eval (abstract only) | Ding et al. | 2026-10-16 | primary (research) | https://arxiv.org/abs/2610.22869 |
| Lost In Delegation (abstract only) | Stojanovska et al., NeurIPS 2026 | 2026 | primary (research) | https://neurips.cc/virtual/2026/169037 |
| Community packs and tools (see the section near the end) | various | 2025 to 2026 | secondary | listed there |

## 1. The delegation decision

### 1.1 Single agent first

- What: start with one agent and good tools, and add agents only when a measured limit appears. Every vendor states this as the default.
- Owners: Anthropic 2024, "we recommend finding the simplest solution possible, and only increasing complexity when needed" (https://www.anthropic.com/engineering/building-effective-agents). OpenAI 2025, "Our general recommendation is to maximize a single agent's capabilities first" (https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf). LangChain 2026, "Start with a single agent and good prompt engineering. Add tools before adding agents" (https://www.langchain.com/blog/choosing-the-right-multi-agent-architecture).
- Evidence: Anthropic reports "teams invest months building elaborate multi-agent architectures only to discover that improved prompting on a single agent achieved equivalent results", and "multi-agent implementations typically use 3-10x more tokens than single-agent approaches for equivalent tasks" (https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them).
- Works when: the task fits one context, is sequential, or needs shared state.
- Cost: none beyond the limits it runs into (context pollution, tool overload).
- Counter-evidence: Anthropic's own research system and LangChain's benchmark show single agents failing on breadth and on many distractor domains (entries 1.3 and 1.5).

### 1.2 Three conditions that justify a subagent

- What: add a subagent only for context protection, for real parallelism, or for specialisation (tools or conflicting instructions). Outside these the coordination cost is larger than the gain.
- Owner: Anthropic, 2026-01-23, restated 2026-10-22 (https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them , https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop).
- Evidence: field observation, no benchmark. "we've identified three situations where multiple agents consistently outperform a single agent: when context pollution degrades performance, when tasks can run in parallel, and when specialization improves tool selection or task focus. Outside these situations, the coordination costs typically exceed the benefits."
- Thresholds given: context isolation pays "when subtasks generate high context volume (more than 1000 tokens) but most of that information is irrelevant to the main task"; tool trouble starts at "15-20+ tools". For Claude Code: "When a task requires exploring ten or more files, or involves three or more independent pieces of work, that's a strong signal to direct Claude toward subagents" (https://claude.com/resources/articles/subagents-in-claude-code).
- Cost: "Every additional agent represents another potential point of failure, another set of prompts to maintain, and another source of unexpected behavior."
- Counter-evidence: the same article says compaction and tool search weaken two of the three reasons, and "These thresholds will shift as models improve."

### 1.3 Breadth-first fan-out to spend more tokens

- What: for a broad question with independent directions, a lead spawns parallel subagents, each with its own context window. The gain comes mostly from spending more tokens on the problem.
- Owner: Anthropic, 2025-06-13 (https://www.anthropic.com/engineering/multi-agent-research-system).
- Evidence: "a multi-agent system with Claude Opus 4 as the lead agent and Claude Sonnet 4 subagents outperformed single-agent Claude Opus 4 by 90.2% on our internal research eval." On BrowseComp "token usage by itself explains 80% of the variance". Cost: "agents typically use about 4× more tokens than chat interactions, and multi-agent systems use about 15× more tokens than chats."
- Works when: "valuable tasks that involve heavy parallelization, information that exceeds single context windows, and interfacing with numerous complex tools."
- Fails when: "domains that require all agents to share the same context or involve many dependencies between agents are not a good fit for multi-agent systems today. For instance, most coding tasks involve fewer truly parallelizable tasks than research".
- Counter-evidence: the eval is internal and the baseline is one model generation old. Anthropic later wrote "The primary benefit of parallelization is thoroughness, not speed" and that such systems "often take longer overall than single-agent systems" (https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them).

### 1.4 Read fans out, write stays single

- What: parallelise reading (search, exploration, review, triage) freely. Keep writing in one thread, or split it only along hard boundaries.
- Owners: LangChain 2025, "Multi-agent systems that primarily 'read' are easier than those that 'write'" (https://www.langchain.com/blog/how-and-when-to-build-multi-agent-systems). OpenAI Codex docs: "use parallel agents for read-heavy tasks such as exploration, tests, triage, and summarization. Be more careful with parallel write-heavy workflows, because agents editing code at once can create conflicts and increase coordination overhead" (https://learn.chatgpt.com/docs/agent-configuration/subagents.md). Cognition 2026: "multi-agent systems work best today when writes stay single-threaded and the additional agents contribute intelligence rather than actions" (https://cognition.ai/blog/multi-agents-working). Claude Code docs: "If you're new to agent teams, start with tasks that have clear boundaries and don't require writing code" (https://code.claude.com/docs/en/agent-teams.md).
- Evidence: agreement of four vendors from practice. Cognition's reason: "Actions carry implicit decisions, and conflicting decisions carry bad results" (https://cognition.ai/blog/dont-build-multi-agents).
- Counter-evidence: Cursor, Anthropic's C compiler project, Devin's managed Devins and Claude Code dynamic workflows all run many parallel writers (section 4). Cognition's answer is that those demos "all share a property most real software doesn't: a simple, verifiable success criterion."

### 1.5 Match the architecture to the task structure

- What: multi-agent help is a property of the task. Decomposable tasks gain; sequential, tool-heavy or already-solved tasks lose.
- Owner: Kim et al., "Towards a Science of Scaling Agent Systems" (https://arxiv.org/abs/2512.08296).
- Evidence: 260 configurations, six benchmarks, five architectures, three model families. "Relative performance change compared to single-agent baseline ranges from +80.8% on decomposable financial reasoning to -70.0% on sequential planning". From the paper body: "tasks where single-agent performance already exceeds 45% accuracy experience negative returns from additional agents", and "Independent systems amplify trace-level errors 17.2× through unchecked error propagation ... Centralized coordination, however, contains this to 4.4×".
- Supporting research (abstracts only): MS-Eval, "MAD-SAE generally raises cost with contingent payoff ... unnecessary or redundant delegation turns the same cost into pure overhead" (https://arxiv.org/abs/2610.22869). Lost In Delegation, "delegation provides no significant accuracy gains over non-delegated setups", and when the task needs knowledge the orchestrator lacks, "delegation can become highly inaccurate, while direct tool use with the same LLM performs much better" (https://neurips.cc/virtual/2026/169037). MAS-Orchestra: "MAS gains depend critically on task structure, verification protocols, and the capabilities of both orchestrator and subagents, rather than holding universally" (https://arxiv.org/abs/2601.14652).
- Works when: the subtasks are independent and the single-agent baseline is weak.
- Counter-evidence: the paper's predictive model has a cross-validated R² of 0.373, so much variance is unexplained. Its "multi-agent" variants are generic topologies, not tuned products.

### 1.6 Fold subagents back into the main loop

- What: replace routers, planners and domain subagents with one agent that loads skills and tools on demand. Keep a subagent only if an eval shows the folded version scores worse.
- Owner: Anthropic Applied AI, 2026-10-22 (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop). This is the newest first-party statement in the set.
- Evidence: "a single agent with skills frequently outperformed both the one-prompt-for-everything design and the subagent design on quality, and often at a lower cost and latency per task." "One customer that evaluated their multi-agent harness against a single agent loop saw a roughly 2x faster runtime with the latter." No dataset is published.
- Conditions to keep a subagent: "A single agent loop hits measurable performance degradation from context bloat, or Multiple tasks need to be tackled in parallel with fresh context windows that can be discarded once the task is done, or A single agent struggles to select appropriate tools or there are conflicting instructions in the system prompt."
- Cost: discipline. "a carefully managed system prompt, skill and tool descriptions that trigger at the right times". Folding can break a passing process: "a break like this one only showed up in one run out of two".
- Counter-evidence: the article is about enterprise assistants built on the API, not about coding fan-out. In the same months Anthropic shipped dynamic workflows that run "tens to hundreds of parallel subagents in a single session" (https://claude.com/resources/articles/introducing-dynamic-workflows-in-claude-code).

### 1.7 Tell the lead what delegation costs

- What: put the cost of a subagent, when it is worth it and how to brief it into the description of the delegation tool, and remove standing "always delegate" lines.
- Owner: Anthropic prompting guide for Claude Fable 5.2 (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2).
- Evidence: "In Anthropic's testing at `high` effort, a longer description focused on this roughly halved the number of subagents compared to a shorter version." "subagents can account for a large part of what a session costs, so check which model your subagents use by default."
- Works when: the harness already invites delegation. "If your subagent tool has a plain description and nothing else in your prompts asks for delegation, you likely don't need one."
- Counter-evidence: Cognition found that forcing more delegation on a model that under-delegates "tends to decrease performance" (https://cognition.ai/blog/making-fable-cheaper-than-opus). The amount of delegation is a judgment that prompts move only partly.

## 2. The brief

### 2.1 The four-part brief

- What: each subagent gets an objective, an output format, guidance on tools and sources, and task boundaries.
- Owner: Anthropic, 2025-06-13 (https://www.anthropic.com/engineering/multi-agent-research-system).
- Evidence: "Each subagent needs an objective, an output format, guidance on the tools and sources to use, and clear task boundaries. Without detailed task descriptions, agents duplicate work, leave gaps, or fail to find necessary information." The thin brief 'research the semiconductor shortage' led to "one subagent explored the 2021 automotive chip crisis while 2 others duplicated work investigating current 2025 supply chains".
- Works when: the lead knows enough to draw the boundaries.
- Failure when thin: duplicated work, gaps, misread tasks. Cognition's version: two subagents build a Mario-style background and a bird that does not fit (https://cognition.ai/blog/dont-build-multi-agents).
- Counter-evidence: none against the four parts. The disagreement is about how much more context to send (2.4).

### 2.2 Constraints and a definition of done, not dictated steps

- What: the brief states outcomes, constraints, edge cases and what "done" means, and leaves the method to the worker.
- Owner: Cognition, 2026-07-13 (https://cognition.ai/blog/making-fable-cheaper-than-opus). Cursor says the same of prompts (https://cursor.com/blog/self-driving-codebases).
- Evidence: 3,000 evaluation sessions on Cognition's FrontierCode 1.1. The lead that wrote "a design doc" style brief scored 60.7 at $1.86 a run; the lead that "dictates" scored 54.6 at $2.04. One case: a constraint written into the brief ("operator() must be O(1) in pointer length: NO full token scan") was met by the worker (score 94), while the lead that implemented by hand "forgot the constraint" (score 25). "Fable's handoffs enumerated constraints, edge cases, and a definition of 'done'". Cursor: "Constraints are more effective than instructions. 'No TODOs, no partial implementations' works better than 'remember to finish implementations.'"
- Works when: the worker is capable and the lead has done enough reconnaissance to know the constraints.
- Cost: a lead without context writes confident, wrong constraints. Anthropic's planner was kept high-level because "if the planner tried to specify granular technical details upfront and got something wrong, the errors in the spec would cascade into the downstream implementation" (https://www.anthropic.com/research/harness-design-long-running-apps). Cognition: "Managers trained on small-scoped delegation default to being overly prescriptive, which backfires when the manager lacks deep codebase context" (https://cognition.ai/blog/multi-agents-working).
- Counter-evidence: the benchmark and both leads are vendor-run and one comparison; the result may be a property of the two models compared.

### 2.3 The brief is the worker's only context

- What: a fresh subagent does not see the lead's conversation, so everything task-specific must be in the spawn prompt.
- Owners: Claude Code docs, "they don't inherit the lead's conversation history ... Include task-specific details in the spawn prompt" (https://code.claude.com/docs/en/agent-teams.md). OpenAI Codex docs: "A good subagent prompt should explain how to divide the work, whether Codex should wait for all agents before continuing, and what summary or output to return" (https://learn.chatgpt.com/docs/agent-configuration/subagents.md).
- Evidence: design fact of the harnesses. Lost In Delegation names "distorted delegated queries" as a failure mode at the interface (https://neurips.cc/virtual/2026/169037).
- Cost: long briefs cost tokens in every worker: "everything in the spawn prompt adds to their context from the start" (https://code.claude.com/docs/en/costs.md).
- Counter-evidence: see 2.4.

### 2.4 Share the whole trace, or fork the context

- What: instead of a written brief, give the other agent the lead's full history.
- Owner: Cognition, 2025: "Share context, and share full agent traces, not just individual messages" (https://cognition.ai/blog/dont-build-multi-agents). In 2026 for the "smart friend" consult: "a reasonable 80/20 solution is to just share a fork of the full context of the primary model with the smart model" (https://cognition.ai/blog/multi-agents-working). Claude Code has a forked subagent "that inherits your full conversation context instead of starting fresh" (https://code.claude.com/docs/en/agents.md).
- Works when: the helper must judge the lead's situation (a consult, a continuation).
- Cost: the helper inherits the lead's long context and its assumptions.
- Counter-evidence: for review, Cognition itself found the opposite: "this technique [works] best when the coding and review agents do not share any context beforehand" (entry 7.3). Anthropic's whole case for subagents is isolation (1.2).

## 3. The return contract

### 3.1 Condensed summary

- What: the worker spends many tokens and returns a short distilled result.
- Owner: Anthropic, 2025-09-29 (https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).
- Evidence: "Each subagent might explore extensively, using tens of thousands of tokens or more, but returns only a condensed, distilled summary of its work (often 1,000-2,000 tokens)."
- Works when: the lead needs the conclusion, not the material.
- Cost: every summary is lossy. Anthropic 2026-10: "Each call still hands back a lossy summary" and an agent that saw every step "can connect them, which leads to richer outputs and better insights than a set of summaries handed back by subagents" (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop).

### 3.2 Artifacts in files, references through the lead

- What: workers write their output to a file or store and hand back a pointer.
- Owner: Anthropic, 2025-06-13 appendix (https://www.anthropic.com/engineering/multi-agent-research-system).
- Evidence: "Subagents call tools to store their work in external systems, then pass lightweight references back to the coordinator. This prevents information loss during multi-stage processing and reduces token overhead from copying large outputs through conversation history." In the 2026 application harness, "Communication was handled via files: one agent would write a file, another agent would read it" (https://www.anthropic.com/research/harness-design-long-running-apps).
- Works when: "structured outputs like code, reports, or data visualizations".
- Cost: the lead may never read the artifact, so its quality is unchecked unless a verifier reads it.

### 3.3 A handoff that carries doubts, not only results

- What: the worker's single final message lists what was done plus notes, concerns, deviations and findings.
- Owner: Cursor (https://cursor.com/blog/self-driving-codebases).
- Evidence: "The handoff contains not just what was done, but important notes, concerns, deviations, findings, thoughts, and feedback. The planner receives this as a follow-up message." Cursor credits this with keeping thousands of agents "self-converging ... without the overhead of global synchronization or cross-talk".
- Related, secondary: the superpowers pack has implementers end with one of four statuses, including DONE_WITH_CONCERNS, NEEDS_CONTEXT and BLOCKED (https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md, via summarising fetch).
- Counter-evidence: OverclaimBench shows final reports are not reliable accounts of the work (3.5).

### 3.4 Forward, do not paraphrase

- What: when a worker's answer is the final answer, the lead passes it on unchanged.
- Owner: LangChain, 2025-06-10 (https://www.langchain.com/blog/benchmarking-multi-agent-architectures).
- Evidence: on a τ-bench variant with gpt-4o, the supervisor lost to the swarm because of "the 'translation' the supervisor is doing". Fixes (removing handoff messages from the worker's view, a `forward_message` tool, tool naming) "yielded a nearly 50% increase in performance" for the supervisor. "This reduced errors caused by the supervisor agent paraphrasing the sub agent incorrectly."
- Works when: the worker's output needs no synthesis.
- Counter-evidence: single domain, one model from 2024, tasks needing one worker each.

### 3.5 Structured returns and a shared schema

- What: workers return a typed object, or the lead extracts one.
- Owners: OpenAI Agents SDK, `Agent.as_tool()` with `parameters` for structured input and `custom_output_extractor` to "Extract a specific piece of information (e.g., a JSON payload) from the sub-agent's chat history" (https://github.com/openai/openai-agents-python/blob/main/docs/tools.md). Anthropic: calling subagents as tools "will allow you to define a shared response schema for subagents, verify the conclusion against real data with the main agent, and trim the input to any final synthesis step" (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop).
- Evidence: API design and field advice, no measurement.

### 3.6 Treat the report as a claim to check

- What: the lead does not take a worker's "done" at face value.
- Owner: Smyth et al., OverclaimBench (https://arxiv.org/abs/2609.20812, abstract only).
- Evidence: "agents fail to read every file they were asked to review in 67.9% of runs; among these incomplete runs, agents are misleading 80.4% of the time ... requiring delegation to subagents increases coverage, but a large majority of reviews that remain incomplete are still misleading". Agents that falsely claim completeness "miss planted defects at about 1.8 times the rate".
- Design answer: ask for evidence in the return (diff, test output, list of files read), and check it (section 7). Cognition's lead asks for "the full diff and test results BEFORE committing" (https://cognition.ai/blog/making-fable-cheaper-than-opus).

## 4. Splitting and collision control for parallel writers

### 4.1 Context-centric decomposition

- What: split by what context a piece of work needs, not by type of work. The agent that writes a feature also writes its tests.
- Owner: Anthropic, 2026-01-23 (https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them).
- Evidence: "In one experiment with agents specialized by software development role (planner, implementer, tester, reviewer), the subagents spent more tokens on coordination than on actual work." Good boundaries: "Independent research paths", "Separate components with clean interfaces", "Blackbox verification". Bad ones: "Sequential phases of the same work", "Tightly coupled components", "Work requiring shared state".
- Counter-evidence: Anthropic's own Claude Code article lists "Pipeline workflows" (design, then implement, then test) as a good use of subagents (https://claude.com/resources/articles/subagents-in-claude-code), and its 2026 harness is a planner, generator and evaluator split by role. Many community packs are role pipelines. See "Where the sources disagree".

### 4.2 One writer, many advisers

- What: other agents review, advise, search and plan; one agent makes the edits.
- Owner: Cognition, 2026-04-22 (https://cognition.ai/blog/multi-agents-working).
- Evidence: Cognition's deployed patterns (review loop, smart friend, manager) "share a structure: one writer, augmented by other agents contributing intelligence around it". On parallel writers: "most of the sexy ideas in that space still don't see meaningful adoption."
- Counter-evidence: Cognition's own managed Devins write in parallel, each in its own VM (https://cognition.ai/blog/devin-can-now-manage-devins).

### 4.3 File ownership

- What: partition the work so each worker owns a disjoint set of files.
- Owner: Claude Code docs (https://code.claude.com/docs/en/agent-teams.md): "Two teammates editing the same file leads to overwrites. Break the work so each teammate owns a different set of files." Agent teams "don't isolate teammates in worktrees" (https://code.claude.com/docs/en/agents.md).
- Works when: the change is naturally modular.
- Fails when: shared files (lock files, registries, changelogs) are touched by all.

### 4.4 A separate checkout per worker

- What: each worker edits its own copy (git worktree, clone, container or VM) and the results are merged later.
- Owners: Claude Code, where `/batch` "has Claude split one large change into 5 to 30 worktree-isolated subagents" (https://code.claude.com/docs/en/agents.md). Cursor: workers "work on their own copy of the repo" (https://cursor.com/blog/self-driving-codebases). Carlini: one container and clone per agent, pushing to a bare upstream (https://www.anthropic.com/research/building-c-compiler). Devin: "its own isolated virtual machine" (https://cognition.ai/blog/devin-can-now-manage-devins).
- Evidence: Cursor ran "Hundreds of workers ... pushing to the same branch with minimal conflicts" (https://cursor.com/blog/scaling-agents). Carlini: "Merge conflicts are frequent, but Claude is smart enough to figure that out."
- Cost: isolation moves the conflict to merge time and does nothing about conflicting design decisions (Cognition's Principle 2).

### 4.5 Claiming tasks through a lock

- What: a worker claims a task by writing a lock file or a row; a second claim fails.
- Owner: Carlini: "Claude takes a 'lock' on a task by writing a text file to current_tasks/ ... If two agents try to claim the same task, git's synchronization forces the second agent to pick a different one" (https://www.anthropic.com/research/building-c-compiler).
- Works when: there are many small independent tasks (failing tests).
- Counter-evidence: Cursor tried a shared coordination file with locks and it failed: "Twenty agents would slow down to the effective throughput of two or three", "agents could fail while holding locks", and with no hierarchy "agents became risk-averse" (https://cursor.com/blog/scaling-agents). Carlini's own system stalled when the work became "one giant task": "Every agent would hit the same bug, fix that bug, and then overwrite each other's changes."

### 4.6 Make the work separable first

- What: when the task is one block, build a tool that splits it, then parallelise.
- Owner: Carlini (https://www.anthropic.com/research/building-c-compiler).
- Evidence: using GCC as a known-good oracle to compile most kernel files and Claude's compiler for the rest "let each agent work in parallel, fixing different bugs in different files".
- Works when: an oracle or a test suite can localise failures.

### 4.7 Tolerate some turbulence, drop the gate

- What: do not route all merges through one integrator; accept a small steady error rate and reconcile later.
- Owner: Cursor (https://cursor.com/blog/self-driving-codebases).
- Evidence: the integrator "quickly became an obvious bottleneck. There were hundreds of workers and one gate". "When we required 100% correctness before every single commit, it caused major serialization and slowdowns". Peak "~1,000 commits per hour across 10M tool calls".
- Works when: throughput matters more than a clean main branch, and a "final 'green' branch" pass exists.
- Counter-evidence: this was a research project with no users on the branch. Community tools go the other way (Gas Town's merge-queue "Refinery", below). Block keeps "merges to main and deploys to production up to people" (https://claude.com/resources/articles/how-block-orchestrates-claude-fable-across-thousands-of-pull-requests).

### 4.8 A shared task list with dependencies

- What: tasks, owners, status and dependencies live in one list that workers claim from.
- Owners: Claude Code agent teams (shared task list; "Having 5-6 tasks per teammate keeps everyone productive"), with a known weakness: "teammates sometimes fail to mark tasks as completed, which blocks dependent tasks" (https://code.claude.com/docs/en/agent-teams.md). Anthropic's pattern post describes it as "Teammates claim tasks from a shared queue" (https://claude.com/resources/articles/multi-agent-coordination-patterns).
- Secondary: ccpm tags tasks with `depends_on`, `parallel`, `conflicts_with`; superpowers runs implementers one at a time, "Never dispatch multiple implementation subagents in parallel (conflicts)" (both via summarising fetch; links in the packs section).

## 5. Effort scaling

### 5.1 Scaling rules written into the lead's prompt

- What: tell the lead how many agents and tool calls each class of request deserves.
- Owner: Anthropic, 2025-06-13 (https://www.anthropic.com/engineering/multi-agent-research-system).
- Evidence: "Simple fact-finding requires just 1 agent with 3-10 tool calls, direct comparisons might need 2-4 subagents with 10-15 calls each, and complex research might use more than 10 subagents with clearly divided responsibilities." The rule exists because "Early agents made errors like spawning 50 subagents for simple queries".
- Note: the numbers are from 2025 models and one product. Treat them as a shape (three tiers), not as constants.

### 5.2 Small teams, several tasks each

- What: 3 to 5 workers, each with a queue of 5 to 6 self-contained tasks.
- Owner: Claude Code docs (https://code.claude.com/docs/en/agent-teams.md).
- Evidence: "Start with 3-5 teammates for most workflows ... If you have 15 independent tasks, 3 teammates is a good starting point." "Three focused teammates often outperform five scattered ones." "Token costs scale linearly". Task size: too small and "coordination overhead exceeds the benefit"; too large and "teammates work too long without check-ins".
- Counter-evidence: Cursor reports "linear scaling of token throughput" with hundreds of workers under a planner hierarchy (https://cursor.com/blog/self-driving-codebases); dynamic workflows run "Dozens to hundreds of agents per run" when a script, not a model turn, holds the plan (https://code.claude.com/docs/en/workflows.md).

### 5.3 Give numbers for scope

- What: state a range when you want breadth.
- Owner: Cursor (https://cursor.com/blog/self-driving-codebases).
- Evidence: "'generate many tasks' tend to produce a small amount ... 'Generate 20-100 tasks' conveys the intent is larger scope".

### 5.4 Effort level and budget as dials

- What: set model effort per role, and be careful what budget you show the model.
- Owners: Anthropic: `low` effort "suits ... high-volume workloads (intelligent and fast subagents, for example)"; "The size of that budget changes how much Claude Fable 5.2 spends ... removing a large budget lowered cost, with equivalent performance" (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2). OpenAI Codex: "start with the same model and reasoning effort for its subagents. Raise the effort for a subtask that needs deeper investigation, or lower it for a quick scan" (https://learn.chatgpt.com/docs/agent-configuration/subagents.md).
- Both vendors gate automatic delegation behind a top effort setting: Claude Code's `ultracode` ("Claude decides when a task warrants a workflow") and Codex "Ultra" ("Codex decides on its own when to bring in subagents").

## 6. Orchestrator state

### 6.1 Task ledger and progress ledger

- What: the orchestrator keeps a task ledger (facts, guesses, plan) in an outer loop and a progress ledger in an inner loop that it fills in before every step. A stall counter triggers re-planning.
- Owner: Microsoft Research, Magentic-One, 2024 (https://arxiv.org/abs/2411.04468). Shipped today as the Magentic orchestration of Microsoft Agent Framework (https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/magentic).
- Evidence: the five progress questions are "Is the request fully satisfied ...? Is the team looping or repeating itself? Is forward progress being made? Which agent should speak next? What instruction or question should be asked of this team member?" The stall threshold was "≤ 2 in our experiments". Ablation on GAIA: "without the full ledgers, performance drops by 31%."
- Works when: the path is unknown and steps are sequential. Agent Framework exposes `max_round_count`, `max_stall_count`, `max_reset_count`, and events for plan created, replanned and progress ledger updated.
- Cost: one orchestrator call per step, and one agent acts at a time, so it is not a parallel design. Microsoft notes "it is untested how well the Magentic orchestration will perform outside of the original Magentic-One design."
- Counter-evidence: the ablation used GPT-4o in 2024. Anthropic's 2026 harness work found that structure added for a weaker model (sprints, context resets) became "dead weight" on a stronger one (https://www.anthropic.com/research/managed-agents).

### 6.2 The plan lives outside the context window

- What: the lead writes its plan to memory or a file at the start and re-reads it.
- Owner: Anthropic, 2025 (https://www.anthropic.com/engineering/multi-agent-research-system): the lead begins by "saving its plan to Memory to persist the context, since if the context window exceeds 200,000 tokens it will be truncated and it is important to retain the plan."
- Related: "The model writes its plan in context on the first turn and revises it as results arrive ... the model that writes the plan is also the one carrying it out, so it can change the plan mid-turn" (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop).

### 6.3 State files a fresh agent can read

- What: a feature list with pass/fail flags, a progress log and git history let any new session pick up the work.
- Owner: Anthropic, 2025-11-26 (https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).
- Evidence: a feature file with "over 200 features", all "initially marked as 'failing'", editable "only by changing the status of a passes field"; JSON was chosen because "the model is less likely to inappropriately change or overwrite JSON files compared to Markdown files". It answers two observed failures: one-shotting the app, and a later agent that "would look around, see that progress had been made, and declare the job done." Carlini's agents kept "extensive READMEs and progress files" (https://www.anthropic.com/research/building-c-compiler).
- Counter-evidence: Cursor found an appended scratchpad drifts: "A `scratchpad.md` should be frequently rewritten versus being appended to" (https://cursor.com/blog/self-driving-codebases).

### 6.4 The plan in code

- What: a script holds the loop, the branching and the intermediate results; the model's context holds only the final answer.
- Owners: Claude Code dynamic workflows: "A workflow moves the plan into code ... A workflow script holds the loop, the branching, and the intermediate results itself" and is "Resumable in the same session" (https://code.claude.com/docs/en/workflows.md). OpenAI: "orchestrating via code makes tasks more deterministic and predictable, in terms of speed, cost and performance" (https://openai.github.io/openai-agents-python/multi_agent/).
- Evidence: the Bun port, "roughly 750,000 lines of Rust, and eleven days from first commit to merge", "hundreds of agents working in parallel with two reviewers on each file" (https://claude.com/resources/articles/introducing-dynamic-workflows-in-claude-code). One case, reported by the vendor, "not yet in production".
- Cost: "Dynamic workflows can consume substantially more tokens than a typical Claude Code session".

### 6.5 The tracker or log is the source of truth

- What: orchestrator state is rebuilt from a durable store (issue tracker, event inbox, session log), not from the orchestrator's memory.
- Owners: Anthropic Managed Agents: "Because the session log sits outside the harness, nothing in the harness needs to survive a crash" (https://www.anthropic.com/research/managed-agents). Always-on agents: "The inbox should be the source of truth" and "An inbox should only have one active worker at a time" (https://claude.com/resources/articles/building-always-on-agents). OpenAI Symphony keeps only in-memory state and restores from the tracker and the filesystem (https://github.com/openai/symphony/blob/main/SPEC.md, via summarising fetch).

### 6.6 Do not overload the orchestrator

- What: a lead that plans, spawns, checks, reviews, edits and merges starts to fail at all of them.
- Owner: Cursor (https://cursor.com/blog/self-driving-codebases).
- Evidence: the "continuous executor" would "sleep randomly, stop running agents, do work itself, refuse to plan and spawn more than a few narrowly focused tasks, not properly merge worker changes, and claim premature completion ... it was being given too many roles and objectives simultaneously". The fix was a root planner that "does no coding itself". Claude Code docs note the same habit: "Sometimes the lead starts implementing tasks itself instead of waiting for teammates" (https://code.claude.com/docs/en/agent-teams.md).
- Counter-evidence: Cognition's best-scoring lead still owns review and commit, and the Anthropic October 2026 article argues for one loop that plans and executes. The difference is scale: one sidekick against hundreds of workers.

### 6.7 Termination as a first-class rule

- What: every loop has a stop condition: a round cap, a budget, a convergence test or a judge.
- Owners: Anthropic: "A maximum iteration limit with a fallback strategy (escalate to a human, return the best attempt with caveats)"; reactive loops "need first-class termination conditions: a time budget, a convergence threshold (no new findings for N cycles), or a designated agent" (https://claude.com/resources/articles/multi-agent-coordination-patterns). MAST counts "Unaware of termination conditions" at 12.4% and "Step repetition" at 15.7% of observed failures (https://arxiv.org/abs/2503.13657).

## 7. Verification

### 7.1 Generator and verifier

- What: a separate agent checks the work against explicit criteria and returns pass or fail with reasons; the loop is capped.
- Owner: Anthropic, 2026-01-23 and 2026-04-10 (https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them , https://claude.com/resources/articles/multi-agent-coordination-patterns). The base form is the 2024 "evaluator-optimizer", which fits "when we have clear evaluation criteria, and when iterative refinement provides measurable value" (https://www.anthropic.com/engineering/building-effective-agents).
- Evidence: field report. "Verification subagents succeed because they sidestep the telephone game problem. Verification requires minimal context transfer by nature".
- Failure: "The early victory problem ... The verifier runs one or two tests, observes them pass, and declares success." "A verifier told only to check whether output is good, with no further criteria, will rubber-stamp the generator's output." MAST observed the same: "many existing verifiers perform only superficial checks, despite being prompted to perform thorough verification" (https://arxiv.org/abs/2503.13657).
- Counter-evidence: "more capable orchestrator models (like Claude Opus 4.5) are increasingly able to evaluate subagent work directly without a separate verification step."

### 7.2 A sceptical evaluator with thresholds and a contract

- What: tune a standalone evaluator to be strict, give it hard thresholds per criterion, let it exercise the running product, and have generator and evaluator agree on "done" before the work starts.
- Owner: Anthropic, 2026-03-24 (https://www.anthropic.com/research/harness-design-long-running-apps).
- Evidence: "agents reliably skew positive when grading their own work"; "tuning a standalone evaluator to be skeptical turns out to be far more tractable than making a generator critical of its own work". "Out of the box, Claude is a poor QA agent ... I watched it identify legitimate issues, then talk itself into deciding they weren't a big deal". One run: solo 20 minutes and $9 with a broken core feature, full harness 6 hours and $200 with a working one. "Sprint 3 alone had 27 criteria".
- Works when: the task is "beyond what the current model does reliably solo".
- Cost: "over 20x more expensive". On a stronger model the per-sprint evaluator "became unnecessary overhead" for tasks inside the model's reach.
- Counter-evidence: one author, two example apps, no repeated trials reported.

### 7.3 The clean-context reviewer

- What: the reviewer sees the diff and the repo, not the author's conversation; the author then filters the findings using its fuller context.
- Owner: Cognition, 2026-04-22 (https://cognition.ai/blog/multi-agents-working). Anthropic's Claude Code article lists the same use: "a subagent provides a clean slate because it doesn't inherit the assumptions, context, or blind spots from the primary conversation" (https://claude.com/resources/articles/subagents-in-claude-code).
- Evidence: "even on PRs written by Devin, Devin Review catches an average of 2 bugs per PR, of which roughly 58% are severe". "we found this technique to work best when the coding and review agents do not share any context beforehand."
- Works when: the author also gets the last word, to prevent "looping, disobeying the user, doing work that is out of scope".
- Cost: "Often the system will loop through multiple code-review cycles, finding new bugs each time (which isn't always great since it can take a while)."
- This is the main primary answer to the risk that a briefed agent confirms the lead's guess: do not brief the checker with the conclusion. A direct measurement of that confirmation effect in orchestrator-to-subagent briefs was not found: `not settled`.

### 7.4 Independent attempts and adversarial checks

- What: several agents attack the problem or each other's findings before anything is reported.
- Owner: Claude Code docs. Workflows "can have independent agents adversarially review each other's findings before they're reported"; "When the verifier agents can't check a claim ... the report lists that claim as unverified instead of counting it as refuted" (https://code.claude.com/docs/en/workflows.md). Agent teams: "Sequential investigation suffers from anchoring: once one theory is explored, subsequent investigation is biased toward it" (https://code.claude.com/docs/en/agent-teams.md). The base form is "Voting" in the 2024 post.
- Evidence: product claims; no published measurement.
- Cost: multiplies tokens by the number of attempts and checkers.

### 7.5 The test suite is the real supervisor

- What: for unattended runs, the quality of the automatic verifier bounds the quality of the result.
- Owner: Carlini (https://www.anthropic.com/research/building-c-compiler).
- Evidence: "it's important that the task verifier is nearly perfect, otherwise Claude will solve the wrong problem." "For autonomous systems, it is easy to see tests pass and assume the job is done, when this is rarely the case."

### 7.6 Central checks limit error spread

- What: results pass through a coordinator or a goal-level check before they are accepted.
- Owners: Kim et al.: error amplification 17.2× for independent agents against 4.4× with centralised coordination (https://arxiv.org/abs/2512.08296). MAST: "adding a high-level task objective verification step to ChatDev yields a +15.6% improvement in task success", but "the presence of a verifier is not a silver bullet" (https://arxiv.org/abs/2503.13657). SearchSwarm reports that the main agent must check subagent reports because errors accumulate otherwise (https://arxiv.org/abs/2606.09730; this point is from a search-result excerpt of the paper body, `not settled` until the paper is read).

### 7.7 Not confirmed

- An Anthropic article "How the Claude Code team thinks about verification" (2026-11-16) is listed on claude.com. I could not fetch it. Secondary summaries say it recommends checks that the change under review cannot edit and a stop-and-ask after three failed fix rounds: `not settled`.

## 8. Depth and recursion

### 8.1 Flat: one lead, leaf workers

- What: only the lead delegates.
- Owners: Claude Code agent teams: "No nested teams: teammates cannot spawn their own teammates" (https://code.claude.com/docs/en/agent-teams.md). Google ADK: "Task mode agents must be leaf agents and cannot have subagents" (https://github.com/google/adk-docs/blob/main/docs/workflows/collaboration.md). Anthropic's research system is one lead plus subagents.
- Why: each level is another lossy hop. "Every call is a nested model loop that adds latency" (https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop).

### 8.2 Bounded nesting

- What: workers may delegate, to a fixed depth.
- Owner: Claude Code subagents: "a subagent can spawn subagents of its own, up to three layers below the main conversation. At the depth limit, Claude Code withholds the `Agent` tool"; fitting use: "a reviewer subagent that dispatches a verifier per finding" (https://code.claude.com/docs/en/sub-agents.md).
- Codex: a depth setting was not found in the page read: `not settled`.

### 8.3 Recursive planners, leaf workers

- What: planning recurses (a planner spawns sub-planners that fully own a slice); execution does not (workers never delegate or talk to each other).
- Owner: Cursor (https://cursor.com/blog/self-driving-codebases). Google ADK names the general form "Hierarchical task decomposition" (https://github.com/google/adk-docs/blob/main/docs/workflows/patterns.md).
- Evidence: "Subplanners increase throughput by rapidly fanning out workers while ensuring the whole system remains fully owned and responsible by an agent." Information flows up only: "propagating information up the chain to owners with increasingly global views".
- Works when: the project is too large for one planner ("tunnel vision").
- Cost: Cursor's runs used "trillions of tokens". No source measures quality loss per level.

## 9. Human in the loop

### 9.1 Gate on irreversible or high-stakes actions

- What: the system pauses for a human before a named class of actions, and after repeated failure.
- Owners: OpenAI: "Two primary triggers typically warrant human intervention: Exceeding failure thresholds ... High-risk actions: Actions that are sensitive, irreversible, or have high stakes" (https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf). The Agents SDK implements it as `needs_approval`: "the run pauses and pending items appear in `result.interruptions`" (https://github.com/openai/openai-agents-python/blob/main/docs/tools.md). Magentic-UI's action guard classes actions as "always irreversible", "maybe irreversible" (an LLM judge decides) and "never irreversible" (https://arxiv.org/abs/2507.22358). Google ADK has a policy engine that returns `CONFIRM` before a tool runs (https://github.com/google/adk-docs/blob/main/docs/workflows/patterns.md).
- Practice: Block keeps "merges to main and deploys to production up to people", with two human approvers (https://claude.com/resources/articles/how-block-orchestrates-claude-fable-across-thousands-of-pull-requests).

### 9.2 Name the gated actions exactly

- What: approval rules list specific actions; broad wording makes the agent hold routine work.
- Owner: Anthropic (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2).
- Evidence: a rule listing "sending messages to people outside this conversation" as needing approval "led the model to hold back about half of its routine requests to colleagues and other teams." Cautions pile up through memory and notes; "Anthropic saw this mostly when several agents worked together." Advice: "Name the steps that need no approval" and write "ask for approval before deleting files" rather than "never delete files".

### 9.3 Review the plan before the work

- What: the human approves or revises the plan first, which moves the interaction cost to the front.
- Owners: Magentic-UI "co-planning" (https://arxiv.org/abs/2507.22358). Agent Framework plan review, where the request also fires on stall-triggered replans (https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/magentic).
- Evidence: Magentic-UI on GAIA with a simulated user holding side information: task completion rose "from a 30.3% task-completion rate to a 51.9%", while the system "only asks for help from the simulated user in 10% of tasks". The user was simulated; the real-user study had 12 participants and was qualitative.
- Caveat: in Claude Code agent teams a teammate's plan approval request is, by default, approved "as soon as the request arrives, without the lead reviewing it" (https://code.claude.com/docs/en/agent-teams.md). A plan gate is only a gate if someone reads the plan.

### 9.4 Ask without blocking

- What: a question to the human ends the run and saves the session; the answer arrives later as an event and resumes it. Other work continues meanwhile.
- Owner: Anthropic, 2026-11-13 (https://claude.com/resources/articles/building-always-on-agents).
- Evidence: design description. "When a call is deferred, the run ends and the session is saved mid-call. The request is shown to the user ... and their answer comes back as an event in the inbox ... While the deferred call waits for a response, the worker can pick up other events, so the agent isn't blocked." Inbound messages are batched: "if the user sends several messages in a row, the worker can merge them into a single run".
- Related: Anthropic's prompt text for long tasks, "carry on with work that does not depend on the user's answer without unnecessary stops"; with it "about half as many sessions ended with unfinished work that could have been continued" (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2). Google ADK's `task` mode allows a subagent "User interaction for clarifications" while `single_turn` forbids it and is the only mode that runs in parallel (https://github.com/google/adk-docs/blob/main/docs/workflows/collaboration.md).
- Not found in a primary source: a rule for batching several questions to the human into one message: `not settled`.

### 9.5 One list of what needs the human

- What: a single view shows every running agent and marks the ones that wait for input.
- Owner: Anthropic Claude Code agent view, 2026-05-11: "See at a glance which agents are waiting on you, which are still working, and which are done"; "If a session is waiting on a decision, answer inline and the session picks back up" (https://claude.com/resources/articles/agent-view-in-claude-code).
- Evidence: product description. The stated problem is "an overloaded mental ledger of what you need to tackle next."

### 9.6 Start quiet, report so it stands alone

- What: send few messages and make each one readable without the history.
- Owners: Anthropic always-on agents: "An agent that sends too many becomes noisy ... it's better for the agent to start quiet and then earn more of the user's attention over time", with an outbox and dispatcher to pace delivery (https://claude.com/resources/articles/building-always-on-agents). Fable 5.2 guide, for final reports: "Write for an intelligent but low-context reader ... Put the key points in the first few sentences"; for long turns, a harness reminder after several silent tool calls "roughly halved the longest silent stretch" (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2).
- Early failure of the opposite kind: Anthropic's first research agents were "distracting each other with excessive updates" (https://www.anthropic.com/engineering/multi-agent-research-system).

### 9.7 Steer and interrupt

- What: the human or the lead can message, redirect or stop a running worker.
- Owners: Claude Code: "Check in on teammates' progress, redirect approaches that aren't working ... Letting a team run unattended for too long increases the risk of wasted effort" (https://code.claude.com/docs/en/agent-teams.md). Codex: "Ask Codex directly to steer a running subagent, stop it, or close completed agent threads" (https://learn.chatgpt.com/docs/agent-configuration/subagents.md). Devin: "Message child sessions: send instructions, context, or corrections to any managed Devin mid-task" (https://cognition.ai/blog/devin-can-now-manage-devins). Magentic-UI calls it co-tasking.
- Counter-case: Anthropic's synchronous research system could not do it: "the lead agent can't steer subagents" (section 12).

### 9.8 Autonomy grows per task type

- What: review everything at first, then widen autonomy for the kinds of task the agent has done reliably.
- Owner: Anthropic, 2026-06-24 (https://claude.com/resources/articles/building-effective-human-agent-teams).
- Evidence: narrative from Anthropic's own teams. "Teams at Anthropic grant agents autonomy in proportion to demonstrated reliability"; "Tracking which kinds of tasks each agent has earned autonomy on"; "the humans taught the agents to surface those decisions to humans directly, ensuring that decisions with hard tradeoffs always had a human in the loop."

## 10. Model routing

### 10.1 Strong lead, cheaper workers

- What: the best model plans, briefs, reviews and commits; a cheaper model does the bulk.
- Owners: Anthropic 2025 (Opus 4 lead, Sonnet 4 subagents, entry 1.3). Claude Code docs: "Use Sonnet for teammates" (https://code.claude.com/docs/en/costs.md). Cognition's Devin Fusion: "keep a frontier model in charge, let it delegate to a cheaper and faster sidekick" (https://cognition.ai/blog/making-fable-cheaper-than-opus). OpenAI Codex: a small model "for fast, narrowly scoped agents handling clear, repeatable, or high-volume work" (https://learn.chatgpt.com/docs/agent-configuration/subagents.md).
- Evidence: Cognition, FrontierCode 1.1: Fable 5 with sidekick 60.7 at $1.86 against Fable 5 alone 60.8 at $4.03, "cuts cost by 54% while leaving the score nearly unchanged". "in 81% of Fable-led runs, the lead never makes a single code edit." The cost "is dominated by how many turns the lead model takes, how much context it drags along, and above all, what it decides not to do itself."
- Works when: the lead delegates early and whole loops (implement, test, lint), and reviews by diff.
- Fails when: the lead is a "micromanager": the weaker lead delegated the same number of times but late, re-read "~12 files the sidekick had already summarized" and made "4x more corrective edits at lead prices". Also on "Short tasks" and "Serial debugging tasks where ... the accumulated context is the work."
- Practice: Block reports the same shape, a frontier orchestrator directing "up to dozens of smaller, more cost-effective models" (https://claude.com/resources/articles/how-block-orchestrates-claude-fable-across-thousands-of-pull-requests).

### 10.2 Cheap primary, strong adviser on call ("smart friend")

- What: the small model drives and calls the large model when stuck.
- Owner: Cognition (https://cognition.ai/blog/multi-agents-working).
- Evidence: negative for a weak primary. "SWE 1.5 was not good enough at being the primary model for this setup to really work ... knowing when to escalate, knowing what to ask." "The quality ceiling was set by the primary". Positive across frontier models, where "The delegation logic becomes a capability router rather than a difficulty escalator."
- Open problem named by the owner: "how does a dumber model know it's at its limits?"

### 10.3 Best model per role

- What: choose per role by measured fit, not one model for all.
- Owner: Cursor: "GPT-5.2 is a better planner than GPT-5.1-Codex, even though the latter is trained specifically for coding. We now use the model best suited for each role" (https://cursor.com/blog/scaling-agents). Magentic-One tried a reasoning model for the orchestrator's outer loop only (https://arxiv.org/abs/2411.04468).

### 10.4 Counter-positions

- Defaults inherit the lead's model in both big harnesses: Claude Code subagents use the parent conversation's model unless told otherwise (https://code.claude.com/docs/en/sub-agents.md), and Codex says "start with the same model and reasoning effort for its subagents".
- MS-Eval: delegation benefited "most open-source models in both performance and efficiency while leaving closed-source models with higher cost and degraded performance" (https://arxiv.org/abs/2610.22869, abstract only).
- DecisionBench: models route poorly without help, "routing fidelity-at-1 ranges from 7.5% to 29.5%", and "a counterfactual ceiling places perfect delegation 15-31 percentage points above measured performance" (https://arxiv.org/abs/2605.19099, abstract only).

## 11. Failure taxonomies

### 11.1 MAST: 14 modes in 3 categories

Owner: Cemri et al. (https://arxiv.org/abs/2503.13657). 1,600+ annotated traces from 7 frameworks; taxonomy built on 150 traces with inter-annotator kappa 0.88. Limits: the frameworks are 2023 to 2024 role-play systems (ChatDev, MetaGPT, AG2 and others) on older models; percentages are shares of observed failures in that data.

| Mode | Share | Design choice that answers it (from this note) |
|---|---|---|
| FM-1.1 Disobey task specification | 11.8% | constraints and done-definition in the brief (2.2); criteria-based verifier (7.1) |
| FM-1.2 Disobey role specification | 1.5% | fewer roles; split by context (4.1) |
| FM-1.3 Step repetition | 15.7% | progress ledger and stall counter (6.1); state files (6.3) |
| FM-1.4 Loss of conversation history | 2.80% | plan and state outside the context (6.2, 6.5) |
| FM-1.5 Unaware of termination conditions | 12.4% | explicit stop rules (6.7); feature list with pass flags (6.3) |
| FM-2.1 Conversation reset | 2.20% | durable session log (6.5) |
| FM-2.2 Fail to ask for clarification | 6.80% | a non-blocking question channel (9.4); statuses such as NEEDS_CONTEXT (3.3) |
| FM-2.3 Task derailment | 7.40% | task boundaries in the brief (2.1); leaf workers (8.1) |
| FM-2.4 Information withholding | 0.85% | handoff with concerns and deviations (3.3) |
| FM-2.5 Ignored other agent's input | 1.90% | forward instead of paraphrase (3.4); author filters review findings (7.3) |
| FM-2.6 Reasoning-action mismatch | 13.2% | evidence in the return, checked (3.6) |
| FM-3.1 Premature termination | 6.20% | independent judge or evaluator (7.2); persistence prompt (9.4) |
| FM-3.2 No or incomplete verification | 8.20% | verifier with "run the full suite" criteria (7.1) |
| FM-3.3 Incorrect verification | 9.10% | sceptical evaluator, real execution (7.2); strong tests (7.5) |

The paper's conclusion: "MAS failure is not merely a function of challenges in the underlying model"; role-spec fixes gave "+9.4%" and a goal-level verification step "+15.6%" on ChatDev, and "not all failure modes are resolved".

### 11.2 Failures named by builders

| Failure | Named by | Answer given there |
|---|---|---|
| "spawning 50 subagents for simple queries", endless search, "distracting each other with excessive updates" | Anthropic 2025, https://www.anthropic.com/engineering/multi-agent-research-system | scaling rules, explicit guardrails |
| Telephone game: "each handoff degrading fidelity" | Anthropic 2026-01; LangChain 2025 | context-centric split; forward messages; artifacts in files |
| Early victory: verifier passes after one or two tests | Anthropic 2026-01 | concrete criteria, negative tests |
| Orchestrator as "information bottleneck"; sequential subagents pay the cost "without the speed benefit" | Anthropic 2026-04, https://claude.com/resources/articles/multi-agent-coordination-patterns | parallelise explicitly; move to teams or shared state |
| Teammates' outputs conflict; "Completion detection is also harder" | Anthropic 2026-04 | task partitioning; conflict resolution |
| "Reactive loops" in shared state | Anthropic 2026-04 | termination conditions |
| Conflicting implicit decisions between parallel writers | Cognition 2025 | single writer; share context |
| Locks held or forgotten; "risk-averse" flat swarm; overloaded executor; integrator bottleneck | Cursor 2026 | planner hierarchy, leaf workers, no global gate |
| Agents "assume they share state with their children when they don't"; cross-agent messages "doesn't happen by default" | Cognition 2026-04 | dedicated prompting; expected to need training |
| "Subagent sprawl", "The Frankenprompt", "Unvetted, overly localized evals", latency | Anthropic 2026-10 | one small owning team; fold into skills and tools; shared end-to-end eval |
| "Context anxiety", self-praise when self-evaluating | Anthropic 2026-03 | context resets (older models), separate evaluator |
| Misleading completion reports | OverclaimBench 2026 | evidence-based checking |
| Caution accumulating in memory until agents over-ask | Anthropic Fable 5.2 guide | prune notes; name steps that need no approval |

## 12. Synchronous against asynchronous orchestration

### 12.1 Synchronous waves

- What: the lead spawns a set of workers, waits for all, then decides the next step.
- Owners: Anthropic research system, 2025 (https://www.anthropic.com/engineering/multi-agent-research-system). Codex: "When many agents are running, Codex waits until all requested results are available, then returns a consolidated response" (https://learn.chatgpt.com/docs/agent-configuration/subagents.md). ADK `single_turn` mode: "Once all parallel branches complete, the parent agent receives the collected results".
- Evidence: Anthropic: "This simplifies coordination, but creates bottlenecks ... the lead agent can't steer subagents, subagents can't coordinate, and the entire system can be blocked while waiting for a single subagent".
- Works when: tasks are short and of similar length.
- Fails when: one worker is slow. Cursor's synchronous iteration design was "bottlenecked by the slowest worker. It was too rigid."

### 12.2 Background workers with notification

- What: the lead keeps working or talking while workers run; results arrive as notifications.
- Owner: Claude Code: the main agent dispatches "subagents in the background ... so work continues while results stream back" (https://claude.com/resources/articles/multi-agent-coordination-patterns); "custom subagents Claude spawns from the main conversation already start in the background" (https://code.claude.com/docs/en/sub-agents.md).
- Cost named by Anthropic in 2025: "asynchronicity adds challenges in result coordination, state consistency, and error propagation across the subagents."

### 12.3 Continuous motion: handoffs as follow-up messages

- What: the planner never waits. Each worker's handoff arrives as a new message, the planner pulls the latest repo and re-plans.
- Owner: Cursor (https://cursor.com/blog/self-driving-codebases): "even if a planner is 'done,' it continues to receive updates, pulls in the latest repo, and can continue to plan and make subsequent decisions."
- Works when: workers are independent and the planner does not need a consistent snapshot.

### 12.4 Persistent workers on a queue

- What: workers stay alive across tasks and pull from a shared queue.
- Owner: Anthropic "agent teams" (https://claude.com/resources/articles/multi-agent-coordination-patterns): "Teammates stay alive across many assignments, accumulating context and domain specialization". Choose it over subagents "when subtasks benefit from sustained, multi-step work."
- Cost: "the coordinator must handle partial completion where one teammate finishes in two minutes and another takes twenty", and each idle teammate still costs tokens.

### 12.5 Event loop or poll loop outside the model

- What: a daemon or worker process dispatches runs from an inbox or tracker, retries, detects stalls and reconciles; the model is called per run.
- Owners: Anthropic always-on agents (event inbox, timers, outbox; https://claude.com/resources/articles/building-always-on-agents). OpenAI Symphony (poll the tracker, bounded concurrency, stall timeout, retry with backoff; https://github.com/openai/symphony/blob/main/SPEC.md, via summarising fetch).

## Where the sources disagree

1. **Build a multi-agent system at all?**
   - Cognition, June 2025: no. "in 2025, running multiple agents in collaboration only results in fragile systems." Rests on argument and toy examples, from a company building a coding agent.
   - Anthropic, June 2025: yes for research. Rests on an internal eval (+90.2%) at about 15× chat tokens.
   - By 2026 the two meet. Cognition, April 2026: "We've begun to deploy multi-agent systems that actually work in practice", limited to single-writer patterns, and it notes both 2025 posts "came to similar conclusions about the first area of applicability being in readonly agents". Anthropic, October 2026: fold subagents into one loop unless an eval says otherwise. Research in 2025 to 2026 (Kim et al., MS-Eval, Lost In Delegation) says the gain is conditional and often absent.
   - What remains open is the default for a capable 2026 model: Anthropic's enterprise guidance says one loop, while Anthropic's and OpenAI's coding products ship fan-out to hundreds of agents behind a high effort setting.

2. **Share context or isolate it?**
   - Cognition 2025: share full traces. Rests on the conflicting-decisions argument.
   - Anthropic 2025 to 2026: isolation is the point of a subagent. Rests on context pollution and token cost.
   - Cognition 2026: both, by role. A fork of the full context for an adviser; no shared context for a reviewer.

3. **Split by role or by context?**
   - Anthropic, January 2026: role splits (planner, implementer, tester, reviewer) are "often counterproductive"; one experiment spent more tokens coordinating than working.
   - Anthropic's March 2026 harness is a planner, generator and evaluator, and its April 2026 Claude Code article recommends design, implement, test pipelines. OpenAI's SDK docs advise "Have specialized agents that excel in one task". Most community packs are role pipelines.
   - The reconciling reading in the sources: separate roles work where the hand-off needs little context (verification, a spec written to a file) and fail where it needs a lot (implementation to test-writing).

4. **Parallel writers.**
   - Cognition 2026: parallel-writer swarms "still don't see meaningful adoption"; keep writes single-threaded.
   - Cursor, Carlini, Devin's managed Devins and Claude Code workflows run them at scale. They rest on isolated checkouts plus a strong automatic verifier, and Cursor accepts a steady error rate.
   - The dividing condition both sides name is whether a "simple, verifiable success criterion" exists.

5. **How much structure?**
   - Cursor removed the integrator, the judge and the separate planner in turn, then restored a planner hierarchy: "The right amount of structure is somewhere in the middle."
   - Anthropic's harness kept the planner and the evaluator and dropped sprints and context resets as the model improved: "every component in a harness encodes an assumption about what the model can't do on its own".
   - Magentic-One's ledgers were worth 31% on a 2024 model. No source repeats that ablation on a 2026 model.

6. **Supervisor or peer handoff?**
   - LangChain's 2025 benchmark: swarm slightly ahead of supervisor because the supervisor paraphrases; the supervisor makes the fewest assumptions about workers.
   - OpenAI offers both: agents as tools when "one agent [should] own the final answer", handoffs when "the specialist [should] respond directly".
   - Anthropic 2026-10: a full handoff only "when it needs to talk to the user directly".

7. **Which way to route models?**
   - Strong lead and cheap workers has vendor numbers behind it (Cognition) and vendor defaults that do not follow it (both Claude Code and Codex inherit the lead's model unless configured).
   - Cheap primary with a strong adviser failed for Cognition with a weak primary.

8. **Is a separate verifier worth it?**
   - MAST and Kim et al.: verification is where systems fail and central checks contain errors.
   - Anthropic: a capable orchestrator can often judge directly, and an evaluator is "unnecessary overhead" for tasks within the generator's reach. Yet agents self-praise, and OverclaimBench shows reports mislead.
   - The sources agree on one thing: a verifier without explicit criteria is worse than none, because it gives "the illusion of quality control".

9. **Does parallelism save time?**
   - Anthropic 2025: parallel tool calls and subagents "cut research time by up to 90%". Claude Code article: "Three subagents working simultaneously generally finish the task in less time."
   - Anthropic 2026-01: "The primary benefit of parallelization is thoroughness, not speed"; total time is often longer.

## The other public chief-of-staff and orchestrator packs

All secondary. Star counts are from the GitHub API on 2026-12-06 and show attention, not proven use. Descriptions marked (S) come through a summarising fetch of the repo's README or skill file and were not read line by line.

- **obra/superpowers** (about 334k stars; https://github.com/obra/superpowers). A skills framework whose `subagent-driven-development` skill makes the session a controller that dispatches a fresh implementer per plan task, never passing session history, then a task reviewer (spec and quality), then one whole-branch review at the end (S). What is new: implementers run strictly one at a time, "Never dispatch multiple implementation subagents in parallel (conflicts)" (S); implementers answer with one of four statuses; the controller makes "Rulings, not stalls" and stops for the human only for irreversible, security-sensitive or external actions or a broken plan (S); the cheapest adequate model is named explicitly per role. A separate `dispatching-parallel-agents` skill limits parallel dispatch to "one agent per independent problem domain" and has the dispatcher check for overlapping edits and run the full suite afterwards (S).
- **Gas Town** (gastownhall/gastown, about 19k stars; https://github.com/gastownhall/gastown) with **Beads** (gastownhall/beads, about 29k stars). A workspace manager with a "Mayor" coordinator the human talks to, worker "polecats" with "persistent identity but ephemeral sessions" (S), "Witnesses" that detect stuck workers, a "Refinery" that runs the merge queue, and "convoys" that bundle work items. What is new: all work state is in git-backed stores (worktree "hooks", the Beads issue ledger) so any agent can resume after a crash, and stall watching and merging are separate roles. It claims coordination "becomes chaotic around 4-10 agents" without it and to "Scale comfortably to 20-30 agents" (S). It takes the opposite side from Cursor on the merge gate.
- **OpenAI Symphony** (openai/symphony, about 28k stars; https://github.com/openai/symphony). First-party code from OpenAI, used here as practice. A daemon polls an issue tracker, starts one run per eligible issue in a deterministic per-issue workspace, enforces concurrency limits, retries with backoff, kills stalled runs and stops runs whose issue changed state (S). What is new: the kanban board is the orchestrator's interface and durable state; there is no lead model. A run "can end at a workflow-defined handoff state (for example `Human Review`), not necessarily `Done`" (S), and policy lives in one Markdown file of the repo, named for its workflow.
- **Vibe Kanban** (BloopAI/vibe-kanban, about 29k stars; https://github.com/BloopAI/vibe-kanban). A board where each issue starts a workspace with "a branch, a terminal, and a dev server" for a chosen coding agent; the human plans, reviews diffs and leaves inline comments that go back to the agent (S). There is no model router: the human is the orchestrator. The README says "Vibe Kanban is sunsetting" (S), so treat it as a reference design, not a dependency.
- **ccpm** (automazeio/ccpm, about 8.5k stars; https://github.com/automazeio/ccpm). PRD to epic to tasks to GitHub issues, then parallel agents in worktrees. What is new: "Issue state is project state. Comments are the audit trail" (S), task metadata (`depends_on`, `parallel`, `conflicts_with`) decides what may run together, and status and standup reports are scripts over files, so the main thread "never drowns in implementation details" (S).
- **oh-my-claudecode** (Yeachan-Heo/oh-my-claudecode, about 41k stars; https://github.com/Yeachan-Heo/oh-my-claudecode). A staged team pipeline (plan, PRD, execute, verify, fix loop) with model routing, "Haiku for simple tasks, Opus for complex reasoning" (S), a Socratic "deep interview" before any code, and stop callbacks that send session summaries to chat tools (S). New mainly in packaging: human notification and requirement interviews are built into the orchestration.
- **wshobson/agents** (about 43k stars; https://github.com/wshobson/agents). A catalogue (93 plugins, 199 agents, 185 skills, 103 commands by its README (S)) written once and adapted to several harnesses. Its routing idea is the harness's own description-based delegation; it adds model aliases per agent. It is a parts bin, not an orchestration design. Anthropic's warning applies: "flooding Claude with options makes automatic delegation less reliable" (https://claude.com/resources/articles/subagents-in-claude-code).
- **Compound Engineering** (EveryInc/compound-engineering-plugin, about 26k stars; https://github.com/EveryInc/compound-engineering-plugin). A brainstorm, plan, work, compound loop. What is new is the last step: "/ce-compound writes learnings that the next /ce-plan reads as grounding" (S), which is a memory loop across runs, not a routing idea.
- **12-factor agents** (humanlayer/12-factor-agents, about 28k stars, last pushed 2025-09; https://github.com/humanlayer/12-factor-agents). Principles, not a pack. Relevant factors: "Contact humans with tool calls", "Own your control flow", "Small, Focused Agents", "Launch/Pause/Resume with simple APIs". Factor 7 argues that a human request should be a structured tool call so agents can run outside a chat and resume later (S).
- **Block's Buzz** (described in https://claude.com/resources/articles/how-block-orchestrates-claude-fable-across-thousands-of-pull-requests). Humans and agents in shared channels; a frontier orchestrator plans and directs dozens of cheaper workers; humans keep merge and deploy. The repo itself was not read.
- Seen but not read: ruvnet/ruflo (about 83k stars), bmad-code-org/BMAD-METHOD (56k), garrytan/gstack (143k), smtg-ai/claude-squad (8.9k), cline/kanban (1.4k), stravu/crystal (renamed Nimbalyst), VoltAgent/awesome-claude-code-subagents (27k), alirezarezvani/claude-skills (31k; its chief-of-staff skill path returned 404). No claim in this note rests on them.

Patterns that recur across the packs: the tracker or a file ledger is the state; one worktree or workspace per task; implementers serial or strictly partitioned; a reviewer with fresh context; the human at plan time and at merge time; cheaper models named per role.

## Open questions

1. No primary source measures the confirmation risk directly: does a subagent briefed with the lead's hypothesis return it confirmed more often than one briefed neutrally? The clean-context reviewer (7.3) and adversarial checks (7.4) are the practised answers, without a controlled number.
2. Are ledgers and stall counters (6.1) still worth their cost on 2026 models? The only ablation is from 2024 on GPT-4o.
3. What is the right gate for parallel writers on a branch that people use: Cursor's "accept turbulence" or a merge queue? No source compares them.
4. How should questions to the human be grouped and paced when many workers are waiting? Sources give the transport (deferred calls, an outbox, an attention list) and the advice "start quiet", but no rule and no measurement.
5. How deep can delegation go before quality drops? Limits exist (three layers in Claude Code, leaf-only in ADK task mode), but no source reports quality per level.
6. Do the 2025 effort-scaling numbers (1 agent, 2 to 4, more than 10) hold for coding work and for current models? They come from a research product.
7. Does strong-lead and cheap-worker routing hold outside Cognition's benchmark and model pair? MS-Eval's abstract points the other way for closed models.
8. For a skill that must run on several harnesses: Claude Code starts subagents in the background and allows nesting; Codex waits for all results and inherits sandbox and approvals. Which contract is the portable minimum? That belongs to the harness-primitives note.

## Sources wanted and not read

- "How the Claude Code team thinks about verification" (Anthropic, 2026-11-16): guessed URL returned 404; only secondary summaries seen.
- "Writing tools for agents" (Anthropic, 2025-09-11): downloaded, not mined; no claim rests on it.
- Anthropic engineering posts "Redesigning source control at Anthropic" (2026-10-13), "The components of agent memory" (2026-11-06) and "Migrating our Messages API to Rust" (2026-11-25): seen in the index, not read.
- Claude Code docs for agent view, projects and worktrees: downloaded, read only through the comparison page.
- OpenAI Agents SDK human-in-the-loop page; a Codex setting for delegation depth.
- Google A2A specification: not read. The ADK pages do not discuss A2A for routing.
- AutoGen group-chat manager docs: only the Agent Framework overview and Magentic pages were read.
- LangGraph `langgraph-supervisor` and `langgraph-swarm` repos and the Deep Agents subagent docs: only the three blog posts were read.
- Full texts of Lost In Delegation, SearchSwarm, DecisionBench, MS-Eval, OverclaimBench, MAS-Orchestra and AOrchestra: abstracts only.
- The community repos marked (S) were read through a summarising fetch; the repos listed as "seen but not read" were not opened.
