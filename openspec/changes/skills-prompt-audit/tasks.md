# Tasks

## 1. The tree check prints the size of a large skill file

- [x] 1.1 Add tests in a new file `maintainer/test_tree_check_size.py`, at the command line of `maintainer/check_tree.py` on a scratch copy of the tree, for the scenarios A skill file over the figure, A skill file at the figure, The front matter is not counted, A skill file with no front matter, Two skill files over the figure and A reference file is not measured.
- [x] 1.2 Add tests in the same file for the scenarios A size line fails nothing, A failed check with a size line, A wrong call prints no size line and A tree that is no folder prints no size line.
- [x] 1.3 Let `maintainer/check_tree.py` print the size lines after the lines of the checks and before the summary line, as the interface sheet says, with the figure as a named constant; the tests of 1.1 and 1.2 pass, and the other tests of the tree check still pass.
- [x] 1.4 Describe the size line in the head comment of `maintainer/check_tree.py` and in `maintainer/README.md`: what it measures, its form and that it fails nothing; `python3 -I -B maintainer/check_tree.py` on the repo prints its size lines in the form that both texts give.

## 2. The tree check takes the new files of the idea and ship folders

- [x] 2.1 Add tests in `maintainer/test_idea_skill.py`, beside the tests of `SECTIONS.md`, for the scenarios The refine file in the folder of the idea command and Another file in the folder of the idea command.
- [x] 2.2 Add tests in `maintainer/test_tree_check_ship.py`, beside the tests of the ship folder, for the scenarios The failures file in the folder of the ship command and Another file in the folder of the ship command, and let the tests of The folder of the ship command is missing and The repo tree as it stands hold for a ship folder of two files.
- [x] 2.3 Add `REFINE.md` to the files of the idea command and `FAILURES.md` to the files of the ship command in `maintainer/check_tree.py`, name both files in the comment above that list and in the head comment of the script, and say the same in `maintainer/README.md` where it lists the files of a step folder; the tests of 2.1 and 2.2 pass.

## 3. The rules of a refine move to their own file

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 3.1 Create `skills/idea/REFINE.md` with every rule of the section A written change of `skills/idea/SKILL.md`, as that section stands at the build. Change a sentence only where it names its own place, such as "below" or "this file"; read the old section and the new file side by side, and find each rule of the section in the file.
- [x] 3.2 Remove the section from `skills/idea/SKILL.md`. Let the row of the route table for the name of a written change, and each other sentence of `SKILL.md` that named the section, name `REFINE.md` with a link and the condition "when the input names a written change"; `skills/idea/SKILL.md` holds no heading `A written change`, and the tree check finds no link that does not resolve.
- [x] 3.3 Search `skills/`, `docs/reference/` and `openspec/specs/` for `A written change`, and let each pointer to the old section name `REFINE.md` of the `idea-to-code:idea` skill; a second search finds the words only where they are no pointer to that section.
- [x] 3.4 In `docs/reference/idea.md`, where the document describes a refine, name `skills/idea/REFINE.md` with a link, and name five files where it lists the files of the idea command; the check command of the repo exits 0.

## 4. The owner-gate skill gets a file for each gate

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 4.1 Create `skills/owner-gate/PLAN-GATE.md` with the whole procedure of the plan gate, as the text stands at the build: the plan gate and the autonomy, the check of its criteria, how the plan is shown, the owner's answer at the plan gate, and Push and draft; read the old `SKILL.md` and the new file side by side, and find each rule that only the plan gate needs in the file.
- [x] 4.2 Create `skills/owner-gate/RESULT-GATE.md` with the whole procedure of the result gate, as the text stands at the build: the check of its criteria, how the result is shown, the roads of a comment, the approval with comments, the review after feedback, and the commit of the record after the gate; read the old `SKILL.md` and the new file side by side, and find each rule that only the result gate needs in the file.
- [x] 4.3 Reduce `skills/owner-gate/SKILL.md` to what every load needs: the two gates with their criteria, how to tell whether a gate is on, one sentence for each gate that links its file and says when a session reads it, what both gates share while they show the work and wait, the record, the build check and the push check; `python3 -I -B maintainer/check_tree.py` prints no size line for `skills/owner-gate/SKILL.md`.
- [x] 4.4 Search `skills/`, `docs/reference/` and `openspec/specs/` for the name of each section that moved (Push and draft, The plan gate and the autonomy, Apply a gate, the roads of a comment, Review after feedback), and let each pointer name the file that holds the section now. Change the two links to the heading Push and draft in `docs/reference/idea.md` and `docs/reference/ship.md`; the check command of the repo exits 0.
- [x] 4.5 In `docs/reference/optional-parts.md`, in its part on the owner gates, say that the skill has one file for each gate and which file a session reads at which point; each link of the document resolves in the tree check.
- [x] 4.6 Hold `skills/owner-gate/PLAN-GATE.md` against the scenarios The plan gate reads the decisions print and The owner corrects a critical mark of the `context-skills` delta: the file opens the overview with `## Least confident` and the critical behaviours, reads the autonomy with `context-print autonomy`, and writes a correction of a critical mark through `context-record add` and prints `decisions.md` again.

