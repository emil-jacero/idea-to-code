#!/usr/bin/env python3
"""context-record: write one record to the context log of a run.

    context-record add <type> --run <run folder> [--phase <phase>] [--by <by>]
                              [--source <kind>:<ref>] [--about <id>]... [--<field> <value>]...

Prints the new id. Exit 0 done, 1 refused, 2 a wrong call or a missing folder.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402


def wrong(message):
    print(message, file=sys.stderr)
    return 2


def add(argv):
    if not argv or argv[0].startswith("--"):
        return wrong("add needs a type")
    type_name, rest = argv[0], argv[1:]
    spec = context_core.types().get(type_name)
    if spec is None:
        return wrong("unknown type: %s" % type_name)
    fields = spec["fields"]
    run = phase = by = source = None
    about, body = [], {}
    i = 0
    while i < len(rest):
        option = rest[i]
        if not option.startswith("--"):
            return wrong("unexpected argument: %s" % option)
        name = option[2:].replace("-", "_")
        if name in ("run", "phase", "by", "source", "about") or name in fields:
            boolean = name in fields and fields[name].get("type") == "boolean"
            if boolean:
                body[name] = True
                i += 1
                continue
            if i + 1 >= len(rest):
                return wrong("%s needs a value" % option)
            value = rest[i + 1]
            i += 2
            if name == "run":
                run = value
            elif name == "phase":
                phase = value
            elif name == "by":
                by = value
            elif name == "source":
                source = value
            elif name == "about":
                about.append(value)
            else:
                body[name] = value
        else:
            return wrong("unknown option: %s" % option)
    if run is None:
        return wrong("--run is needed")
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    try:
        record = context_core.append(run, type_name, body, by=by or "agent", phase=phase,
                                     source=source, about=about)
    except context_core.Refused as error:
        print(error, file=sys.stderr)
        return 1
    print(record["id"])
    return 0


def run_command(argv):
    if not argv or argv[0] != "add":
        return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    return add(argv[1:])


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
