"""Tests for the release workflow, .github/workflows/release.yml, and the release-please files.

The expected values come from design.md, "The release workflow", "Where the version lives" and
"Workflow hardening", and from the requirements The version rule, The release pull request, The
stable branch and The release credential of the `plugin-release` spec. The tests read the files;
the job `stable` also runs its shell in a scratch folder against a local bare repo that stands for
`origin`, so the fast-forward rule is proved by git itself. The first real release is checked in
Release acceptance, after the merge.

The rule that every `uses:` names a full commit SHA, and the run of `actionlint`, cover every
workflow file in maintainer/test_ci_workflow.py, so release.yml is covered there.
"""

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from maintainer.test_ci_workflow import (SHELLS, WORKFLOWS, WorkflowSyntax, env_of,
                                         read_workflow, walk)
from maintainer.test_reference_docs import REPO_ROOT

RELEASE_WORKFLOW = WORKFLOWS / "release.yml"
RELEASE_REL = ".github/workflows/release.yml"
CONFIG = REPO_ROOT / "release-please-config.json"
MANIFEST = REPO_ROOT / ".release-please-manifest.json"
PLUGIN_MANIFESTS = (".claude-plugin/plugin.json", ".antigravity-plugin/plugin.json")

# design.md, "The release workflow".
RELEASE_JOB = "release"
STABLE_JOB = "stable"
APP_TOKEN_ACTION = "actions/create-github-app-token"
RELEASE_PLEASE_ACTION = "googleapis/release-please-action"
CHECKOUT_ACTION = "actions/checkout"
APP_ID = re.compile(r"^\$\{\{\s*vars\.RELEASE_APP_ID\s*\}\}$")
APP_KEY = re.compile(r"^\$\{\{\s*secrets\.RELEASE_APP_PRIVATE_KEY\s*\}\}$")
EXPRESSION = re.compile(r"\$\{\{\s*(.+?)\s*\}\}")
SEMVER_CORE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")

# The written form of the extra-files of design.md, "The release workflow".
EXTRA_FILES = [
    {"type": "json", "path": ".claude-plugin/plugin.json", "jsonpath": "$.version"},
    {"type": "json", "path": ".antigravity-plugin/plugin.json", "jsonpath": "$.version"},
]


def load_json(test: unittest.TestCase, path: Path):
    rel = path.relative_to(REPO_ROOT)
    test.assertTrue(path.is_file(), "%s does not exist" % rel)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        test.fail("%s does not parse as JSON: %s" % (rel, error))


def action_of(step) -> str:
    """The action that a step uses, less its `@ref`, or ''."""
    uses = step.get("uses") if isinstance(step, dict) else None
    return str(uses).rpartition("@")[0] if uses and "@" in str(uses) else ""


class ReleaseWorkflow:
    """The read release workflow, its jobs `release` and `stable`."""

    def __init__(self, test: unittest.TestCase):
        self.test = test
        test.assertTrue(RELEASE_WORKFLOW.is_file(), "%s does not exist" % RELEASE_REL)
        self.text = RELEASE_WORKFLOW.read_text(encoding="utf-8")
        try:
            self.data = read_workflow(self.text)
        except WorkflowSyntax as error:
            test.fail("%s: %s" % (RELEASE_REL, error))
        test.assertIsInstance(self.data, dict, "%s holds no mapping" % RELEASE_REL)
        jobs = self.data.get("jobs")
        test.assertIsInstance(jobs, dict, "%s has no `jobs`" % RELEASE_REL)
        self.jobs = jobs

    def job(self, name: str) -> dict:
        self.test.assertIn(name, self.jobs, "%s has no job `%s`" % (RELEASE_REL, name))
        job = self.jobs[name]
        self.test.assertIsInstance(job, dict, "the job `%s` is not a mapping" % name)
        self.test.assertIsInstance(job.get("steps"), list, "the job `%s` has no steps" % name)
        return job

    def triggers(self) -> dict:
        on = self.data.get("on")
        if isinstance(on, str):
            return {on: None}
        if isinstance(on, list):
            return {name: None for name in on}
        return on if isinstance(on, dict) else {}

    def step_using(self, job_name: str, action: str) -> dict:
        steps = [step for step in self.job(job_name)["steps"] if action_of(step) == action]
        self.test.assertTrue(steps, "no step of the job `%s` uses %s" % (job_name, action))
        return steps[0]

    def app_token_id(self, job_name: str) -> str:
        """The `id` of the App token step of the job, checked for the vars and the secret."""
        step = self.step_using(job_name, APP_TOKEN_ACTION)
        values = [str(value) for value in (step.get("with") or {}).values()]
        self.test.assertTrue([value for value in values if APP_ID.match(value.strip())],
                             "the App token of `%s` is not made from vars.RELEASE_APP_ID"
                             % job_name)
        self.test.assertTrue([value for value in values if APP_KEY.match(value.strip())],
                             "the App token of `%s` is not made from "
                             "secrets.RELEASE_APP_PRIVATE_KEY" % job_name)
        self.test.assertTrue(step.get("id"), "the App token step of `%s` has no `id`" % job_name)
        return str(step["id"])


