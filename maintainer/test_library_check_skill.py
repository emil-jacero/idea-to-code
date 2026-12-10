"""Tests for slice S5 of idea-seams-and-program-design: the library check as side work, and the
libraries of a plan.

The seam is the text of the skill files: skills/library-check/SKILL.md (its sections
`## The reader`, `## The sheet goes to the owner` and `## When the check does not run`),
skills/idea/LEVELS.md (the topic libraries and `## Side work`), skills/idea/SECTIONS.md (its
section `## Libraries`) and skills/grilling/MODELS.md (the row of the reader). No test runs a
session: whether a session follows a rule is the live check of verify.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence, or in one list together with the lead line right above it
  (a passage). A sentence ends at a full stop, at a question or exclamation mark, or at the end
  of a line. A test looks for one sentence or passage that holds every key pattern of its rule,
  case ignored. A missing file or section reads as an empty text, so each test fails on its
  assertion.
- Sizes stand in backticks: `small`, `medium`, `large`.
- A key of the config file stands in plain words: the skill says "side steps are off" and names
  no dotted key.
- One test runs the example line of the script in skills/library-check/SKILL.md that names
  `--answers`, on the saved answers of the fixture of that library, with the network refused.
"""

import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
LIBRARY_CHECK = SKILLS / "library-check" / "SKILL.md"
SCRIPT = SKILLS / "library-check" / "library_check.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "library-check"
LEVELS = SKILLS / "idea" / "LEVELS.md"
SECTIONS_MD = SKILLS / "idea" / "SECTIONS.md"
MODELS = SKILLS / "grilling" / "MODELS.md"

READER_HEADING = "The reader"
OWNER_HEADING = "The sheet goes to the owner"
NOT_RUN_HEADING = "When the check does not run"
LIBRARIES_HEADING = "Libraries"
SIDE_WORK_HEADING = "Side work"

NO_CALL = r"\bno call\b|\bnot call\b|\bnever call|\bcalls? no\b|\bdoes not run\b|\bruns? no\b"
NOT_CHECKED = r"\bnot checked\b|\bcheck did not run\b|\bwas not checked\b"
DOTTED_KEY = r"`?parts\.side_steps`?"

