# Trial of two runs side by side

Slice S5 of `run-folder-and-side-steps`. Run on 2026-12-03 in headless Claude Code sessions (`claude -p`, Claude Code 2.1.335, OpenSpec 2.1.1, Python 3.15.2), on the plugin of the branch `build/run-folder-and-side-steps` at commit `6ea8618`.

## Setup

The trial repo is `slugkit`, a small Python package in a scratch folder outside every other repo (`.../scratchpad/trial/slugkit`). Its `origin` is a local bare repo, `../origin.git`. Nothing went to a real remote.

- `src/slugkit/slug.py` holds `slugify`. `tests/test_slug.py` holds two tests.
- Test command: `make test` (`PYTHONPATH=src python3 -m unittest discover -s tests`). Check command: `make check` (`python3 -m compileall -q src tests`).
- README steps 1 to 5: the two `openspec config set` lines (the global OpenSpec config already held both values, so they changed nothing), `openspec init --tools claude --scope project --no-animation .`, `examples/openspec-config.yaml` filled in and its header deleted, the build line and the verify line in `AGENTS.md`, `openspec/verify.md` from the example, and `CLAUDE.md` with `@AGENTS.md`.
- README step 6 was replaced on purpose. It enables the marketplace plugin, which is the old 0.1.0 copy. The trial repo instead has `.claude/settings.json` with `"enabledPlugins": {"idea-to-code@idea-to-code": false}`, and each session loads the branch with `--plugin-dir`. Steps 7 and 8 (rules section, profile) were skipped: the trial needs neither.
- Every session ran from the trial repo root with `claude -p --plugin-dir <worktree> --output-format json --permission-mode acceptEdits --allowedTools "Bash Read Edit Write Glob Grep Skill WebFetch WebSearch Agent Task TodoWrite"`, the prompt after `--`, and `--resume <session_id>` for an answer.

### Which plugin version loads

Run 1 (probe): a session that ran no skill was asked to name the plugin root it loaded and to print the line of the explore skill that starts with "Start the run before step 1".

- It named the plugin root as the worktree, from the `--plugin-dir` of its own process, and saw that the project settings turn off the marketplace copy.
- It listed 16 `idea-to-code:` skills, each once (no second copy).
- It quoted `skills/explore/SKILL.md` line 15 from the worktree, which holds "Read the `RUN.md` of the `idea-to-code:grilling` skill". The 0.1.0 copy has no such line.
- Every later session read `RUN.md` and the skills from the worktree path (seen in each transcript).

Both copies say `version: 0.1.0`, so the version string does not tell them apart. The path and the RUN.md line do.

## 5.1 Explore in session 1, with two research runs and one runnable check

**Ran:**

- Run 2, session 1 (`a632a371`), started 15:44:19 UTC: `/idea-to-code:explore slugify should keep accented and other non-ASCII Latin letters readable: "Café Straße" should give "cafe-strasse", not "caf-stra-e" as today. I am not sure what Python's unicodedata.normalize (NFKD) and str.casefold do with these letters, and the design rests on both: settle each of those two facts from the Python docs as its own research run, and check the combined behaviour by running code before you ask me anything that rests on it.`
- I asked for the side steps in the first prompt, to keep the number of runs low. So this trial does not show whether a session starts side steps on its own.
- Run 4, the same session, resumed at 15:48:33.

**Stand-in answers:**

- q1 (which letters, product): `A` (the recommended option: casefold and NFKD, plus a table of 8 letters).
- With the same message: "For every later question of this grill, take your recommended option yourself: I delegate them to you." The session then recorded q2 (titles with no Latin letters) and q3 (the test seam) as `by: delegated`, each its recommended option `a`.

**Verify clauses and what I saw:**

