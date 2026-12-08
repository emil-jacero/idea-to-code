# Build report: merge-explore-propose

Base: main

## Slices and commits

| Slice | Tests commits | Code commit |
| --- | --- | --- |
| S1: The ledger tool | `1a61fc9` test(ledger): cover the settled command and the step idea | `0374602` feat(ledger): add the settled command and the step idea |
| S2: The Idea skill | `d63df55` test(skills): cover the idea skill and its write stage | `a0f0b23` feat(idea)!: merge explore and propose into the idea skill |
| S3: The branch, the plan commit, the draft and the park | `05a892c` test(skills): cover the plan commit, the draft and the park | `c5adbd9` feat(owner-gate)!: push the plan as a draft and offer a park |
| S4: Pick-up and refine | `d948b8d` test(skills): cover the claim check at pick-up and the refine | `43f300d` feat(build): check the claims at pick-up and refine a change |
| S5: The reference in four phases | `dbbc8aa` test(workflow-docs): cover the reference in four phases; `5e8c639` test(workflow-docs): read the stage maps of the four phases (correction after a dispute) | `0cb0c6e` docs(workflow-docs): tell the flow in four phases |
| S6: The diagrams, the walkthrough and the site | `e5c5567` test(workflow-docs): cover the four phase screens, maps and pages | `d0505a9` docs(workflow-docs): show four phases on the page and in the diagrams |
| S7: Trial in headless sessions | none (a trial slice, run by hand) | `188d7aa` test(idea): record the trial of the idea phase in headless sessions |

The first tests commit, `1a61fc9`, carries the change folder with `gates.json`.

Docs commit: `ce6e1bc` docs: name the idea phase and ship in the remaining docs.

## Assumptions of the writers

- S1: a refused old phase exits 2, as argparse refuses a wrong choice. `settled` prints `<id>: open (<phase>) <question>` per open entry. `examples/questions.yaml` uses the phase `idea`. (What does the list of open entries look like? Should the example keep old values?)
- S2: the record of decisions and the rule of no ledger id stand in the report step of `WRITE.md`, as the grill no longer ends with its own record. The several-runs question stands in the no-input branch of `SKILL.md`. `check_tree.py` reads `WRITE.md` as a file of a step command (`STEP_FILES`, `CHECK10_FILES`). New fixed phrases: "the run folder until the write stage has moved the ledger" and "until the write stage has written the captures".
- S3: glossary and decision-record files that the write stage writes stay out of the plan commit, so the draft holds only the change folder. The plan record `gates.json` is a plan commit before the push. The owner-gate session opens the draft with the `pr` skill. At `step` the owner parks in words; the park question shows only at `run`.
- S4 (decided by the session): on a claim whose mark changed, the build runs no `claim update`, writes no test, names the claim and `/idea-to-code:idea <change>`, and stops; the refine records the new mark. A claim that holds gets `claim update`, and the first build commit carries that ledger edit. During a refine the grill writes `openspec/changes/<change>/questions.yaml` as the one file of the checkout. A tests commit is found by its `Tests-For` trailer. The refine path of `WRITE.md` is one paragraph that names the steps it overrides.
- S5: the Open note "who starts the archive" is dropped, because Ship sets the order. "One split is tentative" moves to `idea.md`. `ship.md` keeps `## After main` last. The track question sits in the Decisions stage of `idea.md`. `ship.md` links `skills/pr/SKILL.md` with no anchor (see Leads).
- S6: the ship stage map draws a loop from Merge back to Pull request for an open finding. In the overview, the owner chip of Idea and of Ship is solid. A planted old stage map fails `check_tree.py`; a planted retired screen fails `check_page.py`.
- Docs pass: `docs/design/capture-system.md` and `maintainer/README.md` are live docs; `maintainer/designs/*.md` is history.

## Bugs, fix slices and leads

No bug was fixed in code and no fix slice was added. Leads:

- **The plan of the slices.** S5 removed documents that the page and a test of S6 still read, so S5 could not close green alone. A fresh code writer drew the two new stage maps and repointed the page links in S5, and the dispute round below moved part of task 6.1 into S5.
- **The site build was red behind a skip.** `maintainer/test_build_site.py` skips when `markdown_it` is not installed. Run in a scratch venv with `maintainer/requirements-site.txt` and PyYAML, it showed that S5 broke the site build (`build_site.py` still listed `explore.md`). S6 fixed the page list. The build ran the site tests in that venv from S6 on.
- **Captures of a parked change.** The plan commit holds only the change folder, so a glossary term or a decision record that the grill captured stays uncommitted on one computer. A parked change picked up elsewhere loses them. A likely fix: the plan commit carries the captures too. That changes one sentence of the idea-phase spec.
- **A refine's grill writes one file of the checkout.** The idea-phase spec says the grill writes only the run folder; during a refine the ledger lives in the change folder. The skill states the exception; the spec lacks it.
- **A repo with no forge.** The trial's session ran `gh pr create --draft --dry-run`, failed, and said only that no draft exists. The `pr` and owner-gate skills have no rule for a repo with no forge.
- **Resume, spec against skill.** The idea-phase scenario "A run that stopped in explore" says the session goes on with the open entries; the skill first asks "resume or new name" when the run folder exists, as the question-ledger requirement on an existing run says. One text should change.
- **Two stage maps and two path diagrams were drawn with no renderer.** `diagrams/idea-stages.svg`, `diagrams/ship-stages.svg`, `diagrams/the-path.svg` and `diagrams/the-path-overview.svg` pass the tests, but nobody has looked at them drawn.
- **Check c reads a 4-backtick fence wrong.** The anchor reader of `check_tree.py` miscounts the fence in `skills/pr/SKILL.md`, so `#draft-and-ship` reads as missing. Code from before this change.
- **The trial reached the write after a resume only in part.** The resumed run was stopped mid-grill.

