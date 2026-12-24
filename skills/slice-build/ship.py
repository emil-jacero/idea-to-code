#!/usr/bin/env python3
"""The ship tool of the Idea to Code flow: the questions of Ship that rest on git, on the host and on the
files of a guided review.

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

`ship.py review --base <branch> --change <name> --out <folder> [--since <commit>]
[--test-files <pattern>]...` cuts a built
change into its review patches. The commits of the branch are those that neither the branch
`--base` nor its remote-tracking branch holds. The parts start at the first of them with the trailer
`Tests-For: S1` or `Text-Only: S1`. A commit with `Tests-For: S<n>` or `Text-Only: S<n>` belongs to
the part `S<n>`. A report commit is one that changes `build-report.md` of the change: the first is
that of the build, and each later one ends a fix round. A commit of the type `docs` with no such
trailer, after the last slice commit and before the build report, belongs to the part `docs-pass`.
A commit with no such trailer after the report commit number `n` belongs to the part `fix-<n>`.
Each other commit belongs to the part before it, and a merge commit ends no part. A commit that
changes only the change folder joins no part. A part holds what its own commits changed: a file
goes from before the first of them that changed it to what the later ones made of it, so what a
merge or another part did to the file between them does not show, and where that and a later commit
of the part changed the same lines, the lines of the commit show. A merge that was changed by hand
outside the change folder makes the part `merge-<n>`: the difference between the merge that git
makes by itself and the merge commit. The number `n` counts these merges in the order of the build.
Where git leaves a conflict it shows both sides with their markers as removed lines. What a merge
brought stands in no part. Each file of a part stands as `<prefix>/<path>`; a rename is a removed
and an added file, and a binary file is named with no content. A path that matches
`repo.commands.test_files` goes to `tests.patch`. In a repo whose `i2c.yaml` states no such key,
`--test-files`, given once for each pattern, holds the patterns, and they sort the files as the key
does. Any other path goes to `docs.patch` when a code
span of the section `## Docs` of `design.md` is that path, or when only docs commits of the build
changed it, and every other path goes to `code.patch`. `code.patch` also holds the diff of the
change folder without its `gates.json`, from the parent of the first slice commit to the head, with
no prefix. With `--since` the parts and that diff start at the given commit, and each part keeps the
name it has in the whole build; commits between an older `--since` and the first slice commit belong
to the part `S1`. `parts.json` lists the parts in the order of the build, each with `prefix`, `name`
(the title of the slice in `design.md`, else in `tasks.md`, else the prefix; `Docs pass`;
`Fix round <n>`; `Changes by hand in merge <n>`), `from`, `to` and `files`. The tool makes the
folder `--out` where it is missing, and first removes the patches and the `parts.json` that an
earlier run left there. It prints one line `review: <kind> <n> files` for each patch and exits 0;
with nothing to review it writes no file and exits 1. It refuses a change with no folder, a branch
with no commit of the slice S1, a `--since` that is no ancestor of the head, an `--out` inside the
repo, `--test-files` where `i2c.yaml` states `repo.commands.test_files`, and neither of the two.

`ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan
--thread <name> [--later]` checks a guide and the message beside it, before the guide is sent. It
reads the patch of the review, the guide as JSON and the message, and needs no git and no repo. It
prints one line `guide: <fault>` for each fault and exits 1; with no fault it prints nothing and
exits 0. A fault of the placement is a file of the patch that stands in no chapter or in more than
one place, or that `unplacedFiles` lists; a placed file that the patch lacks; a note that does not
stand inside one hunk of its file, on the side that the note names (`new` when it names none);
more than ten chapters; and a part of the guide that is missing or of the wrong type. A file of the
patch is named as its diff names it, with the prefix of its part; a renamed file has its new name.
A fault of the form is a table, a numbered list or a fenced block in the overview or in the text of
a chapter; a chapter named by a number there, outside a code span and a quoted name; an intent of
more than one line; a title that does not start with the thread name and a colon; a diagram with no
Legend box; a first line of the message that does not name its kind in bold; and a message that
does not hold one `:::action` item whose first line names the review of its kind. At the kind
`code` it is also an overview outside 200 to 400 words, the section `## Your comments` not counted,
and each of the four headings that is missing; `--later`, for a review of what changed since an
earlier one, excuses an overview under 200 words and a missing heading. A patch, a guide or a
message that cannot be read, and a guide that is no JSON, give exit 2.

The change folder is `openspec/changes/<name>/`, and the tool reads it from the root of the repo,
so it runs from any folder of the repo. It changes no file of the repo, nothing of the index and no
branch; its only writes are the fetch of `merge`, the files of `review` in the folder `--out` and
the git objects that its commands add to the object store: `unseen` and `merge` store the trial
merge that git makes, and `review` stores those of a merge that no commit holds, and a file and a
tree where a part changed a file again after another part, or a merge of the default branch, had
changed it. It needs git 2.38 or newer.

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
import tempfile
import time
from pathlib import Path

import yaml

import runner

FILE_NAME = "findings.yaml"
# The kinds of review patch, in the order in which `review` writes and prints them.
KINDS = ("code", "tests", "docs")
# The kinds of guided review, and the most chapters that the guide of one may hold.
REVIEW_KINDS = KINDS + ("plan",)
MOST_CHAPTERS = 10
# What the first line of the message names in bold, and the first line of its item, by the kind.
BOLD_NAMES = {"code": "Code review", "tests": "Tests review", "docs": "Docs review", "plan": "plan"}
ITEM_NAMES = {"code": "the code review of", "tests": "the test review of",
              "docs": "the docs review of", "plan": "the plan of"}
# The overview of a code review: its four headings, the fewest and the most words that it holds,
# and the section whose words do not count.
HEADINGS = ("Where the risk is", "What differs from the plan", "What is open", "The chapters")
LEAST_WORDS, MOST_WORDS = 200, 400
COMMENTS_HEADING = "Your comments"
# The marks of a quote and of a bullet at the start of a line of Markdown.
MARKS = re.compile(r"\s*(?:(?:>|[-*+](?=\s))\s*)*")
FENCE = re.compile(r"```+(?![^`]*`)|~~~+")
# A number of four digits or more is taken for a year.
NUMBERED = re.compile(r"(\d{1,3})[.)]\s+\S")
DELIMITER_ROW = re.compile(r"\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?")
CODE_OR_QUOTE = re.compile(r'(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)|"[^"]*"|\u201c[^\u201d]*\u201d',
                           re.DOTALL)
CHAPTER_NUMBER = re.compile(r"\bchapters?\s+#?(\d+)\b", re.IGNORECASE)
# The lines and the labels of a Mermaid source that draw no box.
NO_BOX = re.compile(r"^\s*(?:%%|(?:style|classDef|class|linkStyle|click)\s).*$|\|[^|\n]*\|"
                    r"|--\s+[^-\n|\[\]]+?\s+-->", re.MULTILINE)
# The letters that git escapes in a quoted path, and what each stands for.
C_ESCAPES = {b"a": b"\a", b"b": b"\b", b"f": b"\f", b"n": b"\n", b"r": b"\r", b"t": b"\t",
             b"v": b"\v"}
# Who and when a commit that only serves a merge is made: fixed, so that its hash is the same on
# each run, and given, so that git needs no name or e-mail address of its own.
NEUTRAL = {"GIT_%s_%s" % (role, key): value for role in ("AUTHOR", "COMMITTER")
           for key, value in (("NAME", "ship"), ("EMAIL", "ship"),
                              ("DATE", "2005-04-07T00:00:00+0000"))}


class Refusal(Exception):
    """A request that the tool refuses, or a failure of git: exit 2, nothing on standard output."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal(message)