def token_of(step_id: str) -> re.Pattern:
    return re.compile(r"^\$\{\{\s*steps\.%s\.outputs\.token\s*\}\}$" % re.escape(step_id))


def secrets_of(node) -> set:
    """The names of the secrets that a node of a read workflow names."""
    found = set()
    for item in (str(item) for item in walk(node)):
        found.update(re.findall(r"\bsecrets\.([A-Za-z_][A-Za-z0-9_]*)", item))
        found.update(re.findall(r"\bsecrets\[\s*['\"]([^'\"]+)['\"]\s*\]", item))
    return found


# --- The release-please files -----------------------------------------------------------------

def root_package(test: unittest.TestCase) -> dict:
    """The package `.` of release-please-config.json, the one package of the repo."""
    config = load_json(test, CONFIG)
    test.assertIsInstance(config, dict, "release-please-config.json holds no object")
    packages = config.get("packages")
    test.assertIsInstance(packages, dict, "release-please-config.json has no `packages`")
    test.assertEqual(list(packages), ["."],
                     "release-please-config.json does not hold the one package `.`")
    return packages["."]


class AFeatureMerged(unittest.TestCase):
    """Scenario A feature merged: on each push to `main`, release-please in manifest mode keeps a
    release pull request that sets the next version in both plugin manifests."""

    def package(self) -> dict:
        return root_package(self)

    def test_the_config_releases_the_repo_root_as_simple(self):
        package = self.package()
        self.assertEqual(package.get("release-type"), "simple")
        self.assertIs(package.get("include-component-in-tag"), False,
                      "a tag with the component in it is not `vX.Y.Z`")

    def test_the_config_bumps_both_plugin_manifests(self):
        package = self.package()
        extra = package.get("extra-files")
        self.assertIsInstance(extra, list, "release-please-config.json has no `extra-files`")
        key = lambda item: json.dumps(item, sort_keys=True)
        self.assertEqual(sorted(extra, key=key), sorted(EXTRA_FILES, key=key))

    def test_each_extra_file_holds_a_version_to_bump(self):
        # The JSON updater skips a file with no `version`, with no error (design.md).
        for rel in PLUGIN_MANIFESTS:
            data = load_json(self, REPO_ROOT / rel)
            self.assertIn("version", data, "%s holds no `version` to bump" % rel)

    def test_the_manifest_holds_the_version_of_both_plugin_manifests(self):
        manifest = load_json(self, MANIFEST)
        self.assertIsInstance(manifest, dict, ".release-please-manifest.json holds no object")
        self.assertEqual(list(manifest), ["."],
                         ".release-please-manifest.json does not hold the one package `.`")
        self.assertRegex(str(manifest["."]), SEMVER_CORE)
        for rel in PLUGIN_MANIFESTS:
            version = load_json(self, REPO_ROOT / rel).get("version")
            self.assertEqual(manifest["."], version,
                             ".release-please-manifest.json and %s disagree" % rel)

    def test_the_marketplace_file_holds_no_version(self):
        # Guard (design.md, Where the version lives): only the two plugin.json files hold it.
        data = load_json(self, REPO_ROOT / ".claude-plugin" / "marketplace.json")
        versions = [item for item in walk(data) if item == "version"]
        self.assertEqual(versions, [], "marketplace.json holds a `version`")

    def test_runs_on_each_push_to_main_only(self):
        workflow = ReleaseWorkflow(self)
        triggers = workflow.triggers()
        self.assertEqual(list(triggers), ["push"],
                         "%s runs on more than a push: %s" % (RELEASE_REL, list(triggers)))
        self.assertEqual((triggers["push"] or {}).get("branches"), ["main"],
                         "the push of %s is not limited to `main`" % RELEASE_REL)
        for key in ("paths", "paths-ignore", "tags"):
            self.assertNotIn(key, triggers["push"] or {},
                             "the push of %s has a filter `%s`" % (RELEASE_REL, key))

    def test_release_please_runs_in_manifest_mode_with_the_app_token(self):
        workflow = ReleaseWorkflow(self)
        token_id = workflow.app_token_id(RELEASE_JOB)
        step = workflow.step_using(RELEASE_JOB, RELEASE_PLEASE_ACTION)
        given = step.get("with") or {}
        self.assertRegex(str(given.get("token", "")).strip(), token_of(token_id),
                         "release-please does not run with the App token")
        # A `release-type` input makes the action ignore both files (manifest mode is off).
        self.assertNotIn("release-type", given, "release-please is not in manifest mode")
        self.assertEqual(str(given.get("config-file") or CONFIG.name), CONFIG.name)
        self.assertEqual(str(given.get("manifest-file") or MANIFEST.name), MANIFEST.name)


class ABreakingChangeBefore100(unittest.TestCase):
    """Scenario A breaking change before 1.0.0: at 0.2.0, a `feat!:` gives 0.3.0, not 1.0.0."""

    def test_a_breaking_change_bumps_the_minor_version_while_major_is_0(self):
        package = root_package(self)
        self.assertIs(package.get("bump-minor-pre-major"), True)

    def test_a_feature_is_not_cut_down_to_a_patch(self):
        # design.md: `bump-patch-for-minor-pre-major` stays off.
        package = root_package(self)
        self.assertNotEqual(package.get("bump-patch-for-minor-pre-major"), True)

    def test_no_version_is_forced(self):
        # No release by hand, no pre-release: nothing pins the next version or a pre-release.
        package = root_package(self)
        for key in ("release-as", "prerelease", "prerelease-type", "versioning"):
            self.assertNotIn(key, package, "release-please-config.json sets `%s`" % key)


# --- The release workflow ---------------------------------------------------------------------

class TheReleaseCredential(unittest.TestCase):
    """Requirement The release credential: a token of the App, made for each run; never the
    default GITHUB_TOKEN, never a personal access token."""

    def test_names_no_default_token_and_no_other_secret(self):
        """The requirement covers release-please and the move of `stable`: the jobs `release`
        and `stable` and the top of the file name no default token and no secret but the App
        key. The image push of the change hosted-platform (slice S7) logs in to GitHub's
        container registry, which takes the default token of its own job: any other job may
        name `GITHUB_TOKEN` and no other secret.

        Fails when: the job `release` or `stable`, or the top of release.yml, names the default
        GITHUB_TOKEN or a secret other than RELEASE_APP_PRIVATE_KEY; or another job names a
        secret other than GITHUB_TOKEN.
        """
        workflow = ReleaseWorkflow(self)
        default = re.compile(r"\bgithub\.token\b|\bsecrets\.GITHUB_TOKEN\b|\bGITHUB_TOKEN\b")
        top = {key: value for key, value in workflow.data.items() if key != "jobs"}
        guarded = [("the top", top)] + [("the job `%s`" % name, workflow.jobs.get(name))
                                        for name in (RELEASE_JOB, STABLE_JOB)]
        for where, node in guarded:
            named = [str(item) for item in walk(node) if default.search(str(item))]
            self.assertEqual(named, [], "%s of %s names the default GITHUB_TOKEN"
                             % (where, RELEASE_REL))
            self.assertLessEqual(secrets_of(node), {"RELEASE_APP_PRIVATE_KEY"},
                                 "%s of %s names a secret other than the App key"
                                 % (where, RELEASE_REL))
        self.assertEqual(secrets_of(workflow.jobs.get(RELEASE_JOB)),
                         {"RELEASE_APP_PRIVATE_KEY"}, "the job `release` names no App key")
        for name, job in workflow.jobs.items():
            if name not in (RELEASE_JOB, STABLE_JOB):
                self.assertLessEqual(secrets_of(job), {"GITHUB_TOKEN"},
                                     "the job `%s` names a secret other than GITHUB_TOKEN"
                                     % name)

    def test_each_job_makes_its_own_app_token(self):
        # A token of one job does not reach the next job: GitHub drops a job output that holds
        # a secret. So each job that writes makes its own.
        workflow = ReleaseWorkflow(self)
        for name in (RELEASE_JOB, STABLE_JOB):
            workflow.app_token_id(name)

    def test_grants_contents_read_at_the_top_and_writes_only_on_jobs(self):
        """The jobs `release` and `stable` may write `contents` and `pull-requests`; any other
        job, such as the image push of the change hosted-platform (slice S7), may write only
        `packages`. Which job may write `packages` is tested in
        maintainer/test_platform_publish.py.

        Fails when: the top of release.yml grants more than `contents: read`, a job asks for
        every permission, the job `release` or `stable` writes a scope other than `contents`
        and `pull-requests`, or another job writes a scope other than `packages`.
        """
        workflow = ReleaseWorkflow(self)
        self.assertEqual(workflow.data.get("permissions"), {"contents": "read"},
                         "%s does not grant only `contents: read` at the top" % RELEASE_REL)
        for name, job in workflow.jobs.items():
            permissions = job.get("permissions") if isinstance(job, dict) else None
            self.assertNotIn(str(permissions), ("write-all", "read-all"),
                             "the job `%s` asks for every permission" % name)
            for scope, value in (permissions or {}).items():
                if str(value) == "write":
                    allowed = (("contents", "pull-requests")
                               if name in (RELEASE_JOB, STABLE_JOB) else ("packages",))
                    self.assertIn(scope, allowed,
                                  "the job `%s` asks to write `%s`" % (name, scope))

    def test_no_step_may_fail_in_silence(self):
        workflow = ReleaseWorkflow(self)
        for name, job in workflow.jobs.items():
            for node in [job] + list(job.get("steps") or []):
                value = str(node.get("continue-on-error", "false")).lower()
                self.assertEqual(value, "false", "the job `%s` lets a failure pass" % name)


