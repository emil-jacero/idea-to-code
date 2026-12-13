"""Tests for the publication workflow, .github/workflows/pages.yml, and for the site build in
ci.yml and in maintainer/requirements-site.txt (change docs-site, slice S3).

The tests read the files at the seam (design.md, "The Pages workflow" and "Packages are pinned
by hash"). Expected values come from the specs `docs-site` and `plugin-release` of the change.
The pins of every `uses:` are tested for all workflow files by `AnActionByTag` in
test_ci_workflow.py, and `actionlint` over all workflow files by `ActionlintPasses` there; both
glob `.github/workflows/`, so they cover pages.yml and are not repeated here.
The workflow files are read with the WorkflowReader of test_ci_workflow.py, because the runner's
system python may lack PyYAML.
"""

import re
import tempfile
import unittest
from pathlib import Path

from maintainer.test_build_site import BUILD, NeedsPackage, run_build
from maintainer.test_ci_workflow import (CI_REL, CI_WORKFLOW, JOB, WORKFLOWS, CIWorkflow,
                                         WorkflowSyntax, read_workflow)
from maintainer.test_reference_docs import REPO_ROOT, TreeCopy

PAGES_REL = ".github/workflows/pages.yml"
PAGES = WORKFLOWS / "pages.yml"
REQUIREMENTS = REPO_ROOT / "maintainer" / "requirements-site.txt"

# design.md, "The Pages workflow".
SITE_URL = "https://emil-jacero.github.io/idea-to-code/"
BUILD_COMMAND = "maintainer/build_site.py"
UNIT_TESTS = "python3 maintainer/run_tests.py"
REQUIREMENTS_REL = "maintainer/requirements-site.txt"
OUT = "_site"
GROUP = "pages"
ENVIRONMENT = "github-pages"
ACTIONS = ("actions/configure-pages", "actions/upload-pages-artifact", "actions/deploy-pages")
LINE = re.compile(r"^[A-Za-z0-9._-]+==(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*))*\s+--hash=sha256:[0-9a-f]{64}$")


class PagesWorkflow:
    """The read pages.yml; each missing part fails as an assertion."""

    def __init__(self, test: unittest.TestCase):
        self.test = test
        test.assertTrue(PAGES.is_file(), "%s does not exist" % PAGES_REL)
        self.text = PAGES.read_text(encoding="utf-8")
        try:
            self.data = read_workflow(self.text)
        except WorkflowSyntax as error:
            test.fail("%s: %s" % (PAGES_REL, error))
        test.assertIsInstance(self.data, dict, "%s holds no mapping" % PAGES_REL)
        self.jobs = self.data.get("jobs")
        test.assertIsInstance(self.jobs, dict, "%s has no `jobs`" % PAGES_REL)

    def triggers(self) -> dict:
        on = self.data.get("on")
        if isinstance(on, str):
            return {on: None}
        if isinstance(on, list):
            return {name: None for name in on}
        return on if isinstance(on, dict) else {}

    def job(self, name: str) -> dict:
        self.test.assertIn(name, self.jobs, "%s has no job `%s`" % (PAGES_REL, name))
        job = self.jobs[name]
        self.test.assertIsInstance(job, dict)
        return job

    def steps(self, name: str) -> list:
        steps = self.job(name).get("steps")
        self.test.assertIsInstance(steps, list, "the job `%s` has no steps" % name)
        return steps

    def runs(self, name: str) -> list[str]:
        return [step["run"] for step in self.steps(name)
                if isinstance(step, dict) and isinstance(step.get("run"), str)]

    def uses(self, name: str) -> list[str]:
        return [step["uses"].split("@")[0] for step in self.steps(name)
                if isinstance(step, dict) and isinstance(step.get("uses"), str)]


