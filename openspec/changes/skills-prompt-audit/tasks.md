# Tasks

## 1. The tree check prints the size of a large skill file

- [ ] 1.1 Add tests in a new file `maintainer/test_tree_check_size.py`, at the command line of `maintainer/check_tree.py` on a scratch copy of the tree, for the scenarios A skill file over the figure, A skill file at the figure, The front matter is not counted, A skill file with no front matter, Two skill files over the figure and A reference file is not measured.
- [ ] 1.2 Add tests in the same file for the scenarios A size line fails nothing, A failed check with a size line, A wrong call prints no size line and A tree that is no folder prints no size line.
- [ ] 1.3 Let `maintainer/check_tree.py` print the size lines after the lines of the checks and before the summary line, as the interface sheet says, with the figure as a named constant; the tests of 1.1 and 1.2 pass, and the other tests of the tree check still pass.
- [ ] 1.4 Describe the size line in the head comment of `maintainer/check_tree.py` and in `maintainer/README.md`: what it measures, its form and that it fails nothing; `python3 -I -B maintainer/check_tree.py` on the repo prints its size lines in the form that both texts give.

## 2. The tree check takes the refine file of the idea folder

- [ ] 2.1 Add tests in `maintainer/test_idea_skill.py`, beside the tests of `SECTIONS.md`, for the scenarios The refine file in the folder of the idea command and Another file in the folder of the idea command.
- [ ] 2.2 Add `REFINE.md` to the files of the idea command in `maintainer/check_tree.py`, and name the file in the comment above that list; the tests of 2.1 pass.

## 3. The rules of a refine move to their own file

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 3.1 Create `skills/idea/REFINE.md` with every rule of the section A written change of `skills/idea/SKILL.md`, as that section stands at the build. Change a sentence only where it names its own place, such as "below" or "this file"; read the old section and the new file side by side, and find each rule of the section in the file.
- [ ] 3.2 Remove the section from `skills/idea/SKILL.md`. Let the row of the route table for the name of a written change, and each other sentence of `SKILL.md` that named the section, name `REFINE.md` with a link and the condition "when the input names a written change"; `skills/idea/SKILL.md` holds no heading `A written change`, and the tree check finds no link that does not resolve.
- [ ] 3.3 Search `skills/`, `docs/reference/` and `openspec/specs/` for `A written change`, and let each pointer to the old section name `REFINE.md` of the `idea-to-code:idea` skill; a second search finds the words only where they are no pointer to that section.
- [ ] 3.4 In `docs/reference/idea.md`, where the document describes a refine, name `skills/idea/REFINE.md` with a link, and name five files where it lists the files of the idea command; the check command of the repo exits 0.

## 4. The owner-gate skill gets a file for each gate

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 4.1 Create `skills/owner-gate/PLAN-GATE.md` with the whole procedure of the plan gate, as the text stands at the build: the plan gate and the autonomy, the check of its criteria, how the plan is shown, the owner's answer at the plan gate, and Push and draft; read the old `SKILL.md` and the new file side by side, and find each rule that only the plan gate needs in the file.
- [ ] 4.2 Create `skills/owner-gate/RESULT-GATE.md` with the whole procedure of the result gate, as the text stands at the build: the check of its criteria, how the result is shown, the roads of a comment, the approval with comments, the review after feedback, and the commit of the record after the gate; read the old `SKILL.md` and the new file side by side, and find each rule that only the result gate needs in the file.
- [ ] 4.3 Reduce `skills/owner-gate/SKILL.md` to what every load needs: the two gates with their criteria, how to tell whether a gate is on, one sentence for each gate that links its file and says when a session reads it, what both gates share while they show the work and wait, the record, the build check and the push check; `python3 -I -B maintainer/check_tree.py` prints no size line for `skills/owner-gate/SKILL.md`.
- [ ] 4.4 Search `skills/`, `docs/reference/` and `openspec/specs/` for the name of each section that moved (Push and draft, The plan gate and the autonomy, Apply a gate, the roads of a comment, Review after feedback), and let each pointer name the file that holds the section now. Change the two links to the heading Push and draft in `docs/reference/idea.md` and `docs/reference/ship.md`; the check command of the repo exits 0.
- [ ] 4.5 In `docs/reference/optional-parts.md`, in its part on the owner gates, say that the skill has one file for each gate and which file a session reads at which point; each link of the document resolves in the tree check.