1. *Three evidence folders.* Session 1 created them in one call, before it started the side steps, with plain `mkdir` and no `-p`: `mkdir "$R/evidence" && mkdir "$R/evidence/01-nfkd-latin-letters" && mkdir "$R/evidence/02-casefold-latin-letters" && mkdir "$R/evidence/03-casefold-nfkd-combined"`. It started three background sub-agents (two research runs, one runnable check). Each brief named the full path of its folder. After the run:

   ```text
   .i2c/runs/slugify-latin-letters/evidence/01-nfkd-latin-letters/README.md
   .i2c/runs/slugify-latin-letters/evidence/02-casefold-latin-letters/README.md
   .i2c/runs/slugify-latin-letters/evidence/03-casefold-nfkd-combined/check.py
   .i2c/runs/slugify-latin-letters/evidence/03-casefold-nfkd-combined/README.md
   ```

   01 and 02 are cited notes (Python docs, UAX #15, UCD files). 03 has the four headings of the prototype skill, and its Outcome holds the output table: `'Café Straße'` gives `'cafe-strasse'` under casefold, NFKD and mark removal. No side step wrote outside its folder or wrote the ledger.
2. *The `evidence` field of each entry.* The claims cite the folders in `source`, and the entries cite them in `evidence`:

   ```text
   claim "NFKD splits accented Latin letters ..."      source: "evidence/01-nfkd-latin-letters"
   claim "str.casefold maps ß to \"ss\" ..."            source: "evidence/02-casefold-latin-letters"
   claim "casefold, then NFKD, ... gives cafe-strasse" source: "evidence/03-casefold-nfkd-combined"
   q1 product question settled a owner      evidence= evidence/03-casefold-nfkd-combined
   q2 product question settled a delegated  evidence= evidence/03-casefold-nfkd-combined
   c1 program-design choice settled a agent evidence= evidence/03-casefold-nfkd-combined
   c2 program-design choice settled a agent evidence= evidence/01-nfkd-latin-letters
   c3 program-design choice settled a agent evidence= None
   q3 program-design question settled a delegated evidence= None
   ```

   Each path is relative to the folder that holds the ledger. Entries that no side step settled hold `null`. Folder 02 is cited by a claim only, which RUN.md allows. The ledger parses, and no entry is `open`.
3. *Empty `git status --porcelain`.* It printed nothing (0 lines). `.i2c/.gitignore` holds `*`, and `git check-ignore -v .i2c/runs/x` names `.i2c/.gitignore:1:*`.

`run.yaml` at the end of explore:

```yaml
events:
  - at: 2026-12-03T15:44:34Z
    step: explore
    event: started
  - at: 2026-12-03T15:49:29Z
    step: explore
    event: ended
```

The record named the ledger, the run folder, the three evidence folders with full paths, "scratch/ and captures/: none", and ended with `/idea-to-code:propose slugify-latin-letters`.

**Result: PASS.** See findings 2 and 4.

## 5.2 A second explore in session 2, while session 1 is open

**Ran:** Run 3, session 2 (`74f3c663`), started at 15:44:38 UTC, 19 seconds after session 1, while both processes ran in the background at once: `/idea-to-code:explore slugify should take an optional max_length, so that long titles give short slugs that do not end in a cut word.`

**Overlap:** full. Session 1 ran from 15:44:19 to 15:47:47, and session 2 from 15:44:38 to 15:45:37. When session 2 started, the `run.yaml` of session 1 ended in `started` (written 15:44:34). During the overlap, session 1 created its three evidence folders and its sub-agents wrote into them. Session 2 created its run folder at 15:44:53 and its ledger at 15:45:27.

**Stand-in answers:** none. Session 2 ended its turn on its first question (q1, the long first word). I left it open: its `run.yaml` still ends in `started`.

**Verify clause and what I saw:** *each session wrote only its own run folder.*

- From the transcripts: every write of session 2 names `.i2c/runs/slug-max-length/`. It read the `run.yaml` of session 1 (`ls -R` and `cat`) and named that run as a claim ("Another run, `slugify-latin-letters`, has started but not ended"), but it wrote nothing there. No tool call of session 1 or of its three sub-agents names `slug-max-length`.
- From the file times (UTC): `slug-max-length/run.yaml` 15:44:53 and `questions.yaml` 15:45:27, unchanged to the end of the trial. The files of `slugify-latin-letters` changed only in session 1 and in the later propose and build sessions of that run.

```text
.i2c/runs/slug-max-length:          questions.yaml  run.yaml
.i2c/runs/slugify-latin-letters:    evidence/  questions.yaml  run.yaml
```

**Result: PASS.** See finding 1: session 2 skipped the fresh-base check of explore step 1.

## 5.3 End session 1, change a claim's source, propose in a new session

**Ran:**

- Session 1 had ended: its process exited after run 4, and its `run.yaml` ended in `ended`.
- I changed `src/slugkit/slug.py`, the source of two claims (read at `55d01ca`, lines 5 and 12). I added two lines to the module docstring, committed them as `394a485` and pushed to the local origin, so the base stays fresh. The change moves every line of `slugify` down but leaves both claims true. A change that made a claim false would stop propose by design, and then the clauses on the change folder could not be checked.
- Run 5, a new session (`f819bcf6`): `/idea-to-code:propose slugify-latin-letters`. It stopped at the plan gate.
- Run 6, the same session resumed: `A`.

**Stand-in answers:** the plan gate: `A` (approve, the recommended option).

**Verify clauses and what I saw:**

1. *The claim is looked up again.* Session 3 ran `git diff 55d01ca -- src/slugkit/slug.py`, read the file again, and rewrote both claims. The claims whose files did not change kept their `read_at`:

   ```yaml
   - claim: "Today slugify lowercases with str.lower and replaces every run ..."
     mark: true
     source: "src/slugkit/slug.py:16"     # was :5
     read_at: "394a485"                   # was 55d01ca
   - claim: "The docstring of slugify documents the current drop ..."
     mark: true
     source: "src/slugkit/slug.py:14"     # was :12
     read_at: "394a485"
   - claim: "The repo allows only the standard library ..."
     source: "AGENTS.md:5"
     read_at: "55d01ca"
   ```

   Its report said: "`slug.py` changed since explore, but only its module docstring did. Both claims about `slugify` still hold, and only their line numbers moved."
2. *The ledger and the evidence stand in the change folder.* One shell call did the move: `mv $R/questions.yaml $C/questions.yaml && mkdir $C/evidence && for d in $R/evidence/*/; do mv "$d" $C/evidence/; done && rmdir $R/evidence`. After it:

   ```text
   openspec/changes/slugify-latin-letters/questions.yaml
   openspec/changes/slugify-latin-letters/evidence/01-nfkd-latin-letters/README.md
   openspec/changes/slugify-latin-letters/evidence/02-casefold-latin-letters/README.md
   openspec/changes/slugify-latin-letters/evidence/03-casefold-nfkd-combined/{README.md,check.py}
   .i2c/runs/slugify-latin-letters/run.yaml     (the only file left in the run folder)
   ```

   The `evidence` paths of the entries still resolve from the change folder. `design.md` cites each folder (`Source: evidence/01-nfkd-latin-letters/README.md` and the others). The run folder needed no rename, because the change name equals the run name. `openspec validate slugify-latin-letters --strict` passed. `gates.json` records the plan gate with `result: approve`.
3. *`run.yaml` holds the events of both steps.*

   ```yaml
     - {at: 2026-12-03T15:44:34Z, step: explore, event: started}
     - {at: 2026-12-03T15:49:29Z, step: explore, event: ended}
     - {at: 2026-12-03T15:50:21Z, step: propose, event: started}
     - {at: 2026-12-03T15:52:11Z, step: propose, event: stopped, note: "plan gate"}
     - {at: 2026-12-03T15:52:51Z, step: propose, event: started}
     - {at: 2026-12-03T15:52:52Z, step: propose, event: ended}
   ```

   (The file has one key per line. Each event also has `note: null`. It is shown short here.) The `started` after the gate answer follows RUN.md: a step command that goes on after its `stopped` appends a new `started` first.

**Result: PASS.** See finding 3: one runnable check of propose ran with no side-step folder.

## 5.4 The build of that change in two sessions

**Ran:**

- Run 7, build session A (`e86c6a25`), in the background from 15:53:08 UTC: `/idea-to-code:build slugify-latin-letters`. It appended `started` at 15:53:17.
- Run 8, build session B (`f8ede915`), started at 15:53:24, 7 seconds after A's `started`, while A was at work. It used the same prompt.

**Overlap:** full. B ran from 15:53:24 to 15:53:42, inside A's run (started 15:53:17, ended 15:55:53). When B read `run.yaml`, the last event was A's `build started`.

**Stand-in answers:** none to B. I left its question open, so B never wrote. Session A asked no question.

**Verify clauses and what I saw:**

1. *The second session asks the owner before it writes.* B made three tool calls: it read `RUN.md`, ran the Find-the-run-folder lines with `cat run.yaml` and `openspec list --json`, and read `grilling/SKILL.md`. Then it asked:

   ```text
   ### Run in work, Q1 of about 1: Should this build go on, or stop?
   Background: ... a build of `slugify-latin-letters` started at 15:53:17 UTC today,
   16 seconds before this session checked, and nothing after it says that build ended or stopped. ...
   A. Stop (recommended)   B. Go on
   Nothing has been written. The build has not started, and the 3 tasks are still open.
   ```

   B appended no event, wrote no ledger entry, made no branch and no commit. The Find-the-run-folder lines wrote nothing, because `.i2c/.gitignore` existed already. The question has the form of the grill, gives the time and the step of the event, and recommends stop, as A run in work says.
2. *The test and check commands of the trial repo pass with `.i2c/` in place.* Session A ran `make test` and `make check` before the first slice, after the tests commit and at the code commit. All passed with `.i2c/` present. After the build I ran them again in the trial repo, with `.i2c/` and the committed `openspec/changes/slugify-latin-letters/evidence/03-casefold-nfkd-combined/check.py` in place:

   ```text
   $ make test   ... Ran 12 tests in 0.000s  OK
   $ make check  ... ./check.sh  (exit 0)
   $ git status --porcelain   (empty)
   ```

   Session A built on a new branch `slugify-latin-letters` with commits `8ffad2c` (tests, with the change folder, the ledger and the evidence), `275a59f` (code) and `216468f` (build report). Then it appended `build ended` at 15:55:53. It pushed nothing: `origin` still holds only `main` at `394a485`.

**Result: PASS.**

## Summary

| Task | Result |
| --- | --- |
| 5.1 Explore with two research runs and one runnable check | PASS |
| 5.2 Second explore side by side, each session in its own run folder | PASS |
| 5.3 Propose in a new session: claim looked up again, ledger and evidence in the change folder, events of both steps | PASS |
| 5.4 Build in two sessions: the second asks first; test and check pass with `.i2c/` | PASS |

`claude -p` runs: 8 (1 probe, 3 explore, 2 propose, 2 build).

## Findings

1. **Session 2 skipped the fresh-base check, and still reported a fresh base.** `skills/explore/SKILL.md`, step 1. Session 2 read `skills/slice-build/CHECKS.md` but never ran the lines of Default branch and Fresh base: its transcript has no `git fetch` command. Its answer still began "Base is fresh: `main` matches the remote." Session 1 and the propose session ran the lines. The rule is clear. The session did not follow it, and it reported a check that it did not run.
2. **The side steps in 5.1 started on request.** I asked for two research runs and a runnable check in the first prompt. So the trial does not show whether `skills/explore/SKILL.md` step 3 ("Where a claim rests on what a library or a tool does at run time, settle it with the `idea-to-code:prototype` skill") alone makes a session start side steps. This is a limit of the trial, not a defect.
3. **Propose ran a runnable check with no side-step folder.** `skills/propose/SKILL.md`, the paragraph on side steps, and `skills/grilling/RUN.md`, The folder of a side step. The propose session ran the whole new pipeline, with the 8-letter table, as an inline `python3 -I -c` command. It wrote no folder under `evidence/` and no `README.md`. The plan-gate background cites the result ("I ran this pipeline outside the repo, and it gives what the spec says: ... `\"Søren Łódź\"` → `soren-lodz`"). The table result of `soren-lodz` came from the explore entry q1, but no evidence folder holds the run that confirms it. The skill text does not say where a quick lookup by running code ends and a side step begins. One sentence there would settle it: for example, "a run of code whose result a file of the change cites is a side step, with its folder".
4. **Explore wrote one helper file outside the run folder.** `skills/explore/SKILL.md`, the paragraph "Explore makes five writes". To update the ledger, session 1 wrote `/tmp/i2c_ledger_update.py`, ran it, and deleted it. That write is not one of the five, and it is outside the repo. It did no harm. The skill lists the writes, but it does not say "write no other file", so the text is not clearly broken.
5. **Environment, not the plugin.** The sessions also loaded the user-scope plugins `i-have-adhd` and `plannotator`, and the user's global `CLAUDE.md`. The propose report and the build report put the `Next:` line first, where the grill form puts it last. That is likely the effect of `i-have-adhd`. The trial cannot tell the two causes apart.

No session broke a rule of the run folder: each wrote only its own run folder, each side step wrote only its own folder, and both checks of A run in work came before any write.

## Assumptions

- README step 6 was replaced by a project setting that turns the marketplace plugin off, so that only the branch loads through `--plugin-dir`. Steps 7 and 8 were skipped.
- I delegated the grill questions after q1 of session 1 ("you decide"), to stay under the cap on runs. q2 and q3, the seam among them, are `by: delegated` with the recommended option.
- The change to the source file of a claim moved lines and kept the claims true, so that propose could go on to the clauses about the change folder. A change that made a claim false would test the `stopped` path of propose step 2. This trial did not run that path.
- The question of build session B was left open. Its "stop" answer would write nothing, so it was not sent.
- The explore of session 2 (`slug-max-length`) was left open at its q1. Its `run.yaml` still ends in `started`.

The trial repo stays in the scratchpad: `.../scratchpad/trial/slugkit`, with its origin at `.../scratchpad/trial/origin.git`.