class TheStableJob(unittest.TestCase):
    """Requirement The stable branch: the job `stable` runs only when a release was made, checks
    out the tag with the App token, and moves `stable` to the tag commit as a fast-forward."""

    def release_output(self, workflow: ReleaseWorkflow, key: str) -> str:
        """The release-please output that the output `key` of the job `release` carries."""
        rp = workflow.step_using(RELEASE_JOB, RELEASE_PLEASE_ACTION)
        self.assertTrue(rp.get("id"), "the release-please step has no `id`")
        outputs = workflow.job(RELEASE_JOB).get("outputs") or {}
        self.assertIn(key, outputs, "the job `release` has no output `%s`" % key)
        match = re.match(r"^\$\{\{\s*steps\.%s\.outputs\.([A-Za-z_]+)\s*\}\}$"
                         % re.escape(str(rp["id"])), str(outputs[key]).strip())
        self.assertIsNotNone(match, "the output `%s` of the job `release` is not an output of "
                             "release-please: %r" % (key, outputs[key]))
        return match.group(1)

    def test_runs_after_the_release_job_only_when_a_release_was_made(self):
        workflow = ReleaseWorkflow(self)
        job = workflow.job(STABLE_JOB)
        needs = job.get("needs")
        needs = [needs] if isinstance(needs, str) else list(needs or [])
        self.assertIn(RELEASE_JOB, needs, "the job `stable` does not need the job `release`")
        condition = str(job.get("if", ""))
        keys = re.findall(r"needs\.%s\.outputs\.([A-Za-z_]+)" % RELEASE_JOB, condition)
        self.assertTrue(keys, "the job `stable` has no `if` on an output of `release`")
        self.assertEqual({self.release_output(workflow, key) for key in keys},
                         {"release_created"},
                         "the `if` of the job `stable` does not test `release_created`")

    def test_checks_out_the_tag_with_the_app_token(self):
        workflow = ReleaseWorkflow(self)
        token_id = workflow.app_token_id(STABLE_JOB)
        checkout = workflow.step_using(STABLE_JOB, CHECKOUT_ACTION)
        given = checkout.get("with") or {}
        self.assertRegex(str(given.get("token", "")).strip(), token_of(token_id),
                         "the checkout of `stable` does not use the App token")
        keys = re.findall(r"needs\.%s\.outputs\.([A-Za-z_]+)" % RELEASE_JOB,
                          str(given.get("ref", "")))
        self.assertTrue(keys, "the checkout of `stable` does not name the released tag")
        self.assertIn(self.release_output(workflow, keys[0]), ("tag_name", "sha"))
        self.assertNotEqual(str(given.get("persist-credentials", "true")).lower(), "false",
                            "the checkout keeps no credential for the push to `origin`")

    def test_pushes_to_stable_with_no_force(self):
        workflow = ReleaseWorkflow(self)
        runs = "\n".join(str(step.get("run", ""))
                         for step in workflow.job(STABLE_JOB)["steps"])
        pushes = [line for line in runs.splitlines() if re.search(r"\bgit\s+push\b", line)]
        self.assertTrue([line for line in pushes if "refs/heads/stable" in line],
                        "no step of the job `stable` pushes to refs/heads/stable")
        for line in pushes:
            self.assertNotRegex(line, r"(^|\s)(--force\S*|-[a-zA-Z]*f[a-zA-Z]*|--mirror|"
                                r"--delete|-d)(\s|$)", "a forced push: %r" % line)
            self.assertNotRegex(line, r"(^|\s)['\"]?\+", "a forced refspec: %r" % line)


