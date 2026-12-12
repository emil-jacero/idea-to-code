# Check of the note

Checked on 2026-12-12 against the sources that README.md cites. Each source was opened directly.

## Claim 1

Claim: Claude Code's `claude plugin eval` runs the eval cases under `evals/` of a plugin, each case three times by default, each run a real model call, from Claude Code v2.1.269.

Note lines: Short answer points 1 and 3; sections "1. What `claude plugin eval` does" and "3. The lowest Claude Code version with `claude plugin eval`".

Source opened: https://code.claude.com/docs/en/plugin-evals ("Test plugins with evals")

What the source says:

- Cases under `evals/`: "An eval suite lives in a directory called `evals/` inside your plugin" and "Each case is its own subdirectory with a prompt and one or more graders." The walkthrough runs "every case under `evals/`" with `claude plugin eval .`. The directory can be changed with `--eval-dir` or the plugin manifest.
- Three runs by default: "One run of a non-deterministic agent tells you little, so each case runs three times by default." With the no-plugin baseline the page adds: "Each case runs three times with your plugin and three times without it, so one case is six runs."
- Real model call: "Every eval run and every judge grader is a real model call on your account, counted against your plan's usage or your API bill".
- Version: the "Requirements" section says "Claude Code v2.1.269 or later." This is the documented minimum. The page does not say which release first added the command, so "from v2.1.269" holds as a minimum requirement only.

Mark: **confirmed**

## Claim 2

Claim: Anthropic's skills guide asks an author to write evaluations before extensive documentation and to observe how an agent uses the skill in real use.

Note lines: Short answer point 2; section "2. Does the skills best-practices page still say there is no built-in way?", the "Author asks" bullet.

Source opened: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices ("Skill authoring best practices")

What the source says:

- Evaluations first: in "Build evaluations first", "**Create evaluations BEFORE writing extensive documentation.** This ensures your Skill solves real problems rather than documenting imagined ones." Step 2 of the list: "**Create evaluations:** Build three scenarios that test these gaps."
- Observing real use: in "Develop Skills iteratively with Claude", "**Observing Claude B's behavior** and bringing insights back to Claude A", with "**Use the Skill in real workflows:** Give Claude B (with the Skill loaded) actual tasks, not test scenarios." The section "Observe how Claude navigates Skills" says "pay attention to how Claude actually uses them in practice." The "Testing" checklist holds "At least three evaluations created" and "Tested with real usage scenarios".

Mark: **confirmed**
