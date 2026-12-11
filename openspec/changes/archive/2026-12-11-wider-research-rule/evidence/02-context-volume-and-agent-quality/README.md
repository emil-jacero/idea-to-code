# Context volume and agent quality: what primary sources say about research before a plan, and about who should read it

Date: 2026-12-06

Scope: the owner's hypothesis is "More context is probably better", and that research files in an `evidence/` folder improve the fresh sub-agents of the later steps (test writer, code writer, code reviewer). This note reports what sources show for and against it. It builds on `docs/research/chief-of-staff/orchestration-field.md` in the `chief-of-staff-research` worktree (called "the field note" below) and does not repeat what that note settles.

## The five questions, short answers

**1. Research before planning: does it improve the work of coding agents?**
Yes for a plan against no plan, and for the right facts against missing facts; no for "more phases" or "more research" as such. A controlled study (21,120 SWE-agent runs) finds that a standard plan raises issue resolution, that a bad or incomplete plan is worse than no plan, and that added early phases can lower success. Practitioner reports (HumanLayer, Cursor, OpenAI) favour research and prototypes before a plan, but their results are case reports, and HumanLayer reports its own failures from wrong or shallow research.
Evidence: medium. One strong controlled study on plans, several abstracts, the rest are vendor case reports. No source measures "small experiments before the plan" on its own: `not settled`.

**2. Is more context better for the agent that receives it?**
No, not as a general rule. What the sources support is: the facts that the task depends on must be available (a missing fact gives fabricated work), and beyond that, added volume costs money and often quality. Repository overview files gave no gain and +20% cost on four coding agents; curated, focused skill files gave +16.6 points while "comprehensive documentation" gave +0.7 and agent-written skill files gave -8 to -11.5; long inputs lower accuracy even with perfect retrieval.
Evidence: strong that volume alone does not help and can hurt; strong that task-specific, hard-to-infer facts help; medium on the exact shape (summary, pointers, constraints), because the studies test different things.

**3. Shared written artifacts for several sub-agents, rather than a hand-written brief each?**
Vendors use one self-contained plan or spec file that a fresh agent can start from (OpenAI ExecPlans, Anthropic `SPEC.md`, Cursor saved plans), and they keep deeper material behind pointers. The named failure modes are staleness, an error in the shared file that spreads to every reader, readers that ignore or misread the notes, and cost per reader. No source compares shared files against per-agent briefs with a measurement: `not settled`.
Evidence: weak to medium. Design reports and one qualitative review; no controlled comparison.

