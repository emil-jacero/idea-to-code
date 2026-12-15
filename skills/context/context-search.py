#!/usr/bin/env python3
"""context-search: find the earlier records that may say the same thing as a text.

    context-search find --run <run folder> [--all] [--type <type>]... [--limit <n>] [--rerank] [<text>]

A stub of slice S1 of the change context-leads: it is not built yet.
"""
import sys


def run_command(argv):
    raise NotImplementedError("context-search find")


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
