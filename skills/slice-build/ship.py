#!/usr/bin/env python3
"""The ship tool of the Idea to Code flow: the questions of Ship that rest on git and on the host.

`ship.py verified --change <name>` says whether verify passed on what the working branch holds.
It exits 0 and prints `verified: pass <n>` when the change holds a pass, no record of the kind
`finding` is open, and no commit after the last pass changes a file outside the change folder.
It exits 1 and prints one line that starts with `not verified:` when the change holds no pass,
when findings are open (named by their ids), or when a commit after the last pass changes a file
outside the change folder (named with the commit and the file). A record is open when its outcome
is empty or `open`; a lead, an item outside the change and an answered record never stop the
change.

`ship.py unseen --base <branch> (--change <name> | --since <commit>) [--patch]` says what the
owner has not seen since a commit. With `--change` the commit is the `commit` of the result record
in `gates.json` of the change, and that `gates.json` is left out; with `--since` the commit is as
given. It looks at the local branch `--base` and at its remote-tracking branch, so a local branch
that is behind its remote changes no answer. What the default branch brought in a merge is never
unseen. Exit 0 and no output: nothing is unseen. Exit 1: the path of each file that holds something
unseen, one on a line, or with `--patch` the patch in the form of `git diff`. A result record that
holds an outcome and no commit gives exit 0, no output and one line on standard error that says so.
A change with no outcome of the result gate, and a call with neither `--change` nor `--since`, are
refused.

`ship.py checks [--pr <number>] [--wait <seconds>] [--every <seconds>] [--settle <seconds>]` says
what the checks of the host say for the head of the pull request (without `--pr`, the pull request
of the current branch). It asks through `gh`, with a list of arguments and no shell, every
`--every` seconds (15 when not given), for at most `--wait` seconds (480 when not given). Whether the
host lists a check comes from the count of the checks in `gh pr view`, never from a message of `gh`.
It prints
one line for each check of the last answer, `<bucket>  <name>  <link>`, where the bucket is `pass`,
`fail`, `pending`, `skipping` or `cancel`, and then one last line:
exit 0 with `checks: green` (every check passed or was skipped) or `checks: none` (the host listed
no check for `--settle` seconds since it showed the head, 120 when not given); exit 1 with `checks: red` (a check failed;
the tool leaves at the first failure) or `checks: conflict` (the host says that the pull request
does not merge); exit 3 with `checks: running` (a check has not finished after the wait; a
cancelled check counts as running). The settle time counts from the first ask at which the host
shows the head of the local branch, not from the start of the call. The wait counts from the start
of the call and stays a hard bound: a wait that is over before the settle time is over, with no
check listed, gives `checks: running` and exit 3, and `checks: none` comes only after the whole
settle time. While the host shows another head for the pull request than the head of the local
branch, the tool keeps asking within the wait; a head that still differs after the wait, a missing
`gh` and an error of `gh` (also of `gh pr checks` when the host lists a check) give exit 2 with the
error in the line; the line says "not pushed" for the head.

`ship.py merge --base <branch>` says whether the working branch merges with the default branch. It
fetches the branch from the remote `origin` where the repo has that remote, and tests the merge
against what it fetched; where there is nothing to fetch (no remote `origin`, or a branch that the
remote does not hold and the repo does), it tests the merge against the branch of the repo. A
remote that cannot be asked, or a fetch that fails, is a failure of git: exit 2, and no answer from
what the repo held before the call. It writes nothing to the working tree, nothing to the index
and no branch. Exit 0 and the line `merge: clean, behind
<n>`, where `<n>` is the count of the commits of the default branch that the head does not hold.
Exit 1 and the line `merge: conflict`, then the path of each conflicted file, one on a line. A
branch that neither the repo nor its remote holds is refused.

The change folder is `openspec/changes/<name>/`, and the tool reads it from the root of the repo,
so it runs from any folder of the repo. It changes no file, nothing of the index and no branch; the fetch of `merge` is its only write.

Exit 2 is a refusal or a failure of git or `gh`, with exactly one line on standard error that starts with `ship:`
and nothing on standard output. The tool refuses, before it runs git, a change name that is no
plain name (an empty value, `.`, `..`, a path separator, an absolute path), a value of `--base`
or `--since` that starts with a dash, and a value of `--pr` that is no whole number. `checks` also
refuses a value of `--every` under one second and a value of `--wait`, `--every` or `--settle` that
is no whole number of seconds.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml

FILE_NAME = "findings.yaml"


class Refusal(Exception):
    """A request that the tool refuses, or a failure of git: exit 2, nothing on standard output."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal(message)


