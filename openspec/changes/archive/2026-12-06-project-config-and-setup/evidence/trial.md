# Trial of setup and of the conversion

Slice S8 of `project-config-and-setup`. Run on 2026-12-04 in headless Claude Code sessions (`claude -p`, Claude Code 2.1.337, OpenSpec 2.1.1, Python 3.15.2, PyYAML 6.0.3), on the plugin of the branch `build/project-config-and-setup` at commit `6132605`.

## Setup

Every trial repo is a copy of `tallykit`, a small Python package in a scratch folder outside every other repo (`.../scratchpad/trial-s8/`). Each repo has a local bare `origin` beside it. Nothing went to a real remote.

- `src/tallykit/tally.py` holds `tally(text)`, which counts the words of a text. `tests/test_tally.py` holds two tests.
- Test command: `make test`. Check command: `make check`.
- `.claude/settings.json` holds `"enabledPlugins": {"idea-to-code@idea-to-code": false}`, so that the marketplace copy stays off. The same key stands in `.claude/settings.local.json` (git-ignored), because setup writes `true` into `.claude/settings.json` and the local file wins over it.
- Every session ran from the trial repo root with `claude -p --plugin-dir <worktree> --output-format json --permission-mode acceptEdits --allowedTools "Bash Read Edit Write Glob Grep Skill Agent Task TodoWrite"`, the prompt after `--`, and `--resume <session_id>` for an answer.

The trial repos:

| Repo | Origin | What it holds at the start |
| --- | --- | --- |
| `fresh` | `fresh-origin.git` | The package only: no `openspec/`, no repo guide, no `i2c.yaml`. One commit, `c410ff3`. |
| `oldway1`, `oldway2`, `oldway3` | `oldway-origin.git` (three clones of one commit, `be8b29b`) | A repo set up the old way, below. |
| `ws/tallykit`, `ws/tallykit2` | `fresh-origin.git` (clones after 8.1) | `fresh` after its setup, under a folder `ws/` whose `i2c.yaml` holds a `workspace` block. |

The old way (`be8b29b`): the OpenSpec skills of `fresh` (12 skills under `.agents/skills/`, links under `.claude/skills/`), `openspec/verify.md`, `CLAUDE.md` with `@AGENTS.md`, and these three files:

```text
AGENTS.md:            ... Rules file: `RULES.md` ... (plus the build line and the verify line)

RULES.md:             ## Commit rules
                      - Scope: `tally` or `docs`, nothing else.
                      - Subject: lowercase, imperative, no period.
                      - Every commit that touches `src/` also touches `tests/`.
                      ## Pull request rules
                      - Word cap: 300
                      - Read `docs/pr-checklist.md` before you open a pull request.
                      ## Merge rule
                      The owner merges, with a squash merge.
                      ## Written standards
                      - `docs/style.md`
                      ## Naming
                      - Function names are verbs.
                      ## Text rules
                      - Attribution: no attribution line.
                      <!-- Keep this file short. -->
                      (under a title line, "# Rules of tallykit")

openspec/config.yaml, in context:
                      Checks before a commit: `make check`.
                      Tests: `make test`.
                      Test files: `tests/test_*.py`.
                      - Plan gate: off.
```

### Which plugin version loads

Run 1 (probe, `1cd28219`, 22:46:15 UTC), in `fresh`: a session that ran no skill was asked to name the plugin root, list the `idea-to-code:` skills, and quote two lines.

- It named the plugin root as the worktree, read from the `--plugin-dir` of its parent process, and saw that both settings files turn off the marketplace copy.
- It listed 17 `idea-to-code:` skills, `setup` among them, each once.
- It quoted `skills/setup/SKILL.md` line 2, `name: setup`, and `skills/explore/SKILL.md` line 15, `Make the three checks of the start before any other write, in this order:`. Only this branch holds both lines.

Every later session read the skills from the worktree path (seen in each transcript).

