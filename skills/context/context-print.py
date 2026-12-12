#!/usr/bin/env python3
"""context-print: print a view of the context log of a run.

    context-print resume --run <run folder>

Writes nothing to the log. Exit 0 done, 2 a wrong call or a missing folder.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402


def wrong(message):
    print(message, file=sys.stderr)
    return 2


def resume(run):
    records, _problems = context_core.read(run)
    ideas = [r for r in records if r.get("type") == "want" and r.get("body", {}).get("idea")]
    if not ideas:
        print("The run holds no idea.")
        return 0
    print("Idea: %s" % ideas[-1]["body"].get("text", ""))
    return 0


def run_command(argv):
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