def build_parser():
    parser = Parser(prog="ship.py", description="The questions of Ship.")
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
    review = sub.add_parser("review", help="cut a built change into its review patches")
    review.add_argument("--base", required=True, help="the default branch")
    review.add_argument("--change", required=True, help="the name of the change")
    review.add_argument("--out", required=True,
                        help="the folder for the patches and parts.json, outside the repo")
    review.add_argument("--since", help="cut only what changed after this commit of the branch")
    review.add_argument("--test-files", action="append", metavar="PATTERN",
                        help="a test-file pattern, once for each; only where i2c.yaml states no "
                             "repo.commands.test_files")
    guide = sub.add_parser("guide-check",
                           help="check the placement and part of the form of a guide and its message")
    guide.add_argument("--patch", required=True, help="the patch of the review")
    guide.add_argument("--guide", required=True, help="the guide, a JSON file")
    guide.add_argument("--body", required=True, help="the message beside the review")
    guide.add_argument("--kind", required=True, choices=REVIEW_KINDS, help="the kind of review")
    guide.add_argument("--thread", required=True, help="the name of the thread of the run")
    guide.add_argument("--later", action="store_true",
                       help="the review shows what changed since an earlier one")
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


def git_bytes(root, *args, feed=None, env=None):
    """What git prints, byte for byte: a patch keeps its line ends and any encoding. `feed` goes
    to its standard input, and `env` adds to its environment."""
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=root,
                          capture_output=True, input=feed, env={**os.environ, **(env or {})})
    if done.returncode != 0:
        raise Refusal("git %s failed: %s" % (args[0], first_line(os.fsdecode(done.stderr))))
    return done.stdout


