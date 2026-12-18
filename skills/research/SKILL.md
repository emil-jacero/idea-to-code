---
name: research
description: "Research a question against primary sources and write a cited Markdown note. Use when the user asks for research, or when a fact that a design rests on needs a source."
---

Spin up a **background agent** to do the research, so you keep working while it reads. Start it with a fresh context window. Several research runs can read at the same time, each in its own folder. If you are already a sub-agent, do the research yourself in the folder that your brief names, and start no other agent.

The background agent runs at the size `small`; [MODELS.md](../grilling/MODELS.md) holds the model of that size, and you name no model.

Before you start it, create the folder of the note:

- **In a run** (a step command of the flow printed its `Run folder:` line in this session): create it as The folder of a side step in the `RUN.md` of the `idea-to-code:grilling` skill says. A kept note goes into `evidence/<nn>-<name>/`, a temporary one into `scratch/<name>/` of the run folder.
- **No run:** `<home>/.i2c/research/<project>/<name>/`, outside the repo that the question serves. Run these lines from that repo in one shell call. The first line is the first line of Find the run folder in that `RUN.md`. When the `mkdir` of the last line fails, the name is taken: pick another.

  ```sh
  G=$(git rev-parse --path-format=absolute --git-common-dir); W=$(git config --file "$G/config" core.worktree); if [ -n "$W" ]; then M=$(cd "$G" && cd "$W" && pwd); else case "$G" in */.git) M=${G%/.git} ;; *) M=$(git rev-parse --show-toplevel) ;; esac; fi
  R="$HOME/.i2c/research/$(printf '%s' "$M" | tr / -)"
  mkdir -p "$R" && mkdir "$R/<name>" && echo "Research folder: $R/<name>"
  ```

Brief the agent with the question, the repo it serves, and the full path of the folder. Done when the folder exists and the brief names its full path.

Its job:

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Write the findings to a single Markdown file, citing each claim's source.
3. Save it as `README.md` in the folder that the brief names. Write no file outside that folder, write no record of the log, and commit nothing.
4. Report the full path and a one-line answer, so the step that started the research goes on with it and the design can cite it. **Done when** every claim in the note cites its primary source or is marked `not settled`.

## The check of a research note

The check of a research note runs only for a note that an `Evidence:` field of a slice names or will name; a note that no slice names gets no check.

1. The check of a note is a fresh sub-agent of the size `large`; [MODELS.md](../grilling/MODELS.md) holds the model of that size, and you name no model.
2. Its brief names the full path of the note. The brief names the claims of the log that cite the note and that the plan rests on, and no other claim.
3. The sub-agent opens the sources of each such claim and marks the claim `confirmed` or `not confirmed`.
4. It writes one file, `CHECK.md`, beside the `README.md` of the note: it lists each checked claim, the source that was opened and its mark `confirmed` or `not confirmed`.
5. The check changes no word of the note and writes no record of the log; the step that started it records the marks as later `claim` records.
6. The check covers research notes only, not the files of a prototype, of a runnable check or of a library check.

A claim that the check marks `not confirmed` is open again:

- Write a later `claim` that names it with `--about`, with the mark `open`, and start one more research run for it.
- When that run gives no source, put the claim to the owner as a question before the write stage writes the change.
- Until the claim is settled, an `Evidence:` field that rests on the note names it for the confirmed claims only.

**Done when** `CHECK.md` holds a mark for each claim of the brief.