**4. Is there a stop rule for research before a plan?**
Yes, three kinds exist in primary sources: a convergence test (OpenAI: stop when "You can name exact content to change" or "Top hits converge (~70%) on one area/path"), a budget by task tier with a diminishing-returns stop (Anthropic's published research prompts: under 5, 5, about 10, up to 15 tool calls), and a tier by task size (skip research or the plan for small work: HumanLayer, Cursor, OpenAI). A "would it change a decision" test was not found in any agent source: `not settled`.
Evidence: medium. The rules are written vendor guidance; only the turn-cap rule has a measurement behind it.

**5. Which reader should not get the planner's research?**
The reviewer should not get the author's reasoning or conversation; sources disagree on whether it should get the spec (Cognition: no spec; Anthropic: review against the spec is a supported mode). A test writer should get the specification and not the implementation: tests written after faulty code detect fewer faults (14% against 25%). The code writer is the role that is helped most, by localisation cues, a repair direction, constraints and exact facts. No study gives a planner's research notes to a reviewer or a test writer and measures the effect: `not settled`.
Evidence: medium for reviewer and test writer independence (one vendor report, two studies read as abstracts, one framing study); weak for the specific case of research notes.

## How to read this note

- `primary` means the organisation or authors that built or measured the thing wrote the source.
- "Body read" means I fetched the paper's HTML and read the passages quoted. "Abstract only" means the claim rests on the arXiv abstract. Claims that come from the field note are cited to it, and I did not fetch those pages again.
- Pages were fetched with `curl` and read as text. Quotes are verbatim, with curly quotation marks written as straight ones, long dashes written as `--`, number ranges written plainly (for example "22-45%") and an ellipsis for a cut.
- `not settled` marks what I could not confirm from a primary source.
- Vendor numbers are the vendor's own. Nothing was reproduced here.
- Model names such as GPT-5.6, Opus 5 and Fable 5.2 are written as the sources write them.

## Findings

### 1. Research before planning

#### 1.1 A plan helps; a bad plan is worse than none; extra early phases can hurt

- What: a controlled study of how instructed plans change the behaviour and success of a coding agent.
- Owner and date: Liu, Dehghan, Ganhotra, Hirzel, Jabbarvand, "From Plan to Action: How Well Do Agents Follow the Plan?", arXiv 2604.12147, 2026-04-13, v3 2026-08-07. https://arxiv.org/abs/2604.12147 (body read).
- Evidence: 21,120 SWE-agent trajectories, four models (GPT-5 mini, DeepSeek-V3, DeepSeek-R1, Devstral-small), SWE-bench Verified and SWE-bench Pro, eight plan settings. "Finding 6. The success rate drops in the absence of the standard plan, although to different degrees across models and difficulty levels." "Finding 8. The negative impact of a bad, incomplete plan is greater on trajectories than the impact of no plan at all." "Finding 10. ... Introducing additional phases provides limited benefit and can degrade performance if the model does not naturally employ those steps. Adding early phases can introduce unnecessary overhead or distract the model if phases are not well internalized."
- Where it holds: the "plan" here is a generic four-phase workflow in the system prompt (navigate, reproduce, patch, validate), not a task-specific research file. Models are mid-tier and open-weight, not frontier.
- Counter-evidence inside the paper: "Finding 7. Agents can fix previously unresolved issues under no-plan setting", because the instructed reproduction step produced wrong reproduction tests and "repeated patch-test failure cycles". On the harder SWE-bench Pro, plan compliance drops by 13% on average and "the high-level standard plan is no longer effective at guiding the agents."
- Meaning for the hypothesis: a mandatory research or experiment phase is a plan phase. The study says an added phase helps only when it is right for the task and the model, and that a wrong one costs more than its absence.

#### 1.2 One plan written at the right moment raises resolution

- What: a separate planner reads the task and the agent's exploration so far, and writes one repair plan before the first source edit.
- Owner and date: Patel, Tan, Xue, Sun, "PAUSE", arXiv 2610.29870, 2026-10-21. https://arxiv.org/abs/2610.29870 (abstract only).
- Evidence: "Agents reach their first source-code edit at a median of 60% of trajectory progress, after exploration, bug reproduction, and testing." "With Qwen3-coder as Executor and GPT-5.6 Sol as Planner, online steering improves resolution by 16.8% on Verified in OpenHands and by 14.7% on Multilingual in SWE-agent." "Coding agents can invest substantial effort in repository exploration and testing yet still produce unsuccessful patches."
- Where it holds: a weaker executor with a stronger planner. The gain may be the stronger model's judgment, not the plan as a form.
- Counter-evidence: Oota et al., arXiv 2609.38108, 2026-09-29 (abstract only): with a generic plan-then-act agent "only 22-45% of trajectories preserve" the declared plan structure, and "the largest gains come from execution", not from plan choice. https://arxiv.org/abs/2609.38108

#### 1.3 HumanLayer: "research, plan, implement" with frequent intentional compaction

- What: three steps, each ending in a compact Markdown artifact that a fresh context starts from; a human reviews the research and the plan.
- Owner and date: Dex Horthy, HumanLayer, "Advanced Context Engineering for Coding Agents", August 2025. https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/ace-fca.md (read in full).
- Stated results: a bug fix in BAML, "a 300k LOC Rust codebase", approved by the maintainer; then "7 hours (3 hours on research/plans, 4 hours on implementation) and shipped 35k LOC", work the team "estimated would take a senior engineer 3-5 days each". One direct comparison: a plan made with no research and a plan made with research "both 'would have worked' but the one built with research fixed the problem in the *best* place and prescribed testing that was in line with the codebase conventions."
- The rule for context: "keeping utilization in the 40%-60% range". Order of harm: "the worst things that can happen to your context window, in order, are: 1. Incorrect Information 2. Missing Information 3. Too much Noise".
- The leverage claim: "a bad line of a **plan** could lead to hundreds of bad lines of code. And a bad line of **research**, a misunderstanding of how the codebase works or where certain functionality is located, could land you with thousands of bad lines of code."
- Counter-evidence from the same author: the first research document was wrong ("Claude decided the bug was invalid and the codebase was correct") and was thrown out. A seven-hour attempt on parquet-java "did not go well ... the research steps didn't go deep enough through the dependency tree". "You have to engage with your task when you're doing this or it WILL NOT WORK." "I won't even try to convince you that research/plan/implement is the right approach for most teams - it probably isn't." Research is optional in the method itself: "sometimes we skip the research and go straight to planning".
- Kind of evidence: case reports by the method's owner, n of about three, with a human expert reading every research file. The method's claim is not "research files improve agents"; it is "a human-checked, compact research file does".
- Later changes to the method (a "QRSPI" successor) are reported only by third parties: `not settled`.

#### 1.4 Vendors: plan first for large work, skip it for small work

- Cursor, 2026-01-09, "Best practices for coding with agents": "The most impactful change you can make is planning before coding." "Not every task needs a detailed plan. For quick changes or tasks you've done many times before, jumping straight to the agent is fine." Cursor cites "A study from the University of Chicago" for the claim that experienced developers plan more; I did not read that study: secondary. https://cursor.com/blog/agent-best-practices
- OpenAI, 2025-10-07, "Using PLANS.md for multi-hour problem solving" (Aaron Friel; the cookbook registry now marks it archived): "Be thorough in reading (and re-reading) source material to produce an accurate specification." The stated result is one run: a plan file like this "has enabled Codex to work for more than seven hours from a single prompt." https://github.com/openai/openai-cookbook/blob/main/articles/codex_exec_plans.md
- OpenAI, 2026-02-11, "Harness engineering": "Ephemeral lightweight plans are used for small changes, while complex work is captured in execution plans with progress and decision logs that are checked into the repository." https://openai.com/index/harness-engineering/
- Anthropic, Claude Code docs "Best practices", fetched 2026-12-06: the current page no longer prescribes "explore, plan, code". It opens with "in most cases, your first plain prompt in a fresh session already does the right thing". It keeps one planning pattern, for unclear requirements: "Interview me until you could write the spec, then write it to SPEC.md", then "start a fresh session to build from it, so the build begins with a clean context and a written definition of done." It warns about unattended runs: "you find out the next morning that it spent the whole night building on the wrong assumption." https://code.claude.com/docs/en/best-practices.md . The 2025 engineering post at https://www.anthropic.com/engineering/claude-code-best-practices now serves this docs page, so I could not read the 2025 wording: `not settled`.
- Meaning: the newest first-party guidance scales planning by task size and by how unattended the run is. It does not say "research every assumption".

#### 1.5 Small experiments (spikes, prototypes)

- What: runnable checks that settle a feasibility question before the full plan.
- Owner and date: OpenAI ExecPlans, 2025-10-07 (same URL as 1.4). "When researching a design with challenging requirements or significant unknowns, use milestones to implement proof of concepts, 'toy implementations', etc., that allow validating whether the user's proposal is feasible." "It is acceptable--and often encouraged--to include explicit prototyping milestones when they de-risk a larger change ... Clearly label the scope as 'prototyping'; describe how to run and observe results; and state the criteria for promoting or discarding the prototype." "consider creating spikes that evaluate the feasibility of these features _independently_ of one another, proving that the external library performs as expected".
- How the evidence is kept: "capture those observations in the `Surprises & Discoveries` section with short evidence snippets (test output is ideal)" and "Keep them concise and focused on what proves success." The evidence goes into the plan file as short snippets, not into a separate folder of raw output.
- Origin of the practice: Extreme Programming, "Create a Spike Solution" (undated, old): "A spike solution is a very simple program to explore potential solutions. Build the spike to only addresses the problem under examination and ignore all other concerns. Most spikes are not good enough to keep, so expect to throw it away." http://www.extremeprogramming.org/rules/spike.html
- Support from research: a missing fact is not noticed, it is invented. Mohammadi et al., "The Working Set of a Coding Agent", arXiv 2608.16630, 2026-08-17 (abstract only): "A missing fact produces wrong work rather than absent work: an agent asked to act acts, fabricating the file or guessing the value". "no model completes a task on an unseen API with both channels empty, and putting the facts in the prompt restores success." https://arxiv.org/abs/2608.16630 . This is the best support I found for checking an assumption about a library or tool before the plan.
- Trigger in both sources: an unknown that threatens the design ("significant unknowns", "a technical difficulty threatens to hold up the system's development"). Neither says to run experiments on every assumption.
- A measurement of agent-run spikes before a plan against none: not found, `not settled`.

#### 1.6 Asking beats assuming when the task is underspecified

- Owner and date: Vijayvargiya, Zhou, Yerukola, Sap, Neubig, "Ambig-SWE", arXiv 2502.13069, ICLR 2026, v3 2026-02-21 (abstract only). https://arxiv.org/abs/2502.13069
- Evidence: "models struggle to distinguish between well-specified and underspecified instructions. However, when models interact for underspecified inputs, they effectively obtain vital information from the user leading to significant improvements in performance, up to 74% over the non-interactive settings".
- Related: Laban et al., "LLMs Get Lost In Multi-Turn Conversation", arXiv 2505.06120, 2025-05-09 (abstract only): "LLMs often make assumptions in early turns and prematurely attempt to generate final solutions, on which they overly rely." https://arxiv.org/abs/2505.06120
- Meaning: for an assumption about what the owner wants, the measured fix is a question to the owner, not more reading.

#### 1.7 Counter-evidence: research that makes the work worse

- Over-exploration is the most common failure in one vendor benchmark. Sourcegraph, 2026-05-08, 1,281 scored runs on CodeScaleBench: "The most common failure mode. The agent navigates endlessly, following references, reading files, but never converges on a plan or produces output. It burns its entire timeout on exploration." One case: "96 tool calls over 84 minutes (including 6 complete reversals of approach) and scored 0.32" against "5 targeted search calls in 4.4 minutes and scored 0.68." The vendor sells the search tool that wins the comparison. https://sourcegraph.com/blog/why-coding-agents-fail-large-codebases
- Research notes can be misread by the next step. Birgitta Böckeler, on martinfowler.com, 2025-10-15, on spec-kit: "it did a lot of research on the existing code ... But ultimately the agent ignored the notes that these were descriptions of existing classes, it just took them as a new specification and generated them all over again, creating duplicates." And on size: "like using a sledgehammer to crack a nut ... The requirements document turned this small bug into 4 'user stories' with a total of 16 acceptance criteria". "just because the windows are larger, doesn't mean that AI will properly pick up on everything that's in there." One practitioner's hands-on review, no measurement. https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
- A planner that fixes details too early passes its errors on: Anthropic kept its planner high-level because "the errors in the spec would cascade into the downstream implementation" (field note 2.2).

### 2. Volume against quality

#### 2.1 Input length alone lowers accuracy

- Chroma, "Context Rot", 2025-07-14, 18 models including GPT-4.1, Claude 4, Gemini 2.5, Qwen3 (page read): "models do not use their context uniformly; instead, their performance grows increasingly unreliable as input length grows." "Across all experiments, model performance consistently degrades with increasing input length." "the impact of distractors and their non-uniformity amplifies as input length grows". Tasks are retrieval and text replication, not coding. https://research.trychroma.com/context-rot
- Du et al., "Context Length Alone Hurts LLM Performance Despite Perfect Retrieval", arXiv 2510.05381, 2025-10-06, EMNLP 2025 Findings (abstract only): on five models and "math, question answering, and coding tasks", "even when models can perfectly retrieve all relevant information, their performance still degrades substantially (13.9%--85%) as input length increases". This holds "even when the irrelevant tokens are replaced with minimally distracting whitespace". https://arxiv.org/abs/2510.05381
- Modarressi et al., NoLiMa, arXiv 2502.05167, ICML 2025 (abstract only): 13 models; "At 32K, for instance, 11 models drop below 50% of their strong short-length baselines." https://arxiv.org/abs/2502.05167
- Liu et al., "Lost in the Middle", arXiv 2307.03172, 2023 (old; abstract only): "performance is often highest when relevant information occurs at the beginning or end of the input context, and significantly degrades when models must access relevant information in the middle". https://arxiv.org/abs/2307.03172
- Zeng, Huang, He, LOCA-bench, arXiv 2602.07962, 2026-02-08 (abstract only): for agents, "performance generally degrades as the environment states grow more complex, advanced context management techniques can substantially improve the overall success rate." https://arxiv.org/abs/2602.07962
- Anthropic, 2025-09-29 (page read): "Context, therefore, must be treated as a finite resource with diminishing marginal returns." "good context engineering means finding the _smallest possible_ set of high-signal tokens that maximize the likelihood of some desired outcome." With a caveat that matters here: "minimal does not necessarily mean short; you still need to give the agent sufficient information up front". https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Where it holds: all models tested, 2023 to 2026. Most numbers are from models of 2025 and from synthetic tasks.
- Counter-evidence: see 2.6.

#### 2.2 Coding agents: generic repository context gives cost without gain

- Owner and date: Gloaguen, Mündler-Sasahara, Müller, Raychev, Vechev (ETH Zurich and LogicStar, affiliation from memory), "Evaluating AGENTS.md", arXiv 2602.11988, 2026-02-12, v3 2026-09-29. https://arxiv.org/abs/2602.11988 (body read).
- Setup: Claude Code with Sonnet-4.5, Codex with GPT-5.2 and GPT-5.1 mini, Qwen Code with Qwen3-30b-coder; 300 SWE-bench Lite tasks and 138 new tasks from 12 repositories that have a developer-written context file.
- Evidence: "LLM-generated context files cause performance drops in 5 out of 8 settings ... the average resolution rate is reduced by 0.5% and 2%" (not significant), while steps rise and cost rises "20% and 23% on average". "Developer-provided context files improve agent performance by 2.4% on average (p=21%), significantly outperforming LLM-generated ones (p=3.8%)", with cost up "at most 19%". Reasoning tokens rise 10% to 22%: "We hypothesize that these additional instructions make the task harder."
- Why: "instructions in context files are well followed", which "leads to increased exploration, testing, and reasoning". Overviews do not help the agent find the files: "context files are not effective at providing a repository overview."
- Their rule: context files "should only contain specific additional instructions beyond what is already available in the codebase."
- Where it holds: always-loaded, repository-level files. It does not test a task-specific research file.
- Counter-evidence: Lulla et al., arXiv 2601.20404, 2026-01-28 (abstract only), 10 repositories and 124 pull requests: an AGENTS.md is "associated with a lower median runtime (28.64%) and reduced output token consumption (16.58%), while maintaining a comparable task completion behavior." Efficiency went the other way in that sample; quality did not change in either study. https://arxiv.org/abs/2601.20404
- Anthropic's current docs agree with the ETH rule. In the table "What you can stop doing": "Describe your architecture and file layout in `CLAUDE.md` | Claude reads the repo itself. Only write down what isn't in there." https://code.claude.com/docs/en/best-practices.md

#### 2.3 Focused context beats comprehensive context, and agent-written context can be worse than none

- Owner and date: Li et al. (a long author list, last author Dawn Song), "SkillsBench", arXiv 2602.12670, 2026-02-13, v4 2026-06-14. https://arxiv.org/abs/2602.12670 (body read).
- Setup: 87 tasks, 8 domains, 18 model and harness configurations (OpenHands, Gemini CLI, Claude Code, Codex CLI), each task with and without curated skill files.
- Evidence for "the right context helps": "Curated Skills raise the average pass rate from 33.9% to 50.5% (+16.6 percentage points". Smaller models with skills beat larger ones without.
- Evidence against volume: "tasks paired with one Skill gain +18.0 pp, 2-3 Skills gain +19.0 pp, and >=4 Skills give only +10.1 pp, suggesting excess content creates overhead or conflicting guidance." "compact and standard-length Skills (+19.0 and +21.5 pp) outperform detailed (+14.5 pp) and comprehensive documentation (+0.7 pp)". "Skill authors should optimize for verifier-facing detail an agent cannot infer, not for completeness."
- Evidence on agent-written context: "Self-generated Skills land _below_ the no-Skills baseline on all three configurations (-8.1 pp on Claude Code + Opus 4.7, -11.3 pp on Codex + GPT-5.5, -11.5 pp on Gemini CLI + Gemini 3.1 Pro)". Causes named: "generated packs the solver never discovers, creator-side authoring that displaces solver work, and confidently wrong pack content".
- When good context hurts: "13 of 87 tasks show negative Skills deltas", because "the Skill prescribes an unnecessarily heavyweight pipeline, displaces a stronger default strategy, or points the agent at a solver it cannot debug."
- The authors' own limit: "Skills injection increases context length, so observed gains could partly reflect 'more context' rather than procedural structure ... Future work requires stronger length-matched baselines".
- Where it holds: skills are reusable procedural files, not research for one change. The self-generated condition had the same agent write and then use the files, which mixes authoring cost with content quality. The parallel with a planner that writes `evidence/` for later agents is an inference of mine, not a claim of the paper.

#### 2.4 What kind of context helps the agent that writes code

- Facts the edit depends on. Mohammadi et al. (arXiv 2608.16630, abstract only): "Availability decides the outcome and distance does not: withholding a fact costs exactly the work it supports, and a supplied fact works as well far from the edit as next to it." "spending more recovers nothing when facts are withheld." "Harnesses should keep the facts an edit depends on available when the agent writes".
- Localisation and a repair direction, not length. Khatib, Mathews, Nagappan, Nie, Zimmermann, arXiv 2607.07593, 2026-07-08 (abstract only): across 433 SWE-bench Verified issues and 87 agents, "fix suggestions, reproduction scripts, repository source code, and localization info are associated with higher resolution likelihood, while longer reports are associated with lower odds." In ablations on SWE-bench Pro, "structural changes alone can reduce solve rates, even without removing any content." https://arxiv.org/abs/2607.07593 . Bruno et al., arXiv 2607.09553, 2026-07-10 (abstract only): agents "benefit most from information that narrows the agent's search and repair space" and "less from information traditionally useful to humans, such as reproduction steps". https://arxiv.org/abs/2607.09553
- Exact text, not a compressed rewrite, when the agent must edit it. Yang et al., "Skip the Compressor", arXiv 2610.21073, 2026-10-15 (abstract only): at an equal token budget on 300 SWE-rebench issues with GPT-5.6 and Claude Opus 5, showing chosen whole files resolves "6.3 points more than the best of three compressors" and 9.3 and 12.7 points more than the best retriever, because "compressors keep them but alter their text, so fewer patches apply." https://arxiv.org/abs/2610.21073
- Less code context, well chosen, resolves more. Jia, Barr, Mechtaev, arXiv 2603.28119, 2026-03-30 (abstract only): a learned compressor "reduces the total token budget by 51.8%-71.3% ... improves issue resolution rates by 5.0%-9.2%" on SWE-bench Verified, because "noise floods the context window and distracts the model from the bug-fixing signal." It disagrees with the previous entry on whether compression is the right tool; both agree that selection matters more than volume. https://arxiv.org/abs/2603.28119
- Agents already over-collect. Li et al., ContextBench, arXiv 2602.05892, 2026-02-05 (abstract only): "LLMs consistently favor recall over precision, and substantial gaps exist between explored and utilized context." https://arxiv.org/abs/2602.05892
- Constraints and a definition of done: settled in the field note, 2.2 (Cognition's 3,000 sessions: design-doc brief 60.7 against dictated steps 54.6).
- Few instructions. Jaroslawicz et al., IFScale, arXiv 2507.11538, 2025-07-15 (abstract only): "even the best frontier models only achieve 68% accuracy at the max density of 500 instructions", with a "bias towards earlier instructions". HumanLayer (Kyle, 2025-11-25) reads this as "Frontier thinking LLMs can follow ~ 150-200 instructions with reasonable consistency" and "As instruction count increases, instruction-following quality decreases uniformly"; that reading is HumanLayer's, secondary for the numbers. https://arxiv.org/abs/2507.11538 , https://www.humanlayer.dev/blog/writing-a-good-claude-md
- Raw history against summary. Lindenbauer et al. (JetBrains Research, affiliation from memory), "The Complexity Trap", arXiv 2508.21433, 2025 (abstract only): hiding old tool output "halves cost relative to the raw agent while matching, and sometimes slightly exceeding, the solve rate of LLM summarization." So raw tool output is the least valuable thing to keep in a window. Whether raw research notes help a different agent was not tested. https://arxiv.org/abs/2508.21433
- A summary is lossy: field note 3.1 (Anthropic, 2026-10: "Each call still hands back a lossy summary").

#### 2.5 A map with pointers, opened on demand

- OpenAI, "Harness engineering", 2026-02-11 (page read): "give Codex a map, not a 1,000-page instruction manual." The large file "failed in predictable ways": "A giant instruction file crowds out the task, the code, and the relevant docs--so the agent either misses key constraints or starts optimizing for the wrong ones." "Too much guidance becomes _non-guidance_." "It rots instantly." Their fix: "A short `AGENTS.md` (roughly 100 lines) ... serves primarily as a map, with pointers to deeper sources of truth", which "enables **progressive disclosure**: agents start with a small, stable entry point and are taught where to look next, rather than being overwhelmed up front." The other half of the same post supports written context: "anything it can't access in-context while running effectively doesn't exist." https://openai.com/index/harness-engineering/
- Anthropic, 2025-09-29: "just in time" context, where agents "maintain lightweight identifiers (file paths, stored queries, web links, etc.) and use these references to dynamically load data into context at runtime", which "keeps the agent focused on relevant subsets rather than drowning in exhaustive but potentially irrelevant information." It also describes a hybrid: some data up front "for speed", the rest on demand.
- HumanLayer, 2025-11-25: "**Prefer pointers to copies**. Don't include code snippets in these files if possible - they will become out-of-date quickly. Instead, include `file:line` references".
- Cursor, 2026-01-09: "if you know the exact file, tag it. If not, the agent will find it. Including irrelevant files can confuse the agent about what's important."
- Cost of on-demand reading, from the ETH study: with a context file present, GPT-5.1 mini spent steps "issuing multiple commands to find the context files and ... reading them (multiple times) despite them being already included in the agent's context." And from Claude Code docs: "a fresh subagent first has to gather context your conversation already had, so it can end up *slower* than doing the task where you are."
- No source measures pointers against inlined notes for a sub-agent: `not settled`.

#### 2.6 Counter-evidence: where volume matters less than it did

- Anthropic's current Claude Code docs list as old advice: "The context window is your main constraint, manage it aggressively | Most current models have a 1M-token window and compaction happens on its own, so running out is rare. `/clear` between tasks is still worth doing, because a focused context gets you better answers and costs less." The constraint moved from capacity to focus and cost; it did not go away.
- Mohammadi et al.: "a supplied fact works as well far from the edit as next to it." On the models tested (seven models, five harnesses), position in the window did not matter once the fact was there. This weakens "lost in the middle" as a reason to cut context, for current models and for single facts.
- The other direction, from practice: HumanLayer (Kyle, 2026-03-23) moved back from a 1M-window model because "instruction adherence was dramatically degraded, and not just at longer context lengths ... It would ignore design documents and other inputs when writing a plan file." They now warn "at the 100k token mark" and conclude "Long-context models degrade at all context lengths, not just long ones." One team's observation over "a couple of weeks", no measurement. https://www.humanlayer.dev/blog/long-context-isnt-the-answer

### 3. Shared files as context for sub-agents

The field note covers the brief (section 2), the forked context (2.4) and artifacts in files (3.2, 6.3). This section adds what the sources say about one shared artifact read by several agents.

#### 3.1 The pattern vendors use: one self-contained file a fresh agent can start from

- OpenAI ExecPlans, 2025-10-07: "Every ExecPlan must be fully self-contained. Self-contained means that in its current form it contains all knowledge and instructions needed for a novice to succeed." "it should always be possible to restart from _only_ the ExecPlan and no other work." The research is folded into the plan (decision log, discoveries with short evidence); the reader is not sent to a folder of notes.
- Anthropic, Claude Code docs, fetched 2026-12-06: "Once `SPEC.md` exists, start a fresh session to build from it ... It's also the file you'll point the reviewer at later". One file, two readers (builder and reviewer).
- Cursor, 2026-01-09: saved plans provide "context for future agents working on the same feature."
- HumanLayer, 2025-08: research file, then plan file; the implementer works from the plan.
- Benefit named by the sources: the same facts for every reader, a restart point, and something a human can review ("When you review the research and the plans, you get more leverage than you do when you review the code", HumanLayer).
- Support from research: availability of the needed fact decides the outcome (2.4, Mohammadi et al.). Cognition's rule "Share context, and share full agent traces" is in the field note, 2.4.
- A controlled comparison of a shared file against a brief written per agent: not found, `not settled`.

#### 3.2 Failure modes a source names

- A wrong line spreads to every reader. HumanLayer's leverage claim (1.3); Liu et al. Finding 8 (a bad plan is worse than none); Anthropic's planner (field note 2.2). SkillsBench names "confidently wrong pack content" in agent-written files.
- Staleness. OpenAI: "A monolithic manual turns into a graveyard of stale rules. Agents can't tell what's still true". Mohammadi et al.: "where standard and code disagree, agents follow the standard even when it prescribes the worse code, so a stale convention file costs more than no file." Cursor: an appended scratchpad drifts (field note 6.3). OpenAI's answer is mechanical: "linters and CI jobs validate that the knowledge base is up to date", plus a "doc-gardening" agent.
- The reader ignores or misreads the file. Böckeler (1.7): research notes on existing classes were taken as a new specification. HumanLayer 2026-03: the model "would ignore design documents and other inputs when writing a plan file."
- The reader follows it too well. ETH: instructions in context files "are well followed", which raised steps and cost without raising success. Böckeler: "the agent go way overboard because it was too eagerly following instructions".
- Cautions pile up in shared notes. Anthropic, Fable 5.2 prompting guide, fetched 2026-12-06: "Cautious instructions can build up from past sessions through memory, notes, and instruction files ... In early testing, Anthropic saw this mostly when several agents worked together." "Memory files, notes, and instruction files collect cautions over time, and the model might have written some of them itself." https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2
- Cost per reader. "everything in the spawn prompt adds to their context from the start" (field note 2.3).
- The file is never read, or the reader claims it read it. Field note 3.2 and 3.6 (OverclaimBench: agents "fail to read every file they were asked to review in 67.9% of runs").
- Review load on the human. Böckeler: "a LOT of markdown files for me to review. They were repetitive, both with each other, and with the code that already existed."

### 4. Stop rules

#### 4.1 A convergence test

- Owner and date: OpenAI, "GPT-5 prompting guide", 2025-08-07 (the cookbook registry now marks it archived). https://github.com/openai/openai-cookbook/blob/main/examples/gpt-5/gpt-5_prompting_guide.ipynb (read).
- The rule, as a prompt block: "Early stop criteria: - You can name exact content to change. - Top hits converge (~70%) on one area/path." "Escalate once: - If signals conflict or scope is fuzzy, run one refined parallel batch, then proceed." "Depth: - Trace only symbols you'll modify or whose contracts you rely on; avoid transitive expansion unless necessary." "Search again only if validation fails or new unknowns appear. Prefer acting over more searching."
- A hard budget variant: "an absolute maximum of 2 tool calls", with "an escape hatch ... a clause that allows the model to proceed under uncertainty", and "If you think that you need more time to investigate, update the user with your latest findings and open questions."
- Evidence: prompt guidance for one model family, no measurement published with it.
- This is the nearest source to a "would it change a decision" test: research is tied to what will be changed and to contracts relied on. The test in those words was not found: `not settled`.

#### 4.2 A budget by tier, with a diminishing-returns stop

- Owner: Anthropic, the published prompts of its research system, fetched 2026-12-06 from `main` (the system is from 2025; the files carry no date). https://github.com/anthropics/anthropic-cookbook/blob/main/patterns/agents/prompts/research_subagent.md and `research_lead_agent.md` in the same folder.
- The rule for a worker: "determine a 'research budget' ... simpler tasks ... should result in under 5 tool calls, medium tasks should result in 5 tool calls, hard tasks result in about 10 tool calls, and very difficult or multi-part tasks should result in up to 15 tool calls." Hard cap: "stay under a limit of 20 tool calls and under about 100 sources." Stop: "when you are no longer finding new relevant information and results are not getting better, STOP using tools".
- The rule for a lead: "when you have reached the point where further research has diminishing returns and you can give a good enough answer to the user, STOP FURTHER RESEARCH and do not create any new subagents."
- The tier table of the 2025 post is in the field note, 5.1.
- Caution from the same vendor in 2026: "The size of that budget changes how much Claude Fable 5.2 spends ... removing a large budget lowered cost, with equivalent performance" (field note 5.4). A budget shown to the model can raise spend.

#### 4.3 A tier by task size

- HumanLayer: "sometimes we skip the research and go straight to planning, and sometimes we'll do multiple passes of compacted research".
- Cursor: "Not every task needs a detailed plan."
- OpenAI: "Ephemeral lightweight plans are used for small changes".
- Böckeler: one workflow for all sizes is the named defect of the spec-driven tools she tried.
- XP: a spike is for when "a technical difficulty threatens to hold up the system's development".
- None gives a size threshold in numbers. Anthropic's threshold for delegation, "ten or more files, or ... three or more independent pieces of work", is in the field note, 1.2.

#### 4.4 A turn cap with extension on demand

- Owner and date: Gao, Peng, "More with Less", arXiv 2510.16786, 2025-10-19 (abstract only). https://arxiv.org/abs/2510.16786
- Evidence: on SWE-bench with three models, "a fixed-turn limit, specifically at the 75th percentile of the baseline, serves as a 'sweet spot', substantially reducing costs (by 24%-68%) with minimal impact on solve rates", and a "dynamic-turn strategy that grants extensions on-demand" cut cost "by an additional 12%-24%" at comparable or better solve rates.
- Where it holds: whole issue-resolution runs, not the research phase alone. It is the only stop rule here with a measurement.

#### 4.5 What stops an experiment

- OpenAI ExecPlans: for a prototype, "state the criteria for promoting or discarding the prototype." XP: build it "to only addresses the problem under examination", "expect to throw it away"; the time box given is for a pair of people ("a week or two") and does not transfer to agents.
- Termination conditions for loops in general (time budget, no new findings for N cycles) are in the field note, 6.7.

### 5. Which reader should not get it

#### 5.1 The reviewer: no author reasoning; the spec is disputed

- Cognition, 2026-04-22 (page read): "we found this technique to work best when the coding and review agents do not share any context beforehand." Two reasons given: the reviewer "is forced to reason backward from the implementation without the spec, and can openly question things which the original agent might have overlooked due to errors in user instruction", and "having a clean context makes the agent smarter because of the math of attention." The author then filters the findings with "its broader context of user instructions, decisions, etc." https://cognition.ai/blog/multi-agents-working
- Anthropic, Claude Code docs, fetched 2026-12-06: `/code-review` "reviews the diff in a fresh subagent that never saw your conversation. It isn't swayed by the reasoning that produced the code." "A fresh reviewer does help, because it hasn't seen your reasoning". But the same page supports a second mode, "Review against your spec": "use a subagent to review the rate limiter diff against SPEC.md, check every requirement is implemented and the listed edge cases have tests". Its reviewer agent definition says "Compare the changed files against the spec you're given".
- So the two vendors agree on withholding the author's conversation and reasoning. They differ on the spec: Cognition's bug-hunting reviewer works without it; Anthropic's conformance reviewer is given it. These are two different checks (find defects, against check requirements), and a flow can run both.
- Framing moves LLM review. Alexopoulos, Alexopoulos, Spinellis, Mitropoulos, "When AI Agrees Too Much", arXiv 2603.18740, 2026-03-19, v5 2026-10-27 (abstract only): across "6 LLMs under five framing conditions", the framing effect is "a systematic and widespread phenomenon in LLM-based vulnerability detection"; a refined attack through pull-request metadata succeeded "in 32/33 (97%) cases" against Claude Code and CodeRabbit review pipelines. Crude framing fails: "template-based attacks are ineffective and may even backfire". The study is about adversarial text on security review; that an honest author's research notes bias a reviewer the same way is an inference. https://arxiv.org/abs/2603.18740
- Research notes that argue for the chosen design are author reasoning in written form. By the two vendor statements they belong with the material the bug-hunting reviewer does not get. No source tests this case directly: `not settled`.

#### 5.2 The test writer: the specification, not the implementation

- Konstantinou, Tambon, Papadakis, "On the risk of coding before testing", arXiv 2607.05139, 2026-07-06 (abstract only): "generating tests after faulty code significantly reduces fault detection effectiveness compared to generating tests independently (14% vs. 25%)." The bias "persists under different prompting strategies, including chain-of-thought reasoning", and errors "propagate across multi-step workflows in which intermediate outputs are reused as context." https://arxiv.org/abs/2607.05139
- Huang, Zhang, Harman, Du, Cui, arXiv 2409.09464, 2024, v3 2025-03-28 (abstract only): "tests generated for incorrect code experience a 47% worse bug detection rate", and "improvements of +18% in accuracy, +4% coverage, and +34% in bug detection can be achieved by providing natural language code descriptions." https://arxiv.org/abs/2409.09464
- Meaning: the test writer is helped by a written statement of intended behaviour and harmed by seeing a possibly wrong implementation. A research file that holds prototype code or a sketched implementation falls between the two; no source tests it: `not settled`.

#### 5.3 The code writer: the role that gains

- Helped by: facts the edit depends on (Mohammadi et al.), localisation cues and a repair direction (Khatib et al., Bruno et al.), constraints and a definition of done (field note 2.2), focused procedural detail it cannot infer (SkillsBench).
- Not helped by: repository overviews (ETH), longer reports (Khatib et al.), comprehensive documentation (SkillsBench, +0.7 pp), dictated steps (field note 2.2).
- Harmed by: a wrong fact stated with confidence (SkillsBench, HumanLayer), a stale convention (Mohammadi et al.).

#### 5.4 The consultant gets everything

- For a "smart friend" consult, Cognition shares "a fork of the full context of the primary model" (field note 2.4). A helper that must judge the lead's situation is the one reader for whom the full trace is recommended.

#### 5.5 The verifier in general

- "Verification requires minimal context transfer by nature" and a verifier without criteria "will rubber-stamp" (field note 7.1). The verifier needs criteria, not the story of how the design was reached.

## Where the hypothesis holds and where it does not

This section is my reading of the findings above, not a claim of any one source.

- Holds: when a later agent lacks a fact that its work depends on, giving it that fact restores the work, and without it the agent invents one (1.5, 2.4). A shared plan or spec that a fresh agent can start from is the pattern three vendors use (3.1). Research before a plan chose a better fix in the one direct comparison (1.3).
- Does not hold: "more" as volume. Length alone lowers accuracy (2.1); overviews and comprehensive documents add cost and no success (2.2, 2.3); files written by an agent and not checked scored below no files in the one study that tested it (2.3); added mandatory phases can lower success (1.1); a wrong research line costs more than a missing one (1.1, 1.3, 3.2).
- Depends on the reader: the code writer gains, the test writer needs the spec only, the bug-hunting reviewer should not see the author's reasoning (5).
- The sources point to quality controls on the research, not to volume: a human or independent check of the research file (HumanLayer), short evidence that proves one thing (OpenAI), only what the agent cannot infer from the repo (ETH, Anthropic, SkillsBench), pointers over copies (OpenAI, HumanLayer), and a stop rule (4).

## Not settled

- Whether agent-run spikes or small experiments before a plan improve the result, measured against no experiments. Only prescriptions exist (OpenAI ExecPlans, XP).
- Whether task-specific research notes, written by a planner agent and not reviewed, help or harm a fresh code writer. SkillsBench (self-generated skills) and ETH (LLM-generated context files) are the nearest tests and both are negative, but neither tests per-change research.
- Whether a shared file read by several sub-agents beats a brief written for each. No comparison found.
- Whether pointers that a sub-agent opens on demand beat the same notes inlined in its prompt. No comparison found.
- A "would it change a decision" stop test in an agent source. Not found; the OpenAI early-stop block (4.1) is the nearest.
- A size threshold in numbers for when to skip research or a plan. Sources give tiers in words only.
- Whether a reviewer or a test writer that receives the planner's research notes does worse. The vendor statements and the framing study make it likely for notes that argue for the design; nobody measured it.
- Whether the reviewer should get the spec. Cognition and Anthropic describe different modes (5.1).
- The 2025 wording of Anthropic's "explore, plan, code, commit" advice. The old URL now serves the current docs page.
- HumanLayer's later change of method ("QRSPI"). Third-party summaries only.
- How much of the length effect in 2.1 remains on the newest models. Mohammadi et al. report no distance effect for single facts; HumanLayer reports worse adherence on a 1M-window model; Anthropic's docs say "a focused context gets you better answers". No 2026 measurement on coding agents with frontier models was read in full.
- Affiliations marked "from memory" (ETH for arXiv 2602.11988, JetBrains for arXiv 2508.21433) were not checked on the fetched pages.

## Sources wanted and not read

- "How the Claude Code team thinks about verification" (Anthropic, listed as 2026-11-16): the URL returned HTTP 404 again.
- "The RPI Methodology" at humanlayer.dev/blog/rpi-methodology: HTTP 404. HumanLayer's research and implement prompt files at the paths the 2025 essay links: empty responses.
- The University of Chicago study that Cursor cites for "experienced developers are more likely to plan".
- The bodies of the papers marked "abstract only", above all arXiv 2608.16630 (Working Set), 2607.05139 (tests after code), 2607.07593 and 2607.09553 (bug reports), 2610.29870 (PAUSE), 2610.21073 and 2603.28119 (code context selection), 2603.18740 (review framing).
- Anthropic's harness posts for the planner and the file-based hand-off (read only through the field note).
- Cognition's posts on planning and on fast context retrieval; Cursor's Plan Mode announcement.
- The original SWE-bench paper's result on context length and retrieval, and the MetaGPT paper on structured shared documents (both old, not fetched).
- Dex Horthy's 2025 and 2026 talks, which are video.

## Sources read

| Source | Owner | Date | How read | URL |
|---|---|---|---|---|
| Advanced Context Engineering for Coding Agents | HumanLayer (D. Horthy) | 2025-08 | full file | https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/ace-fca.md |
| Writing a good CLAUDE.md | HumanLayer (Kyle) | 2025-11-25 | page | https://www.humanlayer.dev/blog/writing-a-good-claude-md |
| Long context isn't the answer | HumanLayer (Kyle) | 2026-03-23 | page | https://www.humanlayer.dev/blog/long-context-isnt-the-answer |
| Effective context engineering for AI agents | Anthropic | 2025-09-29 | page | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents |
| Claude Code docs: Best practices | Anthropic | fetched 2026-12-06 | page | https://code.claude.com/docs/en/best-practices.md |
| Prompting Claude Fable 5.2 | Anthropic | fetched 2026-12-06 | page | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2 |
| Research lead and research subagent prompts | Anthropic | fetched 2026-12-06 | files | https://github.com/anthropics/anthropic-cookbook/tree/main/patterns/agents/prompts |
| GPT-5 prompting guide | OpenAI | 2025-08-07 | file | https://github.com/openai/openai-cookbook/blob/main/examples/gpt-5/gpt-5_prompting_guide.ipynb |
| Using PLANS.md for multi-hour problem solving | OpenAI (A. Friel) | 2025-10-07 | file | https://github.com/openai/openai-cookbook/blob/main/articles/codex_exec_plans.md |
| Harness engineering | OpenAI | 2026-02-11 | page | https://openai.com/index/harness-engineering/ |
| Prompting GPT-6.2 in Codex | OpenAI | fetched 2026-12-06 | page, nothing used beyond the field note | https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra.md |
| Best practices for coding with agents | Cursor | 2026-01-09 | page | https://cursor.com/blog/agent-best-practices |
| Multi-Agents: What's Actually Working | Cognition (W. Yan) | 2026-04-22 | page | https://cognition.ai/blog/multi-agents-working |
| Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl | B. Böckeler, on martinfowler.com | 2025-10-15 | page | https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html |
| Why coding agents fail in large codebases | Sourcegraph | 2026-05-08 | page | https://sourcegraph.com/blog/why-coding-agents-fail-large-codebases |
| Create a Spike Solution | extremeprogramming.org | undated, old | page | http://www.extremeprogramming.org/rules/spike.html |
| Context Rot | Chroma (K. Hong and co-authors) | 2025-07-14 | page | https://research.trychroma.com/context-rot |
| From Plan to Action | Liu et al. | 2026-04-13, v3 2026-08-07 | body | https://arxiv.org/abs/2604.12147 |
| Evaluating AGENTS.md | Gloaguen et al. | 2026-02-12, v3 2026-09-29 | body | https://arxiv.org/abs/2602.11988 |
| SkillsBench | Li et al. | 2026-02-13, v4 2026-06-14 | body | https://arxiv.org/abs/2602.12670 |
| Other arXiv papers cited above | various | 2023 to 2026 | abstract only | given at each finding |
| Orchestrating parallel LLM subagents (the field note) | this project | 2026-12-06 | sections 2, 3, 5, 6.1 to 6.3 and 7 | `docs/research/chief-of-staff/orchestration-field.md` in the `chief-of-staff-research` worktree |