def test_patterns(root, given):
    """The patterns of `repo.commands.test_files`, else those of `--test-files`; never both. A
    key with no value, and a repo with no `i2c.yaml`, state no patterns."""
    hint = ""
    try:
        stated = ((root / "i2c.yaml").is_file()
                  and runner.read_commands(root, "test_files").get("test_files") is not None)
        if not stated:
            if given:
                return given
            hint = "; or give each pattern with --test-files"
        if not given:
            return runner.test_file_patterns(root)
    except runner.Refusal as err:
        raise Refusal("no file can be sorted into a patch: %s%s" % (err, hint))
    raise Refusal("--test-files is refused: i2c.yaml states repo.commands.test_files")


def outside_repo(root, out):
    """The folder `--out` with each link followed; refused when it is the repo or lies in it."""
    folder = Path(out).resolve()
    repo = root.resolve()
    if folder == repo or repo in folder.parents:
        raise Refusal("--out %s is inside the repo" % out)
    if folder.exists() and not folder.is_dir():
        raise Refusal("--out %s is no folder" % out)
    return folder


def branch_commits(root, base):
    """The commits of the branch, merges included, oldest first, each as (hash, parents, slice,
    docs): slice is the `S<n>` of its trailer `Tests-For` or `Text-Only`, or None, and docs says
    that it has no such trailer and its title has the type `docs`. No commit that the local branch
    `base` or its remote-tracking branch holds is one of them."""
    base_commit_held(root, base)  # refuses a branch that neither the repo nor its remote holds
    held = []
    for ref in (base, "origin/%s" % base):
        done = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "--end-of-options",
                               "%s^{commit}" % ref], cwd=root, capture_output=True, text=True)
        if done.returncode == 0:
            held.append("^" + done.stdout.strip())
    form = ("%H%x1f%P%x1f%(trailers:key=Tests-For,valueonly,separator=%x2C)"
            "%x2C%(trailers:key=Text-Only,valueonly,separator=%x2C)%x1f%s")
    out = git(root, "log", "-z", "--reverse", "--topo-order", "--format=" + form,
              "HEAD", *held, "--")
    commits = []
    for record in out.split("\0"):
        if not record:
            continue
        commit, parents, values, title = record.split("\x1f", 3)
        names = [v.strip() for v in values.split(",") if re.fullmatch(r"S[0-9]+", v.strip())]
        name = names[0] if names else None
        docs = name is None and bool(re.match(r"docs(\([^)]*\))?!?:", title))
        commits.append((commit, parents.split(), name, docs))
    return commits


def files_between(root, old, new):
    """The files that differ between the two trees or commits."""
    out = git_bytes(root, "diff-tree", "-r", "-z", "--no-renames", "--name-only", old, new)
    return [os.fsdecode(path) for path in out.split(b"\0") if path]


def changes_of(root, commit):
    """What the commit changed: `path -> (before, after)`, each the (mode, object) of the file, or
    None where there is no file."""
    out = git_bytes(root, "diff-tree", "-r", "-z", "--no-commit-id", "--no-renames", commit)
    fields = out.split(b"\0")
    changes = {}
    for head, path in zip(fields[::2], fields[1::2]):
        old_mode, new_mode, old, new = head.decode("ascii").lstrip(":").split()[:4]
        changes[os.fsdecode(path)] = tuple(None if mode == "000000" else (mode, name)
                                           for mode, name in ((old_mode, old), (new_mode, new)))
    return changes


def merge_tree(root, ours, theirs):
    """(tree, conflicted files) of the merge of two commits that git makes by itself, with no
    checkout. A conflicted file stands in the tree with the markers of both sides."""
    done = subprocess.run(["git", "-c", "merge.conflictStyle=merge", "merge-tree", "--write-tree",
                           "-z", "--name-only", "--allow-unrelated-histories", ours, theirs],
                          cwd=root, capture_output=True)
    fields = done.stdout.split(b"\0")
    if done.returncode not in (0, 1) or not fields[0]:
        raise Refusal("git merge-tree failed: %s" % first_line(os.fsdecode(done.stderr)))
    conflicted = [os.fsdecode(path) for path in fields[1:fields.index(b"", 1)]]
    return fields[0].decode("ascii"), conflicted


def by_hand(root, commit, parents, folder):
    """What was changed by hand in the merge `commit`: segments (old, new, paths) outside the
    change folder, from the merge that git makes by itself to the merge commit. A conflict that
    leaves no marker (a file that one side removed, a binary file) and was solved with what git
    put there shows from the side that it dropped."""
    tree, conflicted = merge_tree(root, *parents[:2])
    for other in parents[2:]:
        # git merges commits, so the tree so far gets one, on the merge base that it shall have.
        common = git(root, "merge-base", parents[0], other).strip()
        so_far = git_bytes(root, "commit-tree", "-p", common, "-m", "merge so far", tree,
                           env=NEUTRAL).decode("ascii").strip()
        tree, more = merge_tree(root, so_far, other)
        conflicted += more
    paths = [p for p in files_between(root, tree, commit) if not p.startswith(folder)]
    segments = [(tree, commit, paths)] if paths else []
    silent = {p for p in conflicted if not p.startswith(folder)} - set(paths)
    for parent in parents:
        dropped = sorted(silent & set(files_between(root, parent, commit)))
        if dropped:
            segments.append((parent, commit, dropped))
            silent -= set(dropped)
    return segments


