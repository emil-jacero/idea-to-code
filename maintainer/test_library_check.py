"""Tests of the library check script, slice S4 of idea-seams-and-program-design.

Seam: the command line of `skills/library-check/library_check.py`, run as a command with a
folder of saved answers (`--answers`) and a day of the check (`--today`). Each case folder
under `maintainer/fixtures/library-check/` holds real answers of deps.dev, OSV and the
registries of PyPI, npm and Go, saved once in the form of the folder `answers/`: one JSON
file for each call, with the keys `url`, `request`, `status` and `body`. A test that needs a
service with no answer copies a case and leaves its file out.

No test uses the network. Each run goes through a small wrapper that turns every socket
connect and name lookup into an error and writes a line into a log; a test fails when the
log holds a line. Expected values come from the spec of library-check, the interface sheet
of design.md and the saved answers themselves.

The cases:
- pypi-rsa-4.9.1: the latest version of `rsa`, released 2025-04-16, Apache-2.0, no known
  vulnerability, one direct dependency (pyasn1).
- pypi-rsa-4.0: a version of `rsa` with four known vulnerabilities at OSV.
- pypi-rsa-99.0.0: a version that PyPI does not hold.
- pypi-invented: `requestz-auth-helper-9431`, which PyPI does not know.
- npm-is-number-7.0.0: three maintainers, MIT, released 2018-07-04.
- npm-wrappy-1.0.2: one maintainer.
- npm-abc-0.6.1: no licence at npm and none at deps.dev.
- npm-path-is-absolute-2.0.0: a version that its publisher deprecated.
- go-uuid-v1.6.0: the module `github.com/google/uuid`, version time 2024-01-23.
- go-invented: a module that the Go module proxy does not know.
- go-uuid-unknown-to-depsdev: the answers of the proxy and OSV for the real module, with the
  not found of deps.dev saved under the address of that module.
- cargo-cfg-if-1.0.5: a crate, licence `Apache-2.0 OR MIT` at deps.dev.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "skills" / "library-check" / "library_check.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "library-check"
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"

GROUPS = ["Real and the one meant", "Maintained", "Safe", "Comes with it", "Used by others"]
FACTS = {
    "Real and the one meant": ["Registry", "Source repository", "First release", "Look-alike name"],
    "Maintained": ["Last release", "Release of this version", "Maintainers", "Withdrawn or deprecated"],
    "Safe": ["Known vulnerabilities", "Scorecard", "Security policy"],
    "Comes with it": ["Licence", "Direct dependencies", "All dependencies", "Install scripts"],
    "Used by others": ["Stars", "Forks"],
}
FACTS_JSON_KEYS = {"system", "name", "version", "version_taken", "checked", "found",
                   "not_found_in", "unknown_services", "facts", "flags"}
ANSWER_KEYS = {"url", "request", "status", "body"}
GUIDE = "Concise Guide"
FACT_LINE = re.compile(r"^- (?P<flag>FLAG )?(?P<fact>[^:]+): (?P<value>.*)$")

# Runs the script as __main__ with every outside connection refused. The first argument
# after `-c` is the log file, the rest is the command line of the script.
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


class Result:
    def __init__(self, proc, out):
        self.code = proc.returncode
        self.stdout = proc.stdout
        self.stderr = proc.stderr
        self.out = out
        sheet = out / "sheet.md"
        self.sheet = sheet.read_text(encoding="utf-8") if sheet.is_file() else None
        facts = out / "facts.json"
        self.facts = json.loads(facts.read_text(encoding="utf-8")) if facts.is_file() else None

    def where(self):
        return "exit %s\nstderr:\n%s\nsheet:\n%s" % (self.code, self.stderr[-2000:], self.sheet)


class LibraryCheckCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="library-check-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.netlog = self.tmp / "network.log"

    def case(self, name, drop=()):
        """A copy of a case folder, less the files in `drop`."""
        dest = self.tmp / ("case-" + name)
        if not dest.exists():
            shutil.copytree(FIXTURES / name, dest)
        for fname in drop:
            (dest / fname).unlink()
        return dest

    def run_check(self, system, name, version=None, answers=None, today=None, out=None,
                  plain=False):
        out = out or self.tmp / "out"
        args = ["--system", system, "--name", name, "--out", str(out)]
        if version is not None:
            args += ["--version", version]
        if answers is not None:
            args += ["--answers", str(answers)]
        if today is not None:
            args += ["--today", today]
        if plain:
            cmd = [sys.executable, str(SCRIPT)] + args
        else:
            cmd = [sys.executable, "-I", "-c", NO_NETWORK, str(self.netlog), str(SCRIPT)] + args
        proc = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=120)
        return Result(proc, out)

    def assertNoNetwork(self):
        log = self.netlog.read_text(encoding="utf-8") if self.netlog.exists() else ""
        self.assertEqual(log, "", "the script tried to reach the network")

    def facts_of(self, sheet):
        """{fact: (flagged, value)} of the fact lines of the sheet."""
        found = {}
        for line in sheet.splitlines():
            m = FACT_LINE.match(line)
            if m:
                found[m.group("fact").strip()] = (bool(m.group("flag")), m.group("value"))
        return found

    def fact(self, res, name):
        self.assertIsNotNone(res.sheet, res.where())
        facts = self.facts_of(res.sheet)
        self.assertIn(name, facts, "the sheet has no line for %s\n%s" % (name, res.where()))
        return facts[name]

    def first_line_after_title(self, sheet):
        lines = [l for l in sheet.splitlines() if l.strip()]
        self.assertTrue(lines and lines[0].startswith("# Library sheet: "), sheet)
        return lines[1] if len(lines) > 1 else ""

    def assertNotFoundLine(self, res, *words):
        self.assertIsNotNone(res.sheet, res.where())
        line = self.first_line_after_title(res.sheet)
        self.assertTrue(line.startswith("NOT FOUND: "),
                        "the line under the title is not a NOT FOUND line\n%s" % res.where())
        self.assertIn(" does not know ", line)
        for word in words:
            self.assertIn(word, line)

    def assertNoFlag(self, res):
        self.assertIsNotNone(res.sheet, res.where())
        flagged = [l for l in res.sheet.splitlines() if "FLAG" in l]
        self.assertEqual(flagged, [], res.where())


class ScriptFetchesThePublicFacts(LibraryCheckCase):
    """Requirement: A script fetches the public facts of a library."""

    def test_a_library_that_exists(self):
        """Scenario A library that exists: pypi, a name and a version that the registry
        knows give exit 0, and the folder holds facts.json and sheet.md. This run is the plain
        command line, as a session calls it."""
        res = self.run_check("pypi", "rsa", "4.9.1", answers=self.case("pypi-rsa-4.9.1"),
                             today="2025-05-16", plain=True)
        self.assertEqual(res.code, 0, res.where())
        self.assertTrue((res.out / "facts.json").is_file())
        self.assertTrue((res.out / "sheet.md").is_file())
        self.assertTrue(FACTS_JSON_KEYS <= set(res.facts), sorted(res.facts))
        self.assertEqual(res.facts["system"], "pypi")
        self.assertEqual(res.facts["name"], "rsa")
        self.assertEqual(res.facts["version"], "4.9.1")
        self.assertIs(res.facts["version_taken"], False)
        self.assertEqual(res.facts["checked"], "2025-05-16")
        self.assertIs(res.facts["found"], True)
        self.assertEqual(res.facts["unknown_services"], [])

    def test_a_wrong_call(self):
        """Scenario A wrong call: the system `conda` gives exit 2 and no sheet. The script
        must exist, so that a missing script does not pass."""
        self.assertTrue(SCRIPT.is_file(), "%s does not exist" % SCRIPT.relative_to(REPO_ROOT))
        res = self.run_check("conda", "rsa", "4.9.1", answers=self.case("pypi-rsa-4.9.1"),
                             today="2025-05-16")
        self.assertEqual(res.code, 2, res.where())
        self.assertFalse((res.out / "sheet.md").exists(), "a wrong call wrote a sheet")
        self.assertNoNetwork()


class NoVersionTakesTheLatest(LibraryCheckCase):
    """Requirement: A call with no version takes the latest."""

    def test_no_version_is_named(self):
        """Scenario No version is named: the sheet names 4.9.1, the latest version that PyPI
        gives, and says that the script took it."""
        res = self.run_check("pypi", "rsa", answers=self.case("pypi-rsa-4.9.1"), today="2025-05-16")
        self.assertEqual(res.code, 0, res.where())
        self.assertEqual(res.sheet.splitlines()[0], "# Library sheet: pypi rsa 4.9.1")
        self.assertRegex(res.sheet.lower(), r"\blatest\b",
                         "the sheet does not say that the script took the latest version")
        self.assertEqual(res.facts["version"], "4.9.1")
        self.assertIs(res.facts["version_taken"], True)
        self.assertNoNetwork()


class SevenPackageSystems(LibraryCheckCase):
    """Requirement: The script covers seven package systems."""

    def test_a_go_module(self):
        """Scenario A Go module: the sheet holds the date of the version and the source
        repository that the Go module proxy gives (Time 2024-01-23T18:54:04Z, Origin URL
        https://github.com/google/uuid)."""
        res = self.run_check("go", "github.com/google/uuid", "v1.6.0",
                             answers=self.case("go-uuid-v1.6.0"), today="2024-02-01")
        self.assertEqual(res.code, 0, res.where())
        self.assertIn("2024-01-23", self.fact(res, "Release of this version")[1])
        self.assertIn("github.com/google/uuid", self.fact(res, "Source repository")[1])
        self.assertNoNetwork()

    def test_a_system_with_no_registry_of_its_own_in_the_script(self):
        """Scenario A system with no registry of its own in the script: for cargo the sheet
        holds the facts of deps.dev (licence `Apache-2.0 OR MIT`, one direct dependency,
        646 stars) and of OSV (no known vulnerability), and says that the facts of the
        registry were not read."""
        res = self.run_check("cargo", "cfg-if", "1.0.5", answers=self.case("cargo-cfg-if-1.0.5"),
                             today="2026-10-01")
        self.assertEqual(res.code, 0, res.where())
        self.assertTrue(self.fact(res, "Registry")[1].startswith("not read"), res.where())
        self.assertIn("Apache-2.0 OR MIT", self.fact(res, "Licence")[1])
        self.assertTrue(self.fact(res, "Direct dependencies")[1].startswith("1"), res.where())
        self.assertIn("646", self.fact(res, "Stars")[1])
        vulns = self.fact(res, "Known vulnerabilities")
        self.assertFalse(vulns[0], res.where())
        self.assertNotIn(vulns[1].split(" ")[0], ("unknown", "not"), res.where())
        self.assertEqual(res.facts["unknown_services"], [])
        self.assertNoNetwork()


class NameThatTheRegistryDoesNotKnow(LibraryCheckCase):
    """Requirement: A name that the registry does not know is reported as such."""

    def test_an_invented_name_on_pypi(self):
        """Scenario An invented name on PyPI: exit 1, and the line under the title says that
        PyPI does not know the name."""
        res = self.run_check("pypi", "requestz-auth-helper-9431", "1.0.0",
                             answers=self.case("pypi-invented"), today="2026-12-10")
        self.assertEqual(res.code, 1, res.where())
        self.assertNotFoundLine(res, "PyPI", "requestz-auth-helper-9431")
        self.assertIs(res.facts["found"], False)
        self.assertTrue(res.facts["not_found_in"], res.facts)
        self.assertNoNetwork()

    def test_an_invented_go_module(self):
        """Scenario An invented Go module: the proxy answers 404, exit 1."""
        res = self.run_check("go", "github.com/requestz-auth-helper-9431/nope", "v1.0.0",
                             answers=self.case("go-invented"), today="2026-12-10")
        self.assertEqual(res.code, 1, res.where())
        self.assertNotFoundLine(res, "github.com/requestz-auth-helper-9431/nope")
        self.assertNoNetwork()

    def test_a_version_that_does_not_exist(self):
        """Scenario A version that does not exist: PyPI knows `rsa` and not 99.0.0; exit 1,
        and the sheet names the version as not found."""
        res = self.run_check("pypi", "rsa", "99.0.0", answers=self.case("pypi-rsa-99.0.0"),
                             today="2026-12-10")
        self.assertEqual(res.code, 1, res.where())
        self.assertNotFoundLine(res, "PyPI", "rsa", "99.0.0")
        self.assertIs(res.facts["found"], False)
        self.assertNoNetwork()


class OnlyTheRegistryKnowsIt(LibraryCheckCase):
    """Requirement: A library that only its registry knows is still checked."""

    def test_a_module_that_depsdev_does_not_know_yet(self):
        """Scenario A module that deps.dev does not know yet: the proxy knows the module and
        deps.dev answers 404; exit 0, the sheet says that deps.dev does not know the module,
        and each fact of deps.dev reads unknown."""
        res = self.run_check("go", "github.com/google/uuid", "v1.6.0",
                             answers=self.case("go-uuid-unknown-to-depsdev"), today="2024-02-01")
        self.assertEqual(res.code, 0, res.where())
        self.assertIn("deps.dev does not know", res.sheet)
        self.assertNotIn("NOT FOUND", res.sheet)
        for name in ("Licence", "Scorecard", "Stars", "Forks"):
            with self.subTest(fact=name):
                self.assertEqual(self.fact(res, name), (False, "unknown"))
        self.assertIn("2024-01-23", self.fact(res, "Release of this version")[1])
        self.assertNoNetwork()


class ServiceWithNoAnswer(LibraryCheckCase):
    """Requirement: A service that gives no answer is not a missing library."""

    def test_the_vulnerability_database_gives_no_answer(self):
        """Scenario The vulnerability database gives no answer: PyPI and deps.dev answer, OSV
        does not; exit 3, the known vulnerabilities read unknown, and OSV is named."""
        res = self.run_check("pypi", "rsa", "4.9.1",
                             answers=self.case("pypi-rsa-4.9.1", drop=["osv-query.json"]),
                             today="2025-05-16")
        self.assertEqual(res.code, 3, res.where())
        self.assertEqual(self.fact(res, "Known vulnerabilities"), (False, "unknown"))
        self.assertIn("OSV", res.sheet)
        self.assertTrue(any("osv" in s.lower() for s in res.facts["unknown_services"]),
                        res.facts["unknown_services"])
        self.assertNoNetwork()

    def test_the_registry_gives_no_answer(self):
        """Scenario The registry gives no answer: PyPI gives no answer; exit 3, and the sheet
        does not say that the library was not found."""
        res = self.run_check("pypi", "rsa", "4.9.1",
                             answers=self.case("pypi-rsa-4.9.1",
                                               drop=["registry-package.json", "registry-version.json"]),
                             today="2025-05-16")
        self.assertEqual(res.code, 3, res.where())
        self.assertNotIn("NOT FOUND", res.sheet)
        self.assertNotIn("does not know", res.sheet)
        self.assertEqual(res.facts["not_found_in"], [])
        self.assertTrue(any("pypi" in s.lower() for s in res.facts["unknown_services"]),
                        res.facts["unknown_services"])
        self.assertNoNetwork()

    def test_an_invented_name_and_a_silent_service(self):
        """Scenario An invented name and a silent service: PyPI answers 404 and OSV gives no
        answer; the not found wins, exit 1."""
        res = self.run_check("pypi", "requestz-auth-helper-9431", "1.0.0",
                             answers=self.case("pypi-invented", drop=["osv-query.json"]),
                             today="2026-12-10")
        self.assertEqual(res.code, 1, res.where())
        self.assertNotFoundLine(res, "PyPI", "requestz-auth-helper-9431")
        self.assertNoNetwork()


class FiveGroups(LibraryCheckCase):
    """Requirement: The library sheet has five groups."""

    def test_the_five_groups(self):
        """Scenario The five groups: the sheet opens with the system, the name, the version
        and the day of the check, holds the five groups in order with their facts, the date
        of the last release (2025-04-16), the licence (Apache-2.0), the known
        vulnerabilities, the number of its own dependencies (1), and the look-alike line
        reads `for the reader`."""
        res = self.run_check("pypi", "rsa", "4.9.1", answers=self.case("pypi-rsa-4.9.1"),
                             today="2025-05-16")
        self.assertEqual(res.code, 0, res.where())
        lines = res.sheet.splitlines()
        self.assertEqual(lines[0], "# Library sheet: pypi rsa 4.9.1")
        first_group = lines.index("## " + GROUPS[0])
        self.assertIn("2025-05-16", "\n".join(lines[:first_group]),
                      "the opening of the sheet does not hold the day of the check")
        headings = [l[3:] for l in lines if l.startswith("## ")]
        self.assertEqual(headings, GROUPS)
        group, seen = None, {g: [] for g in GROUPS}
        for line in lines:
            if line.startswith("## "):
                group = line[3:]
            m = FACT_LINE.match(line)
            if m and group:
                seen[group].append(m.group("fact").strip())
        for name in GROUPS:
            with self.subTest(group=name):
                self.assertEqual(seen[name], FACTS[name])
        self.assertIn("2025-04-16", self.fact(res, "Last release")[1])
        self.assertIn("Apache-2.0", self.fact(res, "Licence")[1])
        vulns = self.fact(res, "Known vulnerabilities")[1]
        self.assertNotIn(vulns.split(" ")[0], ("unknown", "not"), res.where())
        self.assertTrue(self.fact(res, "Direct dependencies")[1].startswith("1"), res.where())
        self.assertEqual(self.fact(res, "Look-alike name"), (False, "for the reader"))
        self.assertNoNetwork()


class BadFactIsAFlag(LibraryCheckCase):
    """Requirement: A bad fact is a flag and no stop."""

    def test_a_version_with_a_known_vulnerability(self):
        """Scenario A version with a known vulnerability: OSV names four for rsa 4.0; the
        sheet flags the fact with each id, and the exit code is 0."""
        res = self.run_check("pypi", "rsa", "4.0", answers=self.case("pypi-rsa-4.0"),
                             today="2025-05-16")
        self.assertEqual(res.code, 0, res.where())
        flagged, value = self.fact(res, "Known vulnerabilities")
        self.assertTrue(flagged, res.where())
        for vid in ("GHSA-537h-rv9q-vvph", "GHSA-xrx6-fmxq-rjj2", "PYSEC-2020-100", "PYSEC-2020-99"):
            self.assertIn(vid, value)
        self.assertRegex(value, r"\([^)]+\)\s*$", "the flag names no source of its limit")
        self.assertNoNetwork()

    def test_an_old_release(self):
        """Scenario An old release: the last release of rsa is 2025-04-16; on 2026-05-16, 13
        months later, the sheet flags it with the Concise Guide as its source. On 2026-04-01,
        within 12 months, it does not."""
        res = self.run_check("pypi", "rsa", "4.9.1", answers=self.case("pypi-rsa-4.9.1"),
                             today="2026-05-16")
        self.assertEqual(res.code, 0, res.where())
        flagged, value = self.fact(res, "Last release")
        self.assertTrue(flagged, res.where())
        self.assertIn("2025-04-16", value)
        self.assertIn(GUIDE, value)
        within = self.run_check("pypi", "rsa", "4.9.1", answers=self.case("pypi-rsa-4.9.1"),
                                today="2026-04-01", out=self.tmp / "out-within")
        self.assertEqual(within.code, 0, within.where())
        self.assertFalse(self.fact(within, "Last release")[0], within.where())
        self.assertNoNetwork()

    def test_one_maintainer(self):
        """Scenario One maintainer: npm names one maintainer of wrappy; the sheet flags the
        number of maintainers, and the exit code is 0."""
        res = self.run_check("npm", "wrappy", "1.0.2", answers=self.case("npm-wrappy-1.0.2"),
                             today="2016-06-01")
        self.assertEqual(res.code, 0, res.where())
        flagged, value = self.fact(res, "Maintainers")
        self.assertTrue(flagged, res.where())
        self.assertTrue(value.startswith("1"), value)
        self.assertIn(GUIDE, value)
        self.assertNoNetwork()

    def test_no_declared_licence(self):
        """Scenario No declared licence: neither npm nor deps.dev gives a licence for abc
        0.6.1; the sheet flags the licence."""
        res = self.run_check("npm", "abc", "0.6.1", answers=self.case("npm-abc-0.6.1"),
                             today="2013-08-15")
        self.assertEqual(res.code, 0, res.where())
        self.assertTrue(self.fact(res, "Licence")[0], res.where())
        self.assertNoNetwork()

    def test_a_withdrawn_version(self):
        """Scenario A withdrawn version: npm says that the publisher deprecated
        path-is-absolute 2.0.0; the sheet flags the fact and gives the reason."""
        res = self.run_check("npm", "path-is-absolute", "2.0.0",
                             answers=self.case("npm-path-is-absolute-2.0.0"), today="2018-12-01")
        self.assertEqual(res.code, 0, res.where())
        flagged, value = self.fact(res, "Withdrawn or deprecated")
        self.assertTrue(flagged, res.where())
        self.assertIn("This package is no longer relevant as Node.js 0.12 is unmaintained", value)
        self.assertNoNetwork()

    def test_a_library_with_no_bad_fact(self):
        """Scenario A library with no bad fact: rsa 4.9.1 a month after its release, and npm
        is-number 7.0.0 with three maintainers, hold no flag."""
        for system, name, version, case, today in (
                ("pypi", "rsa", "4.9.1", "pypi-rsa-4.9.1", "2025-05-16"),
                ("npm", "is-number", "7.0.0", "npm-is-number-7.0.0", "2018-08-01")):
            with self.subTest(case=case):
                res = self.run_check(system, name, version, answers=self.case(case), today=today,
                                     out=self.tmp / ("out-" + case))
                self.assertEqual(res.code, 0, res.where())
                self.assertNoFlag(res)
                self.assertFalse(res.facts["flags"], res.facts["flags"])
                if system == "npm":
                    self.assertTrue(self.fact(res, "Maintainers")[1].startswith("3"), res.where())
        self.assertNoNetwork()


class SavedAnswersReplayACheck(LibraryCheckCase):
    """Requirement: Saved answers replay a check."""

    def test_a_check_from_saved_answers(self):
        """Scenario A check from saved answers: a check saves each answer into `answers/` with
        the address and the text that it sent; a second check on that folder, on the same day,
        writes the same sheet and makes no call to a service."""
        first = self.run_check("pypi", "rsa", "4.9.1", answers=self.case("pypi-rsa-4.9.1"),
                               today="2025-05-16", out=self.tmp / "first")
        self.assertEqual(first.code, 0, first.where())
        saved = sorted((first.out / "answers").glob("*.json"))
        self.assertTrue(saved, "the check saved no answer")
        for path in saved:
            with self.subTest(answer=path.name):
                answer = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(set(answer), ANSWER_KEYS)
                fixture = FIXTURES / "pypi-rsa-4.9.1" / path.name
                self.assertTrue(fixture.is_file(), "an answer of a call that the case does not hold")
                want = json.loads(fixture.read_text(encoding="utf-8"))
                self.assertEqual(answer["url"], want["url"])
                self.assertEqual(answer["request"], want["request"])
        again = self.run_check("pypi", "rsa", "4.9.1", answers=first.out / "answers",
                               today="2025-05-16", out=self.tmp / "again")
        self.assertEqual(again.code, 0, again.where())
        self.assertEqual(again.sheet, first.sheet)
        self.assertNoNetwork()

    def test_a_missing_saved_answer(self):
        """Scenario A missing saved answer: the folder holds no answer of OSV; exit 3, and the
        known vulnerabilities read unknown."""
        res = self.run_check("npm", "is-number", "7.0.0",
                             answers=self.case("npm-is-number-7.0.0", drop=["osv-query.json"]),
                             today="2018-08-01")
        self.assertEqual(res.code, 3, res.where())
        self.assertEqual(self.fact(res, "Known vulnerabilities"), (False, "unknown"))
        self.assertNoNetwork()

    def test_a_saved_answer_for_another_address(self):
        """Scenario A saved answer for another address: each saved answer of deps.dev holds an
        address with one more value than the system, the name and the version; exit 3, and the
        facts of deps.dev read unknown."""
        folder = self.case("pypi-rsa-4.9.1")
        for path in sorted(folder.glob("depsdev-*.json")):
            answer = json.loads(path.read_text(encoding="utf-8"))
            answer["url"] += "?origin=another-project"
            path.write_text(json.dumps(answer), encoding="utf-8")
        res = self.run_check("pypi", "rsa", "4.9.1", answers=folder, today="2025-05-16")
        self.assertEqual(res.code, 3, res.where())
        for name in ("Scorecard", "Stars", "Forks", "All dependencies"):
            with self.subTest(fact=name):
                self.assertEqual(self.fact(res, name), (False, "unknown"))
        self.assertIn("deps.dev", res.sheet)
        self.assertTrue(any("deps.dev" in s.lower() for s in res.facts["unknown_services"]),
                        res.facts["unknown_services"])
        self.assertNoNetwork()


class DoneWhen(unittest.TestCase):
    """Done when: the tree check passes on the repo with the new skill folder."""

    def test_the_tree_check_passes_with_the_skill_folder(self):
        self.assertTrue((REPO_ROOT / "skills" / "library-check" / "SKILL.md").is_file())
        self.assertTrue(SCRIPT.is_file())
        proc = subprocess.run([sys.executable, "-I", "-B", str(CHECK_TREE)], cwd=str(REPO_ROOT),
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 0, proc.stdout[-3000:] + proc.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
