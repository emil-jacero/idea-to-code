# Proposal

## Why

Agents write the question ledger by hand today, mostly through Bash heredocs or python (51 sessions against 7 with the Edit tool). The ledgers on this machine hold 794 text values that break the double-quote rule, and 30 sessions in the last 20 days hit a YAML error on a ledger. 34 questions have no prediction. The owner reason for an answer lands only in the agent-written `thoughts` field, or nowhere. The answer of the owner in the Plannotator Inbox is copied into the ledger by hand, and the copy can drift from the question. The evidence is in [evidence/01-ledger-usage/](evidence/01-ledger-usage/).

The owner wants a tool that writes and checks the ledger, so that the form holds by construction, and wants the prediction of each question and the why of each owner answer on record.

## What Changes

- A new script, `skills/ledger/ledger.py`, in a new skill folder `skills/ledger/`. It needs `python3` and PyYAML only, as the config check does. It is the only writer of `questions.yaml` and of `run.yaml`.
- Commands: `init`, `idea`, `claim add`, `claim update`, `claims check`, `ask`, `choice`, `answer`, `replace`, `drop`, `check`, `lint`, `event` and `rename`. `ask --via inbox` sends the question to the Plannotator Inbox. `pull` reads the answers back. `answer`, `choice` and `replace` also write `thoughts`, `evidence` and `leads_to`.
- **BREAKING** `ask` refuses a question without both predictions, and `answer` refuses an owner answer without a why. The one exception for the why is a plain pick of the recommended option: the why is then the reason of the recommendation, marked as such.
- The tool writes strict YAML (double-quoted text, atomic write) and records a hash of the file after each write in `questions.yaml.sha256`. `check` fails on a ledger that was changed outside the tool.
- Each entry holds `type: decision`, so that other record types fit later. Only decisions are built.
- An open ledger is rewritten in the strict form on its first tool write. An archived ledger is never touched.
- The skill text changes: a new `skills/ledger/SKILL.md`, and `skills/grilling/LEDGER.md`, `skills/grilling/RUN.md`, `skills/explore/SKILL.md`, `skills/propose/SKILL.md`, `skills/build/SKILL.md` and `skills/verify/SKILL.md` call the tool in place of writing YAML. The reference documents under `docs/reference/` name the tool by a link only.
- `ledger lint <change folder>` fails when a change file (`proposal.md`, `design.md`, `tasks.md` or a spec) names the id of a ledger entry or claim as a word. The propose skill runs it in its check step and states the rule for writing change files: no ids, option letters or step numbers, and each decision under a title with a plain explanation. The explore skill states that the record for the owner names no ids.
- The tests run the command line. The Inbox tests run the real `plannotator` against a scratch Inbox on every local test run where it is installed, and a fake `plannotator` first on the PATH covers CI.

Out of scope: the `observed` field and its command (the improve step is a later change), record types other than decisions, a hook, and an MCP server.

## Capabilities

### New Capabilities
- `ledger-tool`: the commands of the ledger tool, the strict form, the hash check, the claims check, the run events and the Inbox send and pull.

### Modified Capabilities
- `question-ledger`: propose checks that the change files name no ledger ids; the tool is the only writer of the ledger; each question holds both predictions; each owner answer holds its why; each entry holds a type; the hash file moves with the ledger.
- `run-folder`: the tool appends the events of `run.yaml`.
- `plugin-release`: the unit tests include Inbox tests that run without `plannotator` in CI.

## Impact

- New: `skills/ledger/SKILL.md`, `skills/ledger/ledger.py`, `maintainer/test_ledger.py` and its fixtures.
- Changed skill text: `skills/grilling/LEDGER.md`, `skills/grilling/RUN.md`, `skills/grilling/SKILL.md`, the four step commands (propose and explore state the plain-English rule), and the plugin skill count in the places that state it.
- Changed docs: a link in `docs/reference/` only. The nine documents hold 18,7xx words of the 19,166 cap.
- No new dependency: PyYAML is already a stated need of the flow. `plannotator` stays optional.
