#!/usr/bin/env python3
"""context-record: write one record to the context log of a run.

    context-record add <type> --run <run folder> [--phase <phase>] [--by <by>]
                              [--source <kind>:<ref>] [--about <id>]... [--<field> <value>]...
                              [--body-file <file> | --body-file -]

A list field takes its option again for each item. In a group field (`choice`) each sub-field option
(`--pro`, `--con`) binds to the `--choice` before it. The envelope options --run, --phase, --by,
--source and --about keep their names: a field of the same name (the `source` of a claim) is given
in a body file. The body file is one JSON object and is not combined with field options.

A question whose normalized first line equals that of an open question of the run is refused.
Prints the new id. Exit 0 done, 1 refused, 2 a wrong call or a missing folder.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402


def wrong(message):
    print(message, file=sys.stderr)
    return 2


def read_body_file(path):
    """The body object of a body file or of standard input, or an error text."""
    try:
        if path == "-":
            text = sys.stdin.read()
        else:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        value = json.loads(text)
    except (OSError, ValueError) as error:
        return None, "body file %s: %s" % (path, error)
    if not isinstance(value, dict):
        return None, "body file %s is not a JSON object" % path
    return value, None


def add(argv):
    if not argv or argv[0].startswith("--"):
        return wrong("add needs a type")
    type_name, rest = argv[0], argv[1:]
    spec = context_core.types().get(type_name)
    if spec is None:
        return wrong("unknown type: %s" % type_name)
    fields = spec["fields"]
    run = phase = by = source = body_file = None
    about, body = [], {}
    group_of = {}  # a sub-field option -> its group field
    for field_name, field in fields.items():
        if field.get("type") == "group":
            for sub in list(field["fields"])[1:]:
                group_of[sub] = field_name
    i = 0
    while i < len(rest):
        option = rest[i]
        if not option.startswith("--"):
            return wrong("unexpected argument: %s" % option)
        name = option[2:].replace("-", "_")
        if name in ("run", "phase", "by", "source", "about", "body_file") or name in fields \
                or name in group_of:
            boolean = name in fields and fields[name].get("type") == "boolean"
            if boolean and name not in ("run", "phase", "by", "source", "about"):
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
            elif name == "body_file":
                body_file = value
            elif name in group_of and name not in fields:
                items = body.get(group_of[name])
                if not items:
                    return wrong("%s needs a --%s before it" % (option, group_of[name].replace("_", "-")))
                items[-1][name] = value
            elif fields[name].get("type") == "group":
                first = next(iter(fields[name]["fields"]))
                body.setdefault(name, []).append({first: value})
            elif fields[name].get("type") == "list":
                body.setdefault(name, []).append(value)
            else:
                body[name] = value
        else:
            return wrong("unknown option: %s" % option)
    if run is None:
        return wrong("--run is needed")
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    if body_file is not None:
        if body:
            return wrong("field options and --body-file are not combined")
        body, error = read_body_file(body_file)
        if error:
            return wrong(error)
        for name in body:
            if name not in fields:
                return wrong("unknown field: --%s" % name.replace("_", "-"))
    if source is None:
        session = os.environ.get("CLAUDE_CODE_SESSION_ID")
        source = "chat:%s" % session if session else "tool:context-record"
    problem = context_core.source_problem(source)
    if problem:
        return wrong(problem)
    by = by or "agent"
    guard = None
    if type_name == "question" and isinstance(body.get("ask"), str):
        key = context_core.first_line_key(body["ask"])

        def guard(records):
            open_ids = set(context_core.replay(records).open_questions)
            for record in records:
                if record.get("id") in open_ids and context_core.first_line_key(
                        (record.get("body") or {}).get("ask", "")) == key:
                    return "an open question of this run has the same first line: %s" % record["id"]
            return None
    if by == "owner" and "quote" in fields and not body.get("quote"):
        print("a record by owner needs a quote: give --quote", file=sys.stderr)
        return 1
    try:
        record = context_core.append(run, type_name, body, by=by, phase=phase,
                                     source=source, about=about, guard=guard)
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
