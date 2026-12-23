"""Tests for the guards of platform/install.py, run as a command (the seam Cluster files of the
change hosted-platform, slice S6).

They run `install.py check` on configs with an unknown or a missing key, `install.py render` for
an install whose secrets file holds known fake values, and `install.py apply` with a secrets
file inside a git checkout, with the stand-ins of `test_platform_cluster.py` first on PATH for
hcloud, talosctl, helm, kubectl, git and go. The checkouts these tests make use the real git,
found on the PATH before the stand-ins are put first. They also read the files that git tracks under `platform/`
for those fake values and for literals in the form of a real token. Every token here is fake.

`render` needs the real talosctl for the Talos machine configs, as the tests of slices S1 and S2
do.
"""

import base64
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

from maintainer.test_platform_cluster import StandIns, example_config, files_under, run_install

REPO_ROOT = Path(__file__).resolve().parent.parent

# The real git: the stand-ins of an install put a git of their own first on PATH.
REAL_GIT = shutil.which("git") or "git"

# The fake secrets of an install of these tests: the three tokens of a sandbox, the Hetzner
# token and the S3 key pair. They are their own, so that no other tracked file holds them.
SECRETS = {
    "claude_token": "fake-claude-token-guard-41d8e2",
    "github_token": "fake-github-token-guard-93b7c5",
    "tailscale_key": "tskey-auth-fake-guard-6e0f14",
    "hcloud_token": "fake-hcloud-token-guard-2a9d73",
    "s3_access_key": "FAKEGUARDACCESS8C31",
    "s3_secret_key": "fake-s3-secret-key-guard-b5e607",
}

# Literals in the form of a real token of the install: a Claude Code token or API key, a GitHub
# token, a Tailscale key, a Hetzner Cloud token (64 letters and digits), a Hetzner S3 key pair
# (20 upper-case letters and digits, 40 letters and digits). A run of 64, 40 or 20 letters and
# digits counts only when it looks random: digits in two places or more, and for 64 and 40 both
# cases of letters. A hex digest, a git object name or a CamelCase name of a test is no token.
PREFIXED = {
    "a Claude token": re.compile(r"sk-ant-(?:oat|api|ort)\d\d-[A-Za-z0-9_-]{20,}"),
    "a GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})"),
    "a Tailscale key": re.compile(r"tskey-(?:auth|client|api)-[A-Za-z0-9]{6,}-[A-Za-z0-9]{20,}"),
}
RANDOM_RUNS = {
    "a Hetzner Cloud token": (64, True),
    "an S3 secret key": (40, True),
    "an S3 access key": (20, False),
}


def looks_random(run, both_cases):
    if len(re.findall(r"\d+", run)) < 2:
        return False
    if both_cases:
        return re.search(r"[a-z]", run) is not None and re.search(r"[A-Z]", run) is not None
    return re.fullmatch(r"[A-Z0-9]+", run) is not None


def token_like(body):
    """Each literal of body in the form of a real token, as (what it looks like, its start)."""
    found = []
    for what, form in PREFIXED.items():
        found += [(what, m.group(0)[:8]) for m in form.finditer(body)]
    for match in re.finditer(r"(?<![A-Za-z0-9+/_-])[A-Za-z0-9]+(?![A-Za-z0-9+/=_-])", body):
        run = match.group(0)
        for what, (size, both_cases) in RANDOM_RUNS.items():
            if len(run) == size and looks_random(run, both_cases):
                found.append((what, run[:8]))
    return found


def write_config(folder: Path, config) -> Path:
    path = folder / "config.yaml"
    path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    return path


def write_secrets(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(SECRETS), encoding="utf-8")
    return path


def names(line, key):
    """True when line names key as a whole word (a dotted path such as storage.key counts)."""
    return re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(key), line) is not None


# ---- An unknown or a missing key fails with its name ---------------------------------------

class CheckCase(unittest.TestCase):
    def check(self, config):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        done = run_install("check", "--config", str(write_config(Path(tmp.name), config)))
        lines = [line for line in (done.stdout + done.stderr).splitlines() if line.strip()]
        return done, lines

    def assert_own_line(self, lines, key, others):
        """One line names key and none of the other faults' keys."""
        own = [line for line in lines
               if names(line, key) and not any(names(line, other) for other in others)]
        self.assertTrue(own, "no line names %r on its own: %s" % (key, lines))