# Runs the script as __main__ with every outside connection refused. The first argument after
# `-c` is the log file, the rest is the command line of the script.
NO_NETWORK = r"""
import os, runpy, socket, sys
log = sys.argv[1]
def refuse(*args, **kwargs):
    with open(log, "a", encoding="utf-8") as fh:
        fh.write("network call: %r\n" % (args[1:] if args else (),))
    raise OSError("the network is off in this test")
socket.socket.connect = refuse
socket.socket.connect_ex = refuse
socket.create_connection = refuse
socket.getaddrinfo = refuse
sys.argv = sys.argv[2:]
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def read_or_empty(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def section_of(text, heading):
    """The `##` section of text whose heading is the given words, up to the next `##` heading."""
    m = re.search(r"(?ms)^## %s\s*\n(.*?)(?=^## |\Z)" % re.escape(heading), text)
    return m.group(1) if m else ""


def sentences(text):
    out = []
    for line in text.splitlines():
        for part in re.split(r"(?<=[.!?])\s+", line.strip()):
            if part:
                out.append(part)
    return out


def passages(text):
    """Each sentence of text, and each list together with the lead line right above it (one
    blank line may stand between them)."""
    out = list(sentences(text))
    lines = text.splitlines()
    item = r"[ \t]*(?:[-*] |\d+\. |\|)"
    i = 0
    while i < len(lines):
        if re.match(item, lines[i]):
            j = i
            while j < len(lines) and (re.match(item, lines[j])
                                      or (lines[j].startswith("  ") and lines[j].strip())):
                j += 1
            k = i - 1
            if k >= 0 and not lines[k].strip():
                k -= 1
            lead = lines[k] if k >= 0 and not re.match(r"[ \t]*(?:[-*] |\d+\. |#)", lines[k]) else ""
            out.append(lead + "\n" + "\n".join(lines[i:j]))
            i = j
        else:
            i += 1
    return out


def find_passage(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    for p in passages(text):
        if all(x.search(p) for x in pats):
            return p
    return None


class TextCase(unittest.TestCase):
    def skill(self):
        return read_or_empty(LIBRARY_CHECK)

    def reader(self):
        return section_of(self.skill(), READER_HEADING)

    def owner(self):
        return section_of(self.skill(), OWNER_HEADING)

    def not_run(self):
        return section_of(self.skill(), NOT_RUN_HEADING)

    def levels(self):
        return read_or_empty(LEVELS)

    def libraries(self):
        return section_of(read_or_empty(SECTIONS_MD), LIBRARIES_HEADING)

    def assertRule(self, text, name, *patterns):
        self.assertIsNotNone(find_passage(text, *patterns),
                             f"no sentence or list of {name} holds all of {patterns}")

    def assertHeading(self, path, heading):
        self.assertIn("## %s" % heading, read_or_empty(path).splitlines(),
                      "%s holds no section ## %s" % (path.relative_to(REPO_ROOT), heading))


# ---------------------------------------------------------------------------
# library-check: A reader judges what a script cannot
# ---------------------------------------------------------------------------

READER = "## %s of skills/library-check/SKILL.md" % READER_HEADING


class ALibraryThatIsNewToTheRepo(TextCase):
    """Scenario: A library that is new to the repo. The folder of the check holds `sheet.md`
    and `reader.md`, and `reader.md` holds one line for each flag of the sheet."""

    def test_the_skill_holds_the_section_the_reader(self):
        self.assertHeading(LIBRARY_CHECK, READER_HEADING)

    def test_one_reader_starts_after_the_script_for_a_library_new_to_the_repo(self):
        self.assertRule(self.reader(), READER, r"\breader\b", r"\bafter\b", r"\bscript\b",
                        r"\bnew to the repo\b")

    def test_the_reader_gets_the_sheet_and_the_facts(self):
        self.assertRule(self.reader(), READER, r"\breader\b", r"\bsheet\b", r"\bfacts\b")

    def test_the_reader_looks_for_a_look_alike_name_that_is_more_popular(self):
        self.assertRule(self.reader(), READER, r"\blook-alike\b", r"\bmore popular\b")

    def test_the_reader_reads_how_the_project_handles_security_reports(self):
        self.assertRule(self.reader(), READER, r"\bsecurity reports?\b", r"\bproject\b")

    def test_the_reader_says_for_each_flag_whether_it_is_real_with_its_source(self):
        self.assertRule(self.reader(), READER, r"\b(each|every) flag\b", r"\breal\b",
                        r"\bsource\b")

    def test_the_reader_writes_reader_md_beside_the_sheet(self):
        self.assertRule(self.reader(), READER, r"`reader\.md`", r"\bbeside\b|\bnext to\b",
                        r"\bsheet\b")

    def test_reader_md_holds_one_line_for_each_flag(self):
        self.assertRule(self.reader(), READER, r"`reader\.md`|\bit writes\b|\bholds\b",
                        r"\bone line\b", r"\b(each|every) flag\b")


class AChangedVersion(TextCase):
    """Scenario: A changed version. The folder of the check holds `sheet.md` and no
    `reader.md`."""

    def test_a_changed_version_gets_the_script_only(self):
        self.assertRule(self.reader(), READER,
                        r"\bchanged version\b|\bversion\b.*\bchang",
                        r"\bscript only\b|\bonly the script\b|\bno reader\b")


# ---------------------------------------------------------------------------
# library-check: The library check is side work of Program design
# ---------------------------------------------------------------------------

OWNER = "## %s of skills/library-check/SKILL.md" % OWNER_HEADING
SIDE_WORK = "## %s of skills/idea/LEVELS.md" % SIDE_WORK_HEADING


class TheSheetGoesWithTheQuestion(TextCase):
    """Scenario: The sheet goes with the question. The question names the sheet of that library,
    and the entry of the question names the folder of the check as its evidence."""

    def test_the_skill_holds_the_section_the_sheet_goes_to_the_owner(self):
        self.assertHeading(LIBRARY_CHECK, OWNER_HEADING)

    def test_the_question_on_a_new_library_names_the_sheet(self):
        self.assertRule(self.owner(), OWNER, r"\bquestion\b", r"\bnew library\b|\blibrary\b",
                        r"\bnames?\b", r"\bsheet\b")

    def test_the_session_says_for_each_flag_whether_it_holds_it_to_be_real(self):
        self.assertRule(self.owner(), OWNER, r"\bsession\b|\byou\b", r"\b(each|every) flag\b",
                        r"\breal\b")

    def test_the_entry_names_the_folder_of_the_check_as_its_evidence(self):
        self.assertRule(self.owner(), OWNER, r"\bentry\b", r"\bfolder of the check\b",
                        r"\bevidence\b")

    def test_side_work_names_the_library_check_in_a_folder_of_the_evidence(self):
        self.assertRule(section_of(self.levels(), SIDE_WORK_HEADING), SIDE_WORK,
                        r"\blibrary check\b|`?library-check`?", r"\bfolder\b", r"\bevidence\b")

    def test_the_library_check_runs_before_the_question_on_the_library(self):
        self.assertRule(section_of(self.levels(), SIDE_WORK_HEADING), SIDE_WORK,
                        r"\blibrary check\b|`?library-check`?", r"\bbefore\b", r"\bquestion\b")

    def test_the_folder_is_named_before_the_check_starts(self):
        self.assertRule(section_of(self.levels(), SIDE_WORK_HEADING), SIDE_WORK,
                        r"\blibrary check\b|`?library-check`?", r"\bfolder\b",
                        r"\bbefore the check starts\b|\bbefore it starts\b")


# ---------------------------------------------------------------------------
# library-check: With side steps off the library check does not run
# library-check: A private library is not sent to a public service
# ---------------------------------------------------------------------------

NOT_RUN = "## %s of skills/library-check/SKILL.md" % NOT_RUN_HEADING


class SideStepsAreOff(TextCase):
    """Scenario: Side steps are off. The session makes no call of the script, and the question to
    the owner says that the library was not checked."""

    def test_the_skill_holds_the_section_when_the_check_does_not_run(self):
        self.assertHeading(LIBRARY_CHECK, NOT_RUN_HEADING)

    def test_with_side_steps_off_the_session_calls_no_script(self):
        self.assertRule(self.not_run(), NOT_RUN, r"\bside steps are off\b", NO_CALL)

    def test_the_question_then_says_that_the_check_did_not_run(self):
        self.assertRule(self.not_run(), NOT_RUN, r"\bquestion\b",
                        r"\b(check|library)\b.*\b(did not run|not checked)\b")

    def test_the_skill_names_the_switch_in_plain_words_and_no_dotted_key(self):
        self.assertIn("side steps are off", self.not_run())
        self.assertIsNone(re.search(DOTTED_KEY, self.skill()),
                          "skills/library-check/SKILL.md names the key of the side steps by its "
                          "dotted name")


class ALibraryThatTheOwnerNamesAsPrivate(TextCase):
    """Scenario: A library that the owner names as private. The session makes no call of the
    script for it, and the Libraries section of the design says that it was not checked."""

    def test_no_call_of_the_script_for_a_library_that_the_owner_names_as_private(self):
        self.assertRule(self.not_run(), NOT_RUN, r"\bowner\b", r"\bprivate\b", NO_CALL)

    def test_the_plan_lists_such_a_library_as_not_checked(self):
        self.assertRule(self.not_run(), NOT_RUN, r"\bplan\b|\bLibraries\b|\bdesign\b",
                        NOT_CHECKED)

    def test_the_libraries_section_holds_the_words_not_checked(self):
        self.assertRule(self.libraries(), "## Libraries of skills/idea/SECTIONS.md",
                        r"\bnot checked\b")


class ARepoWithARegistryOfItsOwn(TextCase):
    """Scenario: A repo with a registry of its own. The session makes no call of the script for
    that library."""

    def test_no_call_for_a_library_whose_package_manager_names_a_registry_of_its_own(self):
        self.assertRule(self.not_run(), NOT_RUN, r"\bpackage manager\b",
                        r"\bregistry of its own\b|\bown registry\b", NO_CALL)


# ---------------------------------------------------------------------------
# idea-phase: The plan names every library
# ---------------------------------------------------------------------------

LIBRARIES = "## Libraries of skills/idea/SECTIONS.md"


class AChangeThatAddsOneLibrary(TextCase):
    """Scenario: A change that adds one library. The Libraries section of the design names its
    package system, its name and its version, says that it is new, and names its library sheet."""

    def test_sections_md_holds_the_section_libraries(self):
        self.assertHeading(SECTIONS_MD, LIBRARIES_HEADING)

    def test_the_section_names_each_library_that_the_change_adds_or_whose_version_it_changes(self):
        self.assertRule(self.libraries(), LIBRARIES, r"\b(each|every) library\b", r"\badds?\b",
                        r"\bversion\b", r"\bchanges?\b")

    def test_a_library_line_holds_system_name_version_new_and_sheet(self):
        self.assertRule(self.libraries(), LIBRARIES, r"\bpackage system\b", r"\bname\b",
                        r"\bversion\b", r"\bnew\b", r"\bsheet\b")

    def test_a_new_library_is_a_question_with_its_sheet_an_alternative_and_own_code(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md", r"\bnew to the repo\b",
                        r"\bquestion\b", r"\bowner\b", r"\bsheet\b", r"\b(one )?alternative\b",
                        r"\bown code\b", r"\b(rough )?size\b")

    def test_the_topic_libraries_names_the_library_check(self):
        topics = section_of(self.levels(), "The topics of Program design")
        self.assertRule(topics, "## The topics of Program design of skills/idea/LEVELS.md",
                        r"\blibrar(y|ies)\b", r"`idea-to-code:library-check`|\blibrary check\b")


class AChangeThatAddsNoLibrary(TextCase):
    """Scenario: A change that adds no library. The Libraries section of the design holds the
    word `none`."""

    def test_the_section_holds_the_word_none_when_there_is_no_library(self):
        self.assertRule(self.libraries(), LIBRARIES, r"`none`|\bnone\b",
                        r"\bno library\b|\badds? no\b|\bthere is none\b|\bchanges? no\b")


# ---------------------------------------------------------------------------
# idea-phase: A library is preferred in a fixed order
# ---------------------------------------------------------------------------

ORDER = [r"\blanguage\b", r"\brepo already has\b|\brepo has\b", r"\bnew library\b",
         r"\bown code\b"]


class OrderCase(TextCase):
    def order(self):
        passage = find_passage(self.levels(), r"\bprefer", *ORDER)
        self.assertIsNotNone(passage, "no sentence or list of skills/idea/LEVELS.md names the "
                                      "order of preference of a library")
        return [re.search(p, passage, re.I).start() for p in ORDER], passage


class TheLanguageAlreadyGivesIt(OrderCase):
    """Scenario: The language already gives it. The session proposes no new library for it."""

    def test_what_the_language_gives_comes_first(self):
        places, _ = self.order()
        self.assertEqual(places[0], min(places),
                         "what the language gives is not the first of the order")

    def test_the_order_holds_where_no_rule_of_the_repo_says_otherwise(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md", r"\bprefer", r"\brule\b",
                        r"\botherwise\b")


class TheRepoAlreadyHasALibraryForIt(OrderCase):
    """Scenario: The repo already has a library for it. The session proposes that library, and no
    new one."""

    def test_the_four_kinds_stand_in_the_fixed_order(self):
        places, passage = self.order()
        self.assertEqual(places, sorted(places),
                         "the order of preference is not language, repo, new library, own code: "
                         "%r" % passage)

    def test_own_code_is_for_a_small_need(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md", r"\bown code\b",
                        r"\bsmall\b")


# ---------------------------------------------------------------------------
# idea-phase: A library that the registry does not know is never proposed
# ---------------------------------------------------------------------------


class ANameThatTheRegistryDoesNotKnow(TextCase):
    """Scenario: A name that the registry does not know. The session puts no question to the
    owner that proposes that library."""

    def test_a_name_that_the_registry_does_not_know_is_never_proposed(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md", r"\bregistry\b",
                        r"\bdoes not know\b|\bunknown\b", r"\bnever propos")


class ALibraryOfAPrivateRegistry(TextCase):
    """Scenario: A library of a private registry. The Libraries section of the design names it
    with the words that it was not checked."""

    def test_a_library_that_the_owner_names_and_no_sheet_covers_stands_as_not_checked(self):
        text = self.levels() + "\n" + self.libraries()
        self.assertRule(text, "skills/idea/LEVELS.md or ## Libraries of skills/idea/SECTIONS.md",
                        r"\bowner\b", r"\bregistry\b|\bno sheet\b", r"\bnot checked\b")


# ---------------------------------------------------------------------------
# sub-agent-models: Each sub-agent of the flow has a size
# ---------------------------------------------------------------------------


class ModelsCase(TextCase):
    def models(self):
        return read_or_empty(MODELS)

    def assertModelsRule(self, *patterns):
        self.assertRule(self.models(), "skills/grilling/MODELS.md", *patterns)


class TheWritersOfASlice(ModelsCase):
    """Scenario: The writers of a slice. Guard: the sizes of the two writers stand before this
    change and stay."""

    def test_guard_the_test_writer_is_large_and_the_code_writer_medium(self):
        self.assertModelsRule(r"\btest writer\b", r"`large`")
        self.assertModelsRule(r"\bcode writer\b", r"`medium`")


class AResearchRun(ModelsCase):
    """Scenario: A research run. Guard: the size stands before this change and stays."""

    def test_guard_a_research_run_is_small(self):
        self.assertModelsRule(r"\bresearch run\b", r"`small`")


class TheWriterOfTheResultGateGuide(ModelsCase):
    """Scenario: The writer of the result-gate guide. Guard: the size stands before this change
    and stays."""

    def test_guard_the_writer_of_the_result_gate_guide_is_medium(self):
        self.assertModelsRule(r"\bresult[- ]gate guide\b", r"`medium`")


class TheReaderOfALibraryCheck(ModelsCase):
    """Scenario: The reader of a library check. The reader is started at the size `medium`."""

    def test_the_table_gives_the_reader_of_a_library_check_the_size_medium(self):
        self.assertModelsRule(r"\breader of a library check\b", r"`medium`")

    def test_the_skill_starts_the_reader_at_the_size_medium(self):
        self.assertRule(self.reader(), READER, r"\breader\b|\bsub-agent\b", r"`medium`")

    def test_the_skill_links_models_md(self):
        self.assertIn("MODELS.md", self.skill(), "skills/library-check/SKILL.md links no MODELS.md")

    def test_guard_the_skill_names_no_model(self):
        # Guard: "Only the table names a model" holds before the change and stays.
        bad = [s for s in sentences(self.skill())
               if re.search(r"\b(haiku|sonnet|opus)\b", s, re.I)]
        self.assertEqual(bad, [], "skills/library-check/SKILL.md names a model")


# ---------------------------------------------------------------------------
# Done when: the example line of the script runs on saved answers with exit 0
# ---------------------------------------------------------------------------


class TheExampleLineRunsOnSavedAnswers(unittest.TestCase):
    """Done when: the example line of the script in skills/library-check/SKILL.md runs on saved
    answers with exit 0. Guard: the line stands since slice S4 and stays runnable."""

    def example_line(self):
        text = read_or_empty(LIBRARY_CHECK)
        blocks = re.findall(r"(?ms)^```[a-z]*\n(.*?)^```", text)
        lines = [ln for b in blocks for ln in b.splitlines()
                 if "library_check.py" in ln and "--answers" in ln]
        self.assertEqual(len(lines), 1, "skills/library-check/SKILL.md holds no single example "
                                        "line of the script with --answers")
        return shlex.split(lines[0])

    def test_guard_the_example_line_with_saved_answers_exits_0(self):
        args = self.example_line()
        self.assertEqual(args[:2], ["python3", "library_check.py"])
        opts = dict(zip(args[2::2], args[3::2]))
        case = "%s-%s-%s" % (opts["--system"], opts["--name"], opts["--version"])
        self.assertTrue((FIXTURES / case).is_dir(), "no fixture folder %s" % case)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        answers = tmp / "answers-in"
        shutil.copytree(FIXTURES / case, answers)
        out = tmp / "out"
        netlog = tmp / "net.log"
        rest = [{"<result folder>": str(out), "<saved answers>": str(answers)}.get(a, a)
                for a in args[2:]]
        cmd = [sys.executable, "-I", "-c", NO_NETWORK, str(netlog), str(SCRIPT)] + rest
        proc = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True,
                              timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue((out / "sheet.md").is_file(), "the example line wrote no sheet.md")
        self.assertFalse(netlog.exists() and netlog.read_text(encoding="utf-8"),
                         "the example line called the network")


if __name__ == "__main__":
    unittest.main()
