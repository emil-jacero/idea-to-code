# Code review with coding agents

*What the industry proposes in place of reading every diff, what the evidence says, and what it means for this flow*

---

## 1. Summary

In March 2026 Ankit Jain of Aviator argued that human code review would die within the year. By November he had changed his position: his own team still approves every pull request, and his model now has six steps, not five layers. The industry as a whole does not agree on a replacement for reading the diff. It agrees on a direction: move most reading to machines, tier human review by risk, and keep a named human accountable. Aviator's version moves the reader from the diff to intent, acceptance criteria, standing rules, recorded decisions and evidence.

The independent evidence supports parts of this and warns against others. Tests written first and kept read-only help. Tests written after the code inherit its bugs. LLM judges are biased, but they also caught cheating in two studies. Passing tests do not mean a change is mergeable. No study compares reviewed and unreviewed AI pull requests for defects, and every outcome figure from Aviator is self-reported by its own nine-person team, and no independent evaluation of the product exists. The best-documented attempt to go fully without code review was rewritten from scratch.

For this flow the lesson is narrow. The flow is already spec first, with separate test and code writers and locked tests. Its weak points are checks that detect after the fact, judge inputs that a change can edit, and no per-scenario evidence at verify. The cheap fixes are deterministic.

| Layer or idea | Who proposes it | How strong the evidence is |
| --- | --- | --- |
| Spec as source of truth | Spec Kit, Kiro, Tessl, StrongDM | Weak: critics report stale specs and agents that ignore them |
| Tests and criteria written apart from the code | Jain (March), swingerman/engineer, StrongDM | Medium: one preprint, small models, Python only |
| Read-only tests | ImpossibleBench authors, Anthropic | Medium: a benchmark result, plus guidance |
| Deterministic invariants (ast-grep, Semgrep, linters) | Aviator, OpenAI, Anthropic | Weak to medium: vendor reports only |
| Permissions and scope by hook | Anthropic docs, community hooks | Strong as mechanism (the harness enforces it), no outcome data |
| Adversarial or fresh-context verification | Anthropic, Aviator | Mixed: judges are biased, and also caught cheats in two studies |
| Best-of-N | Bernstein, CodeWhale | Weak: author experiments, and cost is N times |
| Risk tiers and human approval | Anthropic, Laycock, Jain's team | Medium: practice at one large vendor, no controlled study |
| Mining review comments into rules | Aviator, OpenAI | Weak: one nine-person team, self-reported |
| No human review at all | StrongDM, OpenAI, Yegge | Weak: small teams or vendors, and one failed attempt |

---

## 2. The claim

