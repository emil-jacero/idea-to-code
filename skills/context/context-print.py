#!/usr/bin/env python3
"""context-print: print a view of the context log of a run.

    context-print resume --run <run folder>
    context-print autonomy --run <run folder> [--repo <folder>]

resume prints the idea, the last event, the linked threads, the open questions with where each
was sent, and the decisions with their why and a mark on each second look.

autonomy prints `<value> (<source>)`: the newest autonomy event of the run, then the workspace
i2c.yaml above the primary checkout of the repo, then the i2c.yaml of the repo, then `step`.

Writes nothing to the log. Exit 0 done, 2 a wrong call or a missing folder.
"""
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402


def wrong(message):
    print(message, file=sys.stderr)
    return 2


def _first_line(text):
    lines = str(text).strip().splitlines()
    return lines[0] if lines else ""


def _sent_ref(records, ident):
    """The ref of the newest status `sent` on a question, or None."""
    ref = None
    for r in records:
        body = r.get("body") if isinstance(r.get("body"), dict) else {}
        if r.get("type") == "status" and ident in (r.get("about") or []) and body.get("state") == "sent":
            ref = body.get("ref") or "sent"
    return ref


def resume(run):
    records, _problems = context_core.read(run)
    if not records:
        print("The run holds no record.")
        return 0
    state = context_core.replay(records)
    by_id = {r.get("id"): r for r in records}

    def body_of(r):
        return r.get("body") if isinstance(r.get("body"), dict) else {}

    ideas = [r for r in records if r.get("type") == "want" and body_of(r).get("idea")]
    if ideas:
        print("Idea: %s" % body_of(ideas[-1]).get("text", ""))
    else:
        print("The run holds no idea.")

    events = [r for r in records if r.get("type") == "event"]
    last = [r for r in events if body_of(r).get("kind") not in ("thread", "autonomy", "rename")]
    if last:
        b = body_of(last[-1])
        line = "Last event: %s" % b.get("kind", "")
        if b.get("step"):
            line += ", step %s" % b["step"]
        if b.get("note"):
            line += ": %s" % b["note"]
        print(line)

    threads = [body_of(r) for r in events if body_of(r).get("kind") == "thread"]
    if threads:
        print("Threads:")
        for b in threads:
            print("- %s %s" % (b.get("thread", ""), b.get("name", "")))

    if state.open_questions:
        print("Open questions:")
        for ident in state.open_questions:
            ref = _sent_ref(records, ident)
            print("- %s (%s)" % (_first_line(body_of(by_id[ident]).get("ask", "")),
                                 ref if ref else "not sent"))

    replaced = {body_of(r).get("replaces") for r in records if r.get("type") == "decision"}
    decisions = [r for r in records if r.get("type") == "decision" and r.get("id") not in replaced]
    if decisions:
        print("Decisions:")
        for r in decisions:
            b = body_of(r)
            mark = " [second look]" if r.get("id") in state.second_looks else ""
            print("- %s: %s, because %s%s" % (_first_line(b.get("ask", "")), b.get("pick", ""),
                                             b.get("reason", ""), mark))
    return 0


AUTONOMY_VALUES = ("step", "run", "chief")


def _primary_checkout(repo):
    """The primary checkout of a repo folder: itself, or the owner of the git dir of a worktree."""
    repo = os.path.abspath(repo)
    dot_git = os.path.join(repo, ".git")
    if not os.path.isfile(dot_git):
        return repo
    try:
        with open(dot_git, encoding="utf-8") as handle:
            first = handle.readline().strip()
        if not first.startswith("gitdir:"):
            return repo
        gitdir = os.path.normpath(os.path.join(repo, first[len("gitdir:"):].strip()))
        with open(os.path.join(gitdir, "commondir"), encoding="utf-8") as handle:
            common = os.path.normpath(os.path.join(gitdir, handle.read().strip()))
    except OSError:
        return repo
    return os.path.dirname(common) if os.path.basename(common) == ".git" else repo


def _file_autonomy(folder, block):
    """global.autonomy of the i2c.yaml in a folder when the file holds the block, else None."""
    try:
        with open(os.path.join(folder, "i2c.yaml"), encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError):
        return None
    if not isinstance(data, dict) or block not in data:
        return None
    section = data.get("global")
    value = section.get("autonomy") if isinstance(section, dict) else None
    return value if value in AUTONOMY_VALUES else None


def autonomy(run, repo):
    records, _problems = context_core.read(run)
    value = None
    for r in records:
        body = r.get("body") if isinstance(r.get("body"), dict) else {}
        if r.get("type") == "event" and body.get("kind") == "autonomy" and body.get("value") in AUTONOMY_VALUES:
            value = body["value"]
    if value:
        print("%s (run)" % value)
        return 0
    primary = _primary_checkout(repo)
    for folder, block, source in ((os.path.dirname(primary), "workspace", "workspace"),
                                  (repo, "repo", "repo")):
        found = _file_autonomy(folder, block)
        if found:
            print("%s (%s)" % (found, source))
            return 0
    print("step (default)")
    return 0


def run_command(argv):
    if argv and argv[0] == "autonomy":
        rest = argv[1:]
        if len(rest) not in (2, 4) or rest[0] != "--run" or (len(rest) == 4 and rest[2] != "--repo"):
            return wrong("autonomy needs --run <run folder> [--repo <folder>]")
        if not os.path.isdir(rest[1]):
            return wrong("no run folder: %s" % rest[1])
        repo = rest[3] if len(rest) == 4 else os.getcwd()
        if not os.path.isdir(repo):
            return wrong("no repo folder: %s" % repo)
        return autonomy(rest[1], repo)
    if not argv or argv[0] != "resume":
        return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    rest = argv[1:]
    if len(rest) != 2 or rest[0] != "--run":
        return wrong("resume needs --run <run folder>")
    if not os.path.isdir(rest[1]):
        return wrong("no run folder: %s" % rest[1])
    return resume(rest[1])


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