class TestUnknownAndMissingKey(CheckCase):
    """The scenario's own config: the unknown key `regoin` and no key `tailnet`."""

    def setUp(self):
        config = example_config()
        del config["tailnet"]
        config["regoin"] = "fsn1"
        self.done, self.lines = self.check(config)

    def test_check_exits_1(self):
        """Scenario: An unknown or a missing key fails with its name
        Fails when: `install.py check` on a config with the unknown key `regoin` and without
        the key `tailnet` exits other than 1.
        """
        self.assertEqual(self.done.returncode, 1, self.lines)

    def test_one_line_names_regoin(self):
        """Scenario: An unknown or a missing key fails with its name
        Fails when: no line of the output names the unknown key `regoin` on its own line (it
        is not named, or only on one line together with `tailnet`).
        """
        self.assert_own_line(self.lines, "regoin", ["tailnet"])

    def test_one_line_names_tailnet(self):
        """Scenario: An unknown or a missing key fails with its name
        Fails when: no line of the output names the missing key `tailnet` on its own line (it
        is not named, or only on one line together with `regoin`).
        """
        self.assert_own_line(self.lines, "tailnet", ["regoin"])


class TestEachWrongKeyAlone(CheckCase):
    """Done when: `install.py check` names each wrong key: one fault at a time, and in a nested
    mapping. The other side, the example config passing, is in test_platform_install.py."""

    def test_an_unknown_key_alone_fails_with_its_name(self):
        """Scenario: An unknown or a missing key fails with its name
        Fails when: a config whose only fault is the unknown key `regoin` passes the check
        (exit 0), as a check that reads only the keys it knows would let it.
        """
        config = example_config()
        config["regoin"] = "fsn1"
        done, lines = self.check(config)
        self.assertEqual(done.returncode, 1, lines)
        self.assert_own_line(lines, "regoin", [])

    def test_a_missing_key_alone_fails_with_its_name(self):
        """Scenario: An unknown or a missing key fails with its name
        Fails when: a config whose only fault is the missing key `tailnet` passes the check, or
        exits 1 without a line that names `tailnet`.
        """
        config = example_config()
        del config["tailnet"]
        done, lines = self.check(config)
        self.assertEqual(done.returncode, 1, lines)
        self.assert_own_line(lines, "tailnet", [])

    def test_a_wrong_key_in_a_nested_mapping_is_named(self):
        """Scenario: An unknown or a missing key fails with its name (Done when: names each
        wrong key)
        Fails when: the check looks only at the top-level keys, so an unknown key `regoin` and
        a missing key `bucket` inside `storage` pass, or are not each named on a line.
        """
        config = example_config()
        config["storage"] = dict(config["storage"], regoin="fsn1")
        del config["storage"]["bucket"]
        done, lines = self.check(config)
        self.assertEqual(done.returncode, 1, lines)
        self.assert_own_line(lines, "regoin", ["bucket"])
        self.assert_own_line(lines, "bucket", ["regoin"])


# ---- No generated file holds a secret ------------------------------------------------------

