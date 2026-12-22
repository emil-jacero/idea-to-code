"""Tests of the seam Release publish of the change hosted-platform (slice S7): the CI workflow
builds both images of platform/ on each pull request without pushing, and the release workflow
pushes both to GitHub's container registry, tagged with the version of the release.

The tests read .github/workflows/ci.yml and .github/workflows/release.yml, then run the steps
that build or push an image in a scratch runner, with a fake `docker`, `podman` and `buildah`
on the PATH that log each call and build nothing. A step that uses docker/build-push-action or
docker/login-action is played by its documented inputs (`context`, `file`, `tags`, `push`,
`registry`); any other action is a no-op. The push itself and the registry are not called
(design.md, Seam map, Release publish). `actionlint` on both workflow files is the test
ActionlintPasses of maintainer/test_ci_workflow.py, and the CI step "Run actionlint".

The build context of each image is the one its Dockerfile names in its head comment: the folder
platform/sandbox for the sandbox image, the folder platform for the hub image (it copies `ui/`
and `hub/entrypoint.py`).
"""

import hashlib
import inspect
import itertools
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

from maintainer.test_ci_workflow import (CI_REL, CIWorkflow, FAKE_ASSET, HIDDEN_TOOLS, JOB,
                                         SHELLS, UNIT_TESTS, Sandbox, env_of)
from maintainer.test_reference_docs import REPO_ROOT
from maintainer.test_release_workflow import (RELEASE_JOB, RELEASE_PLEASE_ACTION, RELEASE_REL,
                                              STABLE_JOB, ReleaseWorkflow, action_of)

# The spec, Requirement The images are published with each release, and design.md, Release
# publish: the registry, its owner and the two images with their Dockerfile and build context.
REGISTRY = "ghcr.io"
OWNER = "emil-jacero"
IMAGES = {
    "idea-to-code-sandbox": ("platform/sandbox/Dockerfile", "platform/sandbox"),
    "idea-to-code-hub": ("platform/hub/Dockerfile", "platform"),
}
RELEASE_VERSION = "0.18.0"
RELEASE_TAG = "v0.18.0"

# The outputs of release-please for the root package when it makes the release 0.18.0.
RELEASE_PLEASE_OUTPUTS = {
    "release_created": "true", "releases_created": "true", "tag_name": RELEASE_TAG,
    "version": RELEASE_VERSION, "major": "0", "minor": "18", "patch": "0",
    "sha": "1" * 40, "upload_url": "https://uploads.github.com/x", "html_url":
    "https://github.com/%s/idea-to-code/releases/tag/%s" % (OWNER, RELEASE_TAG),
    "paths_released": '["."]',
}

ENGINES = ("docker", "podman", "buildah")
ENGINE_LINE = re.compile(r"(^|[\s;&|(`])(\S*/)?(docker|podman|buildah)(\s|$)", re.MULTILINE)
DOCKER_ACTIONS = ("docker/build-push-action", "docker/login-action",
                  "docker/setup-buildx-action", "docker/setup-qemu-action",
                  "docker/metadata-action")
EXPRESSION = re.compile(r"\$\{\{\s*(.+?)\s*\}\}")
EXACT_VERSION = re.compile(r"^\d+\.\d+\.\d+$")
GO_MOD = "platform/ui/go.mod"
SETUP_GO = "actions/setup-go"
TALOS_ASSET = "talosctl-linux-amd64"
TALOS_URL = re.compile(r"siderolabs/talos/releases/download/v(\d+\.\d+\.\d+)/" + TALOS_ASSET)


# --- The fake container engine ----------------------------------------------------------------

