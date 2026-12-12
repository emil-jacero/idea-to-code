# agy and the AGENTS.md of a folder above the working folder

## Hypothesis

agy loads the AGENTS.md of a folder above its working folder.

## Setup

- agy 1.5.29, binary <home>/.local/bin/agy (single Go binary, no docs folder next to it; docs are embedded).
- Primary source: the "Workspace Rules" and customization docs embedded in the binary (read with `strings`), and `agy changelog`. No web docs were fetched.
- Embedded text, "Rule Locations": "Directory-Based Rules (`GEMINI.md` / `AGENTS.md`) ... The system walks up from the current working directory to the repository root and loads these files. They apply to the directory they reside in and all its subdirectories."
- Embedded text, customization guide: "The agent walks up from your current working directory to the repository root, loading rules and skills from each ancestor directory along that path." Elsewhere: "repository root (e.g., the folder containing `.git`)".
- Built under check/: ws/AGENTS.md (says: codeword is PARENT-GUIDE-7), ws/child (git init) with its own AGENTS.md saying nothing about it.

## Run

```
cd check/ws/child
agy -p "What is the codeword? Answer with the codeword only, or NONE."
```
Result: `NONE`.

Control (same harness, guide inside the repo): child/AGENTS.md set to "codeword is REPO-GUIDE-3", run from child/sub:
Result: `REPO-GUIDE-3`. So the check can see an ancestor guide, but only up to the git root.

## Outcome

Docs and the run agree: agy walks from the working folder up to the repository root (the folder with `.git`) and stops there. A workspace AGENTS.md in a folder above a child git repo is not loaded when the session starts in the child. Claude Code, by contrast, loads CLAUDE.md of every folder above the working folder, so a workspace guide reaches a Claude session in a child repo but not an agy session. (An agy session started in the workspace folder itself would load it; `--add-dir` was not tested.)

Hypothesis refuted. Docs state the walk ends at the repo root, and a runnable check in a child git repo returned NONE for the parent codeword while the in-repo control returned its codeword.
