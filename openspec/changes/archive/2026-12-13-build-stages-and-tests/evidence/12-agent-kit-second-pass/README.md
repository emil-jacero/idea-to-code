# Second pass on agent evals

## Short answer

1. What `claude plugin eval` does: settled. A case is a directory under `evals/` holding a prompt and one or more graders; each case runs three times by default; every eval run is a real model call; the replay of recorded answers covers only agent-mock answers, not the agent under test.
2. Whether the skills best-practices page still says there is no built-in way to run evaluations: settled. It still says it, in a note on its example rubric, and it asks authors to build three evaluations before writing extensive documentation and to observe Claude B's real use.
3. The lowest Claude Code version that has `claude plugin eval`: settled as the documented minimum, Claude Code v2.1.269. The page does not say which release first added the command.

## 1. What `claude plugin eval` does

Source: https://code.claude.com/docs/en/plugin-evals (Claude Code docs, "Test plugins with evals")

- **What a case holds.** Quote: "Each case is a realistic prompt plus one or more graders. A grader is a pass/fail check on what Claude produced, such as a regex over the reply, whether a particular tool was called, or a rubric that a second model judges the reply against."
- **Where cases live.** Quote: "An eval suite lives in a directory called `evals/` inside your plugin." Quote: "A case is a directory under the plugin's eval directory that contains a `prompt.md`, a `case.yaml`, or both." The directory can be changed with `experimental.evals` in `plugin.json` or the `--eval-dir` flag.
- **Runs per case.** Quote: "One run of a non-deterministic agent tells you little, so each case runs three times by default." The `--runs <n>` option overrides it; the case field `runs` defaults to `3`.
- **Cost of a run.** Quote: "Every eval run and every judge grader is a real model call on your account, counted against your plan's usage or your API bill." The `--max-cost-usd` option is described as "A ceiling on the run's list-price cost estimate, not on plan usage."
- **Replay without a model call.** Partly settled. The page says: "After you copy a recording there, later runs answer the identical call from it with no model call." This refers to `type: agent` mocks only (the `mocks/.replay/` directory, "adopted agent-mock recordings, answered without a model call"). The agent under test still makes a model call on every run, so the whole run does not replay. Searched: the whole page for "replay", "recorded", "without a model call", "cost ceiling", "--max-cost-usd".

## 2. Does the skills best-practices page still say there is no built-in way?

Source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices (section "Build evaluations first" and the checklist "Testing")

- **Still says it.** Quote, in a note after the example evaluation JSON: "This example demonstrates a data-driven evaluation with a simple testing rubric. There is not currently a built-in way to run these evaluations. You can create your own evaluation system."
- **Scope.** The sentence refers to the rubric-style JSON example, not to every evaluation. The same page does not link `claude plugin eval`.
- **Author asks.** Quote: "**Create evaluations BEFORE writing extensive documentation.**" Quote: "**Create evaluations:** Build three scenarios that test these gaps." Quote, from the iteration section: "**Observing Claude B's behavior** and bringing insights back to Claude A." Quote from the checklist: "At least three evaluations created" and "Tested with real usage scenarios".
- **Mark: settled.** The page still carries the sentence, but the claim "no built-in way to run such evaluations" is out of date for plugin skills, as point 1 and the next source show.

Source: https://code.claude.com/docs/en/skills (section "Evaluate and iterate on a skill")

- Quote: "For a skill that ships in a [plugin](https://code.claude.com/docs/en/plugins/overview.md), [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals) runs each prompt in an isolated session with and without the plugin, scores it with graders you define or that it writes for you, and exits non-zero below a threshold so you can gate CI on it."
- Quote: "Use [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals#the-no-plugin-baseline) instead, which repeats each run with no plugin loaded."

## 3. The lowest Claude Code version with `claude plugin eval`

Source: https://code.claude.com/docs/en/plugin-evals (section "Requirements")

- Quote: "Claude Code v2.1.269 or later. Run `claude --version` to check and `claude update` to upgrade."
- Mark: **settled** as the documented minimum. The page does not say which release first added the command, so this is not a claim about the first release.
- Searched: the requirements section and the whole page for "version", "require", "minimum", "later".
