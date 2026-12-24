# The debt skill change as a case for the shape of a review

Counted on 2026-12-16 with `count_parts.py <checkout that holds the branch debt-skill>`, beside this file. It runs `git diff --numstat` for each part of the build, without the change folder, and sorts each file by the rule of Plannotator (see the evidence on the file kinds). One split is added that Plannotator does not make: a Markdown file under `skills/` is counted as skill text, because in this repo a skill text is the product and not its documentation.

A file that several parts changed counts once for each part.

| Part | code | tests | skill text | docs |
| --- | --- | --- | --- | --- |
| S1 pick and release | 2 files, +88 | 1 files, +579 | 1 files, +24 | - |
| S2 sorted list | 1 files, +56 | 1 files, +337 | - | - |
| S3 issue from an entry | 1 files, +81 | 1 files, +576 | - | - |
| S4 proposals for picked entries | 1 files, +81 | 1 files, +525 | - | - |
| S5 the debt skill text | - | - | 2 files, +71 | - |
| S6 the thread of the skill | - | - | 1 files, +2 | - |
| docs pass | 2 files, +2 | - | 1 files, +4 | 4 files, +36 |
| fix round 1 | 2 files, +26 | 4 files, +225 | 3 files, +16 | 3 files, +8 |
| fix round 2 | 1 files, +26 | 2 files, +280 | 3 files, +16 | 2 files, +5 |
| fix round 3 | - | - | 2 files, +5 | 2 files, +4 |
| fix round 4 | - | - | 1 files, +6 | - |
| fix round 5 | 1 files, +1 | - | 1 files, +2 | - |
| **All parts** | 11 files, +361 | 10 files, +2522 | 15 files, +146 | 11 files, +53 |

23 files in all; 10 changed by more than one part
  skills/debt/SKILL.md <- S1, S5, fix round 1, fix round 2, fix round 3, fix round 4, fix round 5
  skills/slice-build/debt.py <- S1, S2, S3, S4, fix round 1, fix round 2, fix round 5
  docs/reference/other-roads.md <- docs pass, fix round 1, fix round 2, fix round 3
  skills/debt/TIDY.md <- S5, fix round 1, fix round 2
  docs/reference/verify.md <- docs pass, fix round 1, fix round 2
  maintainer/test_debt_pick.py <- S1, fix round 1
  maintainer/test_debt_picked.py <- S4, fix round 1
  skills/inbox/SKILL.md <- S6, fix round 3

The net diff of the same commits is 23 files, 2,941 added and 37 removed lines.

The three behaviours that the plan of the change marked as critical (from `decisions.md` of the archived change): Picking an entry marks it picked (lost data), Tidy closes only the entries that the owner confirms (lost data), An issue from an entry passes its text to no shell (security).
