# Test sort: word tests, code tests, contract tests

Scope: every `def test_...` in `maintainer/test_*.py` (2388 methods in 67 files). One row per method is in `tests.tsv` (file, class, test, kind, reason).
Method: `features.py` walks each test through the helpers it calls (same file, imported test modules, base classes). `classify.py` holds the rules: a default for each file plus ordered overrides, taken from reading the helpers and the test bodies. `analyze.py` writes the table, `word_only_helpers.txt` and `imports.txt`. Run all three from the repo root (paths in the scripts are relative to this folder).

Kinds: WORD = asserts on the prose of a Markdown or text file; CODE = runs a repo script, hook or build; CONTRACT = parses a machine-read file (YAML, JSON, CI workflow, SVG, manifest, version record); MIXED = both, the part that is code or contract is named in the reason.

Counting note: a mixin class (for example the `The...NamesSixFields` classes of `test_openspec_config_example.py`, `APinnedAsset` in `test_ci_workflow.py`) is counted once. Its inherited methods run again in each subclass, so the live count is higher than 2388.

## Per file

file | tests | WORD | CODE | CONTRACT | MIXED | whole file deletable
--- | --- | --- | --- | --- | --- | ---
test_autonomy_rule.py | 52 | 52 | 0 | 0 | 0 | yes
test_build_progress.py | 11 | 11 | 0 | 0 | 0 | yes
test_build_site.py | 33 | 0 | 33 | 0 | 0 | no
test_build_site_skip.py | 4 | 0 | 4 | 0 | 0 | no
test_check_config.py | 101 | 2 | 99 | 0 | 0 | no
test_check_page.py | 37 | 8 | 28 | 1 | 0 | no
test_chief_of_staff_skill.py | 46 | 46 | 0 | 0 | 0 | yes
test_ci_workflow.py | 26 | 0 | 6 | 20 | 0 | no
test_commit_release_switch.py | 6 | 6 | 0 | 0 | 0 | yes
test_compaction_hooks.py | 51 | 0 | 45 | 6 | 0 | no
test_config_doc.py | 4 | 1 | 1 | 1 | 1 | no
test_cross_repo_store.py | 9 | 9 | 0 | 0 | 0 | yes
test_design_flaw.py | 55 | 55 | 0 | 0 | 0 | yes
test_diagrams.py | 8 | 0 | 1 | 7 | 0 | no
test_docs_pass.py | 26 | 26 | 0 | 0 | 0 | yes
test_evidence_briefs.py | 23 | 23 | 0 | 0 | 0 | yes
test_evidence_field.py | 17 | 17 | 0 | 0 | 0 | yes
test_glossary.py | 3 | 0 | 2 | 0 | 1 | no
test_idea_skill.py | 338 | 324 | 14 | 0 | 0 | no
test_inbox_skill.py | 64 | 64 | 0 | 0 | 0 | yes
test_install_docs.py | 18 | 15 | 0 | 3 | 0 | no
test_keep_answer.py | 26 | 26 | 0 | 0 | 0 | yes
test_ledger.py | 334 | 2 | 332 | 0 | 0 | no
test_ledger_inbox.py | 59 | 0 | 58 | 1 | 0 | no
test_ledger_skill.py | 58 | 40 | 17 | 1 | 0 | no
test_library_check.py | 23 | 0 | 23 | 0 | 0 | no
test_library_check_skill.py | 44 | 43 | 1 | 0 | 0 | no
test_migrate_config.py | 158 | 0 | 158 | 0 | 0 | no
test_migrate_guide.py | 37 | 37 | 0 | 0 | 0 | yes
test_models_table.py | 29 | 29 | 0 | 0 | 0 | yes
test_no_old_key.py | 25 | 0 | 25 | 0 | 0 | no
test_note_check.py | 22 | 22 | 0 | 0 | 0 | yes
test_old_place_home.py | 5 | 0 | 5 | 0 | 0 | no
test_openspec_config_example.py | 10 | 3 | 0 | 7 | 0 | no
test_owner_gate_inbox.py | 25 | 23 | 2 | 0 | 0 | no
test_owner_gate_skill.py | 29 | 29 | 0 | 0 | 0 | yes
test_pages_workflow.py | 24 | 0 | 1 | 23 | 0 | no
test_phase_documents.py | 33 | 2 | 23 | 0 | 8 | no
test_phase_wording.py | 7 | 3 | 3 | 0 | 1 | no
test_pick_up.py | 11 | 11 | 0 | 0 | 0 | yes
test_readme.py | 14 | 13 | 1 | 0 | 0 | no
test_reference_docs.py | 13 | 6 | 7 | 0 | 0 | no
test_reference_set.py | 9 | 4 | 1 | 0 | 4 | no
test_reference_tree.py | 21 | 1 | 17 | 1 | 2 | no
test_release_checks.py | 9 | 0 | 9 | 0 | 0 | no
test_release_workflow.py | 21 | 0 | 4 | 17 | 0 | no
test_repo_block.py | 29 | 29 | 0 | 0 | 0 | yes
test_repo_guide_checks.py | 7 | 0 | 7 | 0 | 0 | no
test_setup_choices.py | 47 | 47 | 0 | 0 | 0 | yes
test_setup_stop.py | 9 | 4 | 5 | 0 | 0 | no
test_setup_trim.py | 14 | 9 | 5 | 0 | 0 | no
test_setup_version.py | 17 | 1 | 8 | 8 | 0 | no
test_setup_workspace.py | 37 | 36 | 1 | 0 | 0 | no
test_skill_links.py | 5 | 0 | 5 | 0 | 0 | no
test_slice_ticks.py | 19 | 19 | 0 | 0 | 0 | yes
test_stage_maps.py | 7 | 1 | 1 | 3 | 2 | no
test_start_worker.py | 20 | 0 | 20 | 0 | 0 | no
test_switch_order.py | 3 | 0 | 3 | 0 | 0 | no
test_trial_record.py | 4 | 4 | 0 | 0 | 0 | yes
test_unknowns.py | 51 | 51 | 0 | 0 | 0 | yes
test_verify_clean_context.py | 18 | 18 | 0 | 0 | 0 | yes
test_worker_skill.py | 23 | 23 | 0 | 0 | 0 | yes
test_workflow_html.py | 3 | 1 | 2 | 0 | 0 | no
test_workspace_routing.py | 45 | 45 | 0 | 0 | 0 | yes
test_writer_context.py | 30 | 29 | 0 | 1 | 0 | no
test_writing_review.py | 22 | 22 | 0 | 0 | 0 | yes
TOTAL | 2388 | 1292 | 977 | 100 | 19 |