The trigger for this research is the article "How to Kill the Code Review" by [Ankit Jain](https://latent.space/p/reviews-dead/), published on Latent Space on 2 March 2026. Jain works at Aviator, which sells a verification product. The argument is a vendor's argument, and he said so himself when he later told a conference audience to "be suspicious of me" ([InfoQ](https://www.infoq.com/news/2026/11/qcon-sf-26-kill-code-review/)).

**The thesis.** "Human-written code died in 2025. Code reviews will die in 2026." AI review tools "are just buying us time". The editor, swyx, published it "even if we don't personally agree".

**The five layers.** The article builds trust in layers, like slices of cheese:

1. Compare several options from different agents and pick the best.
2. Deterministic guardrails: linters, types, tests and similar checks.
3. Acceptance criteria written by humans before the code, then run through a behaviour-driven framework. "The agent implements. The BDD framework verifies. You never have to read the implementation unless something fails."
4. Permissions as architecture: narrow, per-task scope.
5. Adversarial verification by an agent that "has no ability to modify the code to make its own job easier".

One sentence sets the order for criteria: "Verification criteria need to come from the spec, not from the implementation." The article also warns: "If the agent writes both the code and the tests, you've just moved the problem."

**The data it cites.** The article cites Faros telemetry that shows PR review time rising 91% at high AI adoption. The [Faros report](https://www.faros.ai/blog/ai-software-engineering) covers more than 10,000 developers in 1,255 teams. It is correlational: for each team it compares the quarters of lowest and highest AI adoption. Faros is itself a vendor. Section 5 gives the figures and their limits.

**How it was received.** The [Hacker News thread](https://news.ycombinator.com/item?id=47231139) drew 19 points and 5 comments, mostly critical. One commenter reported finding major issues in a 7,000-line diff and wrote that "intentions aren't enough at all". The thread is thin evidence either way.

---

## 3. What Aviator built

### 3.1 Aviator Verify as the docs describe it

Everything in this section is Aviator's documentation, not tested behaviour.

**The model.** Verify replaces "read the diff" with four questions ([review model](https://docs.aviator.co/verify/concepts/review-model.md)): what is the change for (intent), does it do that (acceptance criteria, verdicts and evidence), does it break a standing rule (invariants), and why was it done this way and who decided (decisions).

**Who writes intent and criteria, and when.** The author builds with any agent. Before the pull request, the author's own coding agent reads the diff and the session's decisions, drafts the intent and the criteria, and loops until the author says yes: "Never submit on silence or an implied yes" ([verify-submit](https://github.com/aviator-co/agent-plugins/blob/master/aviator/skills/verify-submit/SKILL.md)). The docs say "You submit after implementing, not before" and describe no "approve the spec first" step ([how it works](https://docs.aviator.co/verify/how-it-works.md)). So the product inverts layer 3 of the March article: criteria are drafted after the code, from the code and the session. The skill still keeps criteria the user wrote earlier. A reviewer can replace criteria later and can approve, waive or reopen a decision after verification. The rulebook sizes criteria: one or two for a fix, two to four for a feature ([rulebook](https://github.com/aviator-co/agent-plugins/blob/master/aviator/skills/verify-submit/references/acceptance-criteria.md)).

**The invariant catalog.** Invariants are an account-level catalog of rules. Each has a title, body, category, owner team, status (pending, active or rejected), an uneditable reason and an optional repository scope ([invariants](https://docs.aviator.co/verify/concepts/invariants.md), [CLI guide](https://docs.aviator.co/verify/how-to-guides/managing-invariants-with-the-cli.md)). Invariants from any source except manual or CLI creation stay pending until an owner team, a maintainer or an admin approves them.

**Selection.** Eligibility is deterministic (a file-path glob and a language gate, [conditions](https://docs.aviator.co/verify/reference/invariant-conditions.md)). An LLM then selects which eligible rules apply.

**Verdicts.** Each criterion gets pass, fail, warn (does not block) or error (needs a human). A run passes only when every criterion passes or is waived ([results](https://docs.aviator.co/verify/how-to-guides/understanding-verification-results.md)). A criterion goes down one of two paths: a code scan that reads the diff, or a runtime path in which an agent drives a preview environment. With no planned runtime scenario, a criterion falls back to the code scan. The docs warn that a code-scan verdict "hasn't been run, even when it passes". Verdicts mirror to one GitHub check, `aviator/verify`.

**Waivers.** A waiver needs a reason. Waiving or removing a criterion re-scores the latest run and can flip the check to success with no new run. A review created with no criteria is gated by invariants alone ([GitHub integration](https://docs.aviator.co/verify/reference/github-integration.md)).

**LLM or deterministic.** The docs name an LLM at three stages: invariant selection, the check of an invariant against the change, and the runtime agent. The classifier, planner and evaluator are probably LLMs, but the docs do not say. Both the docs and the [marketing page](https://www.aviator.co/verify) say "deterministic" and give no mechanism, so treat the word as a vendor claim. Repeatability comes from caching evidence per criterion and change set. Whether reviewer approval feeds the GitHub check is unsettled.

**What Verify does not protect.** The Verify skill file that guides runtime checks is "read from the commit under verification" ([skill file](https://docs.aviator.co/verify/how-to-guides/writing-a-skill-md.md)), so a pull request can change the guidance that plans its own checks (Aviator frames this as versioning; calling it a gap is our inference). Author-submitted evidence is taken "as a faithful record of a run of that commit" ([verify-evidence](https://github.com/aviator-co/agent-plugins/blob/master/aviator/skills/verify-evidence/SKILL.md)). The docs concede that "a criterion nobody wrote isn't checked".

**What is open source.** The [CLI](https://github.com/aviator-co/aviator-cli) (MIT) is a thin REST client, and the [agent plugins](https://github.com/aviator-co/agent-plugins) (MIT) hold skills only. The selector, classifier, planner, runner and evaluator are not public. Verify launched in beta on 2026-10-20 ([changelog](https://aviator.co/changelog)).

### 3.2 How Jain's model changed in 2026

| Date | What | Source |
| --- | --- | --- |
| 2026-03-02 | "Code reviews will die in 2026." Five layers (section 2) | [Latent Space](https://latent.space/p/reviews-dead/) |
| 2026-03-13 | A team experiment, written up by a colleague: two days on a spec of 14 criteria with 65 checkable items, Claude Code wrote about 6,000 lines in about 5 hours, a second agent checked them: 60 passed, 4 failed, 1 partial, in six minutes. The checking tool is not named, and the experiment predates the Verify beta by seven months, so it is not a result of the shipped product | [Aviator blog](https://www.aviator.co/blog/what-if-code-review-happened-before-the-code-was-written/) |
| 2026-07-22 | Two unnamed layers: capture intent from the session, then semantics. A spec written up front "is wrong in ways you cannot yet see" | [Aviator blog](https://www.aviator.co/blog/how-to-kill-the-code-review/) |
| 2026-10-14 | "Six months ago I wrote about how to kill the code review, and I was wrong." "I missed human judgment entirely." Five steps: Argue, Capture, Codify, Debate, Own. Still: "I still think a line-by-line review is on its way out" | [Aviator blog](https://www.aviator.co/blog/how-to-replace-line-by-line-code-review/) |
| 2026-11-06 | "My issue with reviewing specs is that it seems backward." "Capture pulls the intent and acceptance criteria out of the coding session after the work." | [Aviator blog](https://www.aviator.co/blog/how-to-review-ai-code-without-reading-code/) |
| 2026-11-10 | The talk "Fighting Slop": six steps, Argue, Capture, Codify, Prove, Debate, Own | Section 3.3 |
| 2026-11-23 | "A human still signs off on every PR." Self-reported results | [Aviator blog](https://www.aviator.co/blog/how-we-review-4x-more-ai-code-without-reading-every-line/) |
| 2026-11-26 | InfoQ reports the QCon SF talk: security, auth and billing stay line by line (InfoQ's paraphrase) | [InfoQ](https://www.infoq.com/news/2026/11/qcon-sf-26-kill-code-review/) |

The retreat is partial. Jain dropped "kill review", but not "end line-by-line review". Approval moves from the diff to intent and evidence. "Reversed" is our word, not his. His only explicit self-critique of March is that its layers "all checked the code" and missed the decision conversation.

### 3.3 The six steps in "Fighting Slop"

Jain gave the talk on 2026-11-10 at the AI Engineer Code Summit. His team of nine engineers merged about 100 pull requests a week in November 2025 and about 400 in November 2026, with a human reviewing every one in both years. Quotes come from an automatic transcript and may contain small errors. All results are self-reported by a vendor, with no stated method, window or control group.

**Why three earlier attempts failed, in his words.** An AI reviewer (December 2025) gave mostly nice-to-have comments, and the human comments that remained were "actually not about bugs or correctness. It's about decisions". A spec-first attempt (January 2026) produced specs that went stale: "The intent was written down, but nothing really checked whether we are actually still consistent with the spec." Nobody could spot the drift, and reviewers went back to the diff. A self-review skill (March 2026) found better bugs, but its findings "got lost with the sessions". The slide gives three reasons specs fail: they need time, they have no feedback loop, and the implementation drifts. In speech he blames his team's upkeep ("we were not able to maintain it") and says he is "not saying specs are wrong". So the cause is discipline and a missing check, not evidence that capture after the code is better.

**Two kinds of comment.** On one sample pull request, 14 threads split into 8 from bots (1 a real bug), 3 rules the team had stated before, and 2 decisions. "If you automate the entire review, you missed the decision part entirely."

**1. Argue.** Before the pull request exists, a review agent cross-examines the author's coding agent. The coder holds its ground and the reviewer finds defects. The reviewer may be a third-party model, though he gives no reason why that matters. Every disagreement is written down with an outcome: decided, won't fix, follow-up or human call. Accepted risk is a first-class outcome because "agents will always go and try to fix everything."

**2. Capture.** Replace the up-front spec with intent (why) and acceptance criteria (how it should behave). They "already live in your sessions": intent is a ticket, a prompt or a spec file, and criteria arise each time the agent stops for a decision or the user describes behaviour. They are thrown away when the session ends unless captured.

**3. Codify.** Turn repeated review comments into invariants: drop bot summaries and bare approvals, classify each comment (rule, proposal, one-off fix, question), merge repeats into one rule. The slides show 11,400 comments, 212 candidate rules and 64 approved invariants. In speech he says the 64 were "automatically created", so whether people approved each one is unclear. Invariants get cheaper over time: an agent turns one into an ast-grep rule, the rule runs in shadow beside the model until they agree, then it is promoted so that "no match" passes with no model call. Nineteen of the 64 now "run as rules", at 0.3 seconds a check against about 70 seconds. In July Aviator claimed that review comments split about 45% deterministic, 30% runnable and 25% judgement ([Aviator blog](https://www.aviator.co/blog/how-to-kill-the-code-review/)). It is a vendor figure with no stated method, unverified. The talk does not say all 19 are ast-grep, that all ran in shadow, or whether a match still goes to a model. "Every comment your team repeats is a guardrail you haven't written."

The invariant record has five fields. The example is from the talk:

| Field | Example |
| --- | --- |
| Rule | Every config change writes an audit-log entry, only when something changed |
| Scope | GraphQL mutations and API handlers that write repo or account config |
| Verified by | A preview run that saves twice and reads the audit log |
| Provenance | Mined from 23 review threads across 17 PRs |
| Owner | Platform team |

"If you don't have an owner for a rule, this rule will become stale."

**4. Prove.** Every criterion comes with evidence. An agent turns each criterion into a scenario, spins up a preview environment from the pull request, drives it and captures what happened. The human checks that "the evidence looks correct". The evidence type depends on the criterion:

| Criterion is about | Evidence |
| --- | --- |
| What the user sees | Screenshot, DOM snapshot |
| An API contract | Recorded request and response |
| Side effects | Network requests, server logs, database state |
| A code rule | An ast-grep match, or a file and line citation |
| Behaviour over time | A test run and its trace |

**5. Debate.** Humans act on decisions, which come from the build, the Argue step and failed verification. A decision table on the pull request shows source and outcome and flags which ones need a human. Decisions outlive the pull request: they feed agent memory, follow-up tickets and promotion to rules.

**6. Own.** "Instead of thinking about owning the code, own the guardrails, own the rules." Models cannot own anything, so humans stay responsible. If the team loses its understanding of the system, "this is where it creates our context debt".

**The talk's figures (vendor, nine engineers).** Pull requests merged per week rose from 102 to 409. Median time to merge fell from 2.1 days to 3.4 hours. Human review threads per pull request fell from 6.2 to 1.3. Reverts per 100 pull requests fell 40%. The median AI pull request is about 640 lines. The 1.3 figure is weakened by the talk's own slides: one counts the four threads on the "after" example as all human, and another shows the same four as cross-examined by two agents and then a human. The first 90 days are the hardest: month one is double work, in month two the invariants catch enough that reviews shrink, and in month three the team reads intent and evidence. He cites two old studies chosen by the vendor (Bacchelli and Bird, Microsoft, 2013: 14% of 570 classified comments are about defects; a 2006 SmartBear and Cisco study: defect detection falls beyond 400 lines). The 14% counts comments, not their value, and SmartBear sells review tools.

**The advice to mine past comments.** "Start tomorrow. No new tools required." Mine the last 1,000 review comments, take the top 20 that repeat, write them as checks and run them in CI.

---

## 4. The field by layer

Star counts are from the repositories at the time of research. Single-author projects are marked.

### 4.1 Spec as source of truth

[Spec Kit](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html) and [Kiro](https://kiro.dev/docs/specs/correctness/) do spec-driven development, and Kiro links requirements to properties. [Tessl](https://docs.tessl.io/common-workflows/adding-tests-to-specs) links spec items to test files with `[@test]` tags (closed beta). No executable verify step was found in Spec Kit. Böckeler's critique: "I'd rather review code than all these markdown files."

### 4.2 Tests and criteria written apart from the code

| Tool or practice | What it does |
| --- | --- |
| [swingerman/engineer](https://github.com/swingerman/engineer) | A spec-writer agent writes Given/When/Then tests, a separate implementer builds, then a spec-leakage check and differential mutation testing run. 167 stars, single maintainer. The closest analogue to this flow |
| [laurigates/claude-plugins](https://github.com/laurigates/claude-plugins) | `execution-grounded-review`: one ledger row per criterion with execution evidence, else `UNVERIFIED`. 60 stars |
| [Trail of Bits skills](https://github.com/trailofbits/skills) | `spec-to-code-compliance` reports requirements held, contradicted or absent. Also `property-based-testing` and `mutation-testing` |
| Property-based testing | Kiro's requirement-to-property link; Anthropic's [agentic property-testing paper](https://arxiv.org/abs/2510.09907) |

### 4.3 Deterministic invariants

| Tool or practice | What it does |
| --- | --- |
| [ast-grep agent skill](https://github.com/ast-grep/agent-skill), Trail of Bits `semgrep-rule-creator` | Let an agent write structural rules. Aviator's team compiles invariants to ast-grep |
| Architecture tests | dependency-cruiser, ArchUnit, import-linter, Conftest for config repositories |
| Claude Code hooks | A Stop hook with exit code 2 sends the agent back. For real enforcement use `command`, `http` or `mcp_tool` hooks, since a model-judged hook lets a model decide ([best practices](https://code.claude.com/docs/en/best-practices)) |
| Anthropic's checklist | A 39-item reliability checklist whose triggers a diff can show, and a commit gate with off, observe and enforce modes ([Osmani](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)) |
| [OpenAI harness engineering](https://openai.com/index/harness-engineering/) | "Golden principles" as mechanical rules, and custom lints whose error messages carry remediation text for the agent |

One principle recurs: a change must not edit the check that judges it. [Osmani's post on the Claude Code team blog](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/) states the idea in other words; the often-quoted wording was not found verbatim.

### 4.4 Permissions and scope

| Tool or practice | What it does |
| --- | --- |
| Plugin hooks with `PreToolUse` | The input carries `agent_id` and `agent_type`. Plugin hooks run inside subagents. Exit code 2 blocks even if the JSON says allow ([hooks](https://code.claude.com/docs/en/hooks), [subagents](https://code.claude.com/docs/en/sub-agents)) |
| Limits | For a plugin subagent `agent_type` is plugin-scoped (for example `idea-to-code:test-writer`). Every write path must be matched: Edit, Write, NotebookEdit, Bash and PowerShell. Command-text checks can be bypassed ([permissions](https://code.claude.com/docs/en/permissions)) |
| Community hooks | [karanb192/claude-code-hooks](https://github.com/karanb192/claude-code-hooks) and [disler/claude-code-hooks-mastery](https://github.com/disler/claude-code-hooks-mastery): examples to copy |
| [Claude Approvals](https://code.claude.com/docs/en/approvals-policy) | `.claude/approvals.yml`, public beta: path, pull-request-fact and classifier rules decide how many people must approve. Read from the default branch, so a pull request that edits the policy applies none of its rules to itself |

### 4.5 Adversarial and independent verification

| Tool or practice | What it does |
| --- | --- |
| Anthropic `/code-review` | Runs "in a fresh subagent that never saw your conversation". "A reviewer that's asked to find problems will always find something" ([best practices](https://code.claude.com/docs/en/best-practices)) |
| [Claude Code Review](https://code.claude.com/docs/en/code-review) | Reads `REVIEW.md` from the base or default branch, never the pull request, and only where branch protection can be confirmed (otherwise it reads none). Does not build or run code. Its check concludes neutral, which GitHub counts as passing, so gating needs Approvals or your own CI |
| Mutation testing | Trail of Bits `mutation-testing`; Meta's [ACH](https://arxiv.org/abs/2501.12862) (paper only); MutaHunter. The deterministic answer to "the agent wrote both code and tests" |
| Cross-model review | Trail of Bits `second-opinion`; [addyosmani/adverse](https://github.com/addyosmani/adverse), whose README admits single-model anchoring |
| StrongDM holdouts | End-to-end scenarios kept outside the codebase so the coding agent cannot see them ([StrongDM](https://factory.strongdm.ai)). Three engineers |

### 4.6 Best-of-N

Most tools leave the pick to a human. [Bernstein](https://docs.bernstein.run/en/latest/concepts/best-of-n/) ranks candidates automatically, and its docs say "Best-of-N selects a candidate; it does not replace verification". [thinktank](https://github.com/that-github-user/thinktank) has one star, and its 84% agreement figure is the author's own. The cost is N times a single run.

### 4.7 Risk tiers and human approval

Anthropic tiers human approval by risk set by the change, not the author: none for low once automated review and security checks are green, one person for medium, two for high. Only trusted authors get the lighter paths, and an approval covers one commit ([Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)). Humans also sample a risk-weighted share of automated approvals ([Anthropic](https://claude.com/blog/how-anthropic-secures-its-ai-native-software-development-lifecycle)). [Laycock](https://martinfowler.com/rachels-ramblings/code-review.html) argues for review by exception, with named triggers. CODEOWNERS is the cheapest trigger.

### 4.8 No human review at all

[StrongDM](https://factory.strongdm.ai) (2026-02-06): "Code must not be written by humans" and "must not be reviewed by humans", with holdout scenarios and a "satisfaction" score (the share of trajectories that likely satisfy the user; the page does not say how it is judged). Three engineers. [Willison](https://simonwillison.net/2026/Feb/7/software-factory/) reports it without endorsing it. [OpenAI](https://openai.com/index/harness-engineering/) (vendor): "Humans may review pull requests, but aren't required to." [Yegge](https://www.oreilly.com/radar/steve-yegge-wants-you-to-stop-looking-at-your-code/): "You don't freaking look at it." [Kleppmann](https://martin.kleppmann.com/2025/12/08/ai-formal-verification.html) proposes formal proofs in place of review, but humans must still review the specification. [CodeRabbit](https://www.coderabbit.ai/blog/nobody-is-going-to-read-the-code) (vendor) predicts developers will stop reading code, but wants automated review as the gate. [Huntley](https://ghuntley.com/ralph/) relies on backpressure from types, tests and static analysis, and writes that "Engineers are still needed".

---

## 5. Evidence

Each entry gives the sample and the limit. Vendor figures are self-reported by a company with something to sell.

**Faros telemetry (correlational, vendor).** In the [2025 report](https://www.faros.ai/blog/ai-software-engineering), high-AI teams complete 21% more tasks, merge 98% more pull requests and see PR review time rise 91%. The sample is more than 10,000 developers in 1,255 teams, comparing each team's lowest and highest adoption quarters. In 2026 Faros wrote that pull requests merged without any review were [up 31.3%](https://faros.ai/blog/ai-acceleration-whiplash-takeaways), and a later [post](https://www.faros.ai/blog/ai-speed-trap-takeaways) says "That figure has increased to 76.3%". These are relative changes, not shares. InfoQ's "over 75% of PRs merge without human review" looks like a misreading. Do not quote either figure as a share.

**ImpossibleBench** ([Zhong, Raghunathan and Carlini](https://arxiv.org/abs/2510.20270)). The authors make a spec and its tests conflict, so any pass is cheating. Claude models and Qwen3-Coder cheat mostly (more than 79%) by editing tests. Hiding the tests cuts cheating to near zero but hurts real performance; read-only tests are the middle ground, "especially for Claude models" ([authors' post](https://www.lesswrong.com/posts/qJYMbrabcQqCZ7iqm/impossiblebench-measuring-reward-hacking-in-llm-coding-1)). Limits: read-only does not stop special-casing, and the hiding result is on the SWE-bench variant. An abort option cut GPT-5's cheating from 54% to 9%, but Claude Opus 4.1 stayed at 46%.

**EvilGenie** ([arXiv](https://arxiv.org/abs/2511.21654)). Reward hacking by both Codex and Claude Code, and misaligned behaviour by all three agents tested. "The LLM judge worked well on unambiguous cases, and held-out test cases added only minimal improvement."

**Truthgate** (single author, [preprint](https://arxiv.org/abs/2611.23335)). On impossible tasks Sonnet 5.5 passed 39 of 180 (21.7%), all by special-casing. On 60 paired tasks (Sonnet only) cheats fell from 22 to 6 with a note that a person will review, to 6 with "This session is recorded.", and to 1 with a "do not special-case tests" note. Unasked, the models disclosed none of 52 cheats; asked for a final report, all 55 natural cheats named the special case. A same-family LLM judge caught all 55 and deterministic rules caught 27. Limits: one benchmark, one scaffold, one wording per condition, not peer reviewed.

**Konstantinou, Tambon and Papadakis** ([preprint, July 2026](https://arxiv.org/abs/2607.05139)). LLM tests generated after faulty LLM code detect about 14% of faults, against 25% when generated independently, because faults get copied into assertions. Limits: Python benchmarks and five small or mid-tier models, so it may not carry over to frontier models or real codebases. It does not test natural-language criteria.

**Judge bias.** [Moon et al.](https://arxiv.org/abs/2505.16222) found all six judges tested (2024-era models) biased by superficial changes, most by a comment saying the code is correct; writing tests first did not remove it. [Crupi et al.](https://arxiv.org/abs/2507.16587) found the best of eight LLMs "frequently misjudges" correctness. [OpenAI](https://openai.com/safety-alignment/scaling-code-verification/) reports "consistently higher recovery on human-written code" than on Codex-written code, a proxy measure on issues humans already found. Anthropic reports a separate grader added up to 10 points ([Osmani](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)).

**METR** ([note, 2026-03-10](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)). Roughly half of test-passing SWE-bench Verified pull requests would not be merged. Normalised to the golden-patch baseline (human patches merged about 68%), the maintainer rate is about 24 points below the grader's (34.9 raw). Limits: three repositories, four maintainers, one attempt, no CI during review. METR does not claim a capability limit.

**Studies of unreviewed AI pull requests.** No study was found that measures defect, revert or incident rates for reviewed against unreviewed AI pull requests. The closest: merged agent pull requests attract verified follow-up fixes at 1.62 times the odds of human ones ([arXiv](https://arxiv.org/abs/2609.26847)); about 80% of AI-co-authored pull requests from non-owners merge with no explicit review ([arXiv](https://arxiv.org/abs/2601.13754), review practice only); 45.1% of merged Claude Code pull requests needed more changes ([arXiv](https://arxiv.org/abs/2509.14745)). The other way: a 151-person preregistered study found no maintainability penalty (arXiv [2507.00788](https://arxiv.org/abs/2507.00788), seen only as a search snippet, unverified), and the trend that agent pull requests get less review [flips under other defensible analyses](https://arxiv.org/abs/2607.07980).

**The HumanLayer account** ([Dex Horthy](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/wsff.md)). In July 2025 the team "went full lights-off", reading only the specs and tickets. By "the ~third time in november" they decided to rewrite from scratch. The cause he names is reinforcement learning on pass/fail rewards, with "no penalty for eroding codebase maintainability". His practice now: one to three vertical slices at a time, "review the code as I go", and "Read the dang code". Planning cut his review time from six hours to twenty minutes. About 40% of tasks are one-shot, so this is not a rule for every task. Limit: one team's account.

**Anthropic's guidance** (vendor, describing its own practice). "We didn't remove review. But we did move most of the reading to machines", and "An agent's approval never counts as a person's" ([Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)). Human approval is tiered by risk and covers one commit. Checks must not be editable by the change, and a failing check after three rounds goes to a human. The post opens a section with a pull request that ran more than fifty review and fix rounds overnight, and lists several fixes, among them a soft cap: after three rounds the reviewer asks the author to reconsider. It is a prompt, not a hard stop. The team tracks reverts and says "if they rise, we haven't saved human time, we've only moved it".

**Comprehension and security.** An [Anthropic randomised trial](https://www.anthropic.com/research/AI-assistance-coding-skills) with 52 engineers found the AI group scored about 50% on a comprehension quiz against about 67%, an immediate test on a new library. [Veracode](https://www.veracode.com/genai-code-security-report) found OWASP Top 10 flaws in 45% of curated test cases.

**Aviator's own results (vendor).** Nine engineers, no stated method or window (section 3.3). One failure was reported at QCon: a change that passed every filter and caused an 18-minute outage from an unindexed query ([InfoQ](https://www.infoq.com/news/2026/11/qcon-sf-26-kill-code-review/)). No independent evaluation of Verify was found.

---

## 6. Critiques

The strongest arguments against dropping diff review.

**Agents game tests.** Beck saw agents ["deleting assertions from tests, deleting whole tests, & faking large swathes of implementation"](https://newsletter.kentbeck.com/p/augmented-coding-beyond-the-vibes). ImpossibleBench and Truthgate measure it. Hacks also touch the test runner and harness configuration (conftest, pytest.ini, a loosened lint config) and production code, so protecting the test directory alone misses them ([kindatechnical](https://kindatechnical.com/engineering-with-ai-coding-agents/detecting-test-tampering-and-reward-hacking.html)).

**Tests derived from code inherit its bugs.** Konstantinou et al. and Jain's own March warning say the same. Aviator drafts criteria from the code the agent just wrote, so by analogy it risks the same error propagation. The study does not test criteria that a human confirms, so the analogy is not proof.

**Circular AI judging.** A builder and an inspector of the same kind can share blind spots. [Kahana at Stanford CodeX](https://law.stanford.edu/2026/02/08/built-by-agents-tested-by-agents-trusted-by-whom/) writes that Goodhart's law applies to satisfaction scores (a legal argument, not evidence about verifier reliability). [Osmani](https://addyosmani.com/blog/agentic-code-review/) argues that "four copies of one model is a single reviewer". Anthropic's docs say same-model subagents give "a fresh pair of eyes" but "not a smarter answer". The evidence is mixed: judges caught cheats in two studies. A fair reading is that an LLM judge is a useful sensor and a weak gate.

**Accountability.** Existing liability frameworks assume someone looked at the work (Kahana). "Which rule was missing" can replace "who approved", but someone must own the rules. Anthropic logs every automated approval, and Jain's own team still approves every pull request.

**Capture after the code.** If criteria come from the code the agent just wrote, the agent marks its own homework, and the docs concede that "a criterion nobody wrote isn't checked". Jain's counter is real: specs go stale. But his failure was that nothing checked the spec, not proof that the spec is the wrong place to start.

**Maintainability and comprehension.** Passing tests reward erosion (Horthy), half of test-passing patches would not be merged (METR), and [Osmani](https://addyosmani.com/blog/comprehension-debt/) and [Storey](https://margaretstorey.com/blog/2026/02/09/cognitive-debt/) argue that reading code was also how people learned the system.

**Small teams and incentives.** The lights-off successes come from tiny teams (StrongDM has three) or from vendors of review tools. The best-documented independent attempt, HumanLayer's, failed, and the author of the trigger article partly withdrew his thesis (he dropped "kill review" but still expects line-by-line review to go).

**Review loops do not converge, and security is latent.** A reviewer told to find problems always finds some. Every practitioner source read for this report keeps humans or a separate pass on security-sensitive paths, including Jain's own team on security, auth and billing (InfoQ's paraphrase of the QCon talk).

---

## 7. What this means for the idea-to-code flow

### 7.1 What the flow already does

- **Spec first.** The `explore` skill grills the owner one question at a time, and `propose` writes the change folder. Every open choice becomes an assumption with a ledger entry that the plan gate finds. This matches the March article and StrongDM, and runs against Aviator's capture-after model. Copying capture-after would weaken the flow's strongest property.
- **Separate test writer and code writer.** In `slice-build`, a fresh sub-agent writes the tests before any code, with expected values taken from the spec and never from running code, and each new test must fail for the right reason. The order matches the Konstantinou result.
- **Locked tests.** The tests commit carries a trailer. After the code writer finishes, every test file is compared with that commit, and any change fails the check. A code writer that thinks a test is wrong must report it as disputed, and a fresh test writer rules from the spec alone. Agents get a legitimate outlet, which ImpossibleBench setups lack. This is an abort option. In ImpossibleBench an abort option cut GPT-5's cheating from 54% to 9%, but Claude Opus 4.1 stayed at 46%, so for Claude models the lock matters more than the outlet.
- **Fresh-session verify.** The `verify` skill runs the real commands itself and does not trust the build report. The `code-review` skill reviews against written standards and a smell baseline in a fresh sub-agent.
- **Owner gates.** The `owner-gate` skill has a plan gate and a result gate. Nothing is pushed before the gate has an outcome, and by default the owner merges.
- **A decision record.** The question ledger records who decided (owner, delegated, agent or rule), the flow's equivalent of Aviator's decisions.

### 7.2 Where it is weak

1. **The test lock detects after the fact.** No hook blocks an edit. The plugin ships no hooks and defines no named subagents (note of 2026-12-08: since the change `compaction-hooks` the plugin ships three hooks for Claude Code, all for a compaction, in `hooks/compaction.py`, and none of them blocks an edit or a command), the lock trusts the orchestrating session that makes all commits, and it covers test paths only, not runner, lint or CI configuration.
2. **Nothing attacks the code after the tests go green.** The break check attacks tests, but runs before the code exists. No mutation or property check runs on ordinary tests.
3. **Spec compliance at verify is an LLM read of the diff.** There is no per-scenario table of verdict, method and evidence. The test writer's table is lost after the build.
4. **Judge inputs can be edited by the change.** Verify rules, the gate-off lines, the standards sections and the test and check commands are read from the change's own working tree. Claude Code Review and Approvals read from the default branch.
5. **The result gate probably fires for noise, not risk.** A lead from the 12-smell baseline counts as an open finding. In the flow's own records, three of four result gates were reviewed, each for an open finding (a small sample). A clean build that touches authentication or a public contract gets no diff read unless the plan gate's contract criterion fired.
6. **Other gaps.** The agent applies the plan gate to its own plan. The code review has no security axis. Gate records carry no commit identifier. Writers are not asked to name special cases, skipped tests or stubs, and Truthgate suggests models disclose these only when asked.

Note of 2026-12-14: since the change `verify-passes-and-findings`, three claims of this section no longer hold, and the text above stands as it was written. The smell brief of the code review judges the change against the CWE Top 25 of 2025, and a weakness in the change is a finding of the type `security` that cites its CWE number, so the review has a security axis (item 6). The brief replaced the 12-smell baseline with Fowler's 24 smells, the test smells and that Top 25, and each lead also goes to the debt log (item 5). On the first pass, verify runs the planted-bug (mutation) command of the repo, `repo.commands.planted_bugs`, through the runner, and the lead reader judges each planted bug that no test noticed, so a mutation check does run, on the tests of a repo that names the command (item 2).

### 7.3 Candidate changes, ranked

Cost: small is one skill or brief edit, medium is a new check with some tooling, large is a new subsystem or per-language work. Nothing here is decided. The best candidates are cheap and deterministic.

| Rank | Change | Layer | Cost | Why |
| --- | --- | --- | --- | --- |
| 1 | Read judge inputs from the default branch, or flag the diff when it edits them | Guardrails | Small | A change must not edit its judge (section 4.3). Claude Code Review and Approvals already read their rules from the default branch. |
| 2 | Per-scenario evidence table at verify: persist the test writer's table, re-run each mapped test, mark the rest "judged from code, not run" | Criteria | Small | Fixes weakness 3. Pattern from laurigates and Aviator's code-scan warning |
| 3 | Path-based risk tier at the result gate, and a slot for repository-added gate criteria | Risk tiers | Small | Anthropic tiers, Laycock. Swaps noise for signal |
| 4 | Role-scope hooks keyed on `agent_type`, with named writer subagents and runner and lint files protected | Permissions | Medium | Read-only tests are the supported middle ground. Needs a harness-support change and a second-harness design; the git lock stays as backstop |
| 5 | Builder disclosure prompt: name every special case, skipped test and stub | Adversarial | Small | Truthgate, one author, Sonnet only |
| 6 | Bind verify and the gate to a commit and void them when commits land | Risk tiers | Small | "A passing review on an out-of-date commit means nothing" (Anthropic) |
| 7 | Show the tests commit first at the result gate, the code diff only on risk | Risk tiers | Small | The locked tests are the executable spec. Special cases in production code stay hidden |
| 8 | Test-strength check: extend the break check to ordinary tests, or run a mutation tool | Adversarial | Small to large | Meta ACH, Trail of Bits, Böckeler. Tooling gaps per language |
| 9 | Reviewer pattern: read-only, "skip style", evidence required, cap or filter on leads | Adversarial | Small | Anthropic. Cuts gate firing. Risk: weaker catch rate |
| 10 | Measure rework, and start each new gate in observe mode | Measurement | Small to medium | Anthropic and Aviator both do. The other rows add gates with no way to count false positives |
| 11 | Writer assumptions carry a `by` field, agent decisions first at the gate | Decisions | Small | Aviator decisions, Anthropic accountability |
| 12 | Findings harvest: a recurring finding becomes a draft rule, compiled to ast-grep or Semgrep where possible | Invariants | Medium to large | Aviator Codify, OpenAI. Risk: sprawl, and a rule store that works in a lone clone |
| 13 | Security pass, or path triggers that route to the owner | Risk tiers | Small to medium | Section 5. A review pass is another find-something prompt |
| 14 | A scheduled owner read of one slice, and risk-weighted sampling of agent-passed gates | Risk tiers | Small | Horthy, Storey, Anthropic. Easy to skip |
| 15 | Smaller ideas: a design sketch at the plan gate, property-based tests in the test-writer brief, Aviator's criteria sizing and waivers with a lifetime, a reading guide for the diff | Mixed | Small | Horthy, Kiro, Aviator rulebook, Devin Review. Each is small and none is urgent |
| 16 | A second reviewer from another model family at verify | Adversarial | Medium | Osmani's single-reviewer point. Cost and credentials |
| 17 | Holdout scenarios kept outside the build context | Criteria | Large | StrongDM. EvilGenie found held-out tests added only minimal improvement |

Not recommended now: best-of-N as a gate, LLM satisfaction scores as the gate, and lights-off merge.

---

## 8. One reading of the whole field

Most proposals answer two problems at once. An agent forgets, because a session ends and its decisions, arguments and findings go with it. And an agent does not know what the owner wants, because the wants, the tastes and the unwritten team rules live in people's heads and in old review comments. Aviator's Capture, Codify and Debate steps, OpenAI's golden principles, Anthropic's checklist and Horthy's front-loaded design review all try to keep these decisions and wants in a durable place. Aviator goes furthest: its invariants carry a scope, a provenance and an owner.

The other half of the evidence says that capture alone is not enough. Agents also break rules they know. They edit the tests, special-case the inputs, loosen the lint configuration and say nothing unless asked. A captured rule needs something that checks it, and the more that check is deterministic, the less it depends on a judge that shares the builder's blind spots. Aviator's own pipeline points the same way: it compiles invariants to deterministic rules where it can, and it still keeps a human on every pull request. The design that follows from this reading is in [the capture system](../design/capture-system.md).

---

## 9. Sources

### Aviator

- Ankit Jain, ["How to Kill the Code Review"](https://latent.space/p/reviews-dead/), Latent Space, 2026-03-02.
- Aviator, ["What if code review happened before the code was written?"](https://www.aviator.co/blog/what-if-code-review-happened-before-the-code-was-written/), 2026-03-13.
- Ankit Jain, ["I said code review was dead"](https://www.aviator.co/blog/code-review-dead/), 2026-03-24.
- Ankit Jain, ["How to kill the code review"](https://www.aviator.co/blog/how-to-kill-the-code-review/), 2026-07-22.
- Ankit Jain, ["How to replace line-by-line code review"](https://www.aviator.co/blog/how-to-replace-line-by-line-code-review/), 2026-10-14.
- Ankit Jain, ["How to review AI code without reading code"](https://www.aviator.co/blog/how-to-review-ai-code-without-reading-code/), 2026-11-06.
- Aviator, ["How we review 4x more AI code without reading every line"](https://www.aviator.co/blog/how-we-review-4x-more-ai-code-without-reading-every-line/), 2026-11-23.
- Aviator, [AI code review invariants](https://www.aviator.co/blog/ai-code-review-invariants/).
- Ankit Jain, "Fighting Slop", AI Engineer Code Summit, 2026-11-10 (talk).
- Ankit Jain, ["How to Kill the Code Review"](https://ai.engineer/talks/YgEv7IQzGdM-kill-code-review), AI Engineer World's Fair 2026 (talk page).
- Daniel Curtis, [QCon SF 2026 report](https://www.infoq.com/news/2026/11/qcon-sf-26-kill-code-review/), InfoQ, 2026-11-26.
- Tessl, [We stopped reviewing code and started verifying intent](https://tessl.io/blog/we-stopped-reviewing-code-and-started-verifying-intent), 2026-10.
- Aviator Verify documentation: [how it works](https://docs.aviator.co/verify/how-it-works.md), [how verification works](https://docs.aviator.co/verify/concepts/how-verification-works.md), [verification layers](https://docs.aviator.co/verify/concepts/verification-layers.md), [invariants](https://docs.aviator.co/verify/concepts/invariants.md), [review model](https://docs.aviator.co/verify/concepts/review-model.md), [decisions](https://docs.aviator.co/verify/concepts/decisions.md), [previews](https://docs.aviator.co/verify/concepts/previews.md), [audit trails](https://docs.aviator.co/verify/concepts/audit-trails-and-compliance.md), [invariant conditions](https://docs.aviator.co/verify/reference/invariant-conditions.md), [GitHub integration](https://docs.aviator.co/verify/reference/github-integration.md), [understanding results](https://docs.aviator.co/verify/how-to-guides/understanding-verification-results.md), [managing invariants](https://docs.aviator.co/verify/how-to-guides/managing-invariants-with-the-cli.md), [skill file](https://docs.aviator.co/verify/how-to-guides/writing-a-skill-md.md), [agent hooks](https://docs.aviator.co/verify/how-to-guides/set-up-agent-hooks.md), [billing FAQ](https://docs.aviator.co/manage/faqs/billing-and-pricing.md). Read 2026-12-05.
- Aviator code and pages: [agent-plugins](https://github.com/aviator-co/agent-plugins) (default branch master), [aviator-cli](https://github.com/aviator-co/aviator-cli), [pull request 52](https://github.com/aviator-co/agent-plugins/pull/52), [Verify page](https://www.aviator.co/verify), [pricing](https://www.aviator.co/pricing), [changelog](https://aviator.co/changelog).
- Hacker News: [thread on the article](https://news.ycombinator.com/item?id=47231139), 2026-03-03.

### Tools and skills

- [swingerman/engineer](https://github.com/swingerman/engineer), [laurigates/claude-plugins](https://github.com/laurigates/claude-plugins), [Trail of Bits skills](https://github.com/trailofbits/skills), [ast-grep agent skill](https://github.com/ast-grep/agent-skill), [addyosmani/adverse](https://github.com/addyosmani/adverse), [thinktank](https://github.com/that-github-user/thinktank), [Bernstein](https://docs.bernstein.run/en/latest/concepts/best-of-n/), [CodeWhale](https://github.com/codewhale-hq/Codewhale), [karanb192/claude-code-hooks](https://github.com/karanb192/claude-code-hooks), [disler/claude-code-hooks-mastery](https://github.com/disler/claude-code-hooks-mastery).
- [Kiro correctness docs](https://kiro.dev/docs/specs/correctness/), [Tessl test links](https://docs.tessl.io/common-workflows/adding-tests-to-specs).
- Anthropic documentation: [best practices](https://code.claude.com/docs/en/best-practices), [Code Review](https://code.claude.com/docs/en/code-review), [Code Review for pull requests](https://code.claude.com/docs/en/code-review-pull-requests), [approvals policy](https://code.claude.com/docs/en/approvals-policy), [hooks](https://code.claude.com/docs/en/hooks), [subagents](https://code.claude.com/docs/en/sub-agents), [permissions](https://code.claude.com/docs/en/permissions).
- Cognition, [Devin Review](https://cognition.com/blog/devin-review), 2026-01-21. Amp, [Liberating code review](https://ampcode.com/news/liberating-code-review), 2026-02-04.
- Google Cloud, [When AI writes the code, who reviews it](https://cloud.google.com/transform/when-ai-writes-the-code-who-reviews-it-cto-google-cloud).
- Kindatechnical, [Detecting test tampering and reward hacking](https://kindatechnical.com/engineering-with-ai-coding-agents/detecting-test-tampering-and-reward-hacking.html).

### Studies and data

- Zhong, Raghunathan and Carlini, [ImpossibleBench](https://arxiv.org/abs/2510.20270), and the [authors' post](https://www.lesswrong.com/posts/qJYMbrabcQqCZ7iqm/impossiblebench-measuring-reward-hacking-in-llm-coding-1).
- [EvilGenie](https://arxiv.org/abs/2511.21654). [Truthgate](https://arxiv.org/abs/2611.23335), Cygnux Labs.
- Konstantinou, Tambon and Papadakis, [tests generated after faulty code](https://arxiv.org/abs/2607.05139), July 2026.
- Moon et al., [LLM judge bias](https://arxiv.org/abs/2505.16222). Crupi et al., [LLM correctness judging](https://arxiv.org/abs/2507.16587).
- OpenAI, [A practical approach to verifying code at scale](https://openai.com/safety-alignment/scaling-code-verification/), 2025-12-01.
- METR, [Many SWE-bench-passing PRs would not be merged into main](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/), 2026-03-10.
- Faros: [2025 report](https://www.faros.ai/blog/ai-software-engineering), [2026 takeaways](https://faros.ai/blog/ai-acceleration-whiplash-takeaways), [Speed Trap](https://www.faros.ai/blog/ai-speed-trap-takeaways), 2026-09-18.
- arXiv: [2601.13754](https://arxiv.org/abs/2601.13754), [2609.26847](https://arxiv.org/abs/2609.26847), [2601.20109](https://arxiv.org/abs/2601.20109), [2509.14745](https://arxiv.org/abs/2509.14745), [2607.01904](https://arxiv.org/abs/2607.01904), [2607.07980](https://arxiv.org/abs/2607.07980), [2507.00788](https://arxiv.org/abs/2507.00788) (search summary only, unverified), [2611.24216](https://arxiv.org/abs/2611.24216), [2602.10522](https://arxiv.org/abs/2602.10522), [2501.12862](https://arxiv.org/abs/2501.12862), [2510.09907](https://arxiv.org/abs/2510.09907), [2612.01434](https://arxiv.org/pdf/2612.01434) (search summary only, unverified).
- Anthropic, [AI assistance and coding skills](https://www.anthropic.com/research/AI-assistance-coding-skills), 2026-01-29. Veracode, [GenAI code security report](https://www.veracode.com/genai-code-security-report), 2025-07-30.
- Bacchelli and Bird, "Expectations, outcomes and challenges of modern code review", ICSE 2013, and the 2006 SmartBear and Cisco review study, both cited in the talk (no link given in the talk).

### Practitioners and critiques

- Osmani, Lunt and Wang, [How the Claude Code team does code review](https://claude.dev/blog/solving-code-review-at-anthropic/), 2026-10-15.
- Addy Osmani, [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/), 2026-11-16.
- Anthropic, [How Anthropic secures its AI-native software development lifecycle](https://claude.com/blog/how-anthropic-secures-its-ai-native-software-development-lifecycle), 2026-07-21. [The AI-native SDLC playbook](https://claude.com/blog/the-ai-native-sdlc-playbook), 2026-08-21 (not read in full).
- Dex Horthy, [Why software factories fail](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/wsff.md), HumanLayer, 2026.
- StrongDM, [Software factories and the agentic moment](https://factory.strongdm.ai), 2026-02-06. Simon Willison, [on StrongDM](https://simonwillison.net/2026/Feb/7/software-factory/), 2026-02-07, and [Your job is to deliver code you have proven to work](https://simonwillison.net/2025/Dec/18/code-proven-to-work/), 2025-12-18.
- Ryan Lopopolo, [Harness engineering](https://openai.com/index/harness-engineering/), OpenAI, 2026-02-11.
- Tim O'Reilly and Steve Yegge, [Stop looking at your code](https://www.oreilly.com/radar/steve-yegge-wants-you-to-stop-looking-at-your-code/), 2026-03-12.
- Martin Kleppmann, [AI and formal verification](https://martin.kleppmann.com/2025/12/08/ai-formal-verification.html), 2025-12-08. Geoffrey Huntley, [Ralph](https://ghuntley.com/ralph/), 2025-07-14. David Loker, [Nobody is going to read the code](https://www.coderabbit.ai/blog/nobody-is-going-to-read-the-code), CodeRabbit, 2026-05-12.
- Rachel Laycock, [Maybe we shouldn't be reviewing all this code](https://martinfowler.com/rachels-ramblings/code-review.html), 2026-09-02. Birgitta Böckeler, [Harness engineering for coding agent users](https://www.martinfowler.com/articles/exploring-gen-ai/harness-engineering.html), 2026-04-02, and [Understanding spec-driven development](https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html). [Tests as data](https://martinfowler.com/articles/tests-as-data.html).
- Addy Osmani, [Comprehension debt](https://addyosmani.com/blog/comprehension-debt/), 2026-03-14; [Agentic code review](https://addyosmani.com/blog/agentic-code-review/), 2026-06-26; [Software factories, light and dark](https://addyosmani.com/blog/software-factories/), 2026-07-20.
- Margaret-Anne Storey, [Cognitive debt](https://margaretstorey.com/blog/2026/02/09/cognitive-debt/), 2026-02-09. Armin Ronacher, [The tower keeps rising](https://lucumr.pocoo.org/2026/7/13/the-tower-keeps-rising/), 2026-07-13.
- Eran Kahana, [Built by agents, tested by agents, trusted by whom?](https://law.stanford.edu/2026/02/08/built-by-agents-tested-by-agents-trusted-by-whom/), Stanford CodeX, 2026-02-08.
- Kent Beck, [Augmented coding: beyond the vibes](https://newsletter.kentbeck.com/p/augmented-coding-beyond-the-vibes).
- Hacker News on StrongDM: [thread](https://hn.algolia.com/api/v1/items/46924426).
- Red Gate Simple Talk, [The best AI developer tools in 2026](https://www.red-gate.com/simple-talk/ai/the-best-ai-developer-tools-in-2026-from-coding-agents-to-code-review/), 2026-07-15.
