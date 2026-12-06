## Ledger usage inventory (read-only; raw output in <home>/dev/idea-to-code/.i2c/runs/decision-log-tool/evidence/01-ledger-usage/: ledgers.txt, ledger-report.jsonl, check_ledgers.py)

**Scope.** `find <home>/dev -name questions.yaml` returned 33 files. Three are `examples/questions.yaml` copies (templates, not runs). Worktree copies under `.claude/worktrees/` and `idea-to-code.wt/` duplicate main-repo archives; I counted their structure but did not diff them (duplication inferred from identical counts). `gates.json` and `build-report.md`: 71 files combined (not split by type). No ledger exists yet in `.i2c/runs/decision-log-tool/`.

### Inventory (entries / claims / parses)

| Ledger (under <home>/dev/) | Entries | Claims | Parses |
|---|---|---|---|
| <private-repo-a>/openspec/changes/archive/2026-11-28-add-gate-ui | 40 | 0 | yes |
| …/archive/2026-11-28-add-project-artifacts | 62 | 0 | yes |
| …/archive/2026-11-29-add-choice-workflow | 27 | 0 | yes |
| …/archive/2026-11-29-add-snapshots | 25 | 0 | yes |
| …/archive/2026-12-02-add-recall | 39 | 0 | yes |
| …/archive/2026-12-02-cve-recall-test | 34 | 0 | yes |
| …/archive/2026-12-04-add-workflow-manifests | 20 | 0 | yes |
| <private-repo-a>/openspec/changes/recall-policy-test (open) | 29 | 15 | yes |
| idea-to-code/openspec/changes/project-config-and-setup (open) | 35 | 38 | yes |
| idea-to-code/openspec/changes/archive/2026-12-04-simplify-workflow-docs | 12 | 0 | yes |
| …/archive/2026-12-04-workflow-reference-docs | 29 | 0 | yes |
| …/archive/2026-12-05-plugin-release | 23 | 15 | yes |
| …/archive/2026-12-05-workflow-guide-redesign | 22 | 5 | yes |
| idea-to-code.wt/project-config-and-setup/…/archive/2026-12-06-project-config-and-setup | 36 | 38 | yes |
| idea-to-code/.i2c/runs/docs-site | 15 | 15 | yes |
| idea-to-code/.i2c/runs/operations-path | 8 | 12 | yes |
| idea-to-code/.i2c/runs/rework-reviews | 0 | 7 | yes (claims only) |
| <private-repo-b>/…/archive/2026-11-27-add-controller-restart-e2e | 10 | 0 | yes |

Source: `ledger-report.jsonl`, from `check_ledgers.py` (`yaml.safe_load` under `python3 -I`). Every file parses. Entry ids are unique in every file. No invalid enum value for phase, scope, kind, status, leads_to or answer.by. Settled entries with a null `answer.choice`: none.

### Quality problems, ranked by count

1. **Text values not double-quoted** (LEDGER.md "Write each text value in double quotes"): 794 of 5,197 text values. Breakdown: 541 plain, 210 folded/literal block (`>-`), 43 single-quoted. Files affected: add-gate-ui (block and plain), operations-path (plain and single), workflow-guide-redesign (plain, single), controller-restart-e2e (plain, one single). Files still parse, so this is a rule violation, not a parse break.
2. **`evidence` key missing**: 298 entries across 10 unique files (add-project-artifacts 62, add-recall 39, add-gate-ui 40, workflow-reference-docs 29, add-choice-workflow 27, add-snapshots 25, cve-recall-test 34, workflow-manifests 20, simplify-workflow-docs 12, controller-restart-e2e 10). Inferred: these predate the current form.
3. **Missing `thoughts`, `leads_to`, `observed`**: all 29 entries of recall-policy-test. That file also has no `answer.at` on 27 settled entries (`grep` of the file shows an `answer:` block with `choice`, `text`, `by`, `rule` only).
4. **Prediction missing or null on question entries**: 34 (add-gate-ui 6, project-artifacts 8, recall-policy-test 5, plugin-release 5, simplify-workflow-docs 4, snapshots 2, workflow-guide-redesign 2, add-recall 1, project-config-and-setup 1). Some are honest nulls (recall-policy-test q1 says `predicted_outcome: "none written"`, which the rule does not cover). `predicted_outcome` is null on 15 entries (workflow-guide-redesign 8, plugin-release 3, snapshots 2, add-recall 1, project-config-and-setup 1).
5. **`answer.by` absent on 4 entries** (gate-ui 1, project-artifacts 3). Inferred: replaced entries.
6. **Replaced entries without a successor**: 2 (project-artifacts c2, c13), against the "Nothing is deleted" rule. Checked against `replaces` links within the same file only.
7. **Claims without a source or mark problems**: none found. All claims carry `mark`, `source`, `read_at`.

### Session logs (`<home>/.claude/projects/*/*.jsonl`, modified in the last 20 days)

- 4,033 jsonl files checked. 306 mention `questions.yaml`, but this count is inflated because the skill text is echoed into sessions.
- 7 sessions have a Write or Edit tool call with `file_path` ending in `questions.yaml`. 51 more show a heredoc or python write pattern near `questions.yaml`. Writes by Bash or Python are the dominant path (inferred from these counts).
- 30 sessions have YAML errors in tool results: `ScannerError` ("mapping values are not allowed here", 19 occurrences; the error names `openspec/changes/add-gate-ui/questions.yaml` line 913 and `add-controller-restart-e2e/questions.yaml` line 189, so the ledgers failed to parse at that time), `ConstructorError` ("the key … stands twice", 34 occurrences, 13 of the same message), `ParserError` (3, in `openspec/config.yaml`, not a ledger).
- The ledgers on disk now all parse, so those failures were repaired later (inferred).

### What a tool would have prevented

- **Parse failures and unquoted text** (items 1, and the 30 sessions above): a writer that emits through `yaml.safe_dump` with forced double quotes cannot produce a ScannerError or a broken scalar.
- **Duplicate keys** ("stands twice", 13 occurrences): an append-only API with a fixed schema prevents this.
- **Missing fields** (items 2 and 3): a template or a schema check on write, with all keys present and `null` where the form allows it.
- **Predictions and answer timestamps** (items 4 and 3): reject `answer` on an entry whose `predicted_outcome` is null or whose `asked` is later than `answer.at`; set `answer.at` from the clock, not by hand.
- **Replacement and deletion** (item 6): an `add_entry(replaces=…)` call that sets the old status and refuses an in-place edit of an answer.
- **Claim freshness**: a `check` command that runs `git ls-files --error-unmatch` and `git diff --quiet <read_at> -- <file>`, as LEDGER.md describes. Nothing in the current ledgers shows that check was ever run (inferred from the absence of any such command in the file set).Raw command output of this side step is not kept in the repo: it held local paths and private data.
