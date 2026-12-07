## Findings: existing designs, ledger and plugin facts (read only, no files changed)

### 1. Rules a ledger tool must keep

**Location and moves**
- Run ledger starts at `.i2c/runs/<name>/questions.yaml`. (`openspec/specs/question-ledger/spec.md:9-14`; `skills/grilling/LEDGER.md:7`; `skills/grilling/RUN.md:21, 28-31`)
- Propose moves it to `openspec/changes/<change>/questions.yaml`, then the run folder holds none. (spec.md:16-19; `skills/propose/SKILL.md:36`, which runs before the check in step 8)
- Propose reads the ledger in any session. With several run folders holding a ledger, it asks the owner. (spec.md:43-52)
- Run folder ignores itself: `.i2c/.gitignore` holds `*`. (`openspec/specs/run-folder/spec.md:25-31`; `RUN.md:19`)
- Main checkout root comes from the first `git worktree list --porcelain` line. (`RUN.md:14-19`)

**Entry shape** (`LEDGER.md:11-46`)
- Top level: `idea`, `idea_history`, `claims`, `entries`.
- `phase` is explore, propose, build or verify. `scope` is product, architecture, program-design or flow. The design (`maintainer/designs/question-ledger.md:92`) names only explore and propose.
- `kind` is question or choice. `status` is open, settled, dropped or replaced.
- Other fields: `opened_by`, `replaces`, `asked`, `question`, `options`, `recommended`, `reason`, `predicted_answer` (questions only), `predicted_outcome`, `answer` {`choice`, `text`, `by`, `rule`, `at`}, `thoughts`, `evidence`, `leads_to` (adr, glossary, guide, idea, none), `observed` (held, missed, not-seen).
- `answer.by` is owner, delegated, agent or rule. `rule` is required when `by: rule`.

**Claims** (`LEDGER.md:52-72`)
- Each claim has `claim`, `mark` (true, false, open), `source` and `read_at` (short commit).
- Staleness check: `git ls-files --error-unmatch -- <file>`, then `git diff --quiet <read_at> -- <file>`. An untracked or ignored file has to be looked up again on every check.
- A changed mark stops propose before it writes (spec.md:54-68).

**Append-only and ordering**
- No entry is deleted. A replacement is a new entry with `replaces`, and the old one becomes `replaced`. A pointless question becomes `dropped`. (`LEDGER.md:102-104`; design lines 83-85)
- Entry and predictions are written before the question is shown. Predictions are written before the answer. (`LEDGER.md:83`; `LEDGER.md:88-89`)
- Build and verify add an entry only when an owner answer changes what an entry settled. (`LEDGER.md:106-110`)

**Encoding**
- Text values are double-quoted, with `\"` for an inner quote. Timestamps come from `date -u +%Y-%m-%dT%H:%M:%SZ`. The file must parse after each write. (`LEDGER.md:48-50`)

**Run folder** (`RUN.md:39-57`, run-folder spec.md:41-55)
- `run.yaml` holds `name`, `created` and `events`, an append-only list of `started`, `ended` or `stopped` events with a `note`.
- The last event decides "a run in work": an owner question is needed when it is `started`. (`RUN.md:59-66`; run-folder spec.md:57-67)
- Side-step evidence folders are `evidence/<nn>-<name>/`, and entries use paths relative to the ledger folder. (`RUN.md:68-83`; question-ledger spec.md:36-41)
- No step command deletes a run folder. (run-folder spec.md:99-104)

### 2. What the designs plan for logging

**Question-ledger design** (`maintainer/designs/question-ledger.md`)
- Capture (built, per its own build-state section, lines 166-190). Improve step (second version, lines 192-240):
  - A command, for example `/idea-to-code:improve`, runs only when the owner starts it (decision 6, line 58).
  - It reads ledgers, `gates.json` comments, the build report answer records, verify findings and the improvement record.
  - The agent judges duplicates itself, with no similarity tool (lines 202-203).
  - The improvement record is YAML with `problems` and `attempts`, each attempt carrying `predicted`, `observed` and `where: {model, plugin}` (lines 220-234).
- Open points (lines 244-263): command name, record name and home, where accepted rules land in PR-only repos, whether propose may run in a fresh session, and when gates and verify write to the ledger.
- Stale in places: the header says "Nothing is built" (line 3). Lines 74-75 put the ledger in `openspec/explore/<name>/`, which the spec and `LEDGER.md` replaced with the run folder. Line 262 asks whether propose may run in a fresh session, which spec.md:43-52 already answers yes.

**Capture-system design** (`docs/design/capture-system.md`)
- A log with one append-only record per input (lines 67-82). Fields: `type` (decision, want, like, correction, fact), `words`, `by`, `source`, `about`, `status` (recorded, grouped, became an output, set aside), `output`.
- In-loop capture (lines 91-111): skill text for asked inputs. For unasked inputs, a hook on every owner message runs a small model, plus hooks before compaction and at session end.
- Out-of-loop capture (lines 113-132) reads PR comments, annotations, gates, the code review, verify findings and reverts.
- Grouping (lines 139-153): a search tool by meaning, words and files, plus a hook that adds hits to the session as context. Thresholds are one occurrence, two similar, or an owner "always" or "never".
- Open questions (lines 300-304): where the log lives and whether it is committed; the decision-record header; where rules live; how often capture may ask; whether the improve command stays.
- Not built: log, search tool, hooks, delivery, audit skill (lines 280-282). It rests on four unproven assumptions (lines 290-294).

