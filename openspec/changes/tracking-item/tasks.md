## 1. A workspace names its tracker at version 6

- [ ] 1.1 Add tests for the scenarios A workspace with a tracker, A workspace tracker of another kind and A workspace tracker with no place, on fixture folders of a workspace file, through the command line of the check script.
- [ ] 1.2 Add tests for the scenarios of The step to version 6, A repo file with a tracker in a workspace and A workspace file with a tracker in a repo, through the command line of the migration program, and for The step to version 6 of Each step of the program has a test on an old file, with an example file of version 5.
- [ ] 1.3 Add a test for The section of version 6 of the migration guide, and move the tests that name the current version 4 to version 6, A fresh repo of setup included.
- [ ] 1.4 Let the check script accept `workspace.tracker` with the check of `repo.tracker`, and raise its current version to 6.
- [ ] 1.5 Add the step to version 6 to the migration program, and move the tracker in `--kind workspace` and `--kind repo`.
- [ ] 1.6 Add the section `## Version 6` to `skills/setup/MIGRATE.md`, the rows of `workspace.tracker` to `skills/setup/CONFIG.md`, and the record `maintainer/fixtures/setup-version/6/`.
- [ ] 1.7 Write `version: 6` where setup writes the version, and name `workspace.tracker` in the comment of the workspace block of `examples/i2c.yaml`.

## 2. A run of the workspace writes a tracking item

- [ ] 2.1 Add tests for the scenarios A new item of two repos and The text of the item, on the text of `skills/tracking/ITEM.md`.
- [ ] 2.2 Add tests for the scenarios A workspace with a tracker, No approval of the list and A workspace with no tracker, on the text of `skills/grilling/WORKSPACE.md` and `examples/workspace-guide.md`.
- [ ] 2.3 Make the skill folder `skills/tracking/`: `SKILL.md` with its name and a description that says the user invokes it to find and pick an open tracking item, and `ITEM.md` with its sections The item and Write an item. Add `tracking` to the skill list of `maintainer/check_tree.py`, and a row for `idea-to-code:tracking` to the table of method skills in `README.md`, which then counts sixteen.
- [ ] 2.4 Let A run of the workspace in `WORKSPACE.md` write the item by `ITEM.md` after the owner approves the list, and end each idea line with `Part of`; keep the ending of today with no `workspace.tracker`.
- [ ] 2.5 Name the tracking item in the third place of the work in `examples/workspace-guide.md`, and its hash in the record of version 6.

## 3. Setup asks for the tracker of a workspace

- [ ] 3.1 Add tests for the scenarios The questions of a workspace, A workspace with a tracker, The child repos name one tracker, No tracker and A repo below a workspace with a tracker, on the text of the setup skill.
- [ ] 3.2 Add the fourth question of The path of a workspace in `skills/setup/SKILL.md`, with its recommendation and the key it writes.
- [ ] 3.3 Let the question on `repo.tracker` recommend the place of `workspace.tracker` in a repo below a workspace.

## 4. A repo run joins a tracking item

- [ ] 4.1 Add tests for the scenarios The repo names a tracker, The proposal of a change of an item, The draft of a change of an item and An edit of one line, on the text of `ITEM.md`, `skills/idea/SKILL.md` and `skills/pr/SKILL.md`.
- [ ] 4.2 Add the section Join an item to `ITEM.md`.
- [ ] 4.3 Let the track question of `skills/idea/SKILL.md` ask, with `repo.tracker`, whether the work is part of an open item, and give the proposal of a change of an item its `Part of` line.
- [ ] 4.4 Let `skills/pr/SKILL.md` end the body of a change of an item with its `Part of` line before a squash footer, and add the link to the item at the draft.

## 5. The tick, the close and the Board initiative

- [ ] 5.1 Add tests for the scenarios The owner asks for a tick of a merged pull request, The pull request is still open, The last line, No ask, A run of the workspace writes an item and A repo run of the item, on the text of `ITEM.md` and `skills/inbox/SKILL.md`.
- [ ] 5.2 Add the section Tick and close to `ITEM.md`.
- [ ] 5.3 Add the initiative of an item to The Board of `skills/inbox/SKILL.md`.

## 6. The tracking skill lists the open items and starts the next step

- [ ] 6.1 Add tests for the scenarios The list in a workspace, The list in a repo, A merged line that is not ticked, No tracker, A session starts, A line with no change and A parked change, on the text of `skills/tracking/SKILL.md`.
- [ ] 6.2 Add the sections Find the open items, Read each item, In a repo and The pick to `skills/tracking/SKILL.md`.