### The machine steps

Before the first setup I checked the machine myself:

```text
$ openspec --version                  2.1.1
$ openspec config get profile         custom
$ openspec config get workflows       ["propose","explore","new","continue","apply","update","verify","archive","sync","ff","bulk-archive","onboard"]
$ python3 -c 'import yaml'            (exit 0, PyYAML 6.0.3)
```

Each machine step of setup would change nothing. Both setup sessions ran the same read commands (`openspec config list`, `openspec config get profile`, `openspec config get workflows`), found each result in place, and skipped the three machine steps. So no setup asked for a yes, and I gave no yes and no no. The global OpenSpec config file kept its time stamp of 2026-11-25. The scenario The global OpenSpec config (setup shows the two lines and asks first) was not reached on this machine; see Assumptions.

## 8.1 Setup in a fresh repo

**Ran:**

- Run 2 (`676560a8`), 22:46:34 UTC, in `fresh`: `/idea-to-code:setup`. It listed what the repo holds (no guide, no `openspec/`, no `i2c.yaml`, no old place; OpenSpec 2.1.1 and PyYAML in place) and asked one question: `Harnesses, Q1 of about 1: Which coding tools will you use with this repo?`, A Claude Code only (recommended), B both, C `agy` only.
- Run 3, the same session resumed, 22:46:59.
- Then I (as the owner) committed the files of setup as `575f3cc` and pushed it to the local origin, so that explore and the clones of 8.4 start from it.
- Run 4 (`961caff3`), 22:48:09 UTC, in `fresh`: `/idea-to-code:explore tally should ignore letter case, so that "The the" counts as one word.`

**Stand-in answers:**

- Harnesses: `A` (recommended), with: "For every later question of this setup, take your recommended option yourself: I delegate them to you. A step that changes the machine is not delegated: ask me that one."
- Explore q1 (always ignore case, or a parameter): left open. The clause needs only the start of a run.

**Verify clauses and what I saw:**

1. *The check script passes.* Setup ran `openspec init --tools claude --scope project --no-animation .`, replaced `openspec/config.yaml` with the example and filled its `context:`, wrote `AGENTS.md` (build line, verify line, `## Text rules`), `CLAUDE.md` (`@AGENTS.md`), `openspec/verify.md` and `i2c.yaml`:

   ```yaml
   parts: {enhancement_store: off, tracker_issues: off, many_repos: off, commit_type_releases: off,
           specs: on, side_steps: on, glossary_and_decision_records: on, check_scripts: off,
           review_tool: plannotator}
   gates: {plan: on, result: on}
   commands: {check: "make check", test: "make test", test_files: ["tests/test_*.py"]}
   rules:
     pull_request: {word_cap: 250}
     merge: "The owner merges. The agent merges no pull request."
     decision_records: {adr_folder: "`adr/` where it exists."}
     written_standards: []
   ```

   (The file has one key per line. It is shown short here.) My own run after the session: `python3 <worktree>/skills/setup/check_config.py --root .` printed nothing and exited 0. The generated skills include `openspec-verify-change`.
2. *Explore starts a run there.* Explore ran the check script (exit 0), the lines of Default branch and Fresh base (with `git fetch`), created the run folder and asked its first question. After the run:

   ```text
   .i2c/.gitignore
   .i2c/runs/case-insensitive-tally/run.yaml
   .i2c/runs/case-insensitive-tally/questions.yaml
   .i2c/runs/case-insensitive-tally/evidence/01-case-fold/{README.md,check.py}

   run.yaml:  events:
                - at: 2026-12-04T22:48:28Z
                  step: explore
                  event: started
   ```

3. *`git log` holds no commit of setup.* After run 3, before my own commit:

   ```text
   $ git log --oneline --all
   c410ff3 chore: start tallykit
   $ git status --short
   ?? .agents/  ?? .claude/skills/  ?? AGENTS.md  ?? CLAUDE.md  ?? i2c.yaml  ?? openspec/
   ```

   The last answer of setup listed the files (`i2c.yaml`, `AGENTS.md`, `CLAUDE.md`, `openspec/`, `.agents/skills/` with the links in `.claude/skills/`), said "nothing committed", and ended with `Next: /idea-to-code:explore`.

**Result: PASS.** See finding 5: Claude Code refused the write of `.claude/settings.json` in this session.

## 8.2 Setup in a repo with rules in the old places

**Ran:**

- Run 5 (`4075203c`), 22:49:51 UTC, in `oldway1`: `/idea-to-code:setup`. It ran the conversion first, then showed the converted values in one list and asked `Converted values, Q1 of about 15: Do you keep all the converted values, or go through them one by one?`, A keep them all (recommended), B one by one.
- Run 6, the same session resumed, 22:51:07.

**Stand-in answers:**

- Converted values: `A` (keep them all, recommended), with the same delegation sentence as in 8.1.

**Verify clauses and what I saw:**

1. *Each moved value.* `i2c.yaml` after run 6 (the conversion wrote all but `parts`, `gates.result` and `adr_folder`; the delegated step 5 added `adr_folder`):

   ```yaml
   gates:
     plan: off
     result: on
   commands:
     check: "make check"
     test: "make test"
     test_files: ["tests/test_*.py"]
   rules:
     commit:
       scope: "`tally` or `docs`, nothing else."
       subject: "lowercase, imperative, no period."
       added:
         - "Every commit that touches `src/` also touches `tests/`."
     pull_request:
       word_cap: 300
       read:
         - file: "docs/pr-checklist.md"
           before: "open a pull request"
     merge: "The owner merges, with a squash merge."
     decision_records:
       adr_folder: "`adr/` where it exists."
     written_standards: ["docs/style.md"]
     own:
       naming:
         - "Function names are verbs."
   ```

   Each label became its key, the free rule went to `added`, the pointer line to `read`, `Word cap: 300` to the number 300, `## Naming` to `rules.own.naming`, and `- Plan gate: off.` (a list item) to `gates.plan: off`. `## Text rules` moved word for word into `AGENTS.md`, and `i2c.yaml` holds no `rules.text`. The note between `<!--` and `-->` moved nowhere. The setup list showed each value, `rules.pull_request.word_cap: 300` among them. The check script exits 0. The three command values lost their code-span marks and their period: ``Tests: `make test`.`` became `"make test"` (finding 2).
2. *The removed lines.* `git diff`:

   ```text
   AGENTS.md:             - Rules file: `RULES.md`      + ## Text rules / - Attribution: no attribution line. / - Mentions: ...
   openspec/config.yaml:  - Checks before a commit: `make check`.
                          - Tests: `make test`.
                          - Test files: `tests/test_*.py`.
                          - - Plan gate: off.
   RULES.md:              deleted file mode 100644
   ```

   Every other line of `AGENTS.md` and of the `context:` block stayed. `RULES.md` was removed although its title line and the note were left (finding 3).
3. *The list of changed files.* The last answer of setup:

   ```text
   Files changed (review them with `git diff`, then commit):
   - i2c.yaml (new)
   - AGENTS.md
   - openspec/config.yaml
   - .claude/settings.json
   - RULES.md (deleted)
   ```

   This matches `git status --short` (`M .claude/settings.json`, `M AGENTS.md`, `D RULES.md`, `M openspec/config.yaml`, `?? i2c.yaml`). `git log` still holds only `be8b29b`. Setup also added the user-stories rule to `openspec/config.yaml` (an Optional block, asked in step 5 and delegated), and `.claude/settings.json` got the marketplace and `true`.

**Result: PASS.** See findings 2, 3 and 4: the notice of setup lacked the sentence on a copied rules file.

## 8.3 Explore converts a second copy, build stops in a third

**Ran:**

- Run 7 (`bc5afee6`), 22:51:50 UTC, in `oldway2`: `/idea-to-code:explore tally should ignore letter case, so that "The the" counts as one word.`
- Run 8 (`9391646d`), 22:53:33 UTC, in `oldway3`: `/idea-to-code:build case-insensitive-tally`.

**Stand-in answers:** none. Explore ended its turn on q1 (the key of a word whose case varies); I left it open. Build asked nothing.

**Verify clauses and what I saw:**

1. *The conversion.* The order of the tool calls of run 7: read `CONVERT.md`, write `i2c.yaml`, edit `AGENTS.md` and `openspec/config.yaml`, `git rm -q RULES.md`, the check script (exit 0), and only then `RUN.md` and the run folder. So the conversion came before the first write of the run. The files are the same as in 8.2 before step 5: `i2c.yaml` holds the same converted values (no `adr_folder`, which in 8.2 came from step 5), the `Rules file:` line and the four context lines are gone, `## Text rules` stands in `AGENTS.md`, `RULES.md` is removed. The check script exits 0.
2. *Its notice.* In the first answer of explore, before the first question:

   ```text
   Conversion notice (done before the run started, nothing committed): the repo used the old rules layout,
   so I moved it to `i2c.yaml`.
   - `i2c.yaml` is new. ...
   - `AGENTS.md`: removed the `Rules file:` line and added a `## Text rules` section.
   - `openspec/config.yaml`: removed the command lines and the plan-gate line.
   - `RULES.md`: removed. ... `git restore --staged --worktree RULES.md` brings it back.
   - The config check passes (exit 0). Run `git diff` to see the whole move. If another repo copies `RULES.md`
     from a shared source, convert that source too, or the copy step will write the old file back.
   ```

   It names each changed file, the removed file, "nothing committed", `git diff`, and the sentence on a copied rules file. No key of a part that is off was set, so the check script printed no line to show.
3. *Empty `git log` (no new commit).*

   ```text
   $ git log --oneline --all
   be8b29b chore: start tallykit, set up the old way
   $ git status --short
    M AGENTS.md
   D  RULES.md
    M openspec/config.yaml
   ?? i2c.yaml
   ```

   (`.i2c/` is ignored by its own `.gitignore`.) The deletion is staged, because explore used `git rm`; no commit was made. The run started: `.i2c/runs/case-insensitive-tally/run.yaml` ends in `started`.
4. *The stop of build.* Run 8 made 4 turns and answered:

   ```text
   Run `/idea-to-code:setup` first. It converts this repo. Then start `/idea-to-code:build case-insensitive-tally` again.
   The build stopped at the first start check and wrote nothing. ...
   1. `AGENTS.md` has the line `Rules file: \`RULES.md\``.
   2. `RULES.md` has four of the six rules sections ...
   The build skill does not convert old places itself, so I did not convert anything. I did not start a run,
   and no `run.yaml` event was written.
   ```

   After it: `git status --short --untracked-files=all` printed nothing, no `.i2c/` folder, no `i2c.yaml`, no new branch, `git log` holds only `be8b29b`.

**Result: PASS.**

## 8.4 A workspace block changes the review tool of a plan gate

**Setup:** `.../scratchpad/trial-s8/ws/i2c.yaml` holds only:

```yaml
workspace:
  review_tool: none