## 5. The slice-build skill gets a file for the start and one for the end of a build

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 5.1 Create `skills/slice-build/BEFORE-FIRST-SLICE.md` with every rule of the section Before the first slice of `skills/slice-build/SKILL.md`, and `skills/slice-build/AFTER-LAST-SLICE.md` with every rule of the section After the last slice, its docs pass and its report, as each section stands at the build. Change a sentence only where it names its own place; read each old section and its new file side by side, and find each rule of the section in the file.
- [x] 5.2 Remove both sections from `skills/slice-build/SKILL.md`. In their place, link each file with its condition: a build reads `BEFORE-FIRST-SLICE.md` before part (a) of its first slice, also on a resume, and `AFTER-LAST-SLICE.md` after the code commit of its last slice. Let each sentence of `SKILL.md` that named a moved section, such as the step 8 of Before the first slice in The runner line, name the new file; `python3 -I -B maintainer/check_tree.py` prints no size line for `skills/slice-build/SKILL.md`.
- [x] 5.3 Search `skills/`, `docs/reference/` and `openspec/specs/` for `Before the first slice` and `After the last slice`, and let each pointer name the file that holds the section now: `skills/build/SKILL.md` among them, and the four links of `docs/reference/build.md`, which name the new files; the check command of the repo exits 0.
- [x] 5.4 Hold `skills/slice-build/BEFORE-FIRST-SLICE.md` against the scenarios The first slice waits for the check and A claim that changed of the `context-skills` delta: the file runs `context-record check --claims` before the first slice, and on a changed mark writes a later `claim`, writes no test and names `/idea-to-code:idea <change>`.
- [x] 5.5 Let check 8 of `maintainer/check_tree.py` require the files `skills/slice-build/BEFORE-FIRST-SLICE.md` and `skills/slice-build/AFTER-LAST-SLICE.md` in place of the headings Before the first slice and After the last slice, and name them in the line of check 8 in `maintainer/README.md`; the check command of the repo exits 0.

## 6. The setup skill gets a file for the path of a workspace

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 6.1 Create `skills/setup/WORKSPACE.md` with every rule of the section The path of a workspace of `skills/setup/SKILL.md`, as it stands at the build. Change a sentence only where it names its own place, such as "above" or "step 1 above", which now names `SKILL.md`; read the old section and the new file side by side, and find each rule of the section in the file.
- [x] 6.2 Remove the section from `skills/setup/SKILL.md`. Let each sentence of The kind of the folder that sends a workspace on, and each other sentence that named the section, name `WORKSPACE.md` with a link; `python3 -I -B maintainer/check_tree.py` prints no size line for `skills/setup/SKILL.md`.
- [x] 6.3 Search `skills/`, `docs/reference/` and `openspec/specs/` for `The path of a workspace`, let each pointer name `WORKSPACE.md` of the setup skill, and in `docs/reference/setup.md`, where it describes a workspace, name the file with a link; the check command of the repo exits 0.

## 7. The ship command gets a file for the roads of a failed answer

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 7.1 Create `skills/ship/FAILURES.md` with the road of each answer of `ship.py merge` and of `ship.py checks` other than `merge: clean`, `checks: green` and `checks: none`, from the stages Push and checks and Archive of `skills/ship/SKILL.md`, and with the paragraph After the archive commit, as they stand at the build. Group the roads by stage and item, under headings that a link can name. Read the old stages and the new file side by side, and find each road in the file.
- [x] 7.2 Remove those roads and the paragraph from `skills/ship/SKILL.md`. Keep the road of a clean merge test and of green or absent checks in each item, and at each call whose answer is another, link the heading of its road in `FAILURES.md`; `python3 -I -B maintainer/check_tree.py` prints no size line for `skills/ship/SKILL.md`.
- [x] 7.3 Search `skills/`, `docs/reference/` and `openspec/specs/` for `After the archive commit` and for each moved road, and let each pointer into `skills/ship/SKILL.md` name `FAILURES.md` where the road stands now. In `docs/reference/ship.md`, where it describes the stages Push and checks and Archive, name the file with a link, and keep its own heading After the archive commit; the check command of the repo exits 0.
