#!/usr/bin/env python3
"""context-output: turn the owner's answers into drafts, and a lead into the text of an issue.

    context-output draft --run <run folder>
    context-output issue --run <run folder> --lead <id>

A stub of slice S1 of the change context-leads: it is not built yet.
"""
import sys


def run_command(argv):
    raise NotImplementedError("context-output issue")


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