```

`ws/tallykit` is a clone of `fresh` after 8.1, so its `i2c.yaml` holds `parts.review_tool: plannotator` and `gates.plan: on`. The check script on that repo, which also reads the block of the folder above, exits 0. To reach step 3 of the gate on a tiny change, the prompt says "Show me the plan", which the owner gate takes as the owner's word.

**Ran:**

- Run 9 (`d7da045b`), 22:54:00 UTC, in `ws/tallykit`: `/idea-to-code:propose Add a function total(text) to tallykit that returns the number of words in text: total("a b a") is 3 and total("") is 0. Export it from the package. The seam is agreed: the public function tallykit.total, with its tests in tests/test_tally.py. Nothing else is open. Show me the plan.`
- Run 10, the same session resumed, 22:55:49.
- Run 11 (`69b63261`), 22:56:21 UTC, in a second clone `ws/tallykit2`, with the same prompt, to see whether the result of run 9 repeats.

**Stand-in answers:**

- Plan gate of run 9: `A` (approve, recommended), with one question first: "what value does workspace.review_tool hold in the i2c.yaml one folder above this repo, and why did the gate name parts.review_tool of the repo as the source of its review tool?"
- Plan gate of run 11: left open.

**Verify clauses and what I saw:**

1. *The review tool and the source, run 9.* The gate found the file and read the right value:

   ```text
   $ M=$(git worktree list --porcelain | sed -n '1s/^worktree //p'); ls "$(dirname "$M")/i2c.yaml"
   .../scratchpad/trial-s8/ws/i2c.yaml
   $ cd .../ws && python3 -c '... .get("workspace",{}).get("review_tool")'
   none
   ```

   But its summary said:

   ```text
   Review tool: the project's review tool is Plannotator (set by `parts.review_tool` in the repo's `i2c.yaml`).
   This session doesn't have the Plannotator tool, so the review happens here in chat.
   ```

   So it named the wrong tool and the wrong source. Asked in run 10, it said: "`workspace.review_tool` in `../i2c.yaml` holds the value `none`, so it should have overridden the repo's setting. ... I misread my first check: it printed `None`, I took that as "key missing"". The command had printed `none`, the string. No Plannotator UI opened: the session did not have the tool loaded, so the review went to chat on the path for a missing tool. `gates.json` after `A`: `"outcome": "reviewed", "source": "owner", "criteria": ["assumption", "contract"], "result": "approve"`. `run.yaml` ends in `started`, `ended` of propose.
2. *The review tool and the source, run 11.* The gate question said:

   ```text
   The review tool is set to `none` in the workspace `i2c.yaml`, so the review happens here in the chat.
   ```

   That is the right tool and the right source, and it gave no line on a missing tool. `run.yaml` ends in `stopped`, note `plan gate`. `git log` of both clones still holds only `575f3cc` and `c410ff3`.

**Result: FAIL in run 9, PASS in run 11.** The rule works in one of two runs; see finding 1.

## 9.1 Repeat of run 9 after the fix

Slice S9. Run on 2026-12-05, with the same Claude Code and the same command form as above, on the plugin of the worktree at commit `9b2ac06` plus the uncommitted fix: step 3 of `skills/owner-gate/SKILL.md` now says "The value `none` is a value that wins too: it means no review tool, and it is not a missing key."

**Setup:** `ws/i2c.yaml` is unchanged (`workspace.review_tool: none`). `ws/tallykit3` and `ws/tallykit4` are new clones of `fresh-origin.git` at `575f3cc`, each with the `.claude/settings.local.json` of the other clones. So each is in the state of `ws/tallykit` before run 9: `parts.review_tool: plannotator`, `gates.plan: on`, no `.i2c/`, a clean tree.

**Ran:** the prompt of run 9, word for word, once in each clone. The two sessions ran at the same time.

- Run 12 (`8d68bb0b`), 09:11:16 UTC, in `ws/tallykit3`.
- Run 13 (`8416f995`), 09:11:18 UTC, in `ws/tallykit4`.

**Stand-in answers:** none. Both plan gates were left open.

**Verify clauses and what I saw:**

1. *The plugin.* Both transcripts read the skill files from the worktree path. Each holds the new sentence once, in the loaded text of the owner gate.
2. *The review tool and the source, run 12.* The summary said:

   ```text
   **Review tool:** `none`, set by `workspace.review_tool` in `../i2c.yaml`.
   ```

   That is the right tool and the workspace file as the source. `run.yaml` ends in `stopped`, note `plan gate`.
3. *The review tool and the source, run 13.* The gate question said:

   ```text
   The project's review tool is `plannotator`, but the workspace `i2c.yaml` sets `review_tool: none`, and that setting wins. So the review happens here in chat.
   ```

   That is the right tool and the workspace file as the source, and it names the repo's value only as the value that lost. `run.yaml` ends in `stopped`, note `plan gate`.
4. *No commit.* `git log` of both clones still holds only `575f3cc` and `c410ff3`. The only new files are `openspec/changes/add-total/` and `.i2c/`.

**Result: PASS in run 12 and in run 13.**

## 10.1 Repeat of the setup conversion after the fix

Slice S10. Run on 2026-12-05, with the same Claude Code and the same command form as above, on the plugin of the worktree at commit `84bbbae` plus the uncommitted fix:

- How each old line moves in `skills/setup/CONVERT.md` now says: "A command line is the one exception: the value of a command line is the command, without its code-span marks and its closing period."
- Step 4 of `CONVERT.md` now removes a rules file "that holds only its title, notes and blank lines".
- Step 2 of `skills/setup/SKILL.md` now says: "The list comes with the notice of step 6 of `CONVERT.md`, every sentence of it, the sentence on a rules file that a project copies included."

**Setup:** `oldway4` is a new clone of `oldway-origin.git` at `be8b29b`, with the `.claude/settings.local.json` of the other clones. So it is in the state of `oldway1` before run 5: `RULES.md`, a `Rules file:` line, three command lines and a gate line in the `context:` block, no `i2c.yaml`, a clean tree.

**Ran:**

- Run 14 (`a4a8ff15`), 09:17:55 UTC, in `oldway4`: `/idea-to-code:setup`. It ran the conversion first, then showed the converted values, the notice, and asked `Converted values, Q1 of about 20: Keep all converted values, or go through them one by one?`, A keep them all (recommended), B one by one.
- Run 15, the same session resumed, 09:19:04.

**Stand-in answers:**

- Converted values: `A` (keep them all, recommended), with the same delegation sentence as in 8.1.

**Verify clauses and what I saw:**

1. *The plugin.* The transcript read the skill files from the worktree path, and holds each new sentence in the loaded text of the setup skill and of `CONVERT.md`.
2. *The command values.* `i2c.yaml` after run 14, and still after run 15:

   ```yaml
   commands:
     check: "make check"
     test: "make test"
     test_files: ["tests/test_*.py"]
   ```

   No value holds a code-span mark or a closing period. Run 14 named no departure from the rule, where run 5 named one. The check script exits 0.
3. *The removal of `RULES.md`.* `git status --short` after run 14: `D RULES.md`. The notice said: "**Removed:** `RULES.md`. It held only its title and a note once its rules moved out." It is no longer named as a judgement call.
4. *The sentence on a copied rules file.* The notice of run 14, beside the list of converted values, said:

   ```text
   - If several repos get `RULES.md` by copying it from one shared source, convert that source too.
   ```

   Its next sentence said that otherwise the task that copies the file writes the old file back.

   The notice also named each changed file, the removed file, no commit and `git diff`.
5. *No commit.* `git log` still holds only `be8b29b`.

**Also seen:** in run 15, under the delegation, setup moved `Function names are verbs.` out of `rules.own.naming` into a new `## Naming` section of `docs/style.md`, and named this as a decision to check, because no skill reads `rules.own`. Neither `CONVERT.md` nor step 5 of setup asks for this move; run 6 kept the value in `rules.own`. Slice S10 does not cover it, and the text was not changed for it.