class AMergeToMainPublishesTheSite(unittest.TestCase):
    """Scenario A merge to main publishes the site (the workflow file only)."""

    def setUp(self):
        self.pages = PagesWorkflow(self)

    def test_runs_on_a_push_to_main_and_on_a_manual_start(self):
        triggers = self.pages.triggers()
        self.assertIn("workflow_dispatch", triggers)
        self.assertIn("push", triggers)
        branches = (triggers["push"] or {}).get("branches")
        self.assertEqual(branches if isinstance(branches, list) else [branches], ["main"])

    def test_reads_the_contents_at_the_top_and_grants_no_more(self):
        self.assertEqual(self.pages.data.get("permissions"), {"contents": "read"})

    def test_the_build_job_installs_the_pinned_packages_with_hash_checking(self):
        runs = self.pages.runs("build")
        installs = [run for run in runs if "pip install" in run]
        self.assertEqual(len(installs), 1, "the job `build` needs one pip install step")
        self.assertIn("--require-hashes", installs[0])
        self.assertIn("-r %s" % REQUIREMENTS_REL, installs[0])

    def test_the_build_job_builds_into_site_after_the_install(self):
        runs = self.pages.runs("build")
        builds = [i for i, run in enumerate(runs) if BUILD_COMMAND in run]
        installs = [i for i, run in enumerate(runs) if "pip install" in run]
        self.assertTrue(builds, "the job `build` does not run %s" % BUILD_COMMAND)
        self.assertTrue(installs and installs[0] < builds[0],
                        "the install does not come before the build")
        self.assertRegex(runs[builds[0]], r"--out\s+['\"]?(\./)?%s\b" % OUT)

    def test_the_build_job_uploads_the_site_folder(self):
        steps = self.pages.steps("build")
        uploads = [s for s in steps if isinstance(s, dict)
                   and str(s.get("uses", "")).startswith("actions/upload-pages-artifact@")]
        self.assertEqual(len(uploads), 1, "the job `build` needs one upload-pages-artifact step")
        self.assertEqual((uploads[0].get("with") or {}).get("path"), OUT)

    def test_the_build_job_checks_out_and_configures_pages(self):
        uses = self.pages.uses("build")
        self.assertIn("actions/checkout", uses)
        self.assertIn("actions/configure-pages", uses)

    def test_the_build_job_has_no_deploy_permission(self):
        permissions = self.pages.job("build").get("permissions") or {}
        self.assertNotIn("pages", permissions)
        self.assertNotIn("id-token", permissions)

    def test_the_deploy_job_needs_the_build_job(self):
        needs = self.pages.job("deploy").get("needs")
        self.assertEqual(needs if isinstance(needs, list) else [needs], ["build"])

    def test_the_deploy_job_has_only_the_two_permissions(self):
        self.assertEqual(self.pages.job("deploy").get("permissions"),
                         {"pages": "write", "id-token": "write"})

    def test_the_deploy_job_runs_in_the_github_pages_environment(self):
        environment = self.pages.job("deploy").get("environment")
        name = environment.get("name") if isinstance(environment, dict) else environment
        self.assertEqual(name, ENVIRONMENT)

    def test_the_deploy_job_deploys_with_the_pages_action(self):
        self.assertIn("actions/deploy-pages", self.pages.uses("deploy"))

    def test_no_job_but_deploy_has_a_token_permission(self):
        for name in self.pages.jobs:
            if name != "deploy":
                permissions = self.pages.job(name).get("permissions") or {}
                self.assertNotIn("pages", permissions, name)
                self.assertNotIn("id-token", permissions, name)

    def test_two_runs_do_not_deploy_at_the_same_time(self):
        concurrency = self.pages.data.get("concurrency")
        self.assertIsInstance(concurrency, dict, "%s has no `concurrency`" % PAGES_REL)
        self.assertEqual(concurrency.get("group"), GROUP)
        self.assertIn(str(concurrency.get("cancel-in-progress")).lower(), ("false",))

    def test_the_workflow_needs_no_secret(self):
        self.assertNotRegex(self.pages.text, r"secrets\.(?!GITHUB_TOKEN)")
        self.assertNotIn("secrets: inherit", self.pages.text)


class APullRequestDoesNotPublish(unittest.TestCase):
    """Scenario A pull request does not publish: pages.yml has no pull_request trigger, and the
    CI workflow runs on the pull request and builds without deploying."""

    def test_pages_does_not_run_on_a_pull_request(self):
        triggers = PagesWorkflow(self).triggers()
        self.assertTrue(triggers, "%s has no trigger" % PAGES_REL)
        for name in triggers:
            self.assertNotIn("pull_request", name)

    def test_ci_runs_on_a_pull_request_to_main(self):
        ci = CIWorkflow(self)
        self.assertIn("pull_request", ci.triggers())

    def test_ci_does_not_deploy(self):
        text = CI_WORKFLOW.read_text(encoding="utf-8")
        self.assertNotIn("deploy-pages", text)
        self.assertNotIn("upload-pages-artifact", text)
        self.assertNotRegex(text, r"(?m)^\s*(pages|id-token):\s*write")