def engine_event(argv, cwd):
    """The event of one call of a container engine: a build (its Dockerfile, context, tags,
    build arguments and whether it pushes), a push, a tag, a login, or another call. Paths are
    absolute. A `--build-arg NAME` with no value takes NAME from the environment, as docker
    does."""
    import os

    takes = {"-f", "--file", "-t", "--tag", "--platform", "--build-arg", "--label", "-o",
             "--output", "--cache-from", "--cache-to", "--target", "--progress", "--builder",
             "--secret", "--iidfile", "--metadata-file", "--network", "--provenance", "--sbom",
             "--annotation", "--build-context", "--ssh", "--format", "--arch", "--os",
             "--username", "-u", "--password", "-p", "--authfile", "--creds", "--squash-all",
             "--layers", "--isolation", "--userns", "--ulimit", "--shm-size", "-m", "--memory",
             "--add-host", "--cgroup-parent", "--allow", "--attest", "--call", "--digestfile",
             "--retry", "--compression-format"}

    def split(words):
        pairs, plain, index = [], [], 0
        while index < len(words):
            word = words[index]
            if word.startswith("--"):
                key, eq, value = word.partition("=")
                if key in takes and not eq and index + 1 < len(words):
                    index += 1
                    value = words[index]
                pairs.append((key, value))
            elif word.startswith("-") and len(word) > 1:
                key, value = word[:2], word[2:]
                if key in takes and not value and index + 1 < len(words):
                    index += 1
                    value = words[index]
                pairs.append((key, value))
            else:
                plain.append(word)
            index += 1
        return pairs, plain

    words = list(argv[1:])
    if words[:1] in (["buildx"], ["image"]):
        words = words[1:]
    if not words:
        return {"kind": "other", "argv": list(argv[1:])}
    sub, rest = words[0], words[1:]
    pairs, plain = split(rest)
    values = lambda *keys: [value for key, value in pairs if key in keys]
    flags = {key for key, _ in pairs}
    if sub in ("build", "bud"):
        outputs = values("-o", "--output")
        push = ("--push" in flags or any("type=registry" in out or "push=true" in out
                                         for out in outputs))
        context = os.path.normpath(os.path.join(cwd, plain[-1] if plain else "."))
        files = values("-f", "--file")
        file = (os.path.normpath(os.path.join(cwd, files[-1])) if files
                else os.path.join(context, "Dockerfile"))
        kind = "check" if ("--check" in flags or values("--call")) else "build"
        build_args = {}
        for given in values("--build-arg"):
            name, eq, value = given.partition("=")
            build_args[name] = value if eq else os.environ.get(name, "")
        return {"kind": kind, "file": file, "context": context,
                "tags": values("-t", "--tag"), "push": push, "build_args": build_args}
    if sub == "push" or (sub == "manifest" and plain[:1] == ["push"]):
        return {"kind": "push", "ref": plain[-1] if plain else ""}
    if sub == "imagetools" and plain[:1] == ["create"]:
        return {"kind": "build", "file": "", "context": "", "tags": values("-t", "--tag"),
                "push": "--dry-run" not in flags}
    if sub == "tag" and len(plain) >= 2:
        return {"kind": "tag", "source": plain[0], "target": plain[1]}
    if sub == "login":
        return {"kind": "login", "registry": plain[0] if plain else "docker.io"}
    return {"kind": "other", "argv": list(argv[1:])}


FAKE_ENGINE = """#!%s -I
import json, os, sys

%s

event = engine_event([os.path.basename(sys.argv[0])] + sys.argv[1:], os.getcwd())
with open(os.environ["ENGINE_LOG"], "a", encoding="utf-8") as log:
    log.write(json.dumps(event) + "\\n")
if event["kind"] == "login" and "--password-stdin" in sys.argv:
    sys.stdin.read()
broken = os.environ.get("ENGINE_BROKEN_DOCKERFILE")
if event["kind"] == "build" and broken and event["file"] == broken:
    sys.stderr.write("ERROR: failed to solve: process did not complete successfully\\n")
    sys.exit(1)
if sys.argv[1:2] == ["version"] or sys.argv[1:2] == ["--version"]:
    print("fake engine 0.0.0")
sys.exit(0)
""" % (sys.executable, inspect.getsource(engine_event))


# --- Running the jobs that build or push an image ---------------------------------------------

def is_image_step(step) -> bool:
    if not isinstance(step, dict):
        return False
    if action_of(step) in DOCKER_ACTIONS:
        return True
    return bool(ENGINE_LINE.search(str(step.get("run") or "")))


def image_jobs(jobs: dict) -> list[str]:
    return [name for name, job in jobs.items()
            if isinstance(job, dict) and any(is_image_step(step)
                                             for step in job.get("steps") or [])]