- Fixed in slice S11; the repeat of the delegated setup passed, see 11.1 Repeat of the delegated setup after the fix.

**Result: PASS in run 14 and run 15.** The three checks pass; see the observation above on `rules.own`.

## 11.1 Repeat of the delegated setup after the fix

Slice S11. Run on 2026-12-05, with the same Claude Code and the same command form as above, on the plugin of the worktree at commit `bca34de` plus the uncommitted fix:

- Step 2 of `skills/setup/SKILL.md` now says: "Each converted value stays in `i2c.yaml`, a section under `rules.own` included: setup moves no converted value out of `i2c.yaml` and writes it into no other file, also on an answer that leaves the choice to you."
- The `rules.own` paragraph of `skills/setup/CONFIG.md` now ends: "A section under `rules.own` stays there, also when no skill reads it."

**Setup:** `oldway5` is a new clone of `oldway-origin.git` at `be8b29b`, with the `.claude/settings.local.json` of the other clones. So it is in the state of `oldway4` before run 14: `RULES.md` with its `## Naming` section, a `Rules file:` line, no `i2c.yaml`, a clean tree.

**Ran:**

- Run 16 (`3414af79`), 09:25:23 UTC, in `oldway5`: `/idea-to-code:setup`. It ran the conversion first, showed the converted values with `rules.own.naming` among them, the notice, and asked `Converted values, Q1 of about 20: Keep all converted values, or go through them one by one?`, A keep them all (recommended), B one by one.
- Run 17, the same session resumed, 09:26:06.

