# Sort of the 19 checks of `maintainer/check_tree.py`

Rule used: KEEP when a tool, script, harness or link relies on it (file or path or command or key that must exist or match, manifest that parses, version that agrees, leak guard). DROP when it checks the wording or style of prose. Line ranges are of the current file (2440 lines).

## Table

| check | function:lines | verdict | why |
|---|---|---|---|
| 1 fixed phrases | `check_1` 1121-1129 (data `P` 121-500, `CHECK1` 536) | DROP | Requires phrases word for word in named files. Pure wording. |
| 2 project rules part | `check_2` 1183-1209 | DROP | Phrases under `## Project rules`; the first-heading rule is layout of prose. |
| 3 repo guide is defined | `check_3` 1212-1223 | DROP | The paragraph of "the repo guide" must hold a fixed phrase. Term definition. |
| 4 retired strings | `check_4` 1226-1235 (`RETIRED` 667, `RETIRED_TREE` 739) | DROP | Bans old words. Wording. A few entries are stale paths (`scripts/kit`), but a dead path in prose breaks no tool. |
| 5 `adr/` in fenced tree | `check_5` 1246-1259 | DROP | Where a string may stand in prose. |
| 6 no lookup | `check_6` 1262-1272 | DROP | Bans lookup phrases in some skills. |
| 7 names, branches, dashes | `check_7` 1275-1315 | DROP | Three sub-rules, all style: skill names need the `idea-to-code:` prefix and no bare code span; `main`/`master` banned in skills; em-dash banned in every file. |
| 8 what another file names exists | `check_8` 1391-1488 | SPLIT | KEEP: `need()` of `LINK_TARGETS` and `codebase-design/DEEPENING.md` (1392-1425 area, 1357), the check that reference documents link to `examples/project-rules.md`, `examples/verify.md`, `profiles/TEMPLATE.md` (1426-1436, spec workflow-docs 135), the exact headings other files point at in `slice-build` and `pr` (borderline KEEP, they are link targets by name). DROP: `Bugs fixed`/`Bugs left`, `gh pr merge ...` string, `idea-to-code:slice-build` strings in examples, the `P[...]` phrase table (1452-1469), `COUNT` in manifest descriptions (1471-1482), `## Many repos in one workspace` with `WS-BLOCK`/`WS-COMPLETE` (1483-1488). |
| 9 no leak | `check_9` 1491-1527 | SPLIT | KEEP: leak grep over every file (1491-1507, `LEAK9` 799, local paths and emails; security). KEEP (soft): layout rules, no `PLUGIN.md`, `profiles/` only `TEMPLATE.md`, no `commands/` folder, `skills/` holds exactly the 21 folders (1508-1527); the harness loads skill folders, so a stray or missing folder changes what ships. |
| 10 step commands | `check_10` 1530-1615 | SPLIT | KEEP: step folder holds only the allowed files and no sub-folder; frontmatter starts, has `name:` equal to folder, `description:`, `argument-hint:`; `disable-model-invocation: true` matches `LOCKED` (the harness reads these); no `$ARGUMENTS` (only Claude Code fills it). DROP: `INPUT`/`GUIDE` phrases, no `## Project rules`, `CHECK10` and `CHECK10_FILES` strings (1581-1604), `OLD_COMMAND` ban of `idea-to-code:explore/propose` (1610-1614; borderline, it is a stale command name, but only prose). |
| a wide leak grep | `check_a` 1623-1637 (`LEAK_A` 803, `load_private` 810, `allowed` 860) | KEEP | Leak guard, security. |
| b JSON manifests | `check_b` 1640-1725 | KEEP | Manifests must parse, hold no placeholder, hold expected fields, semver version, Antigravity equals Claude Code manifest, author equals marketplace owner. Tools read them. |
| c relative links | `check_c` 1821-1854 (+ `md_links` 1322, `resolve` 1347, `link_path` 1376, `slug`/`heading_anchors`/`anchors` 1791-1820) | KEEP | Links and anchors must resolve. `heading_anchors` is also imported by `maintainer/build_site.py:158` (spec docs-site 53), so it must stay even if the rest moves. |
| d Antigravity strict | `check_d` 1728-1766 | KEEP | Runs `agy plugin validate --strict`, a harness validator. |
| e harness tool name | `check_e` 1778-1788 (`HARNESS_TOOLS` 1771) | DROP (borderline) | A line naming `AskUserQuestion` must also name `ask_question`, and so on. It is a sentence-form rule; no tool reads it. Keep only if the owner counts agy portability of skill text as a harness reliance. |
| f reference documents | `check_f` 2255-2275, calls: | SPLIT | See rows below. Also the `<details>` and alert-blockquote loop (2264-2275): DROP (style; `build_site.py` renders raw HTML and any blockquote, so nothing relies on it, spec workflow-docs 122). |
| f1 | `check_set` 2192-2221 | SPLIT | KEEP: the eight reference documents exist (`REFERENCE_DOCUMENTS` 1909; `check_8` and `check_c` link into them). DROP: retired documents absent, stage maps named by phase (STAGE_MAP 1877), prose naming `WORKFLOW.md` (a link to it is already caught by `check_c`). |
| f2 | `check_overview` 1931-1978 | DROP | List of phases and 23 stages in the overview must match `PHASES`. Content of prose. |
| f3 | `check_stage_list` 2063-2127, `check_phase_document` 2135-2189 (helpers 1981-2062, 2130) | DROP | Heading form `## Stage <n>: <name>`, frame rows, `Runs` starts with `Always`/`Only when`, `**Open:**` note, `STAGE_WORDS`. Form and wording. The links of the stage list are still covered by `check_c`. |
| f4 | `check_ship` 2230-2240 | DROP | `ready for review` must stand; "Ship opens a pull request" banned. Wording. |
| f5 | `check_glossary` 2243-2252 | DROP | Four glossary terms need a definition. Wording. (`maintainer/test_glossary.py` also imports the module.) |
| g four parts called phases | `check_g` 2287-2296 (`STEP_FOR_PHASE` 2282) | DROP | Bans "five steps", "Step 1:" and the like. Term choice. |
| h version in four places | `check_h` 2331-2345 (+ `version_of_*` 2301-2320, `VERSION_PLACES` 2322) | KEEP | `CURRENT_VERSION`, `STEPS`, `MIGRATE.md` and `examples/i2c.yaml` must agree; the migration program reads them. |
| i no key of the old form | `check_i` 2379-2402 (`OLD_KEY` 2351, `text_lines_of` 2363) | DROP (borderline) | Bans names of retired config keys in prose. Wording of text, no tool reads it. It does guard skill text that tells an agent which key to read, so the owner may want it as a key check. `maintainer/test_no_old_key.py` and `test_setup_choices.py`/`test_repo_block.py` hold copies of the same patterns. |

Count: KEEP a, b, c, d, h (5). DROP 1-6, 7, e, g, i (10 of 19, counting e and i as DROP). SPLIT 8, 9, 10, f (4).

## Specs under `openspec/specs/` with a SHALL that needs a DROP check

All in `openspec/specs/workflow-docs/spec.md` unless noted. Line numbers are the line of the SHALL sentence.

- 42: overview lists every stage (`check_overview`, DROP). Scenarios at 48-52.
- 54: phase documents hold `## Stage <n>: <name>`, frame table, numbered steps (`check_phase_document`, DROP). Scenarios 64-78.
- 80: stage list and link to `README.md#the-phases-and-their-stages` (`check_stage_list`, DROP; the link part is also a link check, KEEP via `check_c`). Scenarios 89-108.
- 110: `Runs` row starts with `Always` / `Only when` (DROP). Scenario 116.
- 122: no `<details>`, blockquotes are alerts (DROP). Scenarios 124-133.
- 135: fixed phrases in named documents (`check_8` P table, DROP); the link requirement in the same paragraph is KEEP. Scenarios 137-151.
- 287: eight documents exist; retired documents and `WORKFLOW.md` must not (existence part KEEP, the "SHALL NOT exist or be named" part DROP). Scenarios 293-302.
- 324: phase wording `five steps`, `Step <n>:` (`check_g`, DROP).
- 341: `ship.md` says Ship opens no pull request (`check_ship`, DROP).
- 358: `GLOSSARY.md` defines four terms (`check_glossary`, DROP).
- 370: `**Open:**` note and `test strategy document` in `idea.md` (DROP).
- 409: test-work words per stage of `idea.md` (`STAGE_WORDS`, DROP).
- Check 1-7, 10 phrase rules are specified in other specs by scenario text, not by a `check_tree.py` SHALL (grep found none outside workflow-docs); those specs say what a skill SHALL contain, and the check only mirrors them. Review those specs if the owner wants the SHALLs gone too.

Specs that name `check_tree.py` but need only KEEP checks:
- 39 (workflow-docs): README passes check; 153: blob links resolve (`check_c`, KEEP); 387: relative links of `docs/reference/` resolve (KEEP).
- `openspec/specs/plugin-release/spec.md:10`: CI runs `check_tree.py` (KEEP, the script stays).
- `openspec/specs/docs-site/spec.md:53`: anchors computed by `check_tree.heading_anchors` (KEEP the function).

Also 15+ tests in `maintainer/` import `check_tree` (e.g. `test_reference_set.py`, `test_phase_documents.py`, `test_phase_wording.py`, `test_glossary.py`, `test_no_old_key.py`, `test_stage_maps.py`, `test_switch_order.py`, `test_old_place_home.py`); each one that exercises a DROP check goes with it.

## File list and `git ls-files`

How the checks get their files: `main()` (2405-2440) calls `build_tree(tree_dir)` (1012-1024), which does `base.rglob("*")` and keeps every file except under `.git`, `maintainer`, `__pycache__` and `.agents/skills`. It returns `{rel: Doc}`. `Run` (1085-1114) holds that dict as `run.tree`; every check reads `run.tree`, `run.under(prefix, suffix)` (1111) or `run.need(rel)` (1104). Nothing else lists files.

Consequence today: ignored and untracked files are read. `.claude/worktrees/` and `.i2c/` (both git-ignored here, `git status --ignored` shows them) are walked, so the leak checks and every text check can fail on a worktree copy or a run folder. `maintainer/private-words.txt` is skipped only because of the `maintainer` rule.

Is `git ls-files` contained? Yes, mostly.
- `build_tree` is the one place to change: with no `--tree`, list `git ls-files -z` from `ROOT` (still drop `maintainer/` and `.agents/skills/`); with `--tree DIR`, keep `rglob` (the tests copy trees into temp folders that are not git repos; `--tree` is used by 16 test files).
- Four on-disk reads bypass `run.tree` and must follow: `check_9` (1516 `commands/` folder exists, 1518-1519 `skills_dir.iterdir()`), `check_10` (1540-1544, `on_disk.iterdir()` for sub-folders), and `check_d` (1739, `agy plugin validate` runs on the whole folder on disk, so it still sees untracked files; acceptable, or run it on `git ls-files` copy). Rewriting the first three to use `run.tree` paths is small. `Run.__init__` (1086) keeps `skills_dir`.
- Caveats: a new file is invisible until `git add` (add `-o --exclude-standard` or `--cached --others` to include untracked, non-ignored files if the owner wants that); `load_private` (810) is unaffected; a checkout in a worktree works with `git ls-files`, but the script must run `git` with `cwd=ROOT` (the worktree guard refuses `git -C` to another worktree, so use `cwd=`).
