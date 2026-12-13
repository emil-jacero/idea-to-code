"""Sort every test method of maintainer/test_*.py into WORD, CODE, CONTRACT or MIXED.
Input: features.json (from features.py). Output: tests.tsv. Rules = a default per file plus
ordered overrides (file, class regex, test regex, kind, reason); the first match wins.
Judgement behind the rules was taken from reading the helpers and test bodies (see README.md)."""
import json, re, collections, csv, sys

rows = json.load(open("features.json"))

WORD_FILES = """autonomy_rule build_progress chief_of_staff_skill commit_release_switch cross_repo_store
design_flaw docs_pass evidence_briefs evidence_field inbox_skill keep_answer library_check_skill
migrate_guide models_table note_check owner_gate_inbox owner_gate_skill pick_up setup_choices
setup_workspace slice_ticks trial_record unknowns verify_clean_context worker_skill workspace_routing
writer_context writing_review idea_skill repo_block install_docs readme ledger_skill setup_stop
setup_trim""".split()
CODE_FILES = """build_site build_site_skip check_config check_page compaction_hooks ledger ledger_inbox
library_check migrate_config no_old_key old_place_home start_worker switch_order release_checks
repo_guide_checks skill_links glossary phase_documents phase_wording reference_docs reference_set
reference_tree setup_version""".split()
CONTRACT_FILES = "ci_workflow pages_workflow release_workflow diagrams stage_maps openspec_config_example".split()

default = {}
for f in WORD_FILES: default[f] = ("WORD", "prose")
for f in CODE_FILES: default[f] = ("CODE", "runs-script")
for f in CONTRACT_FILES: default[f] = ("CONTRACT", "machine-file")
default["config_doc"] = ("CODE", "runs-check-tree")
default["workflow_html"] = ("CODE", "runs-script")