Totals: WORD 1292, CODE 977, CONTRACT 100, MIXED 19 (of 2388). 25 files hold only WORD tests and can be deleted whole (1 of them, `test_setup_choices.py`, first gives `OLD_KEY` to `test_no_old_key.py`).

Deletable whole (25): autonomy_rule, build_progress, chief_of_staff_skill, commit_release_switch, cross_repo_store, design_flaw, docs_pass, evidence_briefs, evidence_field, inbox_skill, keep_answer, migrate_guide, models_table, note_check, owner_gate_skill, pick_up, repo_block, setup_choices, slice_ticks, trial_record, unknowns, verify_clean_context, worker_skill, workspace_routing, writing_review.

Almost all word: `test_idea_skill.py` (324 of 338 WORD), `test_library_check_skill.py` (43 of 44), `test_setup_workspace.py` (36 of 37), `test_writer_context.py` (29 of 30), `test_owner_gate_inbox.py` (23 of 25), `test_readme.py` (13 of 14), `test_ledger_skill.py` (40 of 58).

## Files that other kept files import from

- `test_inbox_skill.py` is all WORD but exports `read`, `sentences`, `has_sentence`, `section`. Kept files import them: `test_config_doc`, `test_owner_gate_inbox`, `test_setup_stop`, `test_setup_version`, `test_setup_workspace`. Those imports serve only the word tests of those files (checked by the closure), so they go with the word tests. Delete the import lines too.
- `test_setup_choices.py` is all WORD but exports `OLD_KEY`, which the kept `test_no_old_key.py` imports. Move that one constant first.
- `test_idea_skill.py`, `test_writing_review.py`, `test_workspace_routing.py`, `test_pick_up.py` import path constants (`REPO_ROOT`, `SKILLS`, ...) from each other; all of them are word files, so no kept file is hurt.
- `test_reference_docs.py` exports `TreeCopy`, `run_check_tree`, `fail_lines`, `REPO_ROOT` to many CODE files. It stays (7 CODE tests); only its 6 word tests go.
Full list: `imports.txt`.