def matrix_rows(job: dict) -> list[dict]:
    """The rows of a plain `strategy.matrix`: the product of its lists, then `include`."""
    matrix = (job.get("strategy") or {}).get("matrix") if isinstance(job, dict) else None
    if not isinstance(matrix, dict):
        return [{}]
    keys = [key for key, value in matrix.items()
            if key not in ("include", "exclude") and isinstance(value, list)]
    rows = [dict(zip(keys, combo)) for combo in itertools.product(*(matrix[k] for k in keys))]
    rows = rows if keys else []
    rows += [dict(item) for item in matrix.get("include") or [] if isinstance(item, dict)]
    return rows or [{}]


class Outcome:
    def __init__(self, failed: bool, events: list[dict], output: str):
        self.failed = failed
        self.events = events
        self.output = output

    def builds(self) -> list[dict]:
        return [event for event in self.events if event["kind"] == "build"]

    def pushed(self) -> dict:
        """Each pushed reference with the (Dockerfile, context) it was built from, relative to
        the repo, or None when no build made it."""
        origin, pushed = {}, {}
        for event in self.events:
            if event["kind"] == "build":
                where = (rel(event["file"]), rel(event["context"]))
                for tag in event["tags"]:
                    origin[tag] = where
                    if event["push"]:
                        pushed[tag] = where
            elif event["kind"] == "tag":
                origin[event["target"]] = origin.get(event["source"])
            elif event["kind"] == "push":
                pushed[event["ref"]] = origin.get(event["ref"])
        return pushed


def rel(path: str) -> str:
    if not path:
        return ""
    try:
        return Path(path).resolve().relative_to(REPO_ROOT.resolve()).as_posix() or "."
    except ValueError:
        return path


