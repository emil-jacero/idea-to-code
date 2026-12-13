# Test strategy example: a kit of text and scripts for AI agents

## Short answer

- A kit like this needs four kinds of test: script unit tests, structure tests of the Markdown, link and prose checks, and a small agent eval.
- Only the script tests and structure tests are cheap and repeatable. An agent eval calls a model, so it costs money and varies between runs. Sources do not give a number for either.
- Outside systems: stand in the model API and the agent harness, and use real temporary git repos.
- Not tested: whether an agent follows a sentence of a guide. The Anthropic guide says to observe real use for this.
- Critical behaviour beyond the four fixed criteria: destructive operations, the plugin's public contract, and privacy (leaks of private words).

## 1 Kinds of test

Repo facts first. The repo run in has unit tests in `maintainer/test_*.py`. CI runs them with `python3 -m unittest`, next to `python3 maintainer/check_tree.py` and `claude plugin validate --strict .` (`.github/workflows/ci.yml`). No test in `maintainer/` calls a model. A grep for model calls found none.

| Kind | Runs against | Where and command | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Unit tests of scripts | Python or shell scripts, with fixture files | `maintainer/test_*.py`, `python3 -m unittest` (`.github/workflows/ci.yml`) | Logic errors and bad input handling in the scripts | Whether an agent runs the script at all | Seconds. No model call. Low flakiness. Setup: Python only. Source for the general claim: Google ch. 11, https://abseil.io/resources/swe-book/html/ch11.html (small tests are fast and deterministic) |
| Structure tests of Markdown | Skill and guide files as text | `maintainer/test_skill_links.py`, `maintainer/check_page.py`, `maintainer/check_tree.py` (repo files) | Broken links, missing required sections, word caps, forbidden words | Meaning, and whether an agent follows the text | Seconds. No model call. Judgement for the choice of checks. |
| Markdown lint | Markdown style and heading rules | markdownlint, config `.markdownlint.json` (not run in this repo; the CLI is a separate package) | Heading jumps, trailing spaces, and other style rules | Meaning and links | Fast. Rules to tune. Source: https://github.com/DavidAnson/markdownlint |
| Link check | Links in Markdown and HTML | lychee, `lychee .`; `--offline` checks local files only | Dead links and dead anchors (anchors not confirmed in this read) | Links whose page is wrong but live | Network-bound. Rate limits: default 50 ms between requests to one host; a GitHub token avoids limits. Source: https://github.com/lycheeverse/lychee |
| Prose lint | Prose in Markdown | Vale, with rule files (command not settled) | Style and wording rules, applied by section | Correct facts and useful advice | Fast. Rule files to write and keep. Source: https://docs.vale.sh/ (syntax-aware; code is skipped by default) |
| Agent eval | The agent with a skill loaded, on fixed tasks; output graded by code or by a model | Not in this repo. Suggested folder `evals/` (judgement) | Whether the agent does the task the way the text says, for the cases chosen | Cases not chosen; rare failures; run-to-run variation | Each run calls a model (money and time). Repeats needed for variance. Grader model should differ from the model that wrote the output. Source: https://platform.claude.com/docs/en/test-and-evaluate/develop-tests |

Notes on evals:

- Anthropic: "Automate when possible" and "Prioritize volume over quality: More questions with slightly lower signal automated grading is better than fewer questions with high-quality human hand-graded evals." Source: https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
- Anthropic's safety example measures a rate "out of 10,000 trials." This suggests repeated trials are the unit of measure. Source: https://platform.claude.com/docs/en/test-and-evaluate/define-success
- Inspect caches model answers by input, including the epoch number, so repeat epochs are not cached together by default. Caching cuts API calls and gives "increased determinism" while developing a scorer. Source: https://inspect.aisi.org.uk/caching.html
- OpenAI Evals says: "Please be aware of the costs associated with using the API when running evals." Source: https://github.com/openai/evals
- Flakiness of model-judged evals: not settled. No source read gives a rate.

## 2 Outside systems