## Helpers that only word tests use (deletable with them)

293 helper functions and methods, listed with their module in `word_only_helpers.txt` (format `module:name`). The shared ones, by module:

- `inbox_skill`: `read`, `sentences`, `has_sentence`, `section` (imported by 10 files).
- `idea_skill`: `read`, `read_or_empty`, `sentences`, `has_sentence`, `flat`, `idea`, `levels`, `seam`, `assertBefore`, `section_of`, and the path constants `IDEA`, `BUILD`, `SLICE_BUILD`, `LEDGER_MD`, `RUN_MD`, `WRITE`, `START_OLD`, `START_FILE`.
- `assertRule`, `assertParagraph`, `matching_sentences`, `paragraphs`, `section`, `top_bullets`, `find_passage` in the word files (each file has its own copy).
- Per-file kits: `evidence_briefs` 19, `library_check_skill` 15, `keep_answer` 12, `evidence_field` 12, `writer_context` 11, `design_flaw` 11, `readme` 10, `unknowns` 9, `workspace_routing` 9, `migrate_guide` 9.
- In kept files, the word-only helpers are: `check_page.py` (`check_page_paragraph`, readme helpers, anchor-map helpers), `reference_docs.py` (`assertSentence`, `setup_doc_has_sentence`, `unwrapped_sentences`, `overview_section`), `check_config.py` (`hits_of`, `sentence_has_words`), `setup_trim.py` (`delete_unit`, `between`, `sentences`).
- Not word-only: `TreeCopy`, `run_check_tree`, `fail_lines`, `parse_fail`, `github_slug` (the tree-check runners; kept).

## CODE tests that exist only to back a word test

These run code, so they stay by the rule, but they exist to guard skill or doc text:
- `test_ledger_skill.py`, 17 tests: they pull the example command lines out of `skills/ledger/SKILL.md` and run them through `ledger.py` (reason `runs-skill-examples`). If the word tests of the skill go, these examples are the only thing that keeps the skill text runnable; they test the doc examples more than the tool (the tool has its own 332 tests in `test_ledger.py`).
- `test_library_check_skill.py`: `test_guard_the_example_line_with_saved_answers_exits_0` (1, same idea).
- `test_idea_skill.py`: `TheTreeCheck` (2) and `TheTreeCheckWithSectionsMd` (2 of 3) guard that `check_tree.py` still holds the idea-skill sentences; `TheTreeCheckOnAPlantedFault` (10) plants one fault in a copy of the skills and expects a FAIL line. They test the tree check with prose faults.
- `test_setup_stop.py` 5, `test_owner_gate_inbox.py` `TestTreeCheck` 2, `test_setup_workspace.py` 1 (`check_config.py` on a workspace file; real code).
- All the planted-fault tests of `test_phase_documents`, `test_phase_wording`, `test_reference_tree`, `test_reference_docs`, `test_glossary`, `test_no_old_key`, `test_old_place_home`, `test_skill_links`, `test_switch_order`, `test_release_checks` and `test_repo_guide_checks` run `check_tree.py` on a copy with one fault. By the owner's rule they stay. Their purpose is to prove that the tree check's prose rules fire; they test code (the tree check), not the repo's prose.

## The 20 calls of run_check_tree() on the real repo

