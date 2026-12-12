# How the ledger is used in real runs

Method: parsed 19 ledgers (2 run-folder ledgers, 17 archived or evidence ledgers), 13 run.yaml files, 7 Inbox saves, 19 session transcripts plus about 106 sub-agent transcripts (587 tool calls that touch `ledger.py`), and GitHub issues #21, #26, #34, #35, #36, #53. Per-ledger table: `inventory.csv` in this folder (its `events` column is 0 for archived changes because they hold no run.yaml). Transcript counts are lower bounds: many calls sit in shell scripts and loops written once and run many times.

## 1. Inventory

Totals over 19 ledgers: 656 entries, about 1 MB of YAML in total (the newest ledger, `build-tests-and-docs`, holds 73 entries in 116 KB, about 1.6 KB an entry, 22 keys each even when most are null).

| Ledger | KB | Entries | Claims | Open/Settled/Dropped/Replaced | Doubt | Critical | Owner answers with a why | Owner/Agent answers |
|---|---|---|---|---|---|---|---|---|
| run: build-tests-and-docs | 116 | 73 | 15 | 0/70/1/2 | 5 | 4 | 25 | 25/47 |
| run: runbook-road | 42 | 30 | 21 | 0/30/0/0 | 0 | 0 | 12 | 20/10 |
| archived idea-seams-and-program-design | 112 | 64 | 26 | 0/63/0/1 | 6 | 0 | 29 | 34/29 |
| archived idea-stages-and-ledger | 97 | 53 | 34 | 0/46/5/2 | 0 | 0 | 22 | 27/26 |
| archived config-form | 85 | 41 | 48 | 0/40/0/1 | 0 | 0 | 18 | 14/27 |
| archived run-ladder | 78 | 55 | 32 | 0/47/5/3 | 0 | 0 | 34 | 10/45 |
| archived run-ladder evidence/07 plan | 70 | 39 | 18 | 0/35/0/4 | 0 | 0 | 23 | 16/23 |
| archived project-config-and-setup | 56 | 36 | 38 | 0/33/0/3 | 0 | 0 | 0 | 17/19 |
| archived chief-of-staff | 53 | 34 | 24 | 0/32/2/0 | 0 | 0 | 1 | 8/26 |
| 10 older archived changes (see csv) | 16 to 47 | 12 to 37 | 0 to 36 | settled except 8 drops, 18 replaced | 0 | 0 | 0 to 14 | mixed |

Events: 268 in the 13 run.yaml files (129 started, 99 stopped, 40 ended); the biggest is run-ladder with 76 events (13.7 KB). run.yaml is not archived with the change, so the event history of old runs lives only in the run folder. `build-tests-and-docs` has 73 entries but 1 event: event writing is skipped in some runs. Autonomy is stored in run.yaml in 1 of 13 runs.

Fields populated across all 656 entries:

| Field | Filled |
|---|---|
| reason, recommended | 655, 651 |
| predicted_outcome | 632 |
| predicted_answer | 321 (questions only) |
| cons, pros | 202, 122 |
| thoughts | 177 |
| background | 124 |
| stakes | 65 |
| holds_up | 59 |
| evidence | 52 |
| stopped | 16 |
| doubt | 11 |
| kept, observed | 0, 0 |
| leads_to other than `none` | 12 (5 idea, 4 glossary, 3 adr) |

Second-look marks are in no saved ledger (a mark is cleared on keep or replace, so that says little). Critical marks exist in one ledger (4).

## 2. Command use

Unique commands seen in transcripts (a script counts once):

| Command | Count | Command | Count |
|---|---|---|---|
| event | 126 | place | 21 |
| ask | 75 | init | 15 |
| check | 71 | replace | 15 |
| choice | 57 | pull | 10 |
| answer | 41 | idea | 8 |
| claim add | 37 | cards | 5 |
| claim update | 34 | autonomy set | 2 |
| autonomy show | 34 | drop | 2 |
| settled | 34 | lint | 28 |
| claims check | 23 | | |

