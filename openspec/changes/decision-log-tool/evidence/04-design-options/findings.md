## Decision-log tool: three designs

Facts checked in the repo (main branch): `skills/grilling/LEDGER.md` (form, quoting rule, claims check, "Nothing is deleted", build/verify rule), `skills/grilling/RUN.md` (run folder, `run.yaml` events with the same hand-written-YAML rule), `docs/design/capture-system.md` (log record fields, open questions 1 and 5), `openspec/specs/harness-support/spec.md` (no required session-start hook), `skills/owner-gate/SKILL.md:28` (Plannotator is optional, "not part of this plugin"), and `openspec/changes/project-config-and-setup/design.md:98-104`. That design is the precedent for shipping a script: `skills/setup/check_config.py`, "one file for python3, with a YAML parser as its only need beyond the standard library", run by its path in the plugin folder, with exits 0/1/2. Its tasks 1.1 and 1.2 are still unchecked. PyYAML 6.0.3 is on this machine.

### Design A: `ledger` CLI over the existing questions.yaml

**What it is.** One Python file, `skills/grilling/ledger.py`. It runs by path, as check_config.py does (`bin/` is not documented for agy and does not install on claude.ai or Cowork). It becomes the only writer of `questions.yaml`, and the skill text tells the agent to call it and never to edit the file.

**Commands** (each prints JSON or the text to show):
- `init --run <name>` creates the ledger with `idea`.
- `claim add` and `claims check` run the two git commands from LEDGER.md and rewrite the mark, `source` and `read_at`. Their output lists the changed marks.
- `ask --id q3 --phase --scope --question --option a=... --recommended a --reason --predicted-answer --predicted-outcome [--opened-by] [--replaces]` writes the open entry and only then prints the question. It refuses when either prediction is missing. `--format chat` gives the grilling template. `--format inbox` gives a `:::question` block built from the same fields, with choices in their natural order and `Recommended: <label>` on its own line after them.
- `choice` writes `kind: choice` with `by: agent` or `by: rule --rule <file>`.
- `answer q3 --choice b|other [--text] --by owner|delegated` takes `at` from the clock and sets `settled`. It refuses a second answer.
- `drop`, and `replace` (a new entry with `replaces`, the old one set to `replaced`).
- `check` and `render` (the end-of-grill list).
- `link q3 --message msg_… [--key q-…]` and `pull` (see Plannotator below).

**Data.** Same file, location, move-at-propose and archive as today. It adds one optional field per entry: `asked_in: {via: chat|inbox, message: "msg_…", key: "q-…"}`. Every write goes through `yaml.safe_dump` with forced double-quoted strings, a temp file plus rename, and an `fcntl` lock.

**Fit.** It carries out the question-ledger spec as it stands. The spec delta is one requirement: "entries are written by the ledger tool". LEDGER.md keeps the form as reference and swaps its writing prose for commands. It serves the capture log as the writer of the `decision` type only. The log's other types come later.

**Plannotator.** Optional. `ask --format inbox` gives the block, and the agent sends it with its own Inbox tool, or the tool calls `plannotator inbox call send_message` with `idempotency_key = <ledger path>#<id>`. The tool keeps the `message_id`. It does not recompute the key, because the key is a hash of the prompt text. `pull` runs `plannotator inbox call read_thread '{"message_id":…,"format":"full"}'`, matches each question by its stored key (or by prompt on the first pull), and fills `answer`:
- a `selected` label maps back to its letter;
- a note, "Other" or a text answer gives `choice: other` with the words in `text`;
- a skip leaves the entry open.

Without Plannotator (agy, or Inbox off), `ask --format chat` and a manual `answer` work the same way.

**Checks.**
- Enums, required keys, unique ids, and that `opened_by` and `replaces` name ids that exist.
- A replaced entry has a successor.
- Allowed moves: open to settled, dropped or replaced, and nothing else.
- `answer.at` is not earlier than `asked`.
- Predictions are present unless the entry is `phase: build|verify` with `replaces`.
- `rule` is present when `by: rule`.
- Claims are fresh.
- `check --legacy` gives warnings, not failures, for the 10 old ledgers with no `evidence` key and for the recall-policy-test form.

**Cost.** About one script of medium size plus tests, one spec delta, and LEDGER.md and SKILL.md edits. It shares PyYAML with check_config, so there is no new dependency. **Weak point:** in a gitignored run folder, append-only holds only by the API. Nothing can prove that an answer was never edited, because the agent can still open the file.

### Design B: append-only event log, with the ledger as a view (the first part of the capture log)

**What it is.** The same kind of CLI, but the stored truth is JSONL: one line per event (`claim`, `ask`, `answer`, `drop`, `replace`, `idea`), each with `seq`, `at`, `by` and `type`. Today's types are `decision` (question or choice). Later types (`want`, `like`, `correction`, `fact`) fit without a schema break. `questions.yaml` becomes a rendered view (`ledger render --yaml`), or retires.

**Commands.** The ones in A, plus `fold` (current state), `search --words … --files …`, and `export` for propose.

**Data.** `.i2c/runs/<name>/log.jsonl`, moved by propose like the ledger. The capture system's repo-wide log and its committed-or-not question stay open, but B is the first thing that question would bind. Plannotator keeps its own Inbox the same way (per-project JSONL `{at,id,kind,record,seq,v}`), so the shape is proven in practice. That proves nothing about fit here.

**Fit.** This is decision 14 of capture-system ("one record per input, in one append-only log") built for decisions first. Append-only is structural: an answer is a new line, and a change of mind is a `replace` event. `observed` (the improve or review step) becomes an event too, which settles conflict 4d by allowing both writers, each with an attribution.

