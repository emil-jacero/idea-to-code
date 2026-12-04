# Proposal

## Why

Two runs of the flow in one repo can meet today, and a run pauses badly before its build. Explore keeps the facts that it looked up in the conversation only, so propose must run in the same session. A side step writes to a folder under `/tmp`, and only the conversation holds its path, so a restart or a new session loses the evidence. Explore also writes the glossary and decision records into the checkout, where a second explore writes too. Two research agents of one change can take the same number in its `evidence/` folder.

## What Changes

- Each run gets a *run folder*, `.i2c/runs/<name>/`, in the main checkout. The folder `.i2c/` ignores itself, so a repo needs no set-up for it and `git status` never shows it.
- The run folder holds `run.yaml`: the state of the run, as a list of step events that the four step commands append. A step command that finds a start with no end asks the owner before it goes on.
- **BREAKING** The ledger starts at `.i2c/runs/<name>/questions.yaml`, not at `openspec/explore/<name>/questions.yaml`. Propose still moves it into the change folder.
- The ledger holds a `claims:` list: each fact that explore checked, with its mark, its source and the commit it was read at. An entry that a side step settles names the folder of that side step.
- Propose runs in any session. It reads the ledger from the run folder, and looks up again each claim whose source changed since it was read.
- An explore on a name whose run folder exists asks the owner: resume that run, or take a new name.
- Research and prototypes are side steps of explore and of propose. The session names the folder of each side step before it starts. A side step that a ledger entry or a claim cites is kept as evidence. Every other one is temporary.
- **BREAKING** A side step of a run writes into the run folder, or, for a kept side step after propose has moved the ledger, into the change folder, and no longer under `/tmp`. Research that serves no run goes to `.i2c/research/`.
- Research and runnable checks may run in the background, several at once. A logic demo and a UI prototype run one at a time, with the owner.
- A glossary term or a decision record that explore captures waits in the run folder. Propose writes it into the repo.

## Capabilities

### New Capabilities

- `run-folder`: where the working files and the state of one run live, who writes them, and how a second session meets a run that is in work.
- `question-ledger`: where the ledger of a run lives, the checked claims that it holds, and how explore and propose pick a run up again in a new session.
- `side-steps`: where research and prototypes of a run write, which of them are kept as evidence, and which may run at the same time.

### Modified Capabilities

## Impact

- Skills: `explore`, `propose`, `build`, `verify` (run events); `grilling` (`LEDGER.md`, `SKILL.md`); `research`; `prototype` (`SKILL.md`, `LOGIC.md`, `UI.md`); `domain-modeling`; `slice-build` (the wording on files from explore).
- Checks: `maintainer/check_tree.py` gets the fixed phrases and the retired strings of this change.
- Docs: `WORKFLOW.md`, `workflow.html` (kept in step by hand), `README.md`, `examples/questions.yaml`, `skills/CREDITS.md`.
- A run that is open when the plugin updates has its ledger at the old path. No skill reads that path any more: `README.md` gives the one `mv` line that moves such a ledger into a run folder.
- The skill text of this change is written with the `writing-for-agents` skill as its reference.
