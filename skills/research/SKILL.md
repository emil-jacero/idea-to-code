---
name: research
description: "Research a question against primary sources and write a cited Markdown note. Use when the user asks for research, or when a fact that a design rests on needs a source."
---

Spin up a **background agent** to do the research, so you keep working while it reads. Start it with a fresh context window. Several research runs can read at the same time, each in its own folder. If you are already a sub-agent, do the research yourself in the folder that your brief names, and start no other agent.

Before you start it, create the folder of the note:

- **In a run** (a step command of the flow printed its `Run folder:` line in this session): create it as The folder of a side step in the `RUN.md` of the `idea-to-code:grilling` skill says. A kept note goes into `evidence/<nn>-<name>/`, a temporary one into `scratch/<name>/` of the run folder.
- **No run:** `.i2c/research/<name>/` under the root of the repo that the question serves. Run the first two lines of Find the run folder in that `RUN.md` from that repo, then `mkdir -p "$M/.i2c/research"` and `mkdir "$M/.i2c/research/<name>"` in the same shell call. When that `mkdir` fails, the name is taken: pick another.

Brief the agent with the question, the repo it serves, and the full path of the folder. Done when the folder exists and the brief names its full path.

Its job:

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Write the findings to a single Markdown file, citing each claim's source.
3. Save it as `README.md` in the folder that the brief names. Write no file outside that folder, write no ledger entry, and commit nothing.
4. Report the full path and a one-line answer, so the step that started the research goes on with it and the design can cite it. **Done when** every claim in the note cites its primary source or is marked `not settled`.