# (file, class regex, test regex, kind, reason)
O = [
 # ---- idea_skill: tree-check tests run code
 ("idea_skill", r"TheTreeCheck$", r"commands_hold", "CODE", "check_tree-constant"),
 ("idea_skill", r"TheTreeCheck$", r"guard_the_tree_check_passes", "CODE", "real-tree-check"),
 ("idea_skill", r"TheTreeCheckOnAPlantedFault", None, "CODE", "planted-fault"),
 ("idea_skill", r"TheTreeCheckWithSectionsMd", r"idea_folder_holds_sections_md", "WORD", "layout"),
 ("idea_skill", r"TheTreeCheckWithSectionsMd", r"takes_sections_md", "CODE", "check_tree-constant"),
 ("idea_skill", r"TheTreeCheckWithSectionsMd", r"gives_no_fail_line", "CODE", "runs-check-tree"),
 ("idea_skill", None, r"^test_no_folder_explore_or_propose_under_skills$", "WORD", "layout"),
 ("idea_skill", None, r"seam_md_has_the_title|sections_md_opens_with_a_title|levels_md_holds|levels_md_names|levels_holds|sections_md_holds|the_section_stands_in_levels|_stands_in_levels", "WORD", "prose"),
 # ---- check_config
 ("check_config", r"TestNoSkillNamesTheOldPlace", None, "WORD", "skill-text-scan"),
 # ---- check_page
 ("check_page", r"TestRealRepoAndMaintainerReadme", None, "WORD", "readme-prose"),
 ("check_page", r"TestRealPage", r"first_screen_shows", "CONTRACT", "html-structure"),
 # ---- compaction hooks
 ("compaction_hooks", r"HookConfigTest", None, "CONTRACT", "plugin-manifest"),
 ("compaction_hooks", r"AgyTest", r"tree_holds_no_hook_file", "CONTRACT", "layout"),
 # ---- ledger
 ("ledger", r"TestLintSkillText", None, "WORD", "skill-text"),
 # ---- install_docs
 ("install_docs", None, r"repo_settings_name_the_stable_ref|skill_settings_name_the_stable_ref|skill_source_equals_the_readme_source", "CONTRACT", "json-example"),
 # ---- ledger_inbox
 ("ledger_inbox", r"TestInboxTestsInCI", r"installs_no_plannotator", "CONTRACT", "ci-workflow"),
 # ---- ledger_skill
 ("ledger_skill", None, r"example_lines_exit_as_marked|the_grill_asks_a_question_through_ask|hand_edit_fails_check|question_with_no_prediction|owner_explains_the_pick|each_entry_holds_type_decision|claim_update_reports|example_lines_give_each_new_entry|example_lines_keep_a_marked_choice|choice_example_line_gives_a_con|example_lines_mark_a_choice|example_lines_print_the_decisions_file|run_yaml_parses_after|idea_stopped_at_the_plan_gate|example_lines_run_in_order_and_show|cards_line_prints_a_block|ask_line_gives_the_background",
   "CODE", "runs-skill-examples"),
 ("ledger_skill", None, r"example_ledger_holds_a_list_critical", "CONTRACT", "yaml-example"),
 # ---- library_check_skill
 ("library_check_skill", None, r"example_line_with_saved_answers_exits_0", "CODE", "runs-skill-example"),
 ("library_check_skill", None, r"holds_the_section|links_models_md", "WORD", "prose"),
 # ---- setup_workspace
 ("setup_workspace", None, r"guard_the_check_script_passes_on_a_workspace_file", "CODE", "runs-check-config"),
 # ---- setup_stop
 ("setup_stop", None, r"guard_a_file_without_the_stop_fails_the_tree_check|^test_guard_the_(three_checks|file_before|check_script_before)", "CODE", "planted-fault"),
 # ---- setup_trim
 ("setup_trim", r"TestTheCheckScriptWarns", None, "CODE", "runs-check-config"),
 # ---- owner_gate_inbox
 ("owner_gate_inbox", r"TestTreeCheck", None, "CODE", "tree-check"),
 # ---- writer_context
 ("writer_context", None, r"guard_the_build_line_stays_in_the_apply_guidance", "CONTRACT", "yaml-example"),
 ("writer_context", None, r"no_line_is_addressed_to_the_apply_skill", "WORD", "yaml-prose"),
 # ---- config_doc
 ("config_doc", None, r"each_key_of_the_example_stands_as_a_dotted_code_span", "MIXED", "yaml-keys+doc-text"),
 ("config_doc", None, r"no_switch_key_of_the_example_holds_a_text", "CONTRACT", "yaml-values"),
 ("config_doc", None, r"guard_the_header_names_the_switch", "WORD", "yaml-comments"),
 ("config_doc", None, r"old_lookup_in_the_commit_skill_fails", "CODE", "planted-fault"),
 # ---- openspec_config_example
 ("openspec_config_example", r"HoldsNoCommandOrGate", None, "WORD", "yaml-text-lines"),
 ("openspec_config_example", r"TheDesignRuleNamesTheFourSections", r"seam_field_names_the_rows", "CONTRACT", "yaml-prose"),
 ("openspec_config_example", None, None, "CONTRACT", "yaml-prose"),
 # ---- stage_maps
 ("stage_maps", None, r"each_phase_document_shows_its_stage_map", "WORD", "md-structure"),
 ("stage_maps", None, r"names_every_stage_in_order|only_the_conditional_stages_are_dashed", "MIXED", "md-sections+svg-parse"),
 ("stage_maps", None, r"retired_phase_fails_check_tree", "CODE", "planted-fault"),
 ("stage_maps", None, r"holds_the_four_stage_maps", "CONTRACT", "layout"),
 ("stage_maps", None, None, "CONTRACT", "svg-parse"),
 # ---- diagrams
 ("diagrams", None, r"guard_check_tree_passes", "CODE", "real-tree-check"),
 ("diagrams", None, r"labels_all_four_phases|the_path_svg_shortened", "CONTRACT", "svg-label"),
 ("diagrams", None, None, "CONTRACT", "svg-parse"),
 # ---- workflow_html
 ("workflow_html", None, r"setup_of_a_project_names", "WORD", "page-text"),
 # ---- readme
 ("readme", None, r"guard_check_tree_passes", "CODE", "real-tree-check"),
 # ---- ci_workflow
 ("ci_workflow", None, r"changed_download_fails|pinned_digest_lets|downloads_the_pinned_release|lists_every_skill|missing_skill_fails|actionlint_passes", "CODE", "runs-sandbox"),
 # ---- pages_workflow
 ("pages_workflow", None, r"build_fails_and_names_the_page", "CODE", "runs-build"),
 # ---- release_workflow
 ("release_workflow", r"TheStableJobMovesStable|TheLocalOriginGuard", None, "CODE", "runs-job-sandbox"),
 # ---- glossary / reference real-repo runs (check_tree on the real repo plus own prose assertions)
 ("glossary", r"TestGlossaryOnRealRepo", None, "MIXED", "real-tree-check+own-prose"),
 ("phase_documents", r"TestIdeaOnRealRepo|TestShipOnRealRepo", None, "MIXED", "real-tree-check+own-prose"),
 ("phase_documents", r"TestBuildAndVerifyOnRealRepo", r"holds_its_stages_in_order", "MIXED", "real-tree-check+own-prose"),
 ("phase_documents", r"TestBuildAndVerifyOnRealRepo", r"figures|open_note_on_the_code_review", "WORD", "prose"),
 ("phase_documents", r"TestBuildAndVerifyOnRealRepo", r"unittest_check_tree_and_check_page_pass", "CODE", "real-tree-check"),
 ("phase_wording", r"TestRealRepoNamesThePhases", r"check_tree_passes_and_setup", "MIXED", "real-tree-check+own-prose"),
 ("phase_wording", r"TestRealRepoNamesThePhases", None, "WORD", "prose"),
 ("reference_docs", r"TestOverviewOnRealRepo", r"check_tree_passes", "CODE", "real-tree-check"),
 ("reference_docs", r"TestOverviewOnRealRepo", None, "WORD", "prose"),
 ("reference_docs", r"TestTheReferenceSaysTheFormIsNotFinal", None, "WORD", "prose"),
 ("reference_set", r"TestPhaseDocumentsOnRealRepo", None, "MIXED", "real-tree-check+own-prose"),
 ("reference_set", r"TestReferenceSetOnRealRepo", r"link_to_the_owning_skill_files", "MIXED", "real-tree-check+own-prose"),
 ("reference_set", r"TestReferenceSetOnRealRepo", r"check_tree_and_check_page_pass", "CODE", "real-tree-check"),
 ("reference_set", r"TestReferenceSetOnRealRepo", None, "WORD", "prose"),
 ("reference_tree", r"TestRealRepo", r"holds_the_eight_documents|template_links_into", "MIXED", "real-tree-check+own-prose"),
 ("reference_tree", r"TestRealRepo", r"workflow_md_is_gone", "CONTRACT", "layout"),
 ("reference_tree", r"TestRealRepo", None, "WORD", "prose"),
 # ---- setup_version
 ("setup_version", r"TestTheRuleOfTheRepoGuide", None, "WORD", "prose"),
 ("setup_version", r"TestTheRecordOfTheVersion", r"keys_and_the_copied_files_match|check_script_accepts_the_keys", "CODE", "runs-check-config"),
 ("setup_version", r"TestTheRecordOfTheVersion", None, "CONTRACT", "version-record"),
 ("setup_version", r"TestTheFourPlaces", None, "CODE", "runs-tree-check"),
]

def pick(t):
    f = t["file"][5:-3]
    for of, cre, tre, kind, why in O:
        if of != f: continue
        if cre and not re.search(cre, t["cls"]): continue
        if tre and not re.search(tre, t["test"]): continue
        return kind, why
    kind, why = default[f]
    if kind == "WORD":
        n = t["test"]
        if re.search(r"_exists$|_is_gone$|stands_in_the_change_folder|stands_in_levels|holds_the_folder|^test_the_skill_file_exists", n): why = "layout"
        if re.search(r"guard_the_pattern|guard_python_code_is_no_key|key_in_a_message_or_a_comment|guard_a_key_of_the_old_form|guard_a_file_name_is_no_key", n): why = "helper-selftest"
    return kind, why

out = []
for t in rows:
    k, w = pick(t)
    out.append((t["file"], t["cls"], t["test"], k, w))
with open("tests.tsv", "w") as fh:
    fh.write("file\tclass\ttest\tkind\treason\n")
    for r in out: fh.write("\t".join(r) + "\n")
c = collections.Counter(o[3] for o in out)
print(len(out), dict(c))
