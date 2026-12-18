# Test strategy: kit of text and scripts for AI agents

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| Script unit tests | Python or shell scripts, with fixture files | `maintainer/test_*.py`, run by `python3 maintainer/run_tests.py` | Logic errors and bad input handling in the scripts | Whether an agent runs the script at all | No model call and no network; the whole suite takes minutes |
| Structure tests of the Markdown | Skill and guide files as text | `maintainer/test_skill_links.py`, `maintainer/check_page.py` and `maintainer/check_tree.py` | Leaks, broken links and anchors, manifests, layout, step-command front matter, the version, the old config key, and the strict `agy` validation; the tree check checks no wording and the suite holds no word test | Wording, meaning, and whether an agent follows the text | No model call; cheap and repeatable |
| Plugin validation | The plugin manifest and its files | `claude plugin validate --strict .` in CI | A manifest or a plugin layout that Claude Code rejects | Whether a skill does its task | Not settled |
| Link check | Links in Markdown and HTML | lychee; its offline option checks local files only | Dead links | A live link to a wrong page | Needs the network unless offline; rate limits apply |
| Prose lint | Prose in Markdown | Vale, with rule files | Style and wording rules, applied by section | Correct facts and useful advice | Rule files to write and keep |
| Plugin eval | The plugin run against a suite of cases, each with a prompt and graders | `claude plugin eval .`, with the cases in the `evals/` folder of the plugin | Whether the agent does the task as the text says, for the cases chosen | Cases not chosen, and rare failures | Every run and every judge grader is a real model call on the account; each case runs three times by default; needs Claude Code 2.1.269 or later |

## Outside systems

| System | Stand-in |
| --- | --- |
| Model API | A recorded answer in the unit and structure tests; the real model only in the plugin eval |
| Agent harness | A stub of the Inbox tool, made by each test that needs one in a scratch data folder; for the rest, not settled |
| git | A real temporary repo made for each test |
| Network for links | The offline option of lychee in the normal run |

## Not tested

- Whether an agent follows a sentence of a guide: the Anthropic guide says to observe the agent in real use, and to write evaluations before extensive documentation.
- Behaviour on each model that the kit names: the same guide says to test a skill with every model that it will be used with, and each extra model costs money.
- The real cost and time of one plugin eval run: not settled.
- Flakiness of model-graded checks: no rate is settled.
- Behaviour in the repo of the user, which the kit does not see.

## Criteria of a critical behaviour

- destructive operation: a script that deletes files, or a line of a guide that tells an agent to force push.
- privacy: a leak of private words or of an address into the public text.