**Plannotator** works as in A. A `pull` writes `answer` events with `source: inbox/<msg>/<key>`.

**Checks** are those of A over the fold, plus a seq gap and order check (an `ask` event comes before its `answer`, so the prediction order becomes visible in the data, not just claimed).

**Cost.** Much higher:
- the question-ledger spec, LEDGER.md, propose's move and check steps, and the archive form all change;
- the 18 existing ledgers stay in the old form and need a reader or a one-way import;
- an owner who reads an archived change reads a view, not the record;
- it decides capture-system open question 1 early.

### Design C: MCP server exposing the ledger operations

**What it is.** A stdio MCP server declared in the plugin manifests (`mcpServers`, absent in both today). It has tools such as `ledger_ask`, `ledger_answer`, `ledger_claims_check` and `ledger_pull`, with typed input schemas, on the A or B store.

**Gain.** The harness validates arguments, so there is no shell quoting of long question text. Today that quoting is a real cause of the python-heredoc writes: 51 sessions show it.

**Cost and risk.**
- A server process and its lifecycle, a manifest change in two harnesses, and no fallback when it fails to start.
- agy plugin MCP support was not checked by the gatherers.
- harness-support bars requiring a session-start hook. A required server is a near relative of that.
- It still needs the A core for tests and for agy without MCP, so it is an extra layer, not an alternative.

Verdict: do it later as a thin adapter, if at all.

(Baseline considered and rejected: a `check` command only, with skill text still writing the YAML. It would catch the parse and quote failures, but it fixes neither drift, nor the copy from the Inbox, nor the prediction order.)

### Recommendation

**Build A, but name its commands and records after the capture vocabulary, so that B can come later under the same CLI.**

**Why.** All four pains seen today happen at the write and the copy, not at storage:
- the ad-hoc python write;
- the copy from the Inbox;
- drift between Inbox text and entry, gone because both are rendered from one entry;
- predictions before the question, because `ask` refuses without them and prints only after the write.

A fixes all four and keeps every rule and archive readable. It shares the runtime precedent of check_config.py and decides no open capture question.

**Pushback on "generic".** A generic log now (B) would build the capture system's storage before its four unproven assumptions are tested, and before anyone decides where the log lives. The more generic step that pays now is cheap: let the same script write `run.yaml` events (`ledger event started|ended|stopped --note`). Those have the same hand-YAML rule and the same risk.

**Cost of the weak point.** A gives up a provable append-only record in the run folder. If the owner wants that proof, B is the answer, not more checks in A.

**Not verified; prototype before propose:**
1. Whether `send_message` returns question keys in `actions`. Otherwise `pull` must match on prompt once.
2. The exact form of `selected` (label text with or without the `- why` part).
3. That `picked_at` is the right source for `answer.at`.

Re-verify the field names after a Plannotator upgrade: the plugin is 0.28.x and the CLI is 0.29.17.

### Test seams

1. **Store:** load, append and atomic write over a dict. Unit tests on fixture ledgers (round trip, lock, refusing a second answer).
2. **Validator:** a pure function from the ledger to findings. One fixture per rule, plus legacy fixtures copied from the archived form (scrubbed).
3. **Renderer:** entry to chat template and entry to `:::question` block. Golden files. These carry the no-drift guarantee.
4. **Clock and git:** an injected clock (an env var such as `I2C_NOW`) and a temp git repo for `claims check` (tracked unchanged, tracked changed, untracked, missing `read_at`).
5. **Inbox adapter:** a subprocess boundary. Tests put a fake `plannotator` first on PATH that returns recorded JSON, written by hand. Never use `evidence/02-plannotator-answers/rt-full.json` or `export-sample.md`, which hold the owner's Inbox text. Cases: answered, other or note, text, skipped, superseded, exit 1 with no Inbox.
6. **CLI:** a command-level test file, `maintainer/test_ledger.py`, that runs the script and reads exit codes and output, as planned for `test_check_config.py`.

### Open decisions for the owner

1. **Scope of the first change.**
   - (a) Ledger only (A).
   - (b) Ledger plus `run.yaml` events.
   - (c) The event log, as the first part of capture (B).

   Recommended: b.
2. **Who sends to the Inbox.**
   - (a) The agent sends with its Inbox tool and runs `ledger link`.
   - (b) `ledger ask --send` calls the plannotator CLI itself, with an idempotency key.
   - (c) Both, with (a) as the default.

   Recommended: c. With (b) there is no copy at all, but the tool then writes to the owner's Inbox, which the owner's Inbox rule treats as the agent's deliberate act.
3. **Runtime.**
   - (a) python3 plus PyYAML, the same need as check_config.
   - (b) stdlib only, by writing the restricted YAML subset by hand.
   - (c) Store JSON and drop YAML.

   Recommended: a.
4. **Old ledgers.**
   - (a) Leave them. `check --legacy` warns.
   - (b) Normalize a file on its first tool write (it loses block scalars and single quotes).
   - (c) Migrate all open ones now.

   Recommended: a, plus b for open changes only.
5. **Strictness on predictions.**
   - (a) Refuse `ask` without both predictions. `none` is allowed only for the outcome, as LEDGER says.
   - (b) Allow an explicit `--no-prediction "<why>"` that is recorded.

   Today 34 entries lack one, and one says "none written".
6. **Hard rule.** Should a ledger edit outside the tool fail the check?
   - (a) No, the skill text alone forbids it.
   - (b) Yes: record a hash of the file after each write and check it.

   Option b gives some of B's tamper evidence at small cost.
7. **Home of the script.**
   - (a) `skills/grilling/ledger.py`.
   - (b) A new skill folder, `skills/ledger/`, which a runbook learn step could also load later.
Raw command output of this side step is not kept in the repo: it held local paths and private data.
