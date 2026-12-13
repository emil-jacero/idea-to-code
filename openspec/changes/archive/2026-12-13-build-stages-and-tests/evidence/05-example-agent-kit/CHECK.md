# Check of the note

Checked on 2026-12-12 against the sources the note cites, plus two public Claude Code docs pages found by search. Repo facts were checked by a text search of `maintainer/` and `.github/workflows/ci.yml`.

## Claim 1

> An agent eval calls a model, so it costs money and its result varies between runs, while script unit tests and structure tests of the Markdown are cheap and repeatable.

Note lines: Short answer, second item ("Only the script tests and structure tests are cheap and repeatable. An agent eval calls a model, so it costs money and varies between runs."), and the `Costs` column of the table in section 1.

Sources opened:

- https://github.com/openai/evals (cited). On cost it says: "Please be aware of the costs associated with using the API when running evals." It has no sentence on results that vary between runs.
- https://inspect.aisi.org.uk/caching.html (cited). On cost: caching is there "to reduce the number of API calls made, saving both time and expense." On variation: answers served from the cache give "increased determinism", and the cache key holds the "Epoch number (for ensuring distinct generations per epoch)". So repeated calls give different answers.
- https://platform.claude.com/docs/en/test-and-evaluate/develop-tests (cited for the agent eval row; I read the whole page, both parts). It does not say that an eval run costs money or that its result varies between runs, and it does not say "repeats needed for variance". Its "Price" item is about the budget of the application ("the cost for each API call"), not about running evals. On grading it says: "Code-based grading: Fastest and most reliable, extremely scalable", while LLM-based grading needs you to "Test to ensure reliability first, then scale." The note is right that the page advises a grader model different from the one under test ("Generally best practice to evaluate with a different model from the one used to generate the evaluated output", a code comment).
- https://platform.claude.com/docs/en/test-and-evaluate/define-success (cited). It loads the same page text as develop-tests. Its "Consistency" item asks "If a user asks the same question twice, how important is it that they get semantically similar answers?", and its safety example counts "out of 10,000 trials". Both imply that answers vary, but neither says it outright.
- https://abseil.io/resources/swe-book/html/ch11.html (cited for script unit tests). "Small tests, regardless of the scope, are almost always faster and more deterministic than tests that involve more infrastructure or consume more resources." Small tests "must run in a single process" and "aren't allowed to access the network or disk."
- https://code.claude.com/docs/en/plugin-evals (not cited; found by search). This is Anthropic's primary source for agent evals of a Claude Code plugin. On cost: "Every eval run and every judge grader is a real model call on your account, counted against your plan's usage or your API bill." On variation: "One run of a non-deterministic agent tells you little, so each case runs three times by default." It also says graders computed from the transcript and files "cost nothing".
- Repo files (cited): `.github/workflows/ci.yml` runs `python3 -m unittest`, `python3 -I -B maintainer/check_tree.py` and `claude plugin validate --strict .`. A search of `maintainer/` and the workflow found no model call. The only hits were the attribution address and the name of the Claude Code npm package that CI installs.

Limits:

- The note cites develop-tests for the cost and repeats of an agent eval, but that page does not say either. The cost and variation are stated by OpenAI Evals, Inspect and the plugin-evals page.
- No source talks about structure tests of Markdown as such. That part rests on two things: the repo files (no model call, no network) and Google's general rule. By Google's definition, tests that read fixture files from disk are not "small", but they still make no network call and no model call.
- Outside the claim: the `Seconds` figure in the table's Costs column has no source. The owner's own record says the whole kit suite takes 10 to 17 minutes. So "cheap" holds (no money, no model), but "seconds" does not hold for the whole suite.

Mark: `confirmed`

## Claim 2

> Anthropic's guidance on skills says to observe how an agent uses a skill in real use, and that there is no built-in way to run such evaluations.

Note lines: section 3, first item, and the Short answer, fourth item.

Sources opened:

- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices (cited). On observation it says: "Use the Skill in real workflows: Give Claude B (with the Skill loaded) actual tasks, not test scenarios," then "Observe Claude B's behavior: Note where it struggles, succeeds, or makes unexpected choices." A later section, "Observe how Claude navigates Skills", says to "pay attention to how Claude actually uses them in practice." On built-in evals, a note under "Build evaluations first" says: "There is not currently a built-in way to run these evaluations. You can create your own evaluation system." Here "these evaluations" means the JSON evaluations with `expected_behavior` lists, not the watching of real use. The same section says "Create evaluations BEFORE writing extensive documentation", and its checklist asks for "At least three evaluations created". So the guide asks for evaluations as well as observation. It does not give observation as the only test.
- https://code.claude.com/docs/en/plugin-evals (not cited; found by search). This page contradicts the "no built-in way" part for Claude Code. "The `claude plugin eval` shell command runs your plugin against a suite of test cases and scores the results." It needs "Claude Code v2.1.269 or later". The page is "for plugin and skill authors", and it works on a "skills-directory plugin" too.
- https://claude.com/changelog/claude-plugin-eval (not cited; found by search). Dated Sep 11, 2026: "`claude plugin eval` runs a plugin's eval suite against Claude Code" and "returns scored, reproducible results as JSON and an HTML report".
- https://code.claude.com/docs/en/skills (not cited; found by search). For a skill that a plugin provides, it says to use "`claude plugin eval` instead, which repeats each run with no plugin loaded", and that "the skill-creator plugin ... runs a similar loop with its own `evals/evals.json` format".
- Repo file: `.github/workflows/ci.yml` installs Claude Code 2.1.337, which is newer than the 2.1.269 that `claude plugin eval` needs.

Mark: `not confirmed`. The first part, observe real use, holds. The second part, that there is no built-in way to run such evaluations, fails. The Agent Skills best-practices page does still say it. But Anthropic's Claude Code docs name a built-in eval command for skills in a plugin (`claude plugin eval`, released 2026-09-11) and the skill-creator plugin for single skills. This kit is a Claude Code plugin, and its CI pins a version that has the command.