# --- The job `stable` against a local origin --------------------------------------------------

def git(*args, cwd: Path, env: dict | None = None) -> str:
    done = subprocess.run(["git"] + list(args), cwd=cwd, env=env, capture_output=True,
                          text=True, check=True)
    return done.stdout.strip()


class LocalOrigin:
    """A bare repo for `origin`, with `main`, a tag `v0.3.0` and a branch `stable`, and a clone
    at the tag, the way actions/checkout leaves the workspace."""

    TAG = "v0.3.0"

    def __init__(self, test: unittest.TestCase, stable_is_ancestor: bool):
        tmp = tempfile.TemporaryDirectory()
        test.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(self.home),
            "LANG": "C.UTF-8",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            # No network: a push that does not go to the local `origin` fails.
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
        }
        self.origin = self.root / "origin.git"
        seed = self.root / "seed"
        git("init", "-q", "--bare", "-b", "main", str(self.origin), cwd=self.root, env=self.env)
        git("init", "-q", "-b", "main", str(seed), cwd=self.root, env=self.env)
        git("commit", "-q", "--allow-empty", "-m", "base", cwd=seed, env=self.env)
        base = git("rev-parse", "HEAD", cwd=seed, env=self.env)
        if not stable_is_ancestor:
            git("checkout", "-q", "-b", "other", cwd=seed, env=self.env)
            git("commit", "-q", "--allow-empty", "-m", "not on main", cwd=seed, env=self.env)
            self.stable_before = git("rev-parse", "HEAD", cwd=seed, env=self.env)
            git("checkout", "-q", "main", cwd=seed, env=self.env)
        else:
            self.stable_before = base
        git("commit", "-q", "--allow-empty", "-m", "chore(main): release 0.3.0", cwd=seed,
            env=self.env)
        self.tag_commit = git("rev-parse", "HEAD", cwd=seed, env=self.env)
        git("tag", self.TAG, cwd=seed, env=self.env)
        git("push", "-q", str(self.origin), "main", "refs/tags/%s" % self.TAG,
            "%s:refs/heads/stable" % self.stable_before, cwd=seed, env=self.env)
        self.workspace = self.root / "workspace"
        git("clone", "-q", str(self.origin), str(self.workspace), cwd=self.root, env=self.env)
        git("checkout", "-q", "--detach", self.TAG, cwd=self.workspace, env=self.env)

    def stable(self) -> str:
        return git("rev-parse", "refs/heads/stable", cwd=self.origin, env=self.env)


