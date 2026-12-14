#!/usr/bin/env python3
"""context-propose: propose records that no one wrote, from an owner message or a transcript.

    context-propose message --run <run folder> --source <kind>:<ref>
    context-propose transcript --run <run folder> [--session <id>] [--since <time>]
                               [--passes <n>] [--rules <file>]

Stub of slice S1 of the change context-capture: the subcommands are not built yet.
"""
import sys


def run_command(argv):
    raise NotImplementedError("context-propose %s" % " ".join(argv))


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