def carried(root, current, before, after):
    """The file `current` with the change from `before` to `after` made to it, each the (mode,
    object) of the file, or None. Where both changed the same lines, those of `after` win; so does
    `after` as a whole where lines cannot be merged: a removed or a binary file, a link."""
    if current is None or after is None or current == before:
        return after
    mode = current[0] if before and before[0] == after[0] else after[0]
    if before and current[1] == before[1]:
        return mode, after[1]
    if before and after[1] == before[1]:
        return mode, current[1]
    if not (current[0].startswith("100") and after[0].startswith("100")):
        return after
    texts = [git_bytes(root, "cat-file", "blob", entry[1])
             if entry and entry[0].startswith("100") else b""
             for entry in (current, before, after)]
    if any(b"\0" in text[:8000] for text in texts):  # what git takes for binary
        return after
    with tempfile.TemporaryDirectory() as folder:
        files = [Path(folder) / name for name in ("current", "before", "after")]
        for path, text in zip(files, texts):
            path.write_bytes(text)
        merged = git_bytes(root, "merge-file", "-p", "-q", "--theirs", *map(str, files))
    name = git_bytes(root, "hash-object", "-w", "--stdin", feed=merged)
    return mode, name.decode("ascii").strip()


def tree_with(root, commit, entries):
    """The tree of `commit` with the files `entries` (path -> (mode, object)) in place of its own.
    It is built in an index of its own, outside the repo."""
    with tempfile.TemporaryDirectory() as folder:
        env = {"GIT_INDEX_FILE": os.path.join(folder, "index")}
        # A split index or a hook would write into the repo.
        alone = ("-c", "core.splitIndex=false", "-c", "core.hooksPath=" + os.devnull)
        git_bytes(root, *alone, "read-tree", commit, env=env)
        rows = b"".join(("%s %s\t" % entry).encode("ascii") + os.fsencode(path) + b"\0"
                        for path, entry in entries.items())
        git_bytes(root, *alone, "update-index", "-z", "--index-info", feed=rows, env=env)
        return git_bytes(root, *alone, "write-tree", env=env).decode("ascii").strip()


def replayed(root, commits, changed, paths):
    """What `commits`, the commits of one part, changed in `paths`: segments (old, new, paths).
    A file starts before the first commit of the part that changed it. The change of each later
    one is carried onto that, so what a merge or another part did to the file in between does not
    show. Where nothing did, `new` is the last of these commits itself."""
    chains = {}
    for path in sorted(paths):
        chain = tuple(commit for commit in commits if path in changed[commit])
        chains.setdefault(chain, []).append(path)
    segments = []
    for chain, files in chains.items():
        made = {}
        for path in files:
            current = changed[chain[0]][path][1]
            for commit in chain[1:]:
                current = carried(root, current, *changed[commit][path])
            # A file that the last commit removed stays removed, so `current` is None only then.
            if current != changed[chain[-1]][path][1]:
                made[path] = current
        new = tree_with(root, chain[-1], made) if made else chain[-1]
        segments.append((chain[0] + "^", new, files))
    return segments


def prefixes_of(commits, changed, first, folder):
    """The prefix of the part of each commit, in the order of `commits`. `changed` holds the files
    of each commit, `first` is the place of the first slice commit and `folder` the change
    folder."""
    last = max(at for at, (_, name, _) in enumerate(commits) if name)
    found, current, reports, building = [], "S1", 0, True
    for at, (commit, name, docs) in enumerate(commits):
        if name:
            current, building = name, True
        elif not building:
            current = "fix-%d" % reports
        elif docs and at > last and any(not p.startswith(folder) for p in changed[commit]):
            current = "docs-pass"
        found.append(current)
        if at >= first and folder + "build-report.md" in changed[commit]:
            reports, building = reports + 1, False
    return found


def parts_of(root, commits, prefixes, hands, changed, folder):
    """The parts in the order of the build, each as (prefix, its commits, its segments).
    `prefixes` holds the prefix of each commit that is no merge, `hands` the segments of each
    merge that was changed by hand. A commit that changes no file outside the change folder joins
    no part, and neither does a merge that is not in `hands`."""
    parts, numbers = {}, {commit: n for n, commit in enumerate(hands, 1)}
    for commit in commits:
        if commit in hands:
            parts["merge-%d" % numbers[commit]] = ([commit], hands[commit])
        elif commit in prefixes:
            if any(not path.startswith(folder) for path in changed[commit]):
                parts.setdefault(prefixes[commit], ([], None))[0].append(commit)
    found = []
    for prefix, (made, segments) in parts.items():
        if segments is None:
            paths = {p for c in made for p in changed[c] if not p.startswith(folder)}
            segments = replayed(root, made, changed, paths)
        found.append((prefix, made, segments))
    return found