def build_parser():
    parser = Parser(prog="ship.py", description="The questions of Ship that rest on git.")
    sub = parser.add_subparsers(dest="command", parser_class=Parser)
    sub.required = True
    verified = sub.add_parser("verified", help="whether verify passed on the working branch")
    verified.add_argument("--change", required=True, help="the name of the change")
    unseen = sub.add_parser("unseen", help="what the owner has not seen since a commit")
    unseen.add_argument("--base", required=True, help="the default branch")
    unseen.add_argument("--change", help="the name of the change; its result record names the commit")
    unseen.add_argument("--since", help="the commit that the owner has seen")
    unseen.add_argument("--patch", action="store_true", help="print the patch in place of the paths")
    checks = sub.add_parser("checks", help="what the checks of the host say for the pull request")
    checks.add_argument("--pr", help="the number of the pull request; default: that of the branch")
    checks.add_argument("--wait", type=whole_seconds, default=480,
                        help="the seconds to wait for the checks to finish (480)")
    checks.add_argument("--every", type=whole_seconds, default=15,
                        help="the seconds between two asks of the host (15)")
    checks.add_argument("--settle", type=whole_seconds, default=120,
                        help="the seconds, from the first ask that shows the pushed head, that the host may list no check before `checks: none` (120)")
    merge = sub.add_parser("merge", help="whether the working branch merges with the default branch")
    merge.add_argument("--base", required=True, help="the default branch")
    return parser


def whole_seconds(text):
    if not re.fullmatch(r"[0-9]+", text):
        raise argparse.ArgumentTypeError("%r is no whole number of seconds" % text)
    return int(text)


def no_dash(option, value):
    """Refuse a value that git could read as an option."""
    if value.startswith("-"):
        raise Refusal("%s %r starts with a dash" % (option, value))


def plain_change(change):
    """Refuse a `--change` that names more than a folder of `openspec/changes/`."""
    if (not change or change in (".", "..") or Path(change).name != change
            or "/" in change or "\\" in change or os.sep in change):
        raise Refusal("--change %r is no plain name of a change" % change)


def git(root, *args):
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=root,
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise Refusal("git %s failed: %s" % (" ".join(args), first_line(done.stderr)))
    return done.stdout


def repo_root():
    return Path(git(os.getcwd(), "rev-parse", "--show-toplevel").strip())


def read_records(root, change):
    folder = root / "openspec" / "changes" / change
    if not folder.is_dir():
        raise Refusal("no change folder openspec/changes/%s" % change)
    path = folder / FILE_NAME
    if not path.is_file():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as err:
        raise Refusal("cannot read %s: %s" % (FILE_NAME, err))
    if not isinstance(data, dict):
        raise Refusal("%s holds no mapping" % FILE_NAME)
    return data


def code_commit_after(root, change, last):
    """The first commit of `<to of the last pass>..HEAD` that changes a file outside the change
    folder, and that file; None when there is none."""
    folder = "openspec/changes/%s/" % change
    out = git(root, "log", "--reverse", "--no-renames", "--name-only", "--format=commit %H",
              "%s..HEAD" % last)
    commit = None
    for line in out.splitlines():
        if line.startswith("commit "):
            commit = line[len("commit "):]
        elif line.strip() and not line.startswith(folder):
            return commit, line
    return None


def verified(change):
    plain_change(change)
    root = repo_root()
    data = read_records(root, change)
    passes = data.get("passes") or []
    if not passes:
        print("not verified: the change %s has no pass" % change)
        return 1
    last = passes[-1]
    open_ids = [str(r.get("id")) for r in data.get("findings") or []
                if r.get("kind") == "finding" and r.get("outcome") in (None, "open")]
    if open_ids:
        print("not verified: findings are open: %s" % ", ".join(open_ids))
        return 1
    if not last.get("to"):
        raise Refusal("the last pass holds no `to` commit")
    hit = code_commit_after(root, change, str(last["to"]))
    if hit:
        print("not verified: commit %s changed %s after pass %s"
              % (hit[0], hit[1], last.get("number", len(passes))))
        return 1
    print("verified: pass %s" % last.get("number", len(passes)))
    return 0


def result_commit(root, change):
    """The `commit` of the result record of the change; None when the record names none."""
    path = root / "openspec" / "changes" / change / "gates.json"
    if not path.is_file():
        raise Refusal("the change %s holds no gates.json, so the result gate has no outcome" % change)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise Refusal("cannot read gates.json: %s" % err)
    record = data.get("result") if isinstance(data, dict) else None
    if not isinstance(record, dict) or not record.get("outcome"):
        raise Refusal("the result gate of the change %s has no outcome" % change)
    commit = record.get("commit")
    return str(commit) if commit else None


def is_ancestor(root, old, new):
    done = subprocess.run(["git", "merge-base", "--is-ancestor", old, new], cwd=root,
                          capture_output=True, text=True)
    return done.returncode == 0


