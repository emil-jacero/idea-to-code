"""Tests for the trial records: S7 of merge-explore-propose and S6 of build-apply-lessons.

The seam is the trial record of the change, read by a unit test. The trial itself ran in
headless sessions on a scratch repo; this test does not run a session. It checks that the record
stands where the change keeps it, and that it gives each scenario of the trial its verdict.

The contract (the writer of the record follows it):

- The record is `evidence/trial.md` of the change folder: `openspec/changes/merge-explore-propose/`
  before the archive, `openspec/changes/archive/<date>-merge-explore-propose/` after it. The test
  finds it in either place, so it keeps passing after the archive.
- The record names each of the five scenarios of the trial, The grill writes no file of the
  checkout, An open entry holds the write back, The plan gate waits, The plan gate has its
  outcome and A run that stopped in explore, on one line with its verdict: the scenario name,
  a colon, then `holds`, `holds in part`, `does not hold` or `fails` (case ignored).

The record of `build-apply-lessons` (slice S6) follows the same contract, in its own change folder
or its archive, with the seven parts of its trial: The five kept skills, The warning after an
update, The flaw stops the build, The refine keeps S1, The resumed build writes S2's tests again,
The CLI confirms the ticks and The checklist per slice. The test asks for a verdict line per part,
not for `holds`: a part that does not hold stays in the record with its verdict, and the test
does not hide it. A typographic apostrophe in a part name counts as a plain one.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHANGES = REPO_ROOT / "openspec" / "changes"
CHANGE = "merge-explore-propose"
RECORD = Path("evidence") / "trial.md"

SCENARIOS = (
    "The grill writes no file of the checkout",
    "An open entry holds the write back",
    "The plan gate waits",
    "The plan gate has its outcome",
    "A run that stopped in explore",
)
VERDICT = r"\s*:\s*(holds in part|holds|does not hold|fails)\b"


LESSONS = "build-apply-lessons"
LESSONS_PARTS = (
    "The five kept skills",
    "The warning after an update",
    "The flaw stops the build",
    "The refine keeps S1",
    "The resumed build writes S2's tests again",
    "The CLI confirms the ticks",
    "The checklist per slice",
)


def records(change=CHANGE):
    """Each trial record of the change, in the change folder or in the archive."""
    found = []
    active = CHANGES / change / RECORD
    if active.is_file():
        found.append(active)
    found += sorted(p / RECORD for p in (CHANGES / "archive").glob(f"*-{change}")
                    if (p / RECORD).is_file())
    return found


class TheTrialRecord(unittest.TestCase):
    """Done when of S7: the findings stand in `evidence/trial.md` of this change folder."""

    def test_guard_the_trial_record_stands_in_the_change_folder_or_its_archive(self):
        self.assertTrue(records(), f"no {RECORD} in openspec/changes/{CHANGE}/ or in "
                        f"openspec/changes/archive/<date>-{CHANGE}/")

    def test_guard_the_record_gives_each_scenario_of_the_trial_its_verdict(self):
        found = records()
        self.assertTrue(found, f"no trial record of {CHANGE}")
        for path in found:
            text = path.read_text(encoding="utf-8")
            for name in SCENARIOS:
                with self.subTest(record=str(path.relative_to(REPO_ROOT)), scenario=name):
                    pattern = re.compile(re.escape(name) + VERDICT, re.I)
                    self.assertTrue(any(pattern.search(line) for line in text.splitlines()),
                                    f"{path.relative_to(REPO_ROOT)} gives no verdict for "
                                    f"the scenario {name!r}")



class TheTrialRecordOfBuildApplyLessons(unittest.TestCase):
    """Done when of S6 of build-apply-lessons: `evidence/trial.md` records each part with its
    outcome."""

    def test_the_trial_record_stands_in_the_change_folder_or_its_archive(self):
        self.assertTrue(records(LESSONS), f"no {RECORD} in openspec/changes/{LESSONS}/ or in "
                        f"openspec/changes/archive/<date>-{LESSONS}/")

    def test_the_record_gives_each_part_of_the_trial_its_verdict(self):
        found = records(LESSONS)
        self.assertTrue(found, f"no trial record of {LESSONS}")
        for path in found:
            text = path.read_text(encoding="utf-8").replace("\u2019", "'")
            for name in LESSONS_PARTS:
                with self.subTest(record=str(path.relative_to(REPO_ROOT)), part=name):
                    pattern = re.compile(re.escape(name) + VERDICT, re.I)
                    self.assertTrue(any(pattern.search(line) for line in text.splitlines()),
                                    f"{path.relative_to(REPO_ROOT)} gives no verdict for "
                                    f"the part {name!r}")


if __name__ == "__main__":
    unittest.main()