| System the kit depends on | Recommended stand-in | Source |
|---|---|---|
| Model API (the agent's model) | Recorded response, replayed in the unit and structure tests. The real model runs only in the agent eval. | Inspect caching for replay of answers: https://inspect.aisi.org.uk/caching.html. Google ch. 13 order (real, then fake, then stub, then mock): https://abseil.io/resources/swe-book/html/ch13.html |
| Agent harness (the CLI that runs skills) | A fake of the Inbox tool may exist: `maintainer/fixtures/plannotator_fake/` (its contents were not read). For the rest, a fake that replays a fixed transcript (judgement). | Repo file. Google ch. 13 order as above. |
| git | A real temporary git repo, made per test. | Judgement. Google ch. 13 favours real over fake: https://abseil.io/resources/swe-book/html/ch13.html |
| Network for links | `--offline` in lychee for the normal run; a live check on a schedule. | https://github.com/lycheeverse/lychee |
| Python and shell on the PATH | Real, with the pinned packages (`maintainer/requirements-site.txt`, a repo file). | Repo file; judgement. |

The repo's own check of the tree copies the tree into a temporary folder and breaks it on purpose (`TreeCopy` in `maintainer/test_reference_docs.py`, used by `maintainer/test_skill_links.py`). This is a real copy, not a stub. Repo file.

## 3 Not tested

- Whether an agent follows a sentence of a guide. The Anthropic guide says that the real test is to "Observe Claude B's behavior" in real use, and that "There is not currently a built-in way to run these evaluations." Source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices (page read via redirect; the evaluation section is in the first part of the page).
- Behaviour on each model the kit names. The same guide says: "Test your Skill with all the models you plan to use." Source: same URL. Repeating this per model costs money, so the kit may test one model and say so.
- The real cost and time of one agent eval run. Not settled.
- Flakiness of model-graded checks. Not settled.
- Behaviour in the user's own repo. The kit does not see it. Judgement.

## 4 Criteria

Beyond the four fixed criteria:

- Destructive operation: a script that deletes files, or a guide line that tells an agent to force push. The Anthropic guide lists "destructive changes" and "high-stakes operations" as the cases for validation before the change. Source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- Public contract: the plugin manifest and the skill names that Claude Code reads. A rename breaks users. CI runs `claude plugin validate --strict .` (repo file `.github/workflows/ci.yml`). Whether a skill name is a "contract" is judgement.
- Privacy: a leak of the owner's private words or an address into the public text. The repo checks this with `maintainer/check_tree.py` and `maintainer/test_repo_guide_checks.py` (repo files). Privacy as a standard quality is not settled in ISO/IEC 25010 (see the general note, `evidence/01-test-strategy-templates/README.md`).
- Not chosen: availability (the kit runs on the owner's machine, not as a service).

## 5 Published guides

- anthropics/skills (https://github.com/anthropics/skills): the root shows `skills`, `spec`, `template`, a README and a licence file. The README says the skills are "provided for demonstration and educational purposes only," and says to "Always test skills thoroughly in your own environment." No test folder, eval file or CI workflow was visible in the root. Not settled whether `skills/` holds tests.
- This repo (repo files): unit tests in `maintainer/test_*.py`, a tree check, a page check, and a CI workflow that installs Claude Code and runs `claude plugin validate`. No model call in the tests. The tests check text by links, headings, words and leak patterns.
- The second public guide was not read. Gap.

## 6 Draft of the worked example

Source tags: `Anthropic`, `Google`, `Inspect`, `OpenAI`, `repo`, or `judgement`.

```
## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Script unit tests | Python and shell scripts | maintainer/test_*.py, `python3 -m unittest` (repo) | bad logic in the scripts | whether an agent runs them (judgement) | seconds; no model (Google ch. 11) |
| Structure tests | skill and guide Markdown | maintainer/test_skill_links.py, check_page.py (repo) | broken links, missing sections, forbidden words (repo) | meaning (judgement) | seconds; no model (repo) |
| Link check | Markdown links | lychee --offline (lychee docs) | dead local links | wrong target, live URL (judgement) | network; rate limits (lychee docs) |
| Agent eval | agent with a skill, fixed tasks | evals/ (judgement) | task behaviour for chosen cases (Anthropic) | rare cases; run variation (Anthropic) | model calls per run; repeats (Inspect, OpenAI) |

## Outside systems

| System | Stand-in |
|---|---|
| Model API | recorded answer in unit and structure tests (Inspect caching); real model in the eval only (Google ch. 13 order) |
| Agent harness | fake harness (judgement; maintainer/fixtures/plannotator_fake exists, contents not read) |
| git | real temporary repo per test (judgement) |
| Network for links | offline check in the normal run (lychee docs) |

## Not tested

- Whether an agent follows a sentence of a guide: only observed in real use (Anthropic best practices).
- Each model the kit names, unless the eval runs it (Anthropic best practices).
- Cost and flakiness of the agent eval: not settled.

## Critical behaviour

- destructive: a script or guide line that deletes files or force pushes (Anthropic best practices).
- public contract: plugin manifest and skill names that Claude Code reads (repo CI).
- privacy: a leak of private words into public text (repo tree check).
```

Note on the draft: the brief asked for about 40 lines in the four-section form. The draft above is in that form. Each row has a source tag in its cells. Its tables are wider than the template, so it can be trimmed. The `## Kinds of test` table has 6 columns as the template asks.

## Gaps

- The Anthropic "Create strong empirical evaluations" page was not fetched. The develop-tests page is long (about 152,000 characters). Only its first 100,000 characters were read, so its sections on repeat trials, cost and grader consistency are not read. Claims about repeats and cost are `not settled` where they depend on it.
- The "Define your success criteria" page was read only in part; its later text was not read.
- The OpenAI Evals repo page did not give a run command or details of model-graded evals. Its docs links were not opened.
- The promptfoo intro page does not cover assertion types or the repeat option. Those pages were not fetched.
- The Inspect epochs page was not fetched. Epoch behaviour comes from the caching page only.
- Vale's command, rule types and Markdown config were not found on the docs home page.
- markdownlint-cli2 and its config were not read.
- The Agent Skills best-practices page was read through a redirect; the rest of it past the evaluation section was not checked for more testing advice.
- A second published guide was not read. Only anthropics/skills (root listing and README) was checked.
- Flakiness rates and per-run model cost for evals: not settled in any source read.

## Sources

- Anthropic, Develop tests (evals): https://platform.claude.com/docs/en/test-and-evaluate/develop-tests (redirected from https://docs.claude.com/en/docs/test-and-evaluate/develop-tests)
- Anthropic, Define success criteria: https://platform.claude.com/docs/en/test-and-evaluate/define-success
- Anthropic, Agent Skills best practices: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- Inspect, Caching: https://inspect.aisi.org.uk/caching.html
- Inspect, overview: https://inspect.aisi.org.uk/
- OpenAI Evals: https://github.com/openai/evals
- promptfoo intro: https://www.promptfoo.dev/docs/intro/
- markdownlint: https://github.com/DavidAnson/markdownlint
- lychee: https://github.com/lycheeverse/lychee
- Vale docs: https://docs.vale.sh/ (redirected from https://vale.sh/docs/)
- anthropics/skills: https://github.com/anthropics/skills
- Google, Software Engineering at Google, ch. 11 and 13 (read in the general note): https://abseil.io/resources/swe-book/html/ch11.html ; https://abseil.io/resources/swe-book/html/ch13.html
- General note, sections 2 and 3: evidence/01-test-strategy-templates/README.md
- Repo files (paths from the repo root): `.github/workflows/ci.yml`, `maintainer/test_*.py`, `maintainer/check_tree.py`, `maintainer/check_page.py`, `maintainer/test_skill_links.py`, `maintainer/test_reference_docs.py`, `maintainer/test_repo_guide_checks.py`, `maintainer/fixtures/plannotator_fake/`, `maintainer/requirements-site.txt`