class TestRenderedFilesHoldNoSecret(unittest.TestCase):
    """`install.py render` for an install whose secrets file, beside the config, holds the known
    fake values, with the Hetzner token in HCLOUD_TOKEN as `install.py cluster` reads it."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        root = Path(cls._tmp.name)
        install = root / "install"
        install.mkdir()
        config = write_config(install, example_config())
        write_secrets(install / "secrets.yaml")
        cls.out = root / "out"
        env = dict(os.environ, HCLOUD_TOKEN=SECRETS["hcloud_token"])
        cls.done = run_install("render", "--config", str(config), "--out", str(cls.out),
                               env=env, cwd=install)
        cls.files = files_under(cls.out) if cls.out.is_dir() else []

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assertTrue(self.files, "render wrote no file")

    def holders(self, needle: bytes):
        return [str(p.relative_to(self.out)) for p in self.files if needle in p.read_bytes()]

    def test_render_writes_the_talos_configs_that_the_scan_reads(self):
        """Scenario: No generated file holds a secret (every file it wrote, the Talos configs
        included)
        Fails when: the out folder of render holds no Talos `controlplane.yaml`, `worker.yaml`
        and `talosconfig`, so the scans below would not read them.
        """
        written = {p.name for p in self.files}
        self.assertEqual([n for n in ("controlplane.yaml", "worker.yaml", "talosconfig")
                          if n not in written], [], sorted(written))

    def test_the_scan_sees_a_value_of_the_config(self):
        """Scenario: No generated file holds a secret (the other side: the scan reads the
        files)
        Fails when: no rendered file holds the config's tailnet `example.ts.net`, so a scan
        that finds no secret proves nothing.
        """
        self.assertTrue(self.holders(b"example.ts.net"), "no file names example.ts.net")

    def test_no_file_holds_a_secret_value(self):
        """Scenario: No generated file holds a secret
        Fails when: a file that render wrote, a Talos config included, holds any one of the six
        values of the secrets file or HCLOUD_TOKEN as written.
        """
        for key, value in SECRETS.items():
            with self.subTest(key=key):
                self.assertEqual(self.holders(value.encode()), [], "%s is in a file" % key)

    def test_no_file_holds_a_secret_value_in_base64(self):
        """Scenario: No generated file holds a secret (in the form of a Kubernetes Secret's
        data)
        Fails when: a file that render wrote holds one of the six values base64-encoded, as a
        Secret manifest written to the out folder would.
        """
        for key, value in SECRETS.items():
            with self.subTest(key=key):
                encoded = base64.b64encode(value.encode())
                self.assertEqual(self.holders(encoded), [], "%s is in a file in base64" % key)


class TestTrackedFilesHoldNoSecret(unittest.TestCase):
    """The files that git tracks under platform/: no generated or committed file holds a
    secret value (the decision Gap check: who proves how secrets reach a sandbox?)."""

    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["git", "ls-files", "-z", "platform"], cwd=REPO_ROOT,
                              capture_output=True, timeout=60)
        cls.paths = [REPO_ROOT / name for name in done.stdout.decode().split("\0") if name]

    def setUp(self):
        self.assertTrue(self.paths, "git tracks no file under platform/")

    def test_no_tracked_file_holds_a_fake_value_of_these_tests(self):
        """Scenario: No generated file holds a secret (no committed file)
        Fails when: a file that git tracks under platform/ holds one of the fake values of
        this test's secrets file, as a committed render output or secrets file would.
        """
        found = []
        for path in self.paths:
            body = path.read_bytes() if path.is_file() else b""
            found += ["%s: %s" % (path.relative_to(REPO_ROOT), key)
                      for key, value in SECRETS.items() if value.encode() in body]
        self.assertEqual(found, [])

    def test_no_tracked_file_holds_a_token_like_literal(self):
        """Scenario: No generated file holds a secret (no committed file)
        Fails when: a file that git tracks under platform/ holds a literal in the form of a
        real token of the install: a Claude token, a GitHub token, a Tailscale key, a Hetzner
        Cloud token or an S3 key.
        """
        found = []
        for path in self.paths:
            try:
                body = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            found += ["%s: %s (%s...)" % (path.relative_to(REPO_ROOT), what, start)
                      for what, start in token_like(body)]
        self.assertEqual(found, [])


# ---- A secrets file inside a git checkout is refused ---------------------------------------

def git(env, *args, cwd):
    subprocess.run([REAL_GIT, *args], cwd=cwd, env=env, check=True, capture_output=True,
                   timeout=60)


class ApplyCase(unittest.TestCase):
    def setUp(self):
        self.box = StandIns(example_config())
        self.addCleanup(self.box.close)
        hooks = self.box.root / "no-hooks"
        hooks.mkdir()
        self.git_env = dict(self.box.env, GIT_CONFIG_NOSYSTEM="1",
                            GIT_CONFIG_GLOBAL=os.devnull)
        self.git_flags = ["-c", "core.hooksPath=%s" % hooks, "-c", "user.name=tests",
                          "-c", "user.email=tests", "-c", "commit.gpgsign=false",
                          "-c", "init.defaultBranch=main"]

    def checkout(self, name) -> Path:
        folder = self.box.root / name
        git(self.git_env, *self.git_flags, "init", "-q", str(folder), cwd=self.box.root)
        return folder

    def apply(self, secrets: Path):
        return self.box.run("apply", "--config", str(self.box.config), "--secrets", str(secrets))

    def tool_calls(self):
        return [" ".join([c["tool"]] + c["argv"]) for c in self.box.calls()
                if c["tool"] in ("kubectl", "helm")]

    def assert_refused(self, done, secrets: Path):
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 1, output)
        named = str(secrets) in output or str(secrets.resolve()) in output
        self.assertTrue(named, "the output does not name %s: %s" % (secrets, output))
        self.assertEqual(self.tool_calls(), [], output)


class TestSecretsFileInsideACheckout(ApplyCase):
    def test_a_secrets_file_at_the_root_of_a_checkout_is_refused(self):
        """Scenario: A secrets file inside a git checkout is refused
        Fails when: `install.py apply` with a secrets file at the root of a git checkout exits
        other than 1, does not name the file, or calls kubectl or helm.
        """
        secrets = write_secrets(self.checkout("repo") / "secrets.yaml")
        self.assert_refused(self.apply(secrets), secrets)

    def test_a_secrets_file_deep_inside_a_checkout_is_refused(self):
        """Scenario: A secrets file inside a git checkout is refused (a folder of the checkout)
        Fails when: apply looks for `.git` only in the folder of the secrets file, so a file
        two folders down in a checkout is applied.
        """
        secrets = write_secrets(self.checkout("repo") / "deploy" / "private" / "secrets.yaml")
        self.assert_refused(self.apply(secrets), secrets)

    def test_a_secrets_file_inside_a_worktree_is_refused(self):
        """Scenario: A secrets file inside a git checkout is refused (a linked worktree, whose
        `.git` is a file)
        Fails when: apply takes only a `.git` folder for a checkout, so a secrets file in a
        worktree made by `git worktree add` is applied.
        """
        main = self.checkout("repo")
        git(self.git_env, *self.git_flags, "commit", "-q", "--allow-empty", "--no-verify",
            "-m", "init", cwd=main)
        tree = self.box.root / "tree"
        git(self.git_env, *self.git_flags, "worktree", "add", "-q", str(tree), cwd=main)
        self.assertTrue((tree / ".git").is_file(), "git worktree add made no .git file")
        secrets = write_secrets(tree / "secrets.yaml")
        self.assert_refused(self.apply(secrets), secrets)

    def test_a_link_outside_to_a_secrets_file_inside_a_checkout_is_refused(self):
        """Scenario: A secrets file inside a git checkout is refused (named by a link from
        outside)
        Fails when: apply looks at the path it is given and not at the file it names, so a
        symbolic link outside any checkout to a secrets file inside one is applied.
        """
        target = write_secrets(self.checkout("repo") / "secrets.yaml")
        link = self.box.root / "elsewhere" / "secrets.yaml"
        link.parent.mkdir()
        link.symlink_to(target)
        self.assert_refused(self.apply(link), link)


class TestSecretsFileOutsideACheckout(ApplyCase):
    def test_a_secrets_file_outside_any_checkout_is_applied(self):
        """Scenario: A secrets file inside a git checkout is refused (the other side)
        Fails when: apply refuses a secrets file outside any git checkout (beside a checkout
        that holds no secrets file), or calls no kubectl, as a refusal of every file would.
        """
        self.checkout("repo")
        secrets = write_secrets(self.box.root / "private" / "secrets.yaml")
        done = self.apply(secrets)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue([c for c in self.tool_calls() if c.startswith("kubectl")],
                        done.stdout + done.stderr)


# ---- Render refuses an output folder inside git --------------------------------------------

def written(folder: Path):
    """The files under folder that git did not make: all but those under its `.git`."""
    if not folder.exists():
        return []
    return [str(p.relative_to(folder)) for p in files_under(folder)
            if p.relative_to(folder).parts[0] != ".git"]


class RenderCase(ApplyCase):
    def render(self, out, cwd=None):
        return run_install("render", "--config", str(self.box.config), "--out", str(out),
                           env=self.box.env, cwd=cwd or self.box.root)

    def assert_refused_render(self, done, out: Path, checkout: Path):
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 1, output)
        named = str(out) in output or str(out.resolve()) in output
        self.assertTrue(named, "the output does not name %s: %s" % (out, output))
        self.assertEqual(written(checkout), [], output)


class TestRenderIntoACheckout(RenderCase):
    def test_render_into_the_root_of_a_checkout_is_refused(self):
        """Scenario: Render refuses an output folder inside git (the root of the checkout; F71,
        F80: CWE-200)
        Fails when: render looks for `.git` only in the parents of the out folder, so an out
        folder that is the root of a git checkout is taken and the Talos files with the
        cluster's CA keys are written beside its `.git`.
        """
        repo = self.checkout("repo")
        self.assert_refused_render(self.render(repo), repo, repo)

    def test_render_into_the_checkout_it_runs_in_given_as_dot_is_refused(self):
        """Scenario: Render refuses an output folder inside git (`--out .` at the root of a
        checkout; F71)
        Fails when: `install.py render --out .` run from the root of a git checkout exits
        other than 1 or writes any file into that checkout.
        """
        repo = self.checkout("repo")
        done = self.render(".", cwd=repo)
        self.assertEqual((done.returncode, written(repo)), (1, []),
                         done.stdout + done.stderr)

    def test_render_into_the_root_of_a_worktree_is_refused(self):
        """Scenario: Render refuses an output folder inside git (the root of a linked worktree,
        whose `.git` is a file; F71)
        Fails when: render takes the root of a worktree made by `git worktree add` as an out
        folder, as a guard that checks the parents only, or a `.git` folder only, does.
        """
        main = self.checkout("repo")
        git(self.git_env, *self.git_flags, "commit", "-q", "--allow-empty", "--no-verify",
            "-m", "init", cwd=main)
        tree = self.box.root / "tree"
        git(self.git_env, *self.git_flags, "worktree", "add", "-q", str(tree), cwd=main)
        self.assertTrue((tree / ".git").is_file(), "git worktree add made no .git file")
        self.assert_refused_render(self.render(tree), tree, tree)

    def test_render_into_a_new_folder_inside_a_checkout_is_refused(self):
        """Scenario: Render refuses an output folder inside git
        Fails when: render with an out folder two levels down in a git checkout, which does
        not exist yet, exits other than 1, does not name the folder, or creates any file in
        the checkout.
        """
        repo = self.checkout("repo")
        out = repo / "deploy" / "out"
        self.assert_refused_render(self.render(out), out, repo)


class TestRenderOutsideACheckout(RenderCase):
    def test_render_into_a_folder_outside_any_checkout_is_taken(self):
        """Scenario: Render refuses an output folder inside git (the other side)
        Fails when: render refuses an out folder outside any git checkout (beside a checkout),
        or writes there no Talos `controlplane.yaml`, as a refusal of every folder would.
        """
        self.checkout("repo")
        out = self.box.root / "private" / "out"
        done = self.render(out)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("talos/controlplane.yaml", written(out), done.stdout + done.stderr)


# ---- Cluster refuses to run twice ----------------------------------------------------------

class ClusterCase(unittest.TestCase):
    def setUp(self):
        self.box = StandIns(example_config())
        self.addCleanup(self.box.close)

    def cluster_beside(self, *names):
        """Run `install.py cluster` with each named file already beside the config."""
        for name in names:
            (self.box.install / name).write_text("kept: %s\n" % name, encoding="utf-8")
        return self.box.run("cluster", "--config", str(self.box.config))

    def hcloud_calls(self):
        return [" ".join(c["argv"]) for c in self.box.calls() if c["tool"] == "hcloud"]


class TestClusterRefusesToRunTwice(ClusterCase):
    def test_cluster_with_a_kubeconfig_beside_the_config_is_refused(self):
        """Scenario: Cluster refuses to run twice
        Fails when: `install.py cluster` with a `kubeconfig` beside the config exits other
        than 1, or makes any hcloud call (a load balancer or a server on Hetzner).
        """
        done = self.cluster_beside("kubeconfig")
        self.assertEqual((done.returncode, self.hcloud_calls()), (1, []),
                         done.stdout + done.stderr)

    def test_cluster_with_a_talosconfig_beside_the_config_is_refused(self):
        """Scenario: Cluster refuses to run twice (a `talosconfig` alone, as the requirement
        names it)
        Fails when: cluster checks only for a `kubeconfig`, so a `talosconfig` alone beside
        the config lets it call hcloud, or it exits other than 1.
        """
        done = self.cluster_beside("talosconfig")
        self.assertEqual((done.returncode, self.hcloud_calls()), (1, []),
                         done.stdout + done.stderr)

    def test_a_refused_cluster_leaves_the_kubeconfig_as_it_was(self):
        """Scenario: Cluster refuses to run twice (each refusal changes nothing)
        Fails when: a refused cluster writes over the `kubeconfig` beside the config, or runs
        any talosctl call, so the secrets of the cluster that was built are lost.
        """
        done = self.cluster_beside("kubeconfig")
        kept = (self.box.install / "kubeconfig").read_text(encoding="utf-8")
        talosctl = [c["argv"] for c in self.box.calls() if c["tool"] == "talosctl"]
        self.assertEqual((kept, talosctl), ("kept: kubeconfig\n", []), done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
