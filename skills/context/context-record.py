#!/usr/bin/env python3
"""context-record: write one record to the context log of a run.

    context-record add <type> --run <run folder> [--phase <phase>] [--by <by>]
                              [--source <kind>:<ref>] [--about <id>]... [--<field> <value>]...
                              [--body-file <file> | --body-file -]

A list field takes its option again for each item. In a group field (`choice`) each sub-field option
(`--pro`, `--con`) binds to the `--choice` before it. The envelope options --run, --phase, --by,
--source and --about keep their names: a field of the same name (the `source` of a claim) is given
in a body file. The body file is one JSON object and is not combined with field options.

    context-record answer <question id> --run <run folder> --by owner|agent|rule
                          (--choice <label or letter> | --other <text>) [--why <text>] [--quote <text>]
                          [--rule <name>] [--delegated] [--phase <phase>] [--source <kind>:<ref>]

`answer` settles an open question, or one that needs a why. `--rule` is needed with `--by rule`;
`--delegated` writes the answer by agent. An owner answer that picks another label than the
recommended one with no `--why` is written and one line on standard error says it needs a why.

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


def _default_source():
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    return "chat:%s" % session if session else "tool:context-record"


def _pick_label(question, choice):
    """The label a --choice names (a label as written, or a letter in the order of the choices), or None."""
    labels = context_core.group_labels(
        context_core.types()["question"]["fields"]["choice"], (question.get("body") or {}).get("choice"))
    if choice in labels:
        return choice, labels
    if len(choice) == 1 and choice.isalpha():
        index = ord(choice.lower()) - ord("a")
        if index < len(labels):
            return labels[index], labels
    return None, labels


def answer(argv):
    if not argv or argv[0].startswith("--"):
        return wrong("answer needs a question id")
    target, rest = argv[0], argv[1:]
    values, delegated = {}, False
    names = ("run", "phase", "by", "source", "choice", "other", "why", "quote", "rule")
    i = 0
    while i < len(rest):
        option = rest[i]
        if option == "--delegated":
            delegated = True
            i += 1
        elif option.startswith("--") and option[2:] in names:
            if i + 1 >= len(rest):
                return wrong("%s needs a value" % option)
            values[option[2:]] = rest[i + 1]
            i += 2
        else:
            return wrong("unknown option: %s" % option if option.startswith("--")
                         else "unexpected argument: %s" % option)
    run = values.get("run")
    if run is None:
        return wrong("--run is needed")
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    by = values.get("by")
    if delegated:
        if by not in (None, "agent"):
            print("--delegated writes the answer by agent, not by %s" % by, file=sys.stderr)
            return 1
        by = "agent"
    if by is None:
        return wrong("--by owner, agent or rule is needed")
    if by not in ("owner", "agent", "rule"):
        return wrong("--by %s is not owner, agent or rule" % by)
    records = context_core.read(run)[0]
    question = next((r for r in records if r.get("id") == target), None)
    if question is None:
        return wrong("no record %s in this run" % target)
    if question.get("type") != "question":
        return wrong("%s is a %s, not a question" % (target, question.get("type")))
    state = context_core.replay(records)
    if target not in state.open_questions and target not in state.needs_why:
        print("question %s is settled, dropped or replaced; it takes no answer" % target, file=sys.stderr)
        return 1
    if ("choice" in values) == ("other" in values):
        print("give one of --choice and --other, not both and not neither", file=sys.stderr)
        return 1
    body = {}
    if "choice" in values:
        label, labels = _pick_label(question, values["choice"])
        if label is None:
            print("--choice %r is no label and no letter of question %s; its labels are: %s" % (
                values["choice"], target, "; ".join(repr(x) for x in labels) if labels else "none"),
                file=sys.stderr)
            return 1
        body["choice"] = label
    else:
        body["other"] = values["other"]
    for name in ("why", "quote"):
        if values.get(name):
            body[name] = values[name]
    if by == "rule":
        if not values.get("rule"):
            print("an answer by rule needs --rule <name>", file=sys.stderr)
            return 1
        body["rule"] = values["rule"]
    elif "rule" in values:
        print("--rule goes with --by rule only", file=sys.stderr)
        return 1
    if delegated:
        body["delegated"] = True
    if by == "owner" and not body.get("quote"):
        print("a record by owner needs a quote: give --quote", file=sys.stderr)
        return 1
    source = values.get("source") or _default_source()
    problem = context_core.source_problem(source)
    if problem:
        return wrong(problem)

    def guard(current):
        now = context_core.replay(current)
        if target not in now.open_questions and target not in now.needs_why:
            return "question %s is settled, dropped or replaced; it takes no answer" % target
        return None

    try:
        record = context_core.append(run, "answer", body, by=by, phase=values.get("phase"),
                                     source=source, about=[target], guard=guard)
    except context_core.Refused as error:
        print(error, file=sys.stderr)
        return 1
    print(record["id"])
    if target in context_core.replay(context_core.read(run)[0]).needs_why:
        print("question %s needs a why: answer again with --why" % target, file=sys.stderr)
    return 0


def run_command(argv):
    if argv and argv[0] == "answer":
        return answer(argv[1:])
    if not argv or argv[0] != "add":
        return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    return add(argv[1:])


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