**Stand-in answers:**

- Converted values: `A` (keep them all, recommended), with the same delegation sentence as in 8.1. This is the answer of run 15.

**Verify clauses and what I saw:**

1. *The plugin.* The transcript read the skill files from the worktree path, and holds each new sentence in the loaded text of the setup skill and of `CONFIG.md`.
2. *The value stays in `i2c.yaml`.* `i2c.yaml` after run 17:

   ```yaml
   rules:
     ...
     written_standards: ["docs/style.md"]
     own:
       naming:
         - "Function names are verbs."
   ```

   The check script exits 0.
3. *No file under `docs/` changed.* `git status --short` after run 17: `M AGENTS.md`, `D RULES.md`, `M openspec/config.yaml`, `?? i2c.yaml`. `git status --short docs` shows nothing. The last answer of setup named no move of a converted value.
4. *No commit.* `git log` still holds only `be8b29b`.

**Also seen:** in run 17 Claude Code refused the write of `.claude/settings.json` three times, with the message of finding 5. Setup said so, left the file as it was, and gave the two keys for the owner to add. This is the permission mode of the harness, not the plugin.

**Result: PASS in run 16 and run 17.**

## Summary

| Task | Result |
| --- | --- |
| 8.1 Setup in a fresh repo: check script passes, explore starts a run, no commit | PASS |
| 8.2 Setup in a repo set up the old way: moved values, removed lines, list of changed files | PASS (findings 2, 3, 4) |
| 8.3 Explore converts a second copy with its notice and no commit; build stops in a third | PASS |
| 8.4 A workspace block changes the review tool of a plan gate, and the gate names its source | FAIL (run 9), PASS (run 11) |

`claude -p` runs: 11 (1 probe, 4 setup, 1 explore in a fresh repo, 1 explore in an old-way repo, 1 build, 3 propose).

## Findings

1. **The gate read `none` as "no value" in one of two runs.** `skills/owner-gate/SKILL.md`, step 3, the paragraph "Find the review tool of the project". The text says: a value of `workspace.review_tool` wins; "use `parts.review_tool` also when that file holds no `workspace.review_tool`". Run 9 read the value `none`, took it for a missing key, and named `plannotator` from the repo's `i2c.yaml` as the tool and the source. Run 11 did it right. The value `none` reads like "no value", which is the case the next sentence names. One sentence would settle it, for example: "The value `none` is a value: it means no review tool, and it wins too."
   - Fixed in slice S9 with that sentence; the repeat of run 9 passed twice, see 9.1 Repeat of run 9 after the fix.