class TheStableJobMovesStable(unittest.TestCase):
    """Scenario A release moves stable, at this seam: the shell of the job `stable`, run against
    a local `origin`, moves `stable` to the tag commit; a push that is not a fast-forward fails
    the job and leaves `stable` where it was."""

    def run_job(self, origin: LocalOrigin):
        workflow = ReleaseWorkflow(self)
        job = workflow.job(STABLE_JOB)
        outputs = {
            "release_created": "true", "tag_name": origin.TAG, "sha": origin.tag_commit,
            "version": "0.3.0", "major": "0", "minor": "3", "patch": "0",
        }
        release_outputs = workflow.job(RELEASE_JOB).get("outputs") or {}

        def value(name: str) -> str:
            match = re.match(r"^needs\.%s\.outputs\.([A-Za-z_]+)$" % RELEASE_JOB, name)
            if match:
                inner = EXPRESSION.search(str(release_outputs.get(match.group(1), "")))
                source = re.match(r"^steps\.[^.]+\.outputs\.([A-Za-z_]+)$",
                                  inner.group(1)) if inner else None
                if source and source.group(1) in outputs:
                    return outputs[source.group(1)]
            if re.match(r"^steps\.[^.]+\.outputs\.token$", name):
                return "fake-app-token"
            fixed = {"github.repository": "emil-jacero/idea-to-code",
                     "github.sha": origin.tag_commit, "github.ref": "refs/heads/main",
                     "github.ref_name": "main", "github.workspace": str(origin.workspace)}
            if name in fixed:
                return fixed[name]
            self.fail("the test cannot write out the expression `${{ %s }}`" % name)

        env = dict(origin.env)
        output, code = [], 0
        steps = [step for step in job["steps"] if isinstance(step, dict) and "run" in step]
        self.assertTrue(steps, "the job `stable` runs no shell")
        for number, step in enumerate(steps):
            step_env = dict(env)
            for key, raw in env_of(workflow.data, job, step).items():
                step_env[key] = EXPRESSION.sub(lambda m: value(m.group(1)), raw)
            script = EXPRESSION.sub(lambda m: value(m.group(1)), str(step["run"]))
            command = SHELLS.get(step.get("shell")) or str(step.get("shell")).split()
            path = origin.root / ("step-%d.sh" % number)
            path.write_text(script, encoding="utf-8")
            args = [str(path) if part == "{0}" else part for part in command]
            if "{0}" not in command:
                args.append(str(path))
            done = subprocess.run(args, cwd=origin.workspace, env=step_env, capture_output=True,
                                  text=True, timeout=60, check=False)
            output.append("--- step %r: exit %d\n%s%s" % (step.get("name", number),
                                                          done.returncode, done.stdout,
                                                          done.stderr))
            code = done.returncode
            if code:
                break
        return code, "\n".join(output)

    def test_a_release_moves_stable_to_the_tag_commit(self):
        origin = LocalOrigin(self, stable_is_ancestor=True)
        code, output = self.run_job(origin)
        self.assertEqual(code, 0, output)
        self.assertEqual(origin.stable(), origin.tag_commit,
                         "`stable` is not at the commit of %s:\n%s" % (origin.TAG, output))

    def test_a_push_that_is_not_a_fast_forward_fails(self):
        origin = LocalOrigin(self, stable_is_ancestor=False)
        code, output = self.run_job(origin)
        self.assertNotEqual(code, 0, "the job passed with no fast-forward:\n%s" % output)
        self.assertEqual(origin.stable(), origin.stable_before, "`stable` was forced:\n%s"
                         % output)


class TheLocalOriginGuard(unittest.TestCase):
    """A guard of the test helper: the local origin refuses a push that is not a fast-forward,
    and takes one that is."""

    def test_the_local_origin_refuses_a_push_that_is_not_a_fast_forward(self):
        origin = LocalOrigin(self, stable_is_ancestor=False)
        done = subprocess.run(["git", "push", "origin", "HEAD:refs/heads/stable"],
                              cwd=origin.workspace, env=origin.env, capture_output=True,
                              text=True, check=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(origin.stable(), origin.stable_before)

    def test_the_local_origin_takes_a_fast_forward(self):
        origin = LocalOrigin(self, stable_is_ancestor=True)
        git("push", "-q", "origin", "HEAD:refs/heads/stable", cwd=origin.workspace,
            env=origin.env)
        self.assertEqual(origin.stable(), origin.tag_commit)


if __name__ == "__main__":
    unittest.main()