def base_commit_held(root, base):
    """The newest commit of the default branch that the head holds, looking at the local branch
    and at its remote-tracking branch."""
    found = []
    for ref in (base, "origin/%s" % base):
        done = subprocess.run(["git", "merge-base", "HEAD", "--end-of-options", ref], cwd=root,
                              capture_output=True, text=True)
        if done.returncode == 0 and done.stdout.split():
            found.append(done.stdout.split()[0])
    if not found:
        raise Refusal("neither the repo nor its remote holds the branch %s" % base)
    best = found[0]
    for other in found[1:]:
        if is_ancestor(root, best, other):
            best = other
    return best


def commit_of(root, name):
    return git(root, "rev-parse", "--verify", "--end-of-options", "%s^{commit}" % name).strip()


def unseen(base, change, since, patch):
    if bool(change) == bool(since):
        raise Refusal("unseen takes one of --change and --since")
    no_dash("--base", base)
    if since is not None:
        no_dash("--since", since)
    if change:
        plain_change(change)
    root = repo_root()
    left = []
    if change:
        since = result_commit(root, change)
        if since is None:
            print("ship: the result record of %s names no commit, so nothing is counted unseen"
                  % change, file=sys.stderr)
            return 0
        left = [":(exclude)openspec/changes/%s/gates.json" % change]
    approved = commit_of(root, since)
    held = base_commit_held(root, base)
    # The automatic merge of what the owner saw with what the head holds of the default branch:
    # the exit 1 of a conflict still prints its tree.
    done = subprocess.run(["git", "merge-tree", "--write-tree", approved, held], cwd=root,
                          capture_output=True, text=True)
    out = done.stdout.split()
    if done.returncode not in (0, 1) or not out:
        raise Refusal("git merge-tree failed: %s" % first_line(done.stderr))
    command = ["diff", "--no-color", "--no-ext-diff", "--no-renames"]
    if not patch:
        command.append("--name-only")
    text = git(root, *command, out[0], "HEAD", "--", ".", *left)
    if not text.strip():
        return 0
    sys.stdout.write(text if text.endswith("\n") else text + "\n")
    return 1


def first_line(text):
    """The first line of what git printed on standard error: one line for a refusal."""
    return (text.strip().splitlines() or ["no message"])[0]


def tested_branch(root, base):
    """The commit of the default branch that `merge` tests against.

    Where the repo has a remote `origin`, `git ls-remote --exit-code` asks whether the remote holds
    the branch: exit 0 means it does, and the tool fetches it, so the answer is the remote-tracking
    branch just updated. Exit 2 means the remote holds no such branch; that is no failure of the
    tool, and the branch of the repo is tested, never a remote-tracking branch left by an earlier
    fetch (the remote no longer holds it). Any other exit of `ls-remote` and any failure of the
    fetch is a failure of git: exit 2 of the tool, with the line of git. The exit codes of git
    hold in every language of the user's git, so no message of git is read. With no remote
    `origin`, the branch of the repo is tested."""
    ref = None
    if "origin" in git(root, "remote").split():
        asked = subprocess.run(["git", "ls-remote", "--exit-code", "--heads", "origin",
                                "refs/heads/%s" % base], cwd=root, capture_output=True, text=True)
        if asked.returncode == 0:
            fetched = subprocess.run(["git", "fetch", "--quiet", "origin",
                                      "+refs/heads/%s:refs/remotes/origin/%s" % (base, base)],
                                     cwd=root, capture_output=True, text=True)
            if fetched.returncode != 0:
                raise Refusal("git fetch origin %s failed: %s" % (base, first_line(fetched.stderr)))
            ref = "refs/remotes/origin/%s" % base
        elif asked.returncode != 2:
            raise Refusal("git ls-remote origin %s failed: %s" % (base, first_line(asked.stderr)))
    refs = [ref] if ref else ["refs/heads/%s" % base]
    for name in refs:
        done = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "--end-of-options",
                               "%s^{commit}" % name], cwd=root, capture_output=True, text=True)
        if done.returncode == 0 and done.stdout.strip():
            return done.stdout.strip()
    raise Refusal("neither the repo nor its remote holds the branch %s" % base)


def merge(base):
    no_dash("--base", base)
    root = repo_root()
    target = tested_branch(root, base)
    behind = git(root, "rev-list", "--count", "HEAD..%s" % target).strip()
    done = subprocess.run(["git", "-c", "core.quotepath=off", "merge-tree", "--write-tree",
                           "--name-only", "HEAD", target], cwd=root, capture_output=True,
                          text=True)
    if done.returncode == 0:
        print("merge: clean, behind %s" % behind)
        return 0
    if done.returncode != 1:
        raise Refusal("git merge-tree failed: %s" % first_line(done.stderr))
    # The first line is the tree; the conflicted files follow, up to the first empty line.
    paths = []
    for line in done.stdout.splitlines()[1:]:
        if not line:
            break
        if line not in paths:
            paths.append(line)
    print("\n".join(["merge: conflict"] + paths))
    return 1