def named_docs(root, change):
    """The text of each code span in the section `## Docs` of `design.md` of the change."""
    path = root / "openspec" / "changes" / change / "design.md"
    if not path.is_file():
        return set()
    text = path.read_text(encoding="utf-8", errors="replace")
    section = re.search(r"^## Docs[ \t]*$(.*?)(?=^##? |\Z)", text, re.MULTILINE | re.DOTALL)
    if not section:
        return set()
    spans = re.findall(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", section.group(1))
    return {span.strip() for _, span in spans}


def docs_only(commits, changed):
    """The files that docs commits changed and no other commit did."""
    docs, others = set(), set()
    for commit, _, is_docs in commits:
        (docs if is_docs else others).update(changed[commit])
    return docs - others


def commits_since(root, since):
    """(commit, the commits after it) of a `--since` that the head holds."""
    try:
        commit = commit_of(root, since)
    except Refusal:
        raise Refusal("--since %r names no commit" % since)
    if not is_ancestor(root, commit, "HEAD"):
        raise Refusal("--since %s is no ancestor of the head" % since)
    return commit, set(git(root, "rev-list", "%s..HEAD" % commit).split())


def diff(root, old, new, pathspecs, prefix=""):
    """(patch, rows) of `old..new` over the pathspecs; a row is (path, added, removed), with no
    lines counted for a binary file."""
    command = ["diff", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames",
               "--submodule=short"]
    patch = git_bytes(root, *command, "--src-prefix=a/" + prefix, "--dst-prefix=b/" + prefix,
                      old, new, "--", *pathspecs)
    rows = []
    for record in git_bytes(root, *command, "--numstat", "-z", old, new, "--",
                            *pathspecs).split(b"\0"):
        if record:
            added, removed, path = record.split(b"\t", 2)
            rows.append((os.fsdecode(path), 0 if added == b"-" else int(added),
                         0 if removed == b"-" else int(removed)))
    return patch, rows


def part_name(root, change, prefix):
    """The name of a part for a reader. For a slice it is its title in `design.md`, else in
    `tasks.md`, else the prefix."""
    if prefix == "docs-pass":
        return "Docs pass"
    if prefix.startswith("merge-"):
        return "Changes by hand in merge %s" % prefix[len("merge-"):]
    if prefix.startswith("fix-"):
        return "Fix round %s" % prefix[len("fix-"):]
    number = prefix[1:]
    for name, heading in (("design.md", r"### %s:" % prefix), ("tasks.md", r"## %s\." % number)):
        path = root / "openspec" / "changes" / change / name
        if path.is_file():
            found = re.search(r"^%s[ \t]*(\S.*?)[ \t]*$" % heading,
                              path.read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
            if found:
                return found.group(1)
    return prefix


def kind_of(patterns, docs, path):
    """The kind of the patch that the file goes to."""
    if runner.matches(patterns, path):
        return "tests"
    return "docs" if path in docs else "code"


def write_review(folder, files):
    """Write `files` (name -> bytes) into the folder, and remove what an earlier run left there."""
    try:
        if files:
            folder.mkdir(parents=True, exist_ok=True)
        for name in [kind + ".patch" for kind in KINDS] + ["parts.json"]:
            (folder / name).unlink(missing_ok=True)
        for name, data in files.items():
            (folder / name).write_bytes(data)
    except OSError as err:
        raise Refusal("cannot write into --out: %s" % err)


def review(base, change, out, since, test_files):
    no_dash("--base", base)
    if since is not None:
        no_dash("--since", since)
    plain_change(change)
    root = repo_root()
    if not (root / "openspec" / "changes" / change).is_dir():
        raise Refusal("no change folder openspec/changes/%s" % change)
    target = outside_repo(root, out)
    history = branch_commits(root, base)
    plain = [(commit, name, docs) for commit, parents, name, docs in history if len(parents) < 2]
    first = next((at for at, (_, name, _) in enumerate(plain) if name == "S1"), None)
    if first is None:
        raise Refusal("the branch holds no commit with Tests-For: S1 or Text-Only: S1")
    begin = [commit for commit, _, _, _ in history].index(plain[first][0])
    if since is None:
        start = plain[first][0] + "^"
        kept = {commit for commit, _, _, _ in history[begin:]}
    else:
        start, kept = commits_since(root, since)
    patterns = test_patterns(root, test_files)
    folder = "openspec/changes/%s/" % change

    changed = {commit: changes_of(root, commit) for commit, _, _ in plain}
    prefixes = dict(zip((commit for commit, _, _ in plain),
                        prefixes_of(plain, changed, first, folder)))
    taken = [at for at, (commit, _, _, _) in enumerate(history) if commit in kept]
    # The kind of a file and the number of a merge are those of the whole build, so `--since`
    # moves neither.
    build = history[min([begin] + taken):]
    docs = named_docs(root, change) | docs_only(
        [row for row in plain if row[0] in {c for c, _, _, _ in build}], changed)
    hands = {}
    # A merge before the first slice commit, which only an older `--since` reaches, is numbered
    # after those of the build.
    for commit, parents, _, _ in history[begin:] + history[min([begin] + taken):begin]:
        if len(parents) > 1:
            segments = by_hand(root, commit, parents, folder)
            if segments:
                hands[commit] = segments
    parts = parts_of(root, [history[at][0] for at in taken], prefixes, hands, changed, folder)

    patches = {kind: [] for kind in KINDS}
    counts = dict.fromkeys(KINDS, 0)
    listed = []
    for prefix, made, segments in parts:
        files = []
        for kind in KINDS:
            for old, new, held in segments:
                paths = sorted(p for p in held if kind == kind_of(patterns, docs, p))
                if not paths:
                    continue
                patch, rows = diff(root, old, new, [":(literal)" + p for p in paths],
                                   prefix + "/")
                patches[kind].append(patch)
                counts[kind] += len(rows)
                files.extend({"path": path, "kind": kind, "added": added, "removed": removed}
                             for path, added, removed in rows)
        files.sort(key=lambda row: (KINDS.index(row["kind"]), row["path"]))
        listed.append({"prefix": prefix, "name": part_name(root, change, prefix),
                       "from": made[0], "to": made[-1], "files": files})

    # What the default branch brought to the change folder is in the old side already.
    old, _ = merge_tree(root, start, base_commit_held(root, base))
    patch, rows = diff(root, old, "HEAD", [":(literal)" + folder,
                                          ":(exclude,literal)%sgates.json" % folder])
    patches["code"].append(patch)
    counts["code"] += len(rows)

    written = [kind for kind in KINDS if counts[kind]]
    files = {kind + ".patch": b"".join(patches[kind]) for kind in written}
    if written:
        files["parts.json"] = (json.dumps(listed, indent=2) + "\n").encode("ascii")
    write_review(target, files)
    for kind in written:
        print("review: %s %d files" % (kind, counts[kind]))
    return 0 if written else 1


def read_file(path):
    try:
        return Path(path).read_bytes()
    except OSError as err:
        raise Refusal("cannot read %s: %s" % (path, err.strerror))


def read_text(path):
    try:
        return read_file(path).decode("utf-8")
    except UnicodeDecodeError:
        raise Refusal("cannot read %s: it is no UTF-8" % path)


def read_guide(path):
    try:
        return json.loads(read_text(path))
    except (ValueError, RecursionError) as err:
        raise Refusal("%s is no JSON: %s" % (path, err))


def plain_path(name):
    """A path as a patch writes it, without the quotes and escapes that git puts around some."""
    name = name.rstrip(b"\t")
    if len(name) > 1 and name.startswith(b'"') and name.endswith(b'"'):
        # The escapes are those of C; a byte that git does not print stands as three octal digits.
        name = re.sub(rb"\\([0-7]{3}|.)",
                      lambda m: bytes([int(m[1], 8) & 0xFF]) if len(m[1]) == 3
                      else C_ESCAPES.get(m[1], m[1]), name[1:-1])
    return name.decode("utf-8", "surrogateescape")


def without_prefix(name):
    """The path of a file without the `a/` or `b/` of its side."""
    return plain_path(name).partition("/")[2]


def patch_files(patch):
    """The files of a patch in the form of `git diff`: path -> its hunks, each {side: lines}.

    A file is known by its new name, a deleted one by its old name. The header of a file ends at
    its first hunk, so no line of a hunk is read as a header."""
    files = {}
    for block in re.split(rb"^diff --git ", patch, flags=re.MULTILINE)[1:]:
        first, *rest = block.split(b"\n")
        # With no other line to say it, both names are the same: the first line is cut in halves.
        path = without_prefix(first[:len(first) // 2])
        hunks = []
        for line in rest:
            found = re.match(rb"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            if found:
                old, old_count, new, new_count = (1 if n is None else int(n)
                                                  for n in found.groups())
                hunks.append({"old": range(old, old + old_count),
                              "new": range(new, new + new_count)})
            elif hunks:
                continue
            elif line.startswith((b"rename to ", b"copy to ")):
                path = plain_path(line.split(b" ", 2)[2])
            elif line.startswith((b"--- ", b"+++ ")) and line[4:] != b"/dev/null":
                path = without_prefix(line[4:])
        files[path] = hunks
    return files


def entries(holder, key, kind, where, faults):
    """The items of the list `holder[key]` that are of the type `kind`; a fault for each thing
    that is of another type. A missing list is an empty one."""
    found = holder.get(key, [])
    if not isinstance(found, list):
        faults.append("%s of %s is no list" % (key, where))
        return []
    good = [item for item in found if isinstance(item, kind)]
    if len(good) < len(found):
        faults.append("%s of %s holds an entry of the wrong type" % (key, where))
    return good


def note_fault(note, path, hunks):
    """What is wrong with the lines of a note on `path`, or None."""
    start, end, side = note.get("lineStart"), note.get("lineEnd"), note.get("side", "new")
    if type(start) is not int or type(end) is not int or side not in ("old", "new"):
        return "a note of %s holds no whole lineStart and lineEnd, or a side that is unknown" % path
    if start <= end and any(start in hunk[side] and end in hunk[side] for hunk in hunks):
        return None
    return "the note on lines %d to %d (%s side) of %s is not inside one hunk of the file" % (
        start, end, side, path)


def placement_faults(files, guide):
    """The faults of where a guide puts the files of its patch, its notes and its chapters."""
    faults = []
    if "sections" not in guide:
        faults.append("the guide holds no sections")
    chapters = entries(guide, "sections", dict, "the guide", faults)
    if len(chapters) > MOST_CHAPTERS:
        faults.append("the guide holds %d chapters, and %d is the most"
                      % (len(chapters), MOST_CHAPTERS))
    places = {}
    notes = []
    for number, chapter in enumerate(chapters, 1):
        for entry in entries(chapter, "diffs", dict, "chapter %d" % number, faults):
            path = entry.get("file")
            if not isinstance(path, str):
                faults.append("a diff of chapter %d names no file" % number)
                continue
            places[path] = places.get(path, 0) + 1
            if path in files:
                for note in entries(entry, "notes", dict, path, faults):
                    notes.append(note_fault(note, path, files[path]))
    unplaced = set(entries(guide, "unplacedFiles", str, "the guide", faults))
    for path in files:
        count = places.get(path, 0)
        if count == 0:
            faults.append("%s stands in no chapter" % path)
        elif count > 1:
            faults.append("%s is placed %d times" % (path, count))
        elif path in unplaced:
            faults.append("%s stands in a chapter and in unplacedFiles" % path)
    faults += ["%s is placed, and the patch lacks it" % path for path in places if path not in files]
    return faults + [fault for fault in notes if fault]


def outside_fences(text):
    """The lines of a Markdown text, each block between fences left as one empty line, and the
    count of those blocks."""
    kept, blocks, fence = [], 0, None
    for line in text.splitlines():
        bare = line[MARKS.match(line).end():].rstrip()
        if fence:
            if bare.startswith(fence) and not bare.strip(fence[0]):
                fence = None
            continue
        found = FENCE.match(bare)
        if found:
            fence, blocks, line = found[0], blocks + 1, ""
        kept.append(line)
    return kept, blocks


def holds_table(lines):
    """Whether a row of dashes and pipes stands under a row with a pipe."""
    bare = [line[MARKS.match(line).end():].strip() for line in lines]
    return any("|" in head and "|" in row and DELIMITER_ROW.fullmatch(row)
               for head, row in zip(bare, bare[1:]))


def holds_numbered_list(lines):
    """Whether a numbered list starts in the lines. As in CommonMark, a line that goes on a
    paragraph starts a list only with the number 1."""
    in_paragraph = False
    for line in lines:
        marks = MARKS.match(line)[0]
        bare = line[len(marks):]
        found = NUMBERED.match(bare)
        if found and (not in_paragraph or int(found[1]) == 1 or marks.strip(" \t>")):
            return True
        in_paragraph = bool(bare.strip()) and not bare.startswith("#")
    return False


def text_faults(place, text):
    """The faults of the Markdown of one text of a guide, the overview or that of a chapter."""
    lines, blocks = outside_fences(text)
    faults = []
    if holds_table(lines):
        faults.append("%s holds a table" % place)
    if holds_numbered_list(lines):
        faults.append("%s holds a numbered list" % place)
    if blocks:
        faults.append("%s holds a fenced block" % place)
    for paragraph in re.split(r"\n\s*\n", "\n".join(lines)):
        found = CHAPTER_NUMBER.search(CODE_OR_QUOTE.sub(" . ", paragraph))
        if found:
            faults.append("%s names a chapter by the number %s" % (place, found[1]))
            break
    return faults


def overview_faults(text, later):
    """The faults of the words and the headings of the overview of a code review."""
    words, headings, counted = 0, set(), True
    for line in outside_fences(text)[0]:
        found = re.match(r" {0,3}##[ \t]+(.*?)[ \t#:]*$", line)
        if found:
            headings.add(found[1].lower())
            counted = found[1].lower() != COMMENTS_HEADING.lower()
        if counted:
            words += sum(any(c.isalnum() for c in word)
                         for word in re.sub(r"\[![A-Z]+\]", " ", line).split())
    faults = []
    if words > MOST_WORDS or (words < LEAST_WORDS and not later):
        faults.append("the overview holds %d words, and it takes %d to %d"
                      % (words, LEAST_WORDS, MOST_WORDS))
    if not later:
        faults += ["the overview holds no heading `## %s`" % heading
                   for heading in HEADINGS if heading.lower() not in headings]
    return faults


def diagram_faults(place, diagram):
    """The fault of the diagram of a chapter; a chapter may have none."""
    if diagram is None:
        return []
    source = diagram.get("source") if isinstance(diagram, dict) else None
    if not isinstance(source, str):
        return ["the diagram of %s holds no source" % place]
    if "legend" in NO_BOX.sub("", source).lower():
        return []
    return ["the diagram of %s holds no Legend box" % place]


def form_faults(guide, kind, thread, later):
    """The faults of the title, the intent, the texts and the diagrams of a guide. A part of the
    wrong type in `sections` is a fault of the placement, and is passed over here."""
    faults = []
    title, intent, overview = (guide.get(key) for key in ("title", "intent", "overview"))
    if not isinstance(title, str) or not title.startswith(thread + ":"):
        faults.append("the title does not start with `%s:`" % thread)
    if not isinstance(intent, str) or len(intent.strip().splitlines()) != 1:
        faults.append("the intent is not one line of text")
    text = overview.get("text") if isinstance(overview, dict) else None
    if not isinstance(text, str):
        faults.append("the guide holds no overview text")
    else:
        faults += text_faults("the overview", text)
        if kind == "code":
            faults += overview_faults(text, later)
    chapters = guide.get("sections")
    chapters = chapters if isinstance(chapters, list) else []
    # A chapter with no title is named by its number, counted as the placement counts it.
    for number, chapter in enumerate((c for c in chapters if isinstance(c, dict)), 1):
        name = chapter.get("title")
        place = 'the chapter "%s"' % name if isinstance(name, str) else "chapter %d" % number
        text = chapter.get("overview", "")
        if isinstance(text, str):
            faults += text_faults(place, text)
        else:
            faults.append("the overview of %s is no text" % place)
        faults += diagram_faults(place, chapter.get("diagram"))
    return faults


def message_faults(body, kind):
    """The faults of the first line of the message beside a review, and of its action item."""
    lines = outside_fences(body.lstrip("\ufeff").strip())[0]
    faults = []
    bold = re.findall(r"(\*\*|__)(.+?)\1", lines[0] if lines else "")
    name = r"\b%s\b" % BOLD_NAMES[kind]
    if not any(re.search(name, part, re.IGNORECASE) for _, part in bold):
        faults.append("the first line of the message does not name the %s in bold"
                      % BOLD_NAMES[kind])
    # The first line of each item: what follows the opening mark, or else the next line.
    items = []
    for at, line in enumerate(lines):
        found = re.match(r" {0,3}:::action\b(.*)", line)
        if found:
            after = [found[1]] + lines[at + 1:]
            items.append(next((text for text in after if text.strip()), ""))
    if len(items) != 1:
        faults.append("the message holds %d action items, and it takes one" % len(items))
    elif ITEM_NAMES[kind] not in items[0].lower():
        faults.append("the first line of the action item does not hold `%s`" % ITEM_NAMES[kind])
    return faults


def one_line(text):
    """The text on one line that standard output can take, whatever a path in it holds."""
    text = "".join(c if c.isprintable() else repr(c)[1:-1] for c in text)
    encoding = sys.stdout.encoding or "utf-8"
    return text.encode(encoding, "backslashreplace").decode(encoding)


def guide_check(patch, guide, body, kind, thread, later):
    files = patch_files(read_file(patch))
    given = read_guide(guide)
    message = read_text(body)
    if isinstance(given, dict):
        faults = placement_faults(files, given) + form_faults(given, kind, thread, later)
    else:
        faults = ["the guide is no JSON object"]
    faults += message_faults(message, kind)
    for fault in faults:
        print("guide: %s" % one_line(fault))
    return 1 if faults else 0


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
        if args.command == "review":
            return review(args.base, args.change, args.out, args.since, args.test_files)
        if args.command == "guide-check":
            return guide_check(args.patch, args.guide, args.body, args.kind, args.thread,
                               args.later)
        if args.command == "checks":
            return checks(args.pr, args.wait, args.every, args.settle)
        return verified(args.change)
    except Refusal as err:
        # The one place that every refusal passes through: one line, whatever the message holds.
        print("ship: %s" % first_line(str(err)), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(cli())
