#!/usr/bin/env python3
"""context-record: write one record to the context log of a run.

    context-record add <type> --run <run folder> [--phase <phase>] [--by <by>]
                              [--source <kind>:<ref>] [--about <id>]... [--<field> <value>]...
                              [--body-file <file> | --body-file -]

A list field takes its option again for each item. A boolean field is a flag
(sets true) that may be followed by the word `true` or `false`. In a group field (`choice`) each sub-field option
(`--pro`, `--con`) binds to the `--choice` before it. The envelope options --run, --phase, --by,
--source and --about keep their names: a field of the same name (the `source` of a claim) is given
in a body file. The body file is one JSON object and is not combined with field options.

    context-record answer <question id> --run <run folder> --by owner|agent|rule
                          (--choice <label or letter> | --pick <label or letter or none>... | --other <text>)
                          [--why <text>] [--quote <text>]
                          [--rule <name>] [--delegated] [--phase <phase>] [--source <kind>:<ref>]

`answer` settles an open question, or one that needs a why. `--rule` is needed with `--by rule`;
`--delegated` writes the answer by agent. An owner answer that picks another label than the
recommended one with no `--why` is written and one line on standard error says it needs a why: the
note of the owner's answer from the Inbox (`note`) meets that need too, and `answer` takes no `--note`.

A multi-choice card (a question of the kind `multi`, written with `add question --kind multi`, a
`--detail` after each `--choice` and `--recommended-picks` once for each recommended label) is answered
with `--pick`, once for each ticked box (a label as written wins over a letter), or `--pick none`
alone, or `--other`; the answer holds `picks` in the order of the boxes, or `None of these` alone. Only
an answer by owner or a delegated answer settles a card, and a card needs no why. `--choice` goes with a
question of one pick, `--pick` with a card: the other is refused, exit 1, with nothing written.

    context-record check --run <run folder> [--settled] [--claims] [--change <change folder>]

`check` prints one line per finding and writes nothing: a line that does not parse, a torn last
line, a record that does not fit its type, an `about` id that names no record, a home path. With
`--settled` it also finds each open question, question that needs a why, second look and record
that waits by its type file. With `--claims` it also finds each claim whose source file changed
since its `read_at` commit (`git diff`, run in the current folder). With `--change` it also checks the
change folder against the log: a record id in a file, a critical behaviour that is no requirement
name of a spec, a section of `design.md` that is missing, out of order or after `## Slices` (only in a
design that holds `## Slices`), a name on a `Seam:` line of a slice block (a `### ` heading under
`## Slices`, outside a code fence) that is no row of the seam map, and a `decisions.md` that differs from the decisions print.
Exit 0 clean, 1 with findings, 2 a wrong call, no run folder or no change folder.

A `CONTEXT_NOW` or an `at` that is not in the form `YYYY-MM-DDTHH:MM:SSZ` is refused: exit 1, one line
that names it, nothing written.

An `event` of the kind `part` with a total below 2, a number outside 1 to the total, or a number above 1 with
no `after` is refused. A `critical` takes, beside the four criteria, a name that the test strategy document of the
repo lists under `## Criteria of a critical behaviour`, and then holds `criterion_from`; the type files hold these rules.

A card (`add question --kind multi`) is refused, exit 1 with nothing written, when it has a `pro`, a `con`, a
`recommended` or a `predicted`, no `recommended_picks`, a box labelled `None of these` in any case, a label with
a spaced dash, two boxes with one label, a pick that is no label, or `None of these` beside another label; a
`detail`, `recommended_picks` or `predicted_picks` on a question of another kind is refused too. The type file
of `question` holds these rules.

A question (`add question`) takes the answers of the four tests as `--test <key>=<yes|no>`, once for each of `new`,
`shape`, `weight` and `fork`, and `--topic <text>`, the part of the test `new` (the envelope option `--about` keeps its
meaning). It is refused, exit 1 with nothing written, with fewer than the four answers (each test with no answer is
named), a yes with no part, and a part whose test is not yes; the parts are named `topic`, `shows`, `cost`, `leads`.
`check` names no fault for a question of an older version of the type file, which holds no answer.

The other parts: `--shows-file <file>` (the part of `shape`: a file that holds one fenced block, which the record keeps
with its fence and no path; a file with no block or two exits 1, a path that names no file exits 2), `--cost <text>` (the
part of `weight`) and `--leads <text>` after a `--choice` (the part of `fork`, on each choice). `fork` is yes only on a
question of one pick: the kinds `multi` and `text` are refused for it.

A question whose normalized first line equals that of an open question of the run is refused, unless it replaces
that question (`--replaces <id>`).
A `status` `withdrawn` about a question that is still open (no answer, no `dropped`, not replaced) is refused,
exit 1 with nothing written and one line that names the question and says it is still open.
Prints the new id. Exit 0 done, 1 refused, 2 a wrong call or a missing folder.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402


wrong = context_core.wrong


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


def _default_source():
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    return "chat:%s" % session if session else "tool:context-record"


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
        if name == "test" and fields.get("tests", {}).get("type") == "answers":
            if i + 1 >= len(rest):
                return wrong("%s needs a value" % option)
            key, _, answer = rest[i + 1].partition("=")
            body.setdefault("tests", {})[key] = answer  # a key or an answer that does not exist is refused
            i += 2
            continue
        if name == "shows_file" and "shows" in fields:
            if i + 1 >= len(rest):
                return wrong("%s needs a value" % option)
            try:
                block, problem = context_core.shows_from_file(rest[i + 1])
            except (OSError, UnicodeDecodeError) as error:
                return wrong("cannot read %s: %s" % (rest[i + 1], getattr(error, "strerror", None) or error))
            if problem:
                print(problem, file=sys.stderr)
                return 1
            body["shows"] = block  # the block only: the record keeps no path of the file
            i += 2
            continue
        if name in ("run", "phase", "by", "source", "about", "body_file") or name in fields \
                or name in group_of:
            boolean = name in fields and fields[name].get("type") == "boolean"
            if boolean and name not in ("run", "phase", "by", "source", "about"):
                if i + 1 < len(rest) and rest[i + 1] in ("true", "false"):
                    body[name] = rest[i + 1] == "true"
                    i += 2
                else:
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
            elif fields[name].get("type") == "integer":
                # A value that is no whole number stays a string, which the check refuses.
                body[name] = int(value) if re.fullmatch(r"-?[0-9]+", value) else value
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
    refusal = context_core.widen_allowed(spec, body)
    if refusal:
        print(refusal, file=sys.stderr)
        return 1
    if source is None:
        source = _default_source()
    problem = context_core.source_problem(source)
    if problem:
        return wrong(problem)
    by = by or "agent"
    guard = None
    if type_name == "question" and isinstance(body.get("ask"), str):
        def guard(records):
            clash = context_core.same_first_line(records, body)
            return "an open question of this run has the same first line: %s" % clash if clash else None
    elif type_name == "status" and body.get("state") == "withdrawn" and about:
        def guard(records):
            open_now = context_core.replay(records).open_questions
            for target in about:
                if target in open_now:
                    return "question %s is still open: a withdrawal settles no question" % target
            return None
    if by == "owner" and "quote" in fields and not body.get("quote"):
        print("a record by owner needs a quote: give --quote", file=sys.stderr)
        return 1
    try:
        record = context_core.append(run, type_name, body, by=by, phase=phase,
                                     source=source, about=about, guard=guard, version=spec["version"])
    except context_core.Refused as error:
        print(error, file=sys.stderr)
        return 1
    print(record["id"])
    return 0


def _pick_label(question, choice):
    """The label a --choice names (a label as written, or a letter in the order of the choices), or None."""
    labels = context_core.group_labels(
        context_core.types()["question"]["fields"]["choice"], context_core.body_of(question).get("choice"))
    if choice in labels:
        return choice, labels
    if len(choice) == 1 and choice.isalpha():
        index = ord(choice.lower()) - ord("a")
        if index < len(labels):
            return labels[index], labels
    return None, labels


def _card_picks(question, picks):
    """The `picks` of an answer to a card in the order of its boxes, or the cause of the refusal.

    Each pick is a label as written, else `none` (the box for none), else a letter. `none` stands alone."""
    spec = context_core.types()["question"]["fields"]["choice"]
    none = spec["label_rules"]["reserved"]
    labels = context_core.group_labels(spec, context_core.body_of(question).get("choice"))
    chosen = set()
    for pick in picks:
        if pick in labels:
            chosen.add(pick)
        elif pick.lower() in ("none", none.lower()):
            chosen.add(none)
        else:
            label, _ = _pick_label(question, pick)
            if label is None:
                return None, "--pick %r is no label, no letter and not none of card %s; its labels are: %s" % (
                    pick, question["id"], "; ".join(repr(x) for x in labels))
            chosen.add(label)
    if none in chosen and len(chosen) > 1:
        return None, "--pick none (%r) stands alone: it goes beside no box" % none
    return ([none] if none in chosen else [x for x in labels if x in chosen]), None


def answer(argv):
    if not argv or argv[0].startswith("--"):
        return wrong("answer needs a question id")
    target, rest = argv[0], argv[1:]
    values, delegated, picks = {}, False, []
    names = ("run", "phase", "by", "source", "choice", "other", "why", "quote", "rule")
    i = 0
    while i < len(rest):
        option = rest[i]
        if option == "--delegated":
            delegated = True
            i += 1
        elif option == "--pick":
            if i + 1 >= len(rest):
                return wrong("%s needs a value" % option)
            picks.append(rest[i + 1])
            i += 2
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
    card = context_core.body_of(question).get("kind") == "multi"
    if card:
        if "choice" in values:
            print("card %s is a multi-choice card: answer with --pick, not --choice" % target, file=sys.stderr)
            return 1
        if not delegated and by != "owner":
            print("only an answer by the owner or a delegated answer settles card %s: give --by owner or "
                  "--delegated" % target, file=sys.stderr)
            return 1
        if bool(picks) == ("other" in values):
            print("give one of --pick and --other, not both and not neither", file=sys.stderr)
            return 1
    else:
        if picks:
            print("question %s is no multi-choice card: answer with --choice, not --pick" % target, file=sys.stderr)
            return 1
        if ("choice" in values) == ("other" in values):
            print("give one of --choice and --other, not both and not neither", file=sys.stderr)
            return 1
    body = {}
    if card and picks:
        body["picks"], problem = _card_picks(question, picks)
        if problem:
            print(problem, file=sys.stderr)
            return 1
    elif "choice" in values:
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


def _log_findings(run):
    found = []
    lines, clean = context_core.scan(run)
    if not lines:
        return found
    ids = {record["id"]: record for _, record, _ in lines
           if record is not None and isinstance(record.get("id"), str)}
    # An id of another run folder of the project resolves too.
    ids.update(context_core._project_records(run))
    last = lines[-1][0]
    for number, record, why in lines:
        if record is None:
            torn = number == last and not clean
            found.append("line %d: %s" % (number, "torn last line (%s)" % why if torn else why))
            continue
        ident = record.get("id") if isinstance(record.get("id"), str) else None
        label = "%s (line %d)" % (ident, number) if ident else "line %d" % number
        for problem in context_core.record_problems(run, record):
            found.append("%s: %s" % (label, problem))
        about = record.get("about")
        for target in about if isinstance(about, list) else []:
            if isinstance(target, str) and target not in ids:
                found.append("%s: about %s names no record of the project" % (label, target))
        if context_core.holds_home_path(record):
            found.append("%s: holds a home path" % label)
    return found


def _settled_findings(run):
    state = context_core.replay(context_core.read(run)[0])
    found = ["%s: open question" % x for x in state.open_questions]
    found += ["%s: question needs a why" % x for x in state.needs_why]
    found += ["%s: decision waits for a second look" % x for x in state.second_looks]
    found += ["%s: record waits for its answer record" % x for x in state.waiting]
    return found


_LINE_SUFFIX = re.compile(r":\d+(-\d+)?$")


def _claims_findings(run):
    records = context_core.read(run)[0]
    updated = set()
    for record in records:
        if record.get("type") == "claim":
            updated.update(x for x in record.get("about") or [] if isinstance(x, str))
    found = []
    for record in records:
        body = context_core.body_of(record)
        if record.get("type") != "claim" or record.get("id") in updated:
            continue
        source, read_at = body.get("source"), body.get("read_at")
        if not isinstance(source, str) or not isinstance(read_at, str) or not read_at:
            continue
        path = _LINE_SUFFIX.sub("", source.strip())
        if "://" in path or not path or " " in path:
            continue  # a URL or a command: git cannot tell whether it changed
        try:
            done = subprocess.run(["git", "diff", "--quiet", read_at, "--", path],
                                  capture_output=True, text=True)
        except OSError as error:
            found.append("%s: cannot run git: %s" % (record.get("id"), error))
            continue
        if done.returncode == 1:
            found.append("%s: source %s changed since %s" % (record.get("id"), source, read_at))
        elif done.returncode != 0:
            found.append("%s: cannot compare %s with %s: %s" % (
                record.get("id"), source, read_at, done.stderr.strip().splitlines()[-1]
                if done.stderr.strip() else "git failed"))
    return found


_RECORD_ID = re.compile(r"(?<![\w-])r-[2-7a-z]{12}(?![\w-])")
_SECTIONS = ["Seam map", "Interface sheet", "Libraries", "Docs", "Slices"]


def _text_of(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def _headings(text):
    """(line number, level, title) of each Markdown heading outside a code fence."""
    found, fence = [], None
    for number, line in enumerate(text.split("\n"), 1):
        mark = re.match(r"\s*(```+|~~~+)", line)
        if mark:
            if fence is None:
                fence = mark.group(1)[0]
            elif mark.group(1)[0] == fence:
                fence = None
            continue
        heading = re.match(r"(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if fence is None and heading:
            found.append((number, len(heading.group(1)), heading.group(2)))
    return found


def _id_findings(change):
    found = []
    for folder, _, names in sorted(os.walk(change)):
        for name in sorted(names):
            path = os.path.join(folder, name)
            text = _text_of(path)
            for number, line in enumerate((text or "").split("\n"), 1):
                for ident in _RECORD_ID.findall(line):
                    found.append("%s:%d: holds the record id %s" % (os.path.relpath(path, change), number, ident))
    return found


def _critical_findings(run, change):
    names = set()
    specs = os.path.join(change, "specs")
    for folder, _, files in sorted(os.walk(specs)):
        for name in files:
            if name == "spec.md":
                for line in (_text_of(os.path.join(folder, name)) or "").split("\n"):
                    heading = re.match(r"###\s+Requirement:\s*(.*?)\s*$", line)
                    if heading:
                        names.add(heading.group(1))
    records = context_core.read(run)[0]
    state = context_core.replay(records)
    found = []
    for record in records:
        if record.get("id") in state.critical:
            behaviour = context_core.body_of(record).get("behaviour")
            if isinstance(behaviour, str) and behaviour.strip() not in names:
                found.append("critical %s: behaviour \"%s\" is no requirement name of a spec of the change"
                             % (record["id"], behaviour.strip()))
    return found


def _design_findings(change):
    text = _text_of(os.path.join(change, "design.md"))
    if text is None:
        return []
    found = []
    heads = [(n, t) for n, level, t in _headings(text) if level == 2]
    slices = next((n for n, t in heads if t == "Slices"), None)
    if slices is None:
        return []  # a small change has no slices: none of the section checks apply, as in the old lint
    present = {}
    for number, title in heads:
        present.setdefault(title, number)
    for title in _SECTIONS:
        if title not in present:
            found.append("design.md: section ## %s is missing" % title)
    for number, title in heads:
        if number > slices:
            found.append("design.md:%d: section ## %s comes after ## Slices" % (number, title))
    before = [(n, t) for n, t in heads if t in _SECTIONS and n <= slices]
    top = -1
    for number, title in before:
        rank = _SECTIONS.index(title)
        if rank < top:
            earlier = _SECTIONS[top]
            found.append("design.md:%d: section ## %s is out of order: it comes after ## %s"
                         % (number, title, earlier))
        top = max(top, rank)
    found += _seam_findings(text)
    return found


def _seam_findings(text):
    lines = text.split("\n")
    heads = [(n, t) for n, level, t in _headings(text) if level == 2]
    start = next((n for n, t in heads if t == "Seam map"), None)
    if start is None:
        return []
    end = next((n for n, _ in heads if n > start), len(lines) + 1)
    parts = set()
    for line in lines[start:end - 1]:
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
        if cells and not re.fullmatch(r":?-+:?", cells[0]) and cells[0] != "Part":
            parts.add(cells[0])
    found = []
    in_slices, block, fence = False, False, None
    for number, line in enumerate(lines, 1):
        mark = re.match(r"\s*(```+|~~~+)", line)
        if mark:
            if fence is None:
                fence = mark.group(1)[0]
            elif mark.group(1)[0] == fence:
                fence = None
            continue
        if fence is not None:
            continue
        heading = re.match(r"(#{2,3})\s+(.*?)\s*#*\s*$", line)
        if heading and len(heading.group(1)) == 2:
            in_slices, block = heading.group(2) == "Slices", False
        elif heading and in_slices:
            block = True
        seam = re.match(r"\s*Seam:\s*(.*?)\s*$", line) if in_slices and block else None
        if not seam:
            continue
        for name in (x.strip() for x in seam.group(1).split(";")):
            if name and name not in parts:
                found.append("design.md:%d: seam name \"%s\" is no row of the seam map" % (number, name))
    return found


def _print_module():
    return context_core.load_command("print")


def _decisions_findings(run, change):
    path = os.path.join(change, "decisions.md")
    have = _text_of(path)
    if have is None:
        return ["decisions.md: missing or unreadable"]
    try:
        printed = _print_module().render_decisions(context_core.read(run)[0])
    except ValueError as error:
        return ["decisions.md: the print cannot be made: %s" % error]
    if have != printed:
        return ["decisions.md: differs from the decisions print; print it again"]
    return []


def _change_findings(run, change):
    return (_id_findings(change) + _critical_findings(run, change) + _design_findings(change)
            + _decisions_findings(run, change))


def check(argv):
    settled = claims = False
    run = change = None
    i = 0
    while i < len(argv):
        option = argv[i]
        if option == "--settled":
            settled = True
        elif option == "--claims":
            claims = True
        elif option in ("--run", "--change"):
            if i + 1 >= len(argv):
                return wrong("%s needs a value" % option)
            if option == "--run":
                run = argv[i + 1]
            else:
                change = argv[i + 1]
            i += 1
        else:
            return wrong("unknown option: %s" % option if option.startswith("--")
                         else "unexpected argument: %s" % option)
        i += 1
    if run is None:
        return wrong("--run is needed")
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    if change is not None and not os.path.isdir(change):
        return wrong("no change folder: %s" % change)
    found = _log_findings(run)
    if settled:
        found += _settled_findings(run)
    if claims:
        found += _claims_findings(run)
    if change is not None:
        found += _change_findings(run, change)
    for line in found:
        print(line)
    return 1 if found else 0


def run_command(argv):
    if argv and argv[0] == "answer":
        return answer(argv[1:])
    if argv and argv[0] == "check":
        return check(argv[1:])
    if not argv or argv[0] != "add":
        return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    return add(argv[1:])


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