def ask_host(*args):
    """Run `gh` with a list of arguments and no shell: (exit code, standard output, standard error)."""
    try:
        done = subprocess.run(["gh", *args], capture_output=True, text=True)
    except OSError as err:
        raise Refusal("cannot run gh: %s" % err)
    return done.returncode, done.stdout, first_line(done.stderr)


def ask_json(pr, command, fields):
    """The JSON that `gh pr <command> --json <fields>` prints for the pull request; the exit code
    and the error line when `gh` leaves with an error."""
    code, out, err = ask_host("pr", command, "--json", fields, *([pr] if pr else []))
    if code != 0:
        return code, None, err
    try:
        return 0, json.loads(out), ""
    except ValueError as err:
        raise Refusal("gh pr %s printed no JSON: %s" % (command, err))


def answer_of(pr, head):
    """One ask of the host: (kind, <the checks listed now>, <the head that the host shows>), where
    kind is "behind" while the host shows another head than `head` (no checks), "conflict", or
    "checks". Whether the host lists a check comes
    from the count of `statusCheckRollup` of `gh pr view`, never from a message of `gh`."""
    code, view, err = ask_json(pr, "view", "headRefOid,mergeable,mergeStateStatus,statusCheckRollup")
    if code != 0:
        raise Refusal("gh pr view failed: %s" % err)
    if not isinstance(view, dict):
        raise Refusal("gh pr view printed no mapping")
    shown = view.get("headRefOid")
    if shown != head:
        return "behind", [], shown
    if view.get("mergeable") == "CONFLICTING" or view.get("mergeStateStatus") == "DIRTY":
        return "conflict", [], shown
    listed = view.get("statusCheckRollup")
    if not isinstance(listed, list):
        raise Refusal("gh pr view printed no list of checks")
    if not listed:
        return "checks", [], shown
    code, items, err = ask_json(pr, "checks", "bucket,name,link,state")
    if code != 0:
        raise Refusal("gh pr checks failed: %s" % err)
    if not isinstance(items, list):
        raise Refusal("gh pr checks printed no list")
    return "checks", [item for item in items if isinstance(item, dict)], shown


def checks(pr, wait, every, settle):
    if pr is not None and not re.fullmatch(r"[0-9]+", pr):
        raise Refusal("--pr %r is no whole number" % pr)
    if every < 1:
        raise Refusal("--every takes at least one second")
    head = git(repo_root(), "rev-parse", "HEAD").strip()
    began = time.monotonic()
    seen = None  # when the host first showed the head of the local branch: the settle time counts from it
    while True:
        # Ask first, decide, and only then sleep: a slow ask never skips the last look.
        kind, items, shown = answer_of(pr, head)
        elapsed = time.monotonic() - began
        if kind == "behind":
            # A host can show the old head for a moment after a push: keep asking within the wait.
            if elapsed >= wait:
                raise Refusal("the pull request is at %s and the local branch is at %s: "
                              "the branch is not pushed" % (shown, head))
            time.sleep(max(0.0, min(every, wait - elapsed)))
            continue
        if seen is None:
            seen = elapsed
        buckets = [str(item.get("bucket")) for item in items]
        lines = ["%s  %s  %s" % (item.get("bucket"), item.get("name"), item.get("link"))
                 for item in items]
        if kind == "conflict":
            answer, code = "checks: conflict", 1
        elif "fail" in buckets:
            answer, code = "checks: red", 1
        elif not items:
            if elapsed - seen >= settle:
                answer, code = "checks: none", 0
            elif elapsed >= wait:
                answer, code = "checks: running", 3
            else:
                answer = None
        elif all(bucket in ("pass", "skipping") for bucket in buckets):
            answer, code = "checks: green", 0
        elif elapsed >= wait:
            answer, code = "checks: running", 3
        else:
            answer = None
        if answer:
            print("\n".join(lines + [answer]))
            return code
        # With no check listed the next look is due at the end of the settle time, counted from
        # `seen`, and never after the wait, which counts from the start of the call.
        limit = min(seen + settle, wait) if not items else wait
        time.sleep(max(0.0, min(every, limit - elapsed)))


def cli(argv=None):
    try:
        args = build_parser().parse_args(sys.argv[1:] if argv is None else argv)
        if args.command == "unseen":
            return unseen(args.base, args.change, args.since, args.patch)
        if args.command == "merge":
            return merge(args.base)
        if args.command == "checks":
            return checks(args.pr, args.wait, args.every, args.settle)
        return verified(args.change)
    except Refusal as err:
        # The one place that every refusal passes through: one line, whatever the message holds.
        print("ship: %s" % first_line(str(err)), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(cli())