class APullRequestThatBreaksTheSite(unittest.TestCase):
    """Scenario A pull request that breaks the site (at the seam of ci.yml)."""

    def test_ci_builds_the_site_after_the_unit_tests_into_a_temp_folder(self):
        ci = CIWorkflow(self)
        build = ci.need(BUILD_COMMAND, "runs %s" % BUILD_COMMAND)
        tests = ci.need(UNIT_TESTS, "runs the unit tests")
        self.assertGreater(build, tests, "the build does not come after the unit tests")
        self.assertRegex(ci.run(ci.steps[build]), r"--out\s+\S*(RUNNER_TEMP|/tmp|mktemp)")

    def test_a_failed_build_fails_the_job(self):
        ci = CIWorkflow(self)
        step = ci.steps[ci.need(BUILD_COMMAND, "runs %s" % BUILD_COMMAND)]
        self.assertNotIn("continue-on-error", step)
        self.assertNotIn("continue-on-error", ci.job)
        self.assertNotRegex(ci.run(step), r"\|\|\s*(true|:)")


class APullRequestThatAddsABrokenLink(NeedsPackage):
    """Scenario A pull request that breaks the site, run: the build of a copy of the repo tree
    with a link to `verify.md#no-such-heading` in docs/reference/build.md."""

    def test_the_build_fails_and_names_the_page_and_the_link(self):
        copy = TreeCopy(self)
        build = copy.path("docs/reference/build.md")
        build.write_text(build.read_text(encoding="utf-8")
                        + "\nSee [gone](verify.md#no-such-heading).\n", encoding="utf-8")
        with tempfile.TemporaryDirectory() as scratch:
            result = run_build(Path(scratch) / "site", copy.root)
        output = result.stdout + result.stderr
        self.assertNotEqual(result.returncode, 0, output)
        self.assertIn("docs/reference/build.html", output)
        self.assertRegex(output, r"verify\.(md|html)#no-such-heading")


class APythonPackageWithoutAHash(unittest.TestCase):
    """Scenario A Python package without a hash (at the seam)."""

    def test_ci_installs_with_hash_checking_before_the_unit_tests_and_the_build(self):
        ci = CIWorkflow(self)
        install = ci.need("pip install", "installs the Python packages")
        run = ci.run(ci.steps[install])
        self.assertIn("--require-hashes", run)
        self.assertIn("-r %s" % REQUIREMENTS_REL, run)
        self.assertLess(install, ci.need(UNIT_TESTS, "runs the unit tests"))
        self.assertLess(install, ci.need(BUILD_COMMAND, "runs the build"))

    def test_pages_installs_with_hash_checking_from_the_requirements_file(self):
        runs = PagesWorkflow(self).runs("build")
        installs = [run for run in runs if "pip install" in run]
        self.assertTrue(installs, "the job `build` installs no package")
        for run in installs:
            self.assertIn("--require-hashes", run)
            self.assertIn(REQUIREMENTS_REL, run)

    def test_each_line_of_the_requirements_file_has_an_exact_version_and_a_hash(self):
        # Guard: S1 made the file; this keeps it so.
        lines = [line for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines()
                 if line.strip() and not line.lstrip().startswith("#")]
        self.assertTrue(lines, "%s holds no package" % REQUIREMENTS_REL)
        for line in lines:
            self.assertRegex(line, LINE, "a line with no exact version or no hash: %r" % line)

    def test_the_requirements_file_names_the_two_packages_of_the_build(self):
        # Guard (design.md, "Packages are pinned by hash").
        text = REQUIREMENTS.read_text(encoding="utf-8")
        self.assertIn("markdown-it-py==4.3.0 ", text)
        self.assertIn("mdurl==0.1.2 ", text)


if __name__ == "__main__":
    unittest.main()