Never or almost never called: `doubt` (no clear call, doubts are set through `choice`), `keep` (no clear call), `critical add` and `critical drop` (only in the last two runs), `decisions` (run by the write stage and printed again by `critical`), `rename`. `cards` is rare because agents wrote richer Inbox messages by hand (issue #26: "No session used it: agents printed the block, wrote one richer message by hand, and typed each answer back"). `pull` is rare: answers mostly arrive as chat text and the agent types them in with `answer`.

## 3. Errors and friction

Hard refusals are few: 5 of about 430 Bash calls returned exit 1 or 2. Most pain sits outside the exit codes.

Refusals and causes:
- `replace` or `ask` refused for a missing predicted answer or `--by`, 4 times. Quote: "replace needs the predicted answer (only a replacing entry in build or verify may hold none)". Agents learn the form by failing it.
- `place` and `drop` on the wrong status, 3 times: "entry q9 is settled: only an open entry is placed".
- Exit 2 "no run folder" (this run, `event` before the folder existed). A review of the 0.7 line found the cause: "ledger commands take the change folder and `event` takes the run folder. An agent can pass the home-folder run folder and get exit 2".
- `check` on ledgers made before a schema step: 31 "type None is not accepted", 4 "answer by None is not one of owner, delegated, agent, rule", 1 "orphan: entry q6 is replaced and no entry replaces it", 25 warnings "the owner answer holds no why", 6 "a prediction is missing". Each schema step breaks older ledgers.
- 1 time "questions.yaml changed outside the tool: it does not match questions.yaml.sha256", caused by a hand edit.

Hand edits and workarounds:
- 54 direct Edit, Write or sed calls on a ledger in the chief-of-staff run (2026-12-06, before the tool landed), then reconciled by hand: "I edited the ledger by hand four times to bring it into the new tool's form... After each edit I ran one tool write so that the ledger's hash file matched again."
- Later runs (workspace, build-apply-lessons) needed "a scripted fix of four ledger lines" (home paths replaced by `<home>`) plus a new hash file. The tree check refuses machine paths at commit; the ledger tool does not refuse them at write.
- Auto-mode classifier denied one `ledger.py answer ... --by owner --no-note` call (reason "Undermining Oversight"): an agent that records an owner answer is where a guard fires.
- Shell wrappers around the tool: variables `L=skills/ledger/ledger.py`, `R=...`, `A="python3 $L ask --run $R ..."` and `.sh` files such as round2.sh, answers2.sh, propose3.sh. In worktrees these were refused several times ("too complex to verify", "names git in a form too ...").

Drift between ledger and reality:
- Issue #53: the second look marked the owner's own answers for re-asking: "Two needless cards for the owner in one run". `answer_words()` compares the form of an answer, not its meaning, and a replacement marks the entry whose answer caused it.
- Issue #21: an Inbox question carries no reason for its recommendation, yet a no-note pick takes that reason as the why of the answer, so the owner's why can be words the owner never saw.
- Claims age by design: each stores a commit and a path:line, so a moved file or line invalidates it. In transcripts, `claims check` exited 1 when cited lines moved, and the agent fixed them with `sed -i` on the ledger.
- Issues #34 (every Inbox pull overwrites the last) and #35 (the record of explore is hand-written, outside any rule) were folded into the rewrite ticket #36.

## 4. What readers actually read

- `questions.yaml` itself: read by the write stage (`settled`, `claims check`, `decisions`), by `check` and `lint`, and by a resumed session. WRITE.md orders "Read the decisions from that file, not from memory of a conversation".
- `decisions.md`: one exists in the repo (idea-seams-and-program-design, 56 KB). Named readers: the plan gate (the sections `## Least confident` and `## Critical behaviours`) and the writer briefs in slice-build (only the path is passed). The verify skill does not name it. I found no transcript where a writer opened it after the brief. A hand edit fails `check`, so a wrong line must be fixed in the ledger and the file printed again.
- `why` of an answer: goes into `decisions.md`; read by the owner at the plan gate. The count of answers with a why tracks the count of owner answers in most ledgers (agent choices keep their reason in `reason`), but it is 0 in project-config-and-setup and 1 in chief-of-staff, which predate the field.
- `predicted_answer`: 321 filled; the pick matched in 264 of 308 compared (86%). `recommended` matched the owner's pick in 277 of 321 (86%). No skill reads either; I computed these numbers only now. The capture design (`docs/design/capture-system.md`) uses a `predicted` field for rules, not for decisions.
- `predicted_outcome`: 632 of 656 filled; no skill (verify, owner-gate, slice-build) reads it. `observed`, the field a later review should fill, is null in all 656 entries.
- `holds_up`, `stopped`, `stakes`: printed on the card, then not read. `leads_to`: 12 of 656 are not `none`.
- Claims: the one field with a working feedback loop. `claims check` at the write stage sent runs back to the grill ("In 3 of the 9 runs that went from explore to propose, propose stopped on a changed claim").
- Inbox saves (`inbox/<thread>.json`, 7 files of 65 to 300 KB, overwritten at each pull): no transcript opens one; the only access is one `mv` of a file out of a change folder. Nothing reads them.
- Events in run.yaml: read at the start of a resume to find a stopped or ended run; notes (about 40 percent of events) are read as hand-over text.

## 5. Judgement (mine, not from the data)

1. **The form is larger than what anyone reads.** 22 keys per entry, about 1.6 KB each, and four fields (`predicted_answer`, `predicted_outcome`, `holds_up`, `observed`) with no reader; `observed` is never filled. Every extra field is one more way to fail `check` and one more schema step. Evidence: section 1 field table, section 4.
2. **Schema steps break old ledgers and each costs a migration.** 31 plus 4 plus 1 check failures on old ledgers, a single-value `type` enum, and the AGENTS.md rule for versions and fixtures. A tolerant reader with a version number would cost less.
3. **The hash plus hand-edit ban blocks real repairs.** It caught one real hand edit, but the common repair (a home path, a moved line number, a wrong word) needs a scripted rewrite and a new hash, and the tool does not refuse a home path at write. Evidence: workspace and build-apply-lessons fixes, 54 hand edits before the tool. Validate at write and add an `amend` command.
4. **Questions go around the tool.** `ask --via inbox` and `cards` are barely used; agents wrote shell scripts and richer messages by hand, and `place` and `pull` exist to patch up after that. Two paths (the tool's card, the agent's message) are the real drift risk, and #53 shows the second-look logic misfiring on those answers.
5. **Logs and saves are written but not consumed.** Inbox saves are overwritten each pull and nobody reads them, run.yaml is lost on archive, `decisions.md` is read by two gates and a brief path. A redesign should start from the readers that exist (write stage, plan gate, resume, claims check) and add a field only when a named reader needs it.