## Disputed tests

- S5, `maintainer/test_stage_maps.py`: `test_each_phase_document_shows_its_stage_map`, `test_a_stage_map_names_every_stage_in_order`, `test_only_the_conditional_stages_are_dashed` read the removed documents. Ruling by the spec (workflow-docs, "Eight reference documents under docs/reference" and "Each phase document shows its stage map"): the spec backs the code writer. Correction commit: `5e8c639`.

## Guard tests

- S1: a duplicate id is named on an old-phase ledger; an old ledger with the phases explore and propose passes check; a phase outside the values still fails; the fixtures with old phases pass check or fail only for their own fault.
- S2: 15 guards, among them: a claim names a file and a line or a side-step folder; no skill names the old path; a capture in build, verify or outside a run goes into the repo at once; the linked worktree and two-checkout run folder rules; the setup and config refusals.
- S3: a plan gate that is off at `run` starts the build; at `run` the build goes on into verify; a worker holds no go-on rule of its own.
- S4: `claims check` exits 1 when it lists a claim.
- S5: the setup document's three-step-commands sentence; a setup document that names four step commands fails; the link to the profile template; the phase wording scan.
- S6: a stage map draws a loop; a stage map uses the colour tokens; the existing page-check refusals on the four-phase sample.

## Failed checks

- S5, round 1: the full test command and the check command failed at the code commit (check c: two missing stage maps; the page linked three removed documents; 9 errors in `test_stage_maps.py`). A fresh code writer fixed the first two; the third was disputed (above). No restore was needed.
- No red check, test lock, or check command failed in any other slice.

## Stops

None. The build ran from the first slice to the last in one run.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed at every code commit

## Fix round

Verify reported 11 findings and leads. Each finding, its route and its outcome:

- The question-ledger delta named the old ledger path: Owner. Answer: correct it. The spec now says `<run folder>/questions.yaml`. No code change was needed.
- A refine's grill writes the ledger of the change: Owner. Answer: add the exception to the spec. A new scenario was added, with a guard test.
- Resume, spec against skill: Owner. Answer: ask first. The idea-phase scenario now picks resume after the question, with two guard tests.
- Captures of a parked change: Owner. Answer: fix it in this change. Route Test first. The plan commit now carries the files written from captures, with 7 new tests.
- The avoided word "land" named Ship on the page: Fix.
- Tasks 2.1 and 6.1 said how a test fails: Fix.
- The Done when of S7 had no test: Test first. `maintainer/test_trial_record.py` adds two guards.
- `skills/owner-gate/SKILL.md` gave a false reason for the plan record: Fix.
- `workflow.html` step (d) put the change folder in the tests commit: Fix.
- The docstring of check f named explore.md and propose.md: Fix.
- Seven commits with a body or a breaking footer: Past commit. Answer: keep, for all seven.

Commits: `e6925ce` test(idea): cover the captures in the plan commit and the trial record (with the spec edits), `2ce7066` fix(idea): carry the captures in the plan commit and correct stale texts.

The test lock holds against `e6925ce`. The full test command passes under the venv with no skip.

No ledger entry changed: no answer overturned a settled entry.

Leads:

- `skills/slice-build/SKILL.md` (Before the first slice, step 2, and the commit rule) and `docs/reference/build.md` still ask the owner whether the build's first commit carries an uncommitted glossary or decision-record file of the write stage. With captures in the plan commit, that case arises only when the plan commit missed a file. The text is a harmless fallback; removing it would change the build.
- The verify leads stand: duplicated test helpers, fixed counts edited across many files, no entry in `docs/decisions.md`, no rule for a repo with no forge, four SVGs not looked at drawn, and the check-c fence bug.

### Answers

- Answer: past | a0f0b234da0df56350648d9a4ac219f2d2d25193 | keep | breaking footer in a commit body | 2026-12-08T08:33Z
- Answer: past | c5adbd9fe3153f001f412766f860158c38786089 | keep | breaking footer in a commit body | 2026-12-08T08:33Z
- Answer: past | 0374602be083f40267778157ca3033cdcd782067 | keep | body restates the diff | 2026-12-08T08:33Z
- Answer: past | 43f300dc561459caf9f6304f40ac6b58b3ae8a68 | keep | body restates the diff | 2026-12-08T08:33Z
- Answer: past | 0cb0c6eaa1d1f7db56662a077c95faef65809b53 | keep | body restates the diff | 2026-12-08T08:33Z
- Answer: past | d0505a9bc6764b6299613d20fcd9869c22ba1990 | keep | body restates the diff | 2026-12-08T08:33Z
- Answer: past | 188d7aa560739826fcce3b0da8c87101db4c8348 | keep | body restates the diff | 2026-12-08T08:33Z

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed

## Fix round

The second verify left 6 findings. Each went to the owner as a question, and the owner's answers set the route:

- `skills/domain-modeling/SKILL.md` and the domain-modeling row of `skills/CREDITS.md` said that the build carries the capture files. Answer: reword both. The plan commit carries the captures, and the build keeps its question for a file that the plan commit missed.
- The run-folder delta lacked the refine exception. Answer: add it.
- "level" for Autonomy on the page, and "lands" in `proposal.md` and `design.md`. Answer: fix all three.
- The doubled phrase in `skills/owner-gate/SKILL.md` (a lead): fixed in the same commit.
- Past commit `2ce7066` has a title of 72 characters. Answer: keep.

The edits were five sentences and one spec line, so this session made them itself, with no writer. Commit: `d238e18` fix: correct the capture texts and the avoided words.

The test lock holds against `e6925ce`. The full test command passes under the venv with no skip, and the check command and the page check pass.

### Answers

- Answer: past | 2ce70667782b5e3dba63cba9a56cae58eb0e7313 | keep | title of 72 characters | 2026-12-08T08:56Z

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed

## Fix round

The third verify found 3 stale texts, 1 past commit and a moved `main`. The owner then asked for a writing-for-agents review of the skills this change touched. The owner answered each question:

- **Main moved (#41, the compaction hooks).** Answer: merge it now. `6e8a769` merges `origin/main`, with conflicts in `README.md`, `maintainer/test_ledger.py`, `skills/grilling/RUN.md` and `skills/ledger/SKILL.md`. It keeps the `idea` step and the three step commands of this branch, and the `session` field and the hooks of main. `36b65e5` (`Tests-For: verify`) moves the session tests of #41 to the step `idea` and adds `session` to the expected events of the step-idea tests. These test edits were mechanical, so this session made them itself, with no writer. The local `main` was fast-forwarded to `origin/main`.
- **Three stale texts.** Answer: fix all three. The fixture of `maintainer/test_check_page.py` is fixed in `36b65e5`. `skills/prototype/UI.md` and the example in `skills/owner-gate/SKILL.md` are fixed in `aff0a31`.
- **Past commit `d238e18` (no scope).** Answer: keep.
- **The writing-for-agents review.** Three reviewers found 30 findings in the skills that this change touched. The owner chose to apply every one: the twelve fixes where the text sent the agent wrong, the writing-only fixes, and a router table at the top of the idea skill, with `openspec-explore` loaded only on its design-question route. The specs gained the requirement "A design question stops before the grill" and the scenario "The owner parks the change". Tests: `3cda920`. Text: `7a1af59`. `skills/idea/SKILL.md` and `WRITE.md` together shrank from 4,333 to 4,210 words.

The writer of `7a1af59` decided two points:

- The claim check of the build stands after the resume read, as step 7, not right after step 3. The build must know whether it starts at the first slice.
- The `FIRST-COMMIT` phrase of `maintainer/check_tree.py` follows the new text of (d).

The test lock holds against `3cda920`. The full test command passes under the venv with no skip, and the check command and the page check pass.

`aff0a31` has a title of 79 characters. It goes to the owner at the next verify.

### Answers

- Answer: past | d238e18c777ca26e0f484f04a01a4123da612c7a | keep | no scope | 2026-12-08T10:42Z

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed

## Fix round

The fourth verify found 7 problems:

- **The `skills/pr/SKILL.md` splice.** `7a1af59` pasted the second half of the file in twice, under a broken heading. Two tests of `PrSkillShipCase` had passed only on the old copy. The fix removes the copy, and the Ship sentences now name the body update and the mark ready.
- **The design-question route.** In the router it skipped steps 1 and 2: the fresh base, the facts and the claims, which the question-ledger spec needs. The route now runs them first.
- **`docs/reference/build.md`.** It put the claim check after the baseline run. The doc now follows the skill.
- **The draft title and body rule** had no spec. The idea-phase delta gains "The draft takes the title of the change".
- **The bare `@name` copies** went with the splice.
- **Two past commits.** Both answers were keep.

The edits were a removal of the duplicate and a few sentences, so this session made them itself, with no writer. Commit: `94f8c5d` fix(skills): remove the doubled pr text and route design via facts.

The test lock holds against `3cda920`. The full test command passes under the venv with no skip, and the check command and the page check pass.

### Answers

- Answer: past | aff0a31a0655f919baa184c964a6dccf4736b099 | keep | title of 79 characters | 2026-12-08T11:07Z
- Answer: past | 6e8a76921e59d792683471c679e98fe67df839e3 | keep | merge commit in the git merge form with a body | 2026-12-08T11:07Z

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed
