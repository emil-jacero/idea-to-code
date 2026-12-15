#!/usr/bin/env python3
"""The debt tool of the Idea to Code flow: one log of the open and picked debt entries for each
project, and an archive of the closed ones.

`debt.py [--root <folder>] path` prints the path of the log of the project.

`debt.py [--root <folder>] add --type <security|code|test|docs> --text <one line>
--where <path>:<line>[-<line>] --why <one sentence> --commit <hash> [--change <name>]
[--pass <n>] [--check <check>] [--finding <id>] [--thread-id <id>] [--thread-name <name>]` writes
one open entry and prints its id, `D<n>`. The found of the entry holds the project, the folder name
of the main checkout of the repo, and the thread of the run in the Inbox, as the call gives it:
`thread_id` and `thread_name`, each empty when the call gives none.

`debt.py [--root <folder>] list [--type <type>] [--change <name>] [--archive]` prints one line per
entry, `<id>  <type>  <where>  <text>`, sorted by id; with `--archive` the closed entries, each
line `<id>  <type>  <where>  <state>  <text>`.

`debt.py [--root <folder>] list --sorted [--type <type>] [--change <name>]` prints the open entries in the pick order, in groups. The
security entries come first, as the group `security`; then one group per file, the file with the
most entries first, a tie going to the file with the oldest entry, then to the path. A group starts
with the line `<group>  <count>`, and each entry follows on a line `  <id>  <type>  <where>
<text>` (two spaces between the cells), oldest first by the time of its found, with the text cut at
100 characters. A picked entry is left out, and `--type` and `--change` filter as they do for
`list`. It writes nothing, and it refuses `--archive`.

`debt.py [--root <folder>] pick <id> [<id> ...] --branch <name> [--thread-id <id>]
[--thread-name <name>]` sets each named open entry to the state `picked` with
`picked: { at, branch, thread_id, thread_name }`, the thread of the run that picks it, as the call
gives it and each empty when the call gives none, the same thread for each entry, all or none,
and prints `<id> picked <branch>` per entry. `debt.py [--root <folder>] release <id> [<id> ...]` sets each named picked entry to `open`
again, removes its `picked`, all or none, and prints `<id> open` per entry. `list` leaves a picked
entry out, and `add` refuses the place and the text of an open or a picked entry.

`debt.py [--root <folder>] close <id> --as <fixed|dropped> --why <one sentence>` moves an open or a
picked entry from the log to `debt.archive.yaml` beside it, a picked entry with its `picked`, and
prints its id and state.

`debt.py [--root <folder>] issue <id>` opens the GitHub issue of an open or a picked entry, writes
`issue: <link>` into the entry, and prints the link. It runs `gh issue create --title <title>
--body-file <file>` with a list of arguments and no shell, from the root of the repo, with the body
in a temporary file outside the repo that it removes after the call. The title is `<id>: ` and the
text cut at 70 characters. The body holds the type, the place with the short found commit, the
text, the why when it differs from the text, the project, and the change, pass and check of the
found, and no thread id and no thread name. The link is the last line that `gh` prints. The lock of
the debt folder is held from the check of the entry to the write of the link.

`debt.py [--root <folder>] picked` prints one line per picked entry, `<id>  <branch>  <state>
<proposal>  <link or ->` (two spaces between the cells), and writes nothing. For each branch it runs
`gh pr list --head <branch> --state all --json number,state,url` with a list of arguments and no
shell, from the root of the repo. The state is `merged` when a pull request of the branch merged,
else `open` when one is open, else `closed` when one is closed, else `none`. The proposal is `fixed`
for `merged`, `keep` for `open`, `release` for `closed`, and for `none` it is `release` when the repo
holds neither `refs/heads/<branch>` nor a `refs/remotes/<remote>/<branch>` of any remote, else
`keep`; a remote is one of the repo's remotes (its name may hold `/`) or a single path part. The link is the
url of the newest pull request of that state, and `-` with the state `none`.

The log is `<home>/.i2c/debt/<project>/debt.yaml`, where `<project>` is the path of the primary
checkout of the repo with each `/` turned into `-`, so every worktree of a repo writes one log.
The tool writes nothing inside the repo, and the thread of an entry stands only in the log.

Each write holds a lock (a lock file in the debt folder) and writes each file whole through a
temporary file and a rename. A close writes the archive first, then the log; an id that stands in
both files counts as closed, `list` leaves it out, and the next write removes it from the log.

Exit codes: 0 done; 1 a write that failed, with one line on stderr that starts with `debt:`, each
file whole (a failed write of the archive leaves both files as they were; a failed write of the log
after the archive leaves an id in both files, which counts as closed; an `issue` where `gh` is
missing or exits other than 0, with nothing written; a `picked` where `gh` is missing or exits
other than 0); 2 a refusal, with one line on stderr that
starts with `debt:` and nothing written (an `issue` of an id that is not in the log or of an entry
that holds an issue already, with no call to `gh`; a `pick` of an id that is not in the log, of
a picked entry, or with a branch that is empty or starts with `-`; a `release` of an id that is not
a picked entry; a `list` with both `--sorted` and `--archive`).
"""