def run_job(test: unittest.TestCase, data: dict, job: dict, steps: list, values: dict,
            broken: str | None = None) -> Outcome:
    """Run the steps as one job of GitHub Actions does, once per row of its matrix: a run step in
    its shell with the fake engines first on the PATH, a docker action by its inputs.

    The job fails when a step fails that has no `continue-on-error: true`, unless the job has
    `continue-on-error: true`."""
    events, output, failed = [], [], False
    for row in matrix_rows(job):
        # The fake engines come first on the PATH, so a call of an engine reaches a fake.
        sandbox = Sandbox(test, REPO_ROOT)
        for name in ENGINES:
            sandbox.fake(name, FAKE_ENGINE)
        log = sandbox.root / "engine.log"
        log.write_text("", encoding="utf-8")
        env = dict(sandbox.env)
        env["ENGINE_LOG"] = str(log)
        if broken:
            env["ENGINE_BROKEN_DOCKERFILE"] = str((REPO_ROOT / broken).resolve())
        known = dict(values)
        known.update({"matrix.%s" % key: str(value) for key, value in row.items()})
        known.update({"runner.temp": env["RUNNER_TEMP"], "runner.os": "Linux",
                      "runner.arch": "X64", "github.workspace": str(REPO_ROOT)})
        outputs: dict[str, dict] = {}

        def write_out(text: str, step_env: dict) -> str:
            def one(match: re.Match) -> str:
                name = match.group(1).strip()
                if name.startswith("env."):
                    return step_env.get(name[4:], "")
                found = re.match(r"^steps\.([\w-]+)\.outputs\.([\w-]+)$", name)
                if found and found.group(1) in outputs:
                    return outputs[found.group(1)].get(found.group(2), "")
                if name in known:
                    return known[name]
                test.fail("the test cannot write out the expression `${{ %s }}`" % name)
            return EXPRESSION.sub(one, text)

        defaults = [node.get("defaults", {}).get("run", {}) for node in (data, job)
                    if isinstance(node, dict) and isinstance(node.get("defaults"), dict)]
        job_failed = False
        for number, step in enumerate(steps):
            step_env = dict(env)
            for key, raw in env_of(data, job, step).items():
                step_env[key] = write_out(raw, step_env)
            given = {key: write_out(str(value), step_env)
                     for key, value in (step.get("with") or {}).items()}
            code = 0
            if "run" in step:
                out_file = sandbox.root / ("output-%d" % number)
                out_file.write_text("", encoding="utf-8")
                step_env["GITHUB_OUTPUT"] = str(out_file)
                script = write_out(str(step["run"]), step_env)
                shell, folder = step.get("shell"), step.get("working-directory")
                for default in defaults:
                    shell = shell or default.get("shell")
                    folder = folder or default.get("working-directory")
                command = SHELLS.get(shell) or str(shell).split()
                path = sandbox.root / "runner-temp" / ("step-%d.sh" % number)
                path.write_text(script, encoding="utf-8")
                args = [str(path) if part == "{0}" else part for part in command]
                if "{0}" not in command:
                    args.append(str(path))
                done = subprocess.run(args, cwd=REPO_ROOT / (folder or "."), env=step_env,
                                      capture_output=True, text=True, timeout=120, check=False)
                code = done.returncode
                output.append("--- step %r %r: exit %d\n%s%s" % (
                    step.get("name", number), row, code, done.stdout, done.stderr))
                if step.get("id"):
                    outputs[str(step["id"])] = dict(
                        line.split("=", 1) for line in
                        out_file.read_text(encoding="utf-8").splitlines() if "=" in line)
                for line in sandbox.github_env.read_text(encoding="utf-8").splitlines():
                    key, eq, value = line.partition("=")
                    if eq:
                        env[key] = value
                added = sandbox.github_path.read_text(encoding="utf-8").split()
                env["PATH"] = os.pathsep.join(list(reversed(added)) + sandbox.path)
            else:
                action = action_of(step)
                event = None
                if action == "docker/build-push-action":
                    context = given.get("context") or "."
                    file = given.get("file") or os.path.join(context, "Dockerfile")
                    event = {"kind": "build",
                             "file": str((REPO_ROOT / file).resolve()),
                             "context": str((REPO_ROOT / context).resolve()),
                             "tags": [tag.strip() for tag in
                                      re.split(r"[\n,]", given.get("tags", "")) if tag.strip()],
                             "push": given.get("push", "false").strip().lower() == "true",
                             "build_args": dict(
                                 line.strip().partition("=")[::2] for line in
                                 given.get("build-args", "").splitlines()
                                 if "=" in line)}
                    if broken and event["file"] == str((REPO_ROOT / broken).resolve()):
                        code = 1
                elif action == "docker/login-action":
                    event = {"kind": "login", "registry": given.get("registry") or "docker.io"}
                if event:
                    with log.open("a", encoding="utf-8") as handle:
                        handle.write(json.dumps(event) + "\n")
                output.append("--- step %r %r: the action %s, exit %d"
                              % (step.get("name", number), row, action or "?", code))
            if code != 0 and str(step.get("continue-on-error", "false")).lower() != "true":
                job_failed = True
                break
        events += [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        if job_failed and str(job.get("continue-on-error", "false")).lower() != "true":
            failed = True
    return Outcome(failed, events, "\n".join(output))


# --- The CI workflow --------------------------------------------------------------------------

CI_VALUES = {
    "github.event_name": "pull_request", "github.ref": "refs/pull/7/merge",
    "github.ref_name": "7/merge", "github.head_ref": "a-change", "github.base_ref": "main",
    "github.sha": "2" * 40, "github.repository": "%s/idea-to-code" % OWNER,
    "github.repository_owner": OWNER, "github.actor": "a-contributor",
    "github.token": "fake-github-token", "github.run_number": "7", "github.run_id": "7",
}


def run_ci_image_steps(test: unittest.TestCase, broken: str | None = None) -> Outcome:
    """The image steps of the job `check`, the required check of `main` (plugin-release spec,
    Checks on each change), on a pull request."""
    ci = CIWorkflow(test)
    steps = [step for step in ci.steps if is_image_step(step)]
    test.assertTrue(steps, "no step of the job `%s` of %s builds an image" % (JOB, CI_REL))
    return run_job(test, ci.data, ci.job, steps, CI_VALUES, broken)


class APullRequestBuildsBothImages(unittest.TestCase):
    """Scenario A pull request builds both images: when CI runs on a pull request, both images
    are built and none is pushed."""

    def test_each_image_is_built_from_its_dockerfile_and_context(self):
        """Scenario: A pull request builds both images
        Fails when: the job `check` does not build platform/sandbox/Dockerfile with the context
        platform/sandbox and platform/hub/Dockerfile with the context platform, or builds them
        in another job than `check`, the required check of `main`.
        """
        outcome = run_ci_image_steps(self)
        built = {(rel(event["file"]), rel(event["context"])) for event in outcome.builds()}
        for image, where in IMAGES.items():
            with self.subTest(image=image):
                self.assertIn(where, built, "CI does not build %s from %s with the context %s:"
                              "\n%s" % (image, where[0], where[1], outcome.output))

    def test_the_image_steps_pass_when_both_dockerfiles_build(self):
        """Scenario: A pull request builds both images (the control of A pull request that
        breaks an image)
        Fails when: the image steps of the job `check` fail when every build succeeds, so a
        sound pull request could not merge.
        """
        outcome = run_ci_image_steps(self)
        self.assertTrue(outcome.builds(), "the image steps build nothing:\n%s" % outcome.output)
        self.assertFalse(outcome.failed, outcome.output)

    def test_no_image_is_pushed(self):
        """Scenario: A pull request builds both images
        Fails when: a step of CI pushes an image (`docker push`, `--push`, an output of type
        registry, or docker/build-push-action with `push: true`).
        """
        outcome = run_ci_image_steps(self)
        self.assertTrue(outcome.builds(), "the image steps build nothing:\n%s" % outcome.output)
        self.assertEqual(outcome.pushed(), {}, "CI pushes an image:\n%s" % outcome.output)


class APullRequestThatBreaksAnImage(unittest.TestCase):
    """Scenario A pull request that breaks an image: a pull request whose Dockerfile does not
    build fails the job `check`, pushes nothing, and so cannot merge."""

    def assert_breaks(self, dockerfile: str):
        outcome = run_ci_image_steps(self, broken=dockerfile)
        tried = [event for event in outcome.builds() if rel(event["file"]) == dockerfile]
        self.assertTrue(tried, "CI never builds %s:\n%s" % (dockerfile, outcome.output))
        self.assertTrue(outcome.failed, "the job `%s` passes with a %s that does not build:\n%s"
                        % (JOB, dockerfile, outcome.output))
        self.assertEqual(outcome.pushed(), {}, "CI pushes an image:\n%s" % outcome.output)

    def test_a_broken_sandbox_dockerfile_fails_the_job(self):
        """Scenario: A pull request that breaks an image
        Fails when: with platform/sandbox/Dockerfile failing to build, the job `check` still
        passes (no build of it, `continue-on-error`, `|| true`, `set +e`), or an image is pushed.
        """
        self.assert_breaks("platform/sandbox/Dockerfile")

    def test_a_broken_hub_dockerfile_fails_the_job(self):
        """Scenario: A pull request that breaks an image (the same rule for the hub image)
        Fails when: with platform/hub/Dockerfile failing to build, the job `check` still passes,
        or an image is pushed.
        """
        self.assert_breaks("platform/hub/Dockerfile")


class CIBuildsTheHostedPlatform(unittest.TestCase):
    """Requirement CI builds the hosted platform: the tests of platform/ run within the unit
    tests, with a Go toolchain and a talosctl at pinned versions."""

    def test_installs_a_pinned_go_before_the_unit_tests(self):
        """Scenario: A pull request that breaks an image (its requirement: a Go toolchain at a
        pinned version for the tests of platform/)
        Fails when: no step uses actions/setup-go with an exact `go-version` (X.Y.Z) or with
        `go-version-file: platform/ui/go.mod`, or it comes after the unit tests.
        """
        ci = CIWorkflow(self)
        found = [index for index, step in enumerate(ci.steps)
                 if isinstance(step, dict) and action_of(step) == SETUP_GO]
        self.assertTrue(found, "no step of the job `%s` uses %s" % (JOB, SETUP_GO))
        given = ci.steps[found[0]].get("with") or {}
        version = str(given.get("go-version", "")).strip()
        self.assertTrue(EXACT_VERSION.match(version) or
                        str(given.get("go-version-file", "")).strip() == GO_MOD,
                        "%s pins no exact Go version: %r" % (SETUP_GO, given))
        self.assertLess(found[0], ci.need(UNIT_TESTS, "runs `%s`" % UNIT_TESTS))

    def talos_steps(self, ci: CIWorkflow) -> list[dict]:
        return ci.span(TALOS_URL, re.compile("talosctl", re.IGNORECASE),
                       "downloads `%s` from the releases of siderolabs/talos" % TALOS_ASSET)

    def test_installs_a_pinned_talosctl_before_the_unit_tests(self):
        """Scenario: A pull request that breaks an image (its requirement: a talosctl at a
        pinned version for the tests of platform/)
        Fails when: no step downloads talosctl-linux-amd64 of an exact release vX.Y.Z of
        siderolabs/talos, the install holds no SHA-256 pin, or it comes after the unit tests.
        """
        ci = CIWorkflow(self)
        steps = self.talos_steps(ci)
        self.assertTrue(ci.pins(steps), "the install of talosctl holds no 64-hex SHA-256 pin")
        first = ci.steps.index(steps[0])
        self.assertLess(first, ci.need(UNIT_TESTS, "runs `%s`" % UNIT_TESTS))

    def installed_talosctl(self, sandbox: Sandbox) -> list[Path]:
        folders = sandbox.github_path.read_text(encoding="utf-8").split()
        return [Path(folder) / "talosctl" for folder in folders
                if (Path(folder) / "talosctl").is_file()]

    def test_a_changed_talosctl_download_fails_the_install(self):
        """Scenario: A pull request that breaks an image (its requirement: talosctl pinned)
        Fails when: a talosctl download whose digest is not the pin does not fail the step, or
        leaves a talosctl in a folder added to the PATH.
        """
        ci = CIWorkflow(self)
        steps = self.talos_steps(ci)
        sandbox = Sandbox(self, REPO_ROOT, hide=HIDDEN_TOOLS + ("talosctl",))
        sandbox.fake_downloads()
        code, output = sandbox.run_steps(ci, steps, timeout=60)
        self.assertNotEqual(code, 0, "a talosctl download with a changed digest passed:\n%s"
                            % output)
        self.assertEqual(self.installed_talosctl(sandbox), [], output)

    def test_the_pinned_talosctl_digest_lets_the_install_go_on(self):
        """Scenario: A pull request that breaks an image (the control of the talosctl pin)
        Fails when: with the pin set to the digest of the download, no talosctl lands in a
        folder that the step adds to the PATH (GITHUB_PATH), as the agy and actionlint
        installs do.
        """
        ci = CIWorkflow(self)
        pins = ci.pins(self.talos_steps(ci))
        self.assertTrue(pins, "the install of talosctl holds no 64-hex SHA-256 pin")
        text = ci.text
        for pin in pins:
            text = text.replace(pin, hashlib.sha256(FAKE_ASSET).hexdigest())
        changed = CIWorkflow(self, text)
        sandbox = Sandbox(self, REPO_ROOT, hide=HIDDEN_TOOLS + ("talosctl",))
        sandbox.fake_downloads()
        _, output = sandbox.run_steps(changed, self.talos_steps(changed), timeout=60)
        self.assertTrue(self.installed_talosctl(sandbox),
                        "no talosctl on the PATH even with the right digest:\n%s" % output)


# --- The release workflow ---------------------------------------------------------------------

def release_values(workflow: ReleaseWorkflow) -> dict:
    """The expressions of a run that makes the release 0.18.0, by the outputs of the job
    `release` and of its release-please step."""
    values = {
        "github.event_name": "push", "github.ref": "refs/heads/main", "github.ref_name": "main",
        "github.sha": RELEASE_PLEASE_OUTPUTS["sha"],
        "github.repository": "%s/idea-to-code" % OWNER, "github.repository_owner": OWNER,
        "github.actor": "a-maintainer", "github.token": "fake-github-token",
        "secrets.GITHUB_TOKEN": "fake-github-token", "github.run_number": "9",
        "github.run_id": "9",
    }
    jobs = workflow.jobs
    release = jobs.get(RELEASE_JOB) or {}
    rp_ids = [str(step.get("id")) for step in release.get("steps") or []
              if action_of(step) == RELEASE_PLEASE_ACTION and step.get("id")]
    for rp_id in rp_ids:
        for key, value in RELEASE_PLEASE_OUTPUTS.items():
            values["steps.%s.outputs.%s" % (rp_id, key)] = value
    for key, raw in (release.get("outputs") or {}).items():
        inner = EXPRESSION.search(str(raw))
        source = re.match(r"^steps\.([\w-]+)\.outputs\.([\w-]+)$", inner.group(1)) \
            if inner else None
        if source and source.group(1) in rp_ids and source.group(2) in RELEASE_PLEASE_OUTPUTS:
            values["needs.%s.outputs.%s" % (RELEASE_JOB, key)] = \
                RELEASE_PLEASE_OUTPUTS[source.group(2)]
    return values


def run_release_images(test: unittest.TestCase) -> Outcome:
    workflow = ReleaseWorkflow(test)
    names = image_jobs(workflow.jobs)
    test.assertTrue(names, "no job of %s builds or pushes an image" % RELEASE_REL)
    values = release_values(workflow)
    outcomes = [run_job(test, workflow.data, workflow.jobs[name], workflow.jobs[name]["steps"],
                        values) for name in names]
    return Outcome(any(outcome.failed for outcome in outcomes),
                   [event for outcome in outcomes for event in outcome.events],
                   "\n".join(outcome.output for outcome in outcomes))


def expected_ref(image: str) -> str:
    return "%s/%s/%s:%s" % (REGISTRY, OWNER, image, RELEASE_VERSION)


class AReleasePushesBothImages(unittest.TestCase):
    """Scenario A release pushes both images: when the release workflow makes the release
    0.18.0, `idea-to-code-sandbox:0.18.0` and `idea-to-code-hub:0.18.0` are pushed to GitHub's
    container registry."""

    def test_the_release_0_18_0_pushes_both_images_tagged_0_18_0(self):
        """Scenario: A release pushes both images
        Fails when: a run that makes the release 0.18.0 does not push
        ghcr.io/emil-jacero/idea-to-code-sandbox:0.18.0 and
        ghcr.io/emil-jacero/idea-to-code-hub:0.18.0 (a tag `v0.18.0`, `main` or `latest` only,
        another registry or owner), or the image jobs fail.
        """
        outcome = run_release_images(self)
        self.assertFalse(outcome.failed, outcome.output)
        pushed = outcome.pushed()
        for image in IMAGES:
            with self.subTest(image=image):
                self.assertIn(expected_ref(image), pushed, "pushed: %s\n%s"
                              % (sorted(pushed), outcome.output))

    def test_each_pushed_image_is_built_from_its_dockerfile_and_context(self):
        """Scenario: A release pushes both images
        Fails when: the pushed sandbox image is not the build of platform/sandbox/Dockerfile
        with the context platform/sandbox, or the pushed hub image not the build of
        platform/hub/Dockerfile with the context platform.
        """
        outcome = run_release_images(self)
        pushed = outcome.pushed()
        for image, where in IMAGES.items():
            with self.subTest(image=image):
                self.assertEqual(pushed.get(expected_ref(image)), where, outcome.output)

    def test_the_image_jobs_run_only_when_a_release_was_made(self):
        """Scenario: A release pushes both images (the other side of the rule: a push to `main`
        that makes no release pushes no image)
        Fails when: a job that builds or pushes an image does not need the job `release`, or
        its `if` does not compare the output `release_created` of release-please with 'true'.
        """
        workflow = ReleaseWorkflow(self)
        names = image_jobs(workflow.jobs)
        self.assertTrue(names, "no job of %s builds or pushes an image" % RELEASE_REL)
        outputs = workflow.job(RELEASE_JOB).get("outputs") or {}
        rp_ids = [str(step.get("id")) for step in workflow.job(RELEASE_JOB)["steps"]
                  if action_of(step) == RELEASE_PLEASE_ACTION]
        for name in names:
            with self.subTest(job=name):
                job = workflow.jobs[name]
                needs = job.get("needs")
                needs = [needs] if isinstance(needs, str) else list(needs or [])
                self.assertIn(RELEASE_JOB, needs, "the job `%s` does not need `%s`"
                              % (name, RELEASE_JOB))
                keys = re.findall(r"needs\.%s\.outputs\.([\w-]+)\s*==\s*'true'" % RELEASE_JOB,
                                  str(job.get("if", "")))
                self.assertTrue(keys, "the `if` of the job `%s` does not compare an output of "
                                "`%s` with 'true': %r" % (name, RELEASE_JOB, job.get("if")))
                sources = set()
                for key in keys:
                    inner = EXPRESSION.search(str(outputs.get(key, "")))
                    found = re.match(r"^steps\.([\w-]+)\.outputs\.([\w-]+)$",
                                     inner.group(1)) if inner else None
                    if found and found.group(1) in rp_ids:
                        sources.add(found.group(2))
                self.assertEqual(sources, {"release_created"},
                                 "the `if` of the job `%s` does not test `release_created`"
                                 % name)

    def test_only_a_job_that_pushes_an_image_may_write_packages(self):
        """Scenario: A release pushes both images (the credential of the push)
        Fails when: `packages: write` is granted at the top of release.yml, or to a job that
        pushes no image (the jobs `release` and `stable` included), or no image job has it.
        """
        workflow = ReleaseWorkflow(self)
        top = workflow.data.get("permissions") or {}
        self.assertNotEqual(str(top.get("packages", "")) if isinstance(top, dict) else top,
                            "write", "%s grants `packages: write` at the top" % RELEASE_REL)
        names = image_jobs(workflow.jobs)
        self.assertTrue(names, "no job of %s builds or pushes an image" % RELEASE_REL)
        writers = [name for name, job in workflow.jobs.items() if isinstance(job, dict)
                   and str((job.get("permissions") or {}).get("packages", "")) == "write"]
        self.assertTrue(writers, "no job of %s may write packages" % RELEASE_REL)
        for name in writers:
            self.assertIn(name, names, "the job `%s` writes packages and pushes no image"
                          % name)
        for name in (RELEASE_JOB, STABLE_JOB):
            self.assertNotIn(name, writers, "the job `%s` may write packages" % name)



# The build argument of the sandbox Dockerfile that names the release of the idea-to-code
# plugin the image installs: the one its `claude plugin marketplace add` uses.
PLUGIN_ARG = re.compile(r"emil-jacero/idea-to-code#v\$\{?(\w+)\}?")


class AReleaseSandboxHoldsThePluginOfItsRelease(unittest.TestCase):
    """The sandbox image of a release installs the idea-to-code plugin of that release (the
    proposal: the release workflow publishes both images with the plugin's version; F19 of
    verify)."""

    def test_the_sandbox_of_the_release_0_18_0_installs_the_plugin_0_18_0(self):
        """Scenario: A release pushes both images (the image tagged 0.18.0 holds the plugin
        0.18.0; F19)
        Fails when: a build of platform/sandbox/Dockerfile in the run that makes the release
        0.18.0 does not pass the Dockerfile's plugin argument (PLUGIN_VERSION) as 0.18.0, so
        the image keeps the Dockerfile's default plugin, or the run builds no sandbox image.
        """
        text = (REPO_ROOT / IMAGES["idea-to-code-sandbox"][0]).read_text(encoding="utf-8")
        found = PLUGIN_ARG.search(text)
        self.assertIsNotNone(found, "the sandbox Dockerfile adds no idea-to-code marketplace "
                             "at a build argument")
        outcome = run_release_images(self)
        builds = [event for event in outcome.builds()
                  if rel(event["file"]) == IMAGES["idea-to-code-sandbox"][0]]
        self.assertTrue(builds, "the release builds no sandbox image:\n%s" % outcome.output)
        self.assertEqual([event.get("build_args", {}).get(found.group(1)) for event in builds],
                         [RELEASE_VERSION] * len(builds), outcome.output)

if __name__ == "__main__":
    unittest.main()