Where: `test_glossary.py` 1, `test_phase_documents.py` 9, `test_reference_docs.py` 1, `test_phase_wording.py` 1, `test_idea_skill.py` 1, `test_reference_tree.py` 2, `test_reference_set.py` 5.
They run code (the tree check on the real tree), but 16 of the 20 sit in a test that also asserts prose on its own (stage lists, `Runs` rows, Open notes, glossary entries, link targets). Those 16 are MIXED: the own-prose half is WORD, the tree-check half is CODE. The other 4 (`test_check_tree_passes_on_the_real_repo` in reference_docs, `test_guard_the_tree_check_passes_on_the_repo` in idea_skill, `test_unittest_check_tree_and_check_page_pass` in phase_documents, `test_check_tree_and_check_page_pass_on_the_eight_documents` in reference_set) only assert the tree check's exit code and FAIL lines: CODE.
Note that what the tree check asserts on the real repo is prose rules (fixed phrases, stage lists, links). They test the repo's words through the code. After the word tests go, one run of the tree check on the real repo (for example `test_guard_the_tree_check_passes` in `test_idea_skill.py`, or `test_workflow_html.py::test_guard_check_tree_passes`) covers all 20 gates; the other 19 are repeats of it.
Other real-repo runs of `check_tree.py` through `subprocess` (not `run_check_tree()`): `test_workflow_html.py`, `test_diagrams.py`, `test_readme.py`, `test_library_check.py` (`DoneWhen`), `test_pages_workflow.py`, `test_stage_maps.py`. They are CODE.

## Borderline calls the owner may want to flip

- `yaml-prose` (7 CONTRACT + 1 WORD): `test_openspec_config_example.py` parses `examples/openspec-config.yaml` and `openspec/config.yaml` with YAML, then greps the text of one rule (names six fields in order, says "six fields"). The file is machine-read, but the assertion is about words. I put the 7 that pick a rule out of the parsed list in CONTRACT. Flip them to WORD if the words in the rule matter more than the parse.
- `svg-label` (2): `test_diagrams.py` checks the phase labels in SVG `<text>` (CONTRACT, parsed XML, not Markdown).
- `layout` WORD (10): file exists, folder absent, record stands in the change folder. They carry no prose search, but they guard skill or doc files, so they go with them. `layout` CONTRACT (2): `hooks.json` absent, stage-map files present.
- `readme-prose` (8) in `test_check_page.py`: they sit in a CODE file but read `maintainer/README.md` and the anchor-map doc. WORD.
- `test_verify_clean_context.py` `TreeCheckHoldsBothSentencesCase` (4) imports `check_tree.py` and greps its locked sentences (`check_tree.P`). It reads the text of a script, not of a Markdown file; I called it WORD because it asserts on sentences.
- `json-example` (3, `test_install_docs.py`): README code blocks that are `settings.json` examples, parsed with `json.loads`. CONTRACT.
- `test_writer_context.py::test_no_line_is_addressed_to_the_apply_skill_of_openspec` and `test_config_doc.py::test_guard_the_header_names_the_switch_of_a_part` search the text and comments of an example YAML. WORD.
- `test_config_doc.py::test_each_key_of_the_example_stands_as_a_dotted_code_span` is MIXED: it parses the YAML keys (contract) and checks that `CONFIG.md` names each in a code span (word).
- `test_stage_maps.py` `names_every_stage_in_order`, `only_the_conditional_stages_are_dashed` are MIXED: Markdown stage headings and `Runs` rows against SVG boxes parsed as XML.
- `test_ledger_skill.py::test_the_form_holds_the_list_critical_after_claims_with_the_four_criteria` parses a YAML block inside `LEDGER.md`; WORD (the block lives in a doc).
- 906 CODE tests carry the reason `runs-script`; the 977 total includes build_site (33), check_config (99), compaction hooks (45), ledger (332), ledger_inbox (58), library_check (23), migrate_config (158), start_worker (20) and the tree-check fault tests.