import argparse
import contextlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

try:
    import fcntl
except ImportError:  # not a POSIX platform
    fcntl = None

TYPES = ("security", "code", "test", "docs")
PLACE = re.compile(r"^[^:\s][^:]*:\d+(-\d+)?$")
ARCHIVE_NAME = "debt.archive.yaml"
LOG_NAME = "debt.yaml"
LOCK_NAME = "debt.lock"
STATES = ("fixed", "dropped")


class Refusal(Exception):
    """A request that the tool refuses: exit 2, nothing written."""


class Failure(Exception):
    """A write or a read that failed: exit 1."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal(message)


def build_parser():
    parser = Parser(prog="debt.py", description="Write the debt log of the project.")
    parser.add_argument("--root", help="the repo, when not the repo of the current folder")
    sub = parser.add_subparsers(dest="command", parser_class=Parser)
    sub.add_parser("path", help="print the path of the log")
    sub.add_parser("picked", help="print the branch, state and proposal of each picked entry")
    lst = sub.add_parser("list", help="print the open entries, one per line; a picked entry is left out")
    lst.add_argument("--type", dest="kind", help="only this type")
    lst.add_argument("--change", help="only the entries found by this change")
    lst.add_argument("--archive", action="store_true", help="the closed entries")
    lst.add_argument("--sorted", action="store_true",
                     help="the open entries in groups, security first, then by file, oldest first; takes --type and --change, not --archive")
    close = sub.add_parser("close", help="move an open or a picked entry to the archive")
    close.add_argument("id")
    close.add_argument("--as", dest="state", required=True, help="|".join(STATES))
    close.add_argument("--why", required=True, help="one sentence")
    pick = sub.add_parser("pick", help="set open entries to picked, with the branch of the work")
    pick.add_argument("ids", nargs="+", metavar="id")
    pick.add_argument("--branch", required=True, help="the branch of the work")
    pick.add_argument("--thread-id", dest="thread_id", help="the id of the thread of the run that picks")
    pick.add_argument("--thread-name", dest="thread_name",
                      help="the name of the thread of the run that picks")
    issue = sub.add_parser("issue", help="open the GitHub issue of an entry and write its link")
    issue.add_argument("id")
    release = sub.add_parser("release", help="set picked entries back to open")
    release.add_argument("ids", nargs="+", metavar="id")
    add = sub.add_parser("add", help="write one open entry and print its id")
    add.add_argument("--type", dest="kind", required=True, help="|".join(TYPES))
    add.add_argument("--text", required=True, help="one line")
    add.add_argument("--where", required=True, help="<path>:<line>[-<line>]")
    add.add_argument("--why", required=True, help="one sentence")
    add.add_argument("--commit", required=True, help="the commit where it was found")
    add.add_argument("--change")
    add.add_argument("--pass", dest="pass_number")
    add.add_argument("--check")
    add.add_argument("--finding")
    add.add_argument("--thread-id", dest="thread_id", help="the id of the thread of the run")
    add.add_argument("--thread-name", dest="thread_name", help="the name of the thread of the run")
    return parser


def git(root, *args):
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failure("git %s failed: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout.strip()


def main_checkout(root):
    """The root of the primary checkout: the folder above the git common dir."""
    common = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    worktree = subprocess.run(["git", "config", "--file", str(Path(common) / "config"),
                               "core.worktree"], capture_output=True, text=True).stdout.strip()
    if worktree:
        primary = Path(common) / worktree
    elif Path(common).name == ".git":
        primary = Path(common).parent
    else:
        primary = Path(git(root, "rev-parse", "--show-toplevel"))
    return os.path.realpath(primary)


def log_folder(root):
    home = os.environ.get("HOME") or str(Path.home())
    project = main_checkout(root).replace("/", "-")
    return Path(home) / ".i2c" / "debt" / project


def read_entries(path):
    if not path.is_file():
        return []
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as err:
        raise Failure("cannot read %s: %s" % (path, err))
    if data is None:
        return []
    if not isinstance(data, list):
        raise Failure("%s holds no list of entries" % path)
    return data


def write_whole(path, entries):
    """Write the whole file or nothing: a temporary file, then a rename."""
    handle, temp = None, None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, temp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp",
                                        dir=str(path.parent))
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            yaml.safe_dump(entries, out, sort_keys=False, allow_unicode=True)
        os.replace(temp, path)
    except OSError as err:
        if temp:
            try:
                os.unlink(temp)
            except OSError:
                pass
        raise Failure("cannot write %s: %s" % (path, err))


@contextlib.contextmanager
def locked(folder):
    """Hold the lock of the debt folder: a lock file beside the log, outside the repo."""
    handle = None
    try:
        folder.mkdir(parents=True, exist_ok=True)
        handle = os.open(str(folder / LOCK_NAME), os.O_RDWR | os.O_CREAT, 0o644)
        if fcntl:
            fcntl.flock(handle, fcntl.LOCK_EX)
    except OSError as err:
        if handle is not None:
            os.close(handle)
        raise Failure("cannot lock %s: %s" % (folder, err))
    try:
        yield
    finally:
        os.close(handle)


def read_both(folder):
    """The entries of the log, open and picked, and the archive; an id in both files counts as closed."""
    entries = read_entries(folder / LOG_NAME)
    archive = read_entries(folder / ARCHIVE_NAME)
    closed = {entry.get("id") for entry in archive if isinstance(entry, dict)}
    kept = [entry for entry in entries
            if not (isinstance(entry, dict) and entry.get("id") in closed)]
    return kept, archive


def entry_number(entry):
    match = re.fullmatch(r"D(\d+)", str(entry.get("id", ""))) if isinstance(entry, dict) else None
    return int(match.group(1)) if match else 0


def next_id(*lists):
    numbers = [0]
    for entries in lists:
        for entry in entries:
            match = re.fullmatch(r"D(\d+)", str(entry.get("id", ""))) \
                if isinstance(entry, dict) else None
            if match:
                numbers.append(int(match.group(1)))
    return "D%d" % (max(numbers) + 1)


def add_entry(root, kind, text, where, why, commit, change=None, pass_number=None, check=None,
              finding=None, thread_id=None, thread_name=None):
    """Write one open entry into the log of the project and return its id."""
    if kind not in TYPES:
        raise Refusal("an unknown type %r, one of %s" % (kind, ", ".join(TYPES)))
    if not text.strip():
        raise Refusal("an empty text")
    if not why.strip():
        raise Refusal("an empty why")
    if not PLACE.match(where):
        raise Refusal("a place needs a line: <path>:<line>[-<line>], not %r" % where)
    if not commit.strip():
        raise Refusal("no commit")
    folder = log_folder(root)
    project = os.path.basename(main_checkout(root))
    with locked(folder):
        entries, archive = read_both(folder)
        for entry in entries:
            if isinstance(entry, dict) and entry.get("state") in ("open", "picked") \
                    and entry.get("where") == where and entry.get("text") == text:
                raise Refusal("the %s entry %s holds this place and text"
                              % (entry.get("state"), entry.get("id")))
        entry_id = next_id(entries, archive)
        entries.append({
            "id": entry_id, "type": kind, "state": "open", "text": text, "where": where,
            "why": why,
            "found": {"at": now(), "commit": commit, "project": project,
                      "thread_id": thread_id, "thread_name": thread_name, "change": change,
                      "pass": pass_number, "check": check, "finding": finding},
            "closed": {},
        })
        write_whole(folder / LOG_NAME, entries)
    return entry_id


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def close_entry(root, entry_id, state, why):
    """Move an open or a picked entry from the log to the archive: the archive first, then the log."""
    if state not in STATES:
        raise Refusal("an unknown state %r, one of %s" % (state, ", ".join(STATES)))
    if not why.strip():
        raise Refusal("an empty why")
    folder = log_folder(root)
    if not folder.is_dir():
        raise Refusal("%s is not an open or a picked entry" % entry_id)
    with locked(folder):
        entries, archive = read_both(folder)
        found = [entry for entry in entries
                 if isinstance(entry, dict) and entry.get("id") == entry_id]
        if not found:
            raise Refusal("%s is not an open or a picked entry" % entry_id)
        entry = dict(found[0], state=state, closed={"at": now(), "why": why})
        write_whole(folder / ARCHIVE_NAME, archive + [entry])
        write_whole(folder / LOG_NAME, [item for item in entries if item is not found[0]])


def distinct(ids):
    """The ids of a call, each once, in the order given."""
    return list(dict.fromkeys(ids))


def pick_entries(root, ids, branch, thread_id=None, thread_name=None):
    """Set each named open entry to `picked` with its time, its branch and the thread of the run
    that picks it: all or none. The found of an entry stays as it was."""
    if not branch.strip() or branch.startswith("-"):
        raise Refusal("a branch needs a name that does not start with a dash, not %r" % branch)
    ids = distinct(ids)
    folder = log_folder(root)
    if not folder.is_dir():
        raise Refusal("%s is not in the log" % ids[0])
    with locked(folder):
        entries, _ = read_both(folder)
        by_id = {entry.get("id"): entry for entry in entries if isinstance(entry, dict)}
        for entry_id in ids:
            if entry_id not in by_id:
                raise Refusal("%s is not in the log" % entry_id)
            if by_id[entry_id].get("state") != "open":
                raise Refusal("%s is %s, not open" % (entry_id, by_id[entry_id].get("state")))
        at = now()
        for entry_id in ids:
            by_id[entry_id]["state"] = "picked"
            by_id[entry_id]["picked"] = {"at": at, "branch": branch, "thread_id": thread_id,
                                         "thread_name": thread_name}
        write_whole(folder / LOG_NAME, entries)
    return ["%s picked %s" % (entry_id, branch) for entry_id in ids]


def release_entries(root, ids):
    """Set each named picked entry back to `open` and drop its `picked`: all or none."""
    ids = distinct(ids)
    folder = log_folder(root)
    if not folder.is_dir():
        raise Refusal("%s is not a picked entry" % ids[0])
    with locked(folder):
        entries, _ = read_both(folder)
        by_id = {entry.get("id"): entry for entry in entries if isinstance(entry, dict)}
        for entry_id in ids:
            if entry_id not in by_id or by_id[entry_id].get("state") != "picked":
                raise Refusal("%s is not a picked entry" % entry_id)
        for entry_id in ids:
            by_id[entry_id]["state"] = "open"
            by_id[entry_id].pop("picked", None)
        write_whole(folder / LOG_NAME, entries)
    return ["%s open" % entry_id for entry_id in ids]


TITLE_TEXT = 70
SHORT_COMMIT = 7


def issue_body(entry):
    """The body of the issue of an entry: its fields, and no thread."""
    found = entry.get("found") or {}
    text, why = str(entry.get("text")), str(entry.get("why") or "")
    place = str(entry.get("where"))
    if found.get("commit"):
        place += " (at commit %s)" % str(found["commit"])[:SHORT_COMMIT]
    lines = ["Type: %s" % entry.get("type"), "Place: %s" % place, "", text, ""]
    if why.strip() and why != text:
        lines += ["Why: %s" % why, ""]
    lines.append("Project: %s" % found.get("project"))
    for label, key in (("Change", "change"), ("Pass", "pass"), ("Check", "check")):
        if found.get(key):
            lines.append("%s: %s" % (label, found[key]))
    return "\n".join(lines) + "\n"


def issue_entry(root, entry_id):
    """Open the GitHub issue of an open or a picked entry, write its link, and return the link."""
    folder = log_folder(root)
    if not folder.is_dir():
        raise Refusal("%s is not in the log" % entry_id)
    with locked(folder):
        entries, _ = read_both(folder)
        found = [entry for entry in entries
                 if isinstance(entry, dict) and entry.get("id") == entry_id]
        if not found:
            raise Refusal("%s is not in the log" % entry_id)
        entry = found[0]
        if entry.get("issue"):
            raise Refusal("%s holds the issue %s already" % (entry_id, entry["issue"]))
        title = "%s: %s" % (entry_id, str(entry.get("text"))[:TITLE_TEXT])
        top = git(root, "rev-parse", "--show-toplevel")
        handle, body_file = tempfile.mkstemp(prefix="debt-issue.", suffix=".md")
        try:
            with os.fdopen(handle, "w", encoding="utf-8") as out:
                out.write(issue_body(entry))
            try:
                done = subprocess.run(["gh", "issue", "create", "--title", title,
                                       "--body-file", body_file], cwd=top,
                                      capture_output=True, text=True)
            except OSError as err:
                raise Failure("cannot run gh: %s" % err)
        finally:
            try:
                os.unlink(body_file)
            except OSError:
                pass
        if done.returncode != 0:
            raise Failure("gh issue create exited %d" % done.returncode)
        lines = [line.strip() for line in done.stdout.splitlines() if line.strip()]
        if not lines:
            raise Failure("gh issue create printed no link")
        entry["issue"] = lines[-1]
        write_whole(folder / LOG_NAME, entries)
    return lines[-1]


PROPOSALS = {"merged": "fixed", "open": "keep", "closed": "release"}
PULL_STATES = (("MERGED", "merged"), ("OPEN", "open"), ("CLOSED", "closed"))


def has_ref(top, ref):
    """Whether the repo holds the full ref, in its loose or its packed refs."""
    done = subprocess.run(["git", "show-ref", "--verify", "--quiet", ref], cwd=top,
                          capture_output=True, text=True)
    return done.returncode == 0


def on_a_remote(top, branch):
    """Whether a remote-tracking branch of exactly this name stands on any remote: a ref
    `refs/remotes/<remote>/<branch>` where the part after the remote equals the branch exactly and
    the remote is a remote of the repo (`git remote`; its name may hold `/`) or a single path part
    with no `/`, set up or not. When more than one reading of a ref fits, one match counts. A ref
    `refs/remotes/origin/old/<branch>` with no remote `origin/old` is the branch `old/<branch>` of
    `origin`, not this one. A longer name (`<branch>-old`) does not count."""
    configured = set(git(top, "remote").splitlines())
    done = subprocess.run(["git", "for-each-ref", "--format=%(refname)", "refs/remotes/"],
                          cwd=top, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failure("git for-each-ref failed: %s" % done.stderr.strip())
    for ref in done.stdout.splitlines():
        rest = ref[len("refs/remotes/"):]
        parts = rest.split("/")
        for cut in range(1, len(parts)):
            remote, name = "/".join(parts[:cut]), "/".join(parts[cut:])
            if name == branch and (cut == 1 or remote in configured):
                return True
    return False


def branch_pulls(top, branch):
    """The pull requests of a branch, as `gh pr list` gives them."""
    try:
        done = subprocess.run(["gh", "pr", "list", "--head", branch, "--state", "all",
                               "--json", "number,state,url"], cwd=top,
                              capture_output=True, text=True)
    except OSError as err:
        raise Failure("cannot run gh: %s" % err)
    if done.returncode != 0:
        raise Failure("gh pr list exited %d for the branch %s" % (done.returncode, branch))
    try:
        pulls = json.loads(done.stdout)
    except ValueError:
        pulls = None
    if not isinstance(pulls, list):
        raise Failure("gh pr list printed no list for the branch %s" % branch)
    return [item for item in pulls if isinstance(item, dict)]


def picked_lines(root):
    """The lines of `picked`: for each picked entry, its branch, the state of the branch on the
    host, the proposal and the link. It writes nothing."""
    entries, _ = read_both(log_folder(root))
    picked = sorted((entry for entry in entries
                     if isinstance(entry, dict) and entry.get("state") == "picked"),
                    key=entry_number)
    if not picked:
        return []
    top = git(root, "rev-parse", "--show-toplevel")
    seen, lines = {}, []
    for entry in picked:
        branch = str((entry.get("picked") or {}).get("branch"))
        if branch not in seen:
            pulls = branch_pulls(top, branch)
            state, link = "none", "-"
            for host_state, name in PULL_STATES:
                match = [item for item in pulls if item.get("state") == host_state]
                if match:
                    state, link = name, str(match[0].get("url") or "-")
                    break
            if state == "none":
                held = has_ref(top, "refs/heads/" + branch) \
                    or on_a_remote(top, branch)
                proposal = "keep" if held else "release"
            else:
                proposal = PROPOSALS[state]
            seen[branch] = (state, proposal, link)
        state, proposal, link = seen[branch]
        lines.append("  ".join((str(entry.get("id")), branch, state, proposal, link)))
    return lines


def list_entries(root, kind=None, change=None, archive=False):
    """The lines of `list`, sorted by id."""
    if kind is not None and kind not in TYPES:
        raise Refusal("an unknown type %r, one of %s" % (kind, ", ".join(TYPES)))
    folder = log_folder(root)
    entries, closed = read_both(folder)
    chosen = closed if archive else [entry for entry in entries
                                     if not (isinstance(entry, dict)
                                             and entry.get("state") == "picked")]
    lines = []
    for entry in sorted((item for item in chosen if isinstance(item, dict)), key=entry_number):
        found = entry.get("found") or {}
        if kind is not None and entry.get("type") != kind:
            continue
        if change is not None and found.get("change") != change:
            continue
        cells = [entry.get("id"), entry.get("type"), entry.get("where")]
        if archive:
            cells.append(entry.get("state"))
        cells.append(" ".join(str(entry.get("text")).split()))
        lines.append("  ".join(str(cell) for cell in cells))
    return lines


SORTED_TEXT = 100


def sorted_entries(root, kind=None, change=None):
    """The lines of `list --sorted`: the group `security`, then the files by count, oldest first."""
    if kind is not None and kind not in TYPES:
        raise Refusal("an unknown type %r, one of %s" % (kind, ", ".join(TYPES)))
    folder = log_folder(root)
    entries, _ = read_both(folder)
    groups = {}
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("state") == "picked":
            continue
        found = entry.get("found") or {}
        if kind is not None and entry.get("type") != kind:
            continue
        if change is not None and found.get("change") != change:
            continue
        name = "security" if entry.get("type") == "security" \
            else str(entry.get("where")).split(":")[0]
        groups.setdefault(name, []).append(entry)

    def age(entry):
        return (str((entry.get("found") or {}).get("at") or ""), entry_number(entry))

    for rows in groups.values():
        rows.sort(key=age)
    files = sorted((name for name in groups if name != "security"),
                   key=lambda name: (-len(groups[name]), age(groups[name][0])[0], name))
    lines = []
    for name in (["security"] if "security" in groups else []) + files:
        lines.append("%s  %d" % (name, len(groups[name])))
        for entry in groups[name]:
            text = " ".join(str(entry.get("text")).split())[:SORTED_TEXT]
            lines.append("  " + "  ".join(
                str(cell) for cell in (entry.get("id"), entry.get("type"), entry.get("where"),
                                       text)))
    return lines


def run(argv):
    args = build_parser().parse_args(argv)
    if not args.command:
        raise Refusal("no command: path, add, list, pick, release, issue, picked or close")
    root = args.root or os.getcwd()
    if args.command == "path":
        print(log_folder(root) / LOG_NAME)
        return 0
    if args.command == "list":
        if args.sorted:
            if args.archive:
                raise Refusal("--sorted lists the open entries, not the archive")
            for line in sorted_entries(root, args.kind, args.change):
                print(line)
            return 0
        for line in list_entries(root, args.kind, args.change, args.archive):
            print(line)
        return 0
    if args.command == "pick":
        for line in pick_entries(root, args.ids, args.branch, args.thread_id, args.thread_name):
            print(line)
        return 0
    if args.command == "picked":
        for line in picked_lines(root):
            print(line)
        return 0
    if args.command == "issue":
        print(issue_entry(root, args.id))
        return 0
    if args.command == "release":
        for line in release_entries(root, args.ids):
            print(line)
        return 0
    if args.command == "close":
        close_entry(root, args.id, args.state, args.why)
        print(args.id, args.state)
        return 0
    print(add_entry(root, args.kind, args.text, args.where, args.why, args.commit, args.change,
                    args.pass_number, args.check, args.finding, args.thread_id,
                    args.thread_name))
    return 0


def cli(argv=None):
    try:
        return run(sys.argv[1:] if argv is None else argv)
    except Refusal as err:
        print("debt: %s" % err, file=sys.stderr)
        return 2
    except Failure as err:
        print("debt: %s" % err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(cli())