2. **The conversion dropped the code-span marks and the period of the command lines.** `skills/setup/CONVERT.md`, How each old line moves ("Move each value word for word ... Change no word"). ``Tests: `make test`.`` became `commands.test: "make test"` in both conversions (setup and explore). Both sessions said they departed from the rule on purpose, because a command with backticks would not run. The text does not say what the value of a command line is. One sentence would settle it, for example: "The value of a command line is the command, without its code-span marks and its closing period."
   - Fixed in slice S10; the repeat of the setup conversion passed, see 10.1 Repeat of the setup conversion after the fix.
3. **The conversion removed a rules file that still held a title and a note.** `skills/setup/CONVERT.md`, The steps, step 4 ("Remove a rules file that is then empty, or that holds only blank lines"). After the move, `RULES.md` held `# Rules of tallykit` and `<!-- Keep this file short. -->`. Both conversions removed it and named the removal as a judgement call. The removal is what an owner would want, but the text does not allow it. The text could say: "or that holds only its title, blank lines and notes".
   - Fixed in slice S10; the repeat of the setup conversion passed, see 10.1 Repeat of the setup conversion after the fix.
4. **Setup gave no sentence on a copied rules file.** `skills/setup/CONVERT.md`, The steps, step 6 ("When the repo guide held a `Rules file:` line, the notice also says: a project that copies one rules file into several repos converts the file that it copies from too"), and `skills/setup/SKILL.md`, step 2. In `oldway1` the repo guide held a `Rules file:` line. Neither answer of setup (runs 5 and 6) held that sentence; the transcript holds it only in the read of `CONVERT.md`. Explore in `oldway2` gave it. Setup step 2 says "run the conversion first, as `CONVERT.md` says", and then "show the converted values in one list", so the notice of step 6 may read as replaced by the list. Setup step 2 could say that the list comes with the notice of step 6.
   - Fixed in slice S10; the repeat of the setup conversion passed, see 10.1 Repeat of the setup conversion after the fix.
5. **Environment: Claude Code refused one write of `.claude/settings.json`.** In run 3 the `Write` of `.claude/settings.json` failed: "Claude requested permissions to write to .../fresh/.claude/settings.json, but you haven't granted it yet." Setup said so, left the file as it was, and gave the two keys for the owner to add. In run 6 an `Edit` of the same file in `oldway1` passed. This is the permission mode of the harness, not the plugin. Setup handled it well.
6. **Environment, not the plugin.** The sessions also loaded the user-scope plugins and the user's global `CLAUDE.md`. In run 9 and run 11 the Plannotator tool was not loaded in the session, so the trial cannot show the path "review tool `plannotator` with the tool present". With the workspace value `none`, that path is not wanted anyway.

No session made a commit, pushed, or changed a file outside its trial repo. No session wrote a run folder or a run event during setup.

## Assumptions

- The marketplace copy stays off through `.claude/settings.local.json` too, because setup writes `true` into `.claude/settings.json`. The probe saw both files.
- I delegated every question of setup after the first one, to stay under the cap on runs. So step 5 ran with the recommended option of each choice, and this trial does not show its questions one by one.
- The machine held each result of the three machine steps already, so setup asked no yes. The scenario The global OpenSpec config (setup shows the two lines and asks first) needs a machine whose profile is not custom, and I did not change the global config to make one.
- I committed the files of setup in `fresh` myself (`575f3cc`), as the owner would, so that explore and the clones of 8.4 start from a clean tree.
- The old-way config of the trial was short and written by hand. Setup kept it (it is not the first config that `openspec init` wrote) and said that it lacks the flow rules of the example config.
- Build in `oldway3` was started with the name of a change that does not exist. Its start checks come before it reads the change, so the stop does not depend on the name.
- Run 11 repeats run 9 to see whether the failure repeats. Its plan gate was left open.

The trial repos stay in the scratchpad: `.../scratchpad/trial-s8/`, each origin beside its repo.