**Fit (inferred):** a tool would serve three slots. It appends and validates the ledger, which exists as prose rules today. It is the search tool the grouping section asks for. It writes the improvement record. The log and the ledger overlap, and see conflict 4a.

### 3. Runtime and shipping

- **Shipped scripts:** the only executable in `skills/` is `skills/diagnosing-bugs/scripts/hitl-loop.template.sh`. Python lives in `maintainer/` (`check_tree.py`, `check_page.py`, tests), which is repo tooling, not plugin content.
- **Imports:** the maintainer imports I saw are stdlib only. The listing was cut at 40 lines, so test files were not fully checked. No `yaml` import appeared.
- **YAML:** `python3 -c 'import sys, yaml; yaml.safe_load(...)'` is named in `LEDGER.md:50` and `RUN.md:57`. README mentions python3 only for unittest (`README.md:377`). Neither README nor the plugin manifests state a PyYAML need. The planned `check_config.py` would make that need explicit (`project-config-and-setup/design.md:98, 160`).
- **Manifests:** `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json` are identical in metadata, version 0.2.0 (both files). Neither declares `hooks`, `bin` or `mcpServers`. No `hooks/` folder exists.
- **Claude Code** (code.claude.com/docs/en/plugins-reference): `bin/` files are on the Bash tool's PATH while the plugin is enabled. claude.ai and Cowork do not install plugins with that directory. Hooks load from `hooks/hooks.json`, or from a manifest `hooks` key (path or inline). A hooks file needs a top-level `"hooks"` wrapper. Commands use `${CLAUDE_PLUGIN_ROOT}`, which changes on update, so state must not live there. `${CLAUDE_PLUGIN_DATA}` persists per user, not per repo. The event list was not fetched.
- **Antigravity** (antigravity.google/docs/build-plugins.md; search results): `hooks.json` at plugin root. Events named: SessionStart, PreInvocation, PostInvocation, PreToolUse, PostToolUse, Stop. No per-message event is named. No `bin/` documented; `scripts/` is "optional helper scripts" with no PATH claim. Unknown: whether agy adds any plugin folder to PATH. A forum post says hooks run in the CLI only; that is one user's report, not official.
- **Installability (inferred):** a single Python script under `skills/` or `bin/` would need the python3 and yaml stated need, and `bin/` is unavailable on claude.ai and Cowork.

### 4. Conflicts and overlaps

a. **Two schemas for one thing.** Ledger entries (`kind`, `status` open/settled/dropped/replaced) and capture records (`type`, `status` recorded/grouped/output/set aside) overlap. Decide whether one store serves both.

b. **Hooks versus harness-support.** `openspec/specs/harness-support/spec.md:52-54` bars requiring a session-start hook. Capture needs per-message and pre-compaction hooks (capture-system lines 107-108). The agy event list has no per-message event (see Antigravity above). Unknown: whether agy can meet the capture design.

c. **Log location.** `.i2c/` is gitignored (run-folder spec.md:25-31). Capture Q1 asks whether the log is committed. `project-config` makes `i2c.yaml` committed, and "no personal layer" is out of scope there. Personal likes are unresolved (capture-system line 230).

d. **Who writes observed.** Design line 201: the improve step fills `observed`, with the owner. `LEDGER.md:45`: a later review of the change fills it. Two owners for one field.

e. **Improve-only versus hooks.** Design decision 6 (line 58): improve runs only on command. Capture-system lines 146-151: a hook runs search on each new record. Its open question 5 (line 304) is unresolved.

f. **Duplicate detection.** Question-ledger design lines 202-203 says the agent judges duplicates. Capture-system lines 151-153 replaces that with a similarity tool. Only capture-system's version is a design decision, and it is not built.

g. **Phase vocabulary.** The design says explore or propose (`question-ledger.md:92`). `LEDGER.md:22` adds build and verify. The build-and-verify rule (`LEDGER.md:106-110`) depends on the extension.

h. **Predicted-outcome field.** The capture-system `predicted` field lives on rules (line 219), while the ledger keeps predictions per entry. Unclear which one the improvement record reads.

i. **Unbuilt setup layer.** `project-config-and-setup` adds `skills/setup/check_config.py`, a Python checker for `i2c.yaml`. A ledger tool would be a second Python script with the same yaml need. Not verified whether its tasks.md has begun.

j. **Ledger open point.** An explore that ends with no change leaves an uncommitted ledger that the next build reports as unrelated (design lines 253-254). It is still open.Raw command output of this side step is not kept in the repo: it held local paths and private data.
