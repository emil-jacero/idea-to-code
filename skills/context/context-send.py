#!/usr/bin/env python3
"""context-send: build, send and record each message of a run to its owner.

    context-send ask --run <run folder> [--file <JSON file> | --file -]
                     [--intro-file <text file>] [--print] [--reply-to <message id>] [--attach <file>]...
                     [--pull <ref>]...
    context-send stage <stage name> --run <run folder> [--slice S<n>] [--file <text file>] [--print]
                     [--reply-to <message id>] [--attach <file>]... [--pull <ref>]...
    context-send say --run <run folder> --file <text file> [--print] [--reply-to <message id>]
                     [--attach <file>]... [--pull <ref>]... [--done <message id>/<key>]...
                     [--supersedes <message id>/<key>]...
    context-send slice S<n> --run <run folder> [--print]

ask writes one `question` record for each item of the file (a JSON list of objects with the fields of a
`question` record), then sends every open question of the run that has no status `sent` as one message to
the thread of the newest `event` of the kind `thread`: one block each, in the form of `context-print cards`,
under the idempotency key that `context-print cards` gives for the same questions. For each question sent it
writes one `status` `sent` with `<message id>/<key>` in `ref`. `--file -` reads standard input; with no
`--file` it writes no question and sends what waits, and with nothing waiting it prints nothing.

Each item holds `tests`, an object with the keys `new`, `shape`, `weight` and `fork`, each `yes` or `no`, and `topic`
for a yes for `new`. A round with an item that the checks of a question refuse (an item with no `tests` among them)
exits 1 before it writes or sends, with `item <n>:` and the test and part on standard error. A question with a yes goes
out as a section above its block (`context_cards.render_card`). An item may also hold `shows_file` (the path of a
file of one fenced block, kept as `shows` with no path; a path that names no file exits 2), `cost`, and `leads` on
each choice. The round goes out as one message: the sections first, then the heading `### Quick questions` with the
other blocks (`context_cards.render_round`).

With `--intro-file` the text of that file stands in the body before the first block; the words before the
cards are not checked for a home path, the blocks are. A round is not sent, and
no `status` `sent` is written, in three cases that exit 0: `global.plannotator` is off (the round is printed
in the lettered chat form of `context-print cards --chat`, and a run with no thread is no refusal), the shell
names no session (no CLAUDE_CODE_SESSION_ID), and `--print`. In the last two the body of the Inbox message
is printed on standard output and `idempotency_key: <key>` on standard error. A send that Plannotator refused
or that could not run writes its cause on standard error, prints the round in the chat form on standard
output and exits 1; the questions stay,
so that `ask` with no `--file` sends the same round under the same key. A send that Plannotator names as a
replay writes no second `status` for a question that holds one.

For each message sent it prints one line: the word, the message id, then the id of each question written
and of each `status` `sent` written; a `status` `withdrawn` that a send writes prints no id. The program that sends is the value of CONTEXT_PLANNOTATOR, split as a shell
splits it, else `plannotator`; it runs as a list of arguments with no shell (`inbox call --session <session> send_message -`, the session
being the value of CLAUDE_CODE_SESSION_ID, which the command names on every call), and the message goes to
it as JSON on standard input.

say sends the text of the file, unchanged, as the body of one message to the thread of the run (or to
`--reply-to`), with each `--attach` and each `--pull`. `--done <message id>/<key>` and `--supersedes <message id>/<key>`, each as
often as needed, reach Plannotator as the lists `done` and `supersedes` of the message, in the order given
(only `say` takes them); the command adds to `supersedes`, in every message it sends, the card `<message id>/<key>`
of each question that holds a `status` `sent` with a card and no `status` `withdrawn`, and that was dropped or
answered outside the Inbox (an `answer` whose source does not start with `inbox:`), and after a send that
Plannotator took it writes one `status` `withdrawn` for each, with the card in `ref`. A refusal with the code
`invalid_supersedes` sends the message again with no list, with one line on standard error and, for the cards
the command named, a `status` `withdrawn` whose `ref` is `refused: <card>`. An item of `ask` whose `replaces`
names a question with such a card gets the line `Replaces: <card>` in its block, and the replaced question gets
the `status` `withdrawn` after the send. With neither list the message holds neither key. It writes no other
record and carries no idempotency key, and prints one line: the word `say` and the message id. With `global.plannotator` off (a run with no thread
is no refusal), with `--print`, or in a shell that names no session, it prints the text on standard output,
calls no program and exits 0. A run with no thread and the switch on is refused with exit 1; a send that
Plannotator refused or that could not run exits 1, with the words of the failure on standard error and
nothing on standard output.

slice sends the summary of a finished slice. It reads `slices/S<n>.md` in the change folder of the run
(`openspec/changes/<name of the run folder>/` in the checkout of the working folder) and the slices of the
change with `context_slices.read`, and checks in this order: a name that is no slice of the change (exit 1, the
slices of the change named on standard error), a slice with an open box in its section of `tasks.md` (exit 1, the
slice is not finished), a missing summary file (exit 1, the file named), a summary that breaks a limit (exit 1, one
line on standard error for each cause with its count, nothing sent: more than 250 words of prose, more than one
diagram, more than one snippet, a snippet of more than 15 lines, or no line that starts with `Departures:`). A name that is not `S` and a whole
number from 1 exits 2 with the form `S<n>` named. The checks run with `--print` too. The message holds, in this
order, a first line in bold that names the slice and says that nothing is asked, the slice diagram, the text of
the summary file,
and the progress line `S<n> of <total> done \u00b7 <done>/<all> tasks` (`<done>/<all>` count the boxes of the
whole of `tasks.md`). The slice diagram is one Mermaid flowchart from left to right (`context_slices.diagram`),
one box `S<n>: <title>` for each slice of the `## Slices` section of `design.md`, in the colours of the diagram of
the stages: a slice with every box ticked is marked done (green), the slice of the message is marked current
(yellow) in place of done, the others carry no mark. A change whose design holds no `## Slices` section (or no
design) has each section `## <n>.` of `tasks.md` as a slice, and its message holds no diagram. It goes to the thread of the run, with an idempotency key made from the name of the run, the
slice and the text of the summary, so that a second run with the same summary posts no second message; it
prints one line, the word `slice` and the message id. With `global.plannotator` off, with `--print`, or in a
shell that names no session, it prints the body on standard output, calls no program and exits 0. A run with no
thread and the switch on is refused with exit 1; a send that Plannotator refused or that could not run exits 1,
with the words of the failure on standard error and nothing on standard output. It writes no record but the status withdrawn of each card that it names in supersedes.

stage writes one `stage` record with the name, in the phase of the newest `started` event of the run, by
`agent`, with the source `tool:context-send` and the session of CLAUDE_CODE_SESSION_ID when the shell names
one. A name that the phase does not hold, matched as written, exits 2 with the stages of the phase on standard
error and writes nothing; a run with no `started` event exits 1. At a stage that the map OPENERS names
(in the Idea phase Product design, Architecture design, Program design and Slices and tests; Intake in
Build; Mechanical checks in Verify; Final review in Ship) it then sends one opener to the thread of the
run: a Mermaid diagram of the stages of the phase in order, the stages before the named one marked as done
and the named one as current (the opener of a build, where the design of the change holds a `## Slices` section,
draws the slice diagram in place of the stages, with the finished slices marked done and none as current); at
Architecture design, Program design and Slices and tests then the list of what
the level before settled since the newest `stage` record `Intake` of the Idea phase (the heading `### Settled at <level before>` and one
line for each decision and each answered question of its scope, or the sentence that nothing new was settled, or past
twelve lines the count with the list in `openers/<stage name in kebab form>.md` under the run folder, attached) and
the fixed sentence of the level; then the text of `--file` when given. An opener stops nothing. At any other
stage, with `global.plannotator` on, a session in the shell, a thread of the run and no `--print`, it
replaces the checklist of the thread with the list that the command builds, with `inbox call --session
<session> steps -` and one JSON object on standard input that holds `thread_id` and `steps`, and no
message; a refused or failed update writes one line on standard error and the call still exits 0. It prints `stage <message id> <record id>`, or `stage <record id>` where
nothing was sent. With `global.plannotator` off it prints one line of the stage names with the current one
in square brackets, at a design level that lists then the same list or sentence, the fixed sentence and the text of
`--file` (the whole list, whatever its length, and no file), then its line `stage <record id>`; with `--print` or in a shell that names no session it
prints the body of the message, then its line `stage <record id>`; a stage with no opener prints its line
alone. A run with no thread and the switch on is
refused with exit 1 after the record is written; a send that failed exits 1 with the record kept, its cause on standard error and
nothing else on standard output.

`--slice S<n>` of stage (the letter S and a whole number from 1) writes the slice into the `stage` record,
so that the log says which slice a stage of the build works on; another form exits 2 naming the form `S<n>`
and writes nothing.

Every message that the command sends carries the list `steps`, the checklist of the thread, built at the
send from the log and from the change folder `openspec/changes/<name of the run folder>/` of the checkout of
the working folder: the steps `Idea`, `Build`, `Verify` and `Ship`, each `doing` from its newest `started`
event and `done` from the `ended` event after it, else `todo`. From the first `stage` record of the build,
one step `Build: S<n>` for each slice of `design.md` takes the place of `Build`: `done` when every box of its
section of `tasks.md` is ticked, else `doing` when the newest `stage` record names it, else `todo`. A list
past twelve steps is folded, each fold only while the list still passes twelve: `Verify` and `Ship` into
`Verify and ship`; each run of two or more done slices in a row into one step `Build: S<first> to
S<last>`, with the progress line `S<n> of <total> done · <done>/<all> tasks` in the note of the last such
step; the open slices furthest ahead into one last step of that form. The slice in work and the open slice
right after it keep a step of their own, and a list that still passes twelve after the five folds (the two
folds of the parts, then these three) is built as it is. With no change folder, or a file of it that does not
parse, the list holds the steps of the phases alone. In a run cut into parts (a `part` event in the log) the
list holds one step `Part <n>: <name of the change>`, `done`, for each part that ended (an `ended` event of
`ship` after the first `part` event), then the steps above for the part in work, from the records after the
newest such `ended` event, then one step `Part <n>`, `todo`, for each part to come, up to the `of` of the newest
`part` event. Past twelve steps the parts that ended fold first into `Parts <first> to <last>`, then the parts to
come into one step of that form, then the slices as above; one part alone never folds. A message that the
command prints carries no checklist. When Plannotator refuses a message that carries the list with the code
`validation_error`, or with the code `invalid_arguments` and a message that holds `steps:` (its failure line is
`<code>: <message>` on standard error), the message goes again with no list; when Plannotator refuses a message
that carries `supersedes` with the code `invalid_supersedes` (the person ticked a card that the message
withdraws), the message goes again with no `supersedes`, after the fallback of the list. When Plannotator takes
the last send, one line on standard error for each fallback says that the checklist was refused, or names the
refs not withdrawn, and the message counts as sent; when it refuses the last send too, the send has failed, with
the error of the last call on standard error and no such line. A refusal with another code is not sent again.
After a send that was taken, the command writes a `status` `withdrawn` with `refused: <card>` for each card that
it named itself in a `supersedes` that Plannotator refused.

Exit 0 when the message was sent or nothing waited, 1 when the command refused or the send failed (an item
that the checks refuse, a run with no thread, a send that Plannotator refused or that could not run), and 2
for a wrong call, a missing file or folder, or a file that is no JSON list.
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_cards  # noqa: E402
import context_core  # noqa: E402
import context_key  # noqa: E402
import context_slices  # noqa: E402

wrong = context_core.wrong
SOURCE = "tool:context-send"
WORDS = ("ask", "stage", "say", "slice")
PHASES = (("idea", "Idea"), ("build", "Build"), ("verify", "Verify"), ("ship", "Ship"))
LIMIT_OF_STEPS = 12  # the limit of Plannotator for the steps of a thread
SLICE_FORM = re.compile(r"S[1-9][0-9]*\Z")
OPENERS = {
    "idea": ("Product design", "Architecture design", "Program design", "Slices and tests"),
    "build": ("Intake",),
    "verify": ("Mechanical checks",),
    "ship": ("Final review",),
}
# The design levels whose opener lists what the level before settled: the level before, the scope of its
# decisions and questions in the log, and the fixed sentence on what the level settles.
SETTLED = {
    "Architecture design": ("Product design", "product",
                            "Architecture design settles the parts of the change and the seam that the tests "
                            "of each part go through."),
    "Program design": ("Architecture design", "architecture",
                       "Program design settles what a caller of each part types and gets: the interfaces, "
                       "the errors, the libraries and the names."),
    "Slices and tests": ("Program design", "program-design",
                         "Slices and tests settles the cut of the change into slices, the tests of each slice "
                         "and what the docs must learn."),
}
LIMIT_OF_LINES = 12  # a list past this many lines goes into an attached file
CUT = 160  # the characters of a pick or an answer that a line of the list keeps


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(wrong("%s: %s" % (self.prog, message)))


def _slice(value):
    if not SLICE_FORM.match(value):
        raise argparse.ArgumentTypeError("%r is not a slice: the form is S<n>, the letter S and a whole "
                                         "number from 1" % value)
    return value


def _parser(word):
    parser = Parser(prog="context-send %s" % word, add_help=False)
    if word == "stage":
        parser.add_argument("name")
        parser.add_argument("--slice", type=_slice)
    if word == "slice":
        parser.add_argument("name", type=_slice)
        parser.add_argument("--run", required=True)
        parser.add_argument("--print", action="store_true")
        return parser
    parser.add_argument("--run", required=True)
    parser.add_argument("--file")
    parser.add_argument("--intro-file")
    parser.add_argument("--print", action="store_true")
    parser.add_argument("--reply-to")
    parser.add_argument("--attach", action="append", default=[])
    parser.add_argument("--pull", action="append", default=[])
    if word == "say":
        parser.add_argument("--done", action="append", default=[])
        parser.add_argument("--supersedes", action="append", default=[])
    return parser


def _program():
    """The words of the program that takes the place of `plannotator`: CONTEXT_PLANNOTATOR split as a shell
    splits it, else `plannotator`. An empty value counts as not set."""
    value = os.environ.get("CONTEXT_PLANNOTATOR", "")
    words = shlex.split(value) if value.strip() else []
    return words or ["plannotator"]


def _thread_of(records):
    """The thread that the newest `event` of the kind `thread` names, or None."""
    thread = None
    for r in records:
        body = context_core.body_of(r)
        if r.get("type") == "event" and body.get("kind") == "thread" and body.get("thread"):
            thread = body["thread"]
    return thread


def _items(path):
    """The items of the file of a round, `(items, None)`, or `(None, why)` for a file that cannot be read or
    is no JSON list of objects."""
    try:
        if path == "-":
            text = sys.stdin.read()
        else:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
    except OSError as error:
        return None, "cannot read %s: %s" % (path, error.strerror or error)
    try:
        items = json.loads(text)
    except ValueError as error:
        return None, "%s is no JSON: %s" % (path, error)
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        return None, "%s is no JSON list of objects" % path
    return items, None


def _read_shows_files(items):
    """The items with each `shows_file` replaced by `shows`, the fenced block of the file with its fence (the
    record keeps no path): `(items, None, 0)`; `(None, why, 2)` for a file that cannot be read, and
    `(None, why, 1)` for a file that does not hold one fenced block, each naming its item."""
    found = []
    for number, item in enumerate(items, 1):
        item = dict(item)
        if "shows_file" in item:
            path = item.pop("shows_file")
            if not isinstance(path, str) or not path:
                return None, "item %d: shows_file must be the path of a file" % number, 1
            try:
                block, problem = context_core.shows_from_file(path)
            except (OSError, UnicodeDecodeError) as error:
                return None, "item %d: cannot read %s: %s" % (
                    number, path, getattr(error, "strerror", None) or error), 2
            if problem:
                return None, "item %d: %s" % (number, problem), 1
            item["shows"] = block
        found.append(item)
    return found, None, 0


def _problems(run, items):
    """The checks of `context-record add question` on every item, before a write: the problems, each naming
    its item, or an empty list."""
    spec = context_core.types()["question"]
    phase = context_core._newest_started_step(run)
    records = context_core.read(run)[0]
    open_ids = set(context_core.replay(records).open_questions)
    taken = {}  # first-line key -> the id of the open question, or the item, that holds it
    for record in records:
        if record.get("id") in open_ids:
            taken.setdefault(context_core.first_line_key(context_core.body_of(record).get("ask", "")),
                             record["id"])
    found = []
    for number, item in enumerate(items, 1):
        body = dict(item)
        refusal = context_core.widen_allowed(spec, body)
        if refusal:
            found.append("item %d: %s" % (number, refusal))
            continue
        problems = context_core._check(spec, run, body, "agent", phase, SOURCE, [])
        found += ["item %d: %s" % (number, p) for p in problems]
        if isinstance(body.get("ask"), str):
            key = context_core.first_line_key(body["ask"])
            if key in taken and body.get("replaces") != taken[key]:
                found.append("item %d: an open question of this run has the same first line: %s"
                             % (number, taken[key]))
            taken.setdefault(key, "item %d" % number)
    return found


def _write_question(run, item):
    """Write one item as a `question` record, as `context-record add question` writes it. Returns its id, or
    raises Refused."""
    spec = context_core.types()["question"]
    body = dict(item)
    refusal = context_core.widen_allowed(spec, body)
    if refusal:
        raise context_core.Refused(refusal)
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")

    def guard(records):
        clash = context_core.same_first_line(records, body)
        return "an open question of this run has the same first line: %s" % clash if clash else None

    record = context_core.append(run, "question", body, by="agent", version=spec["version"],
                                 source="chat:%s" % session if session else SOURCE, guard=guard)
    return record["id"]


def _phase_states(records):
    """The state of each phase from the `started` and `ended` events of its step, in the order of the log:
    `doing` from a `started` event, `done` from the `ended` event that follows it, else `todo`."""
    states = {key: "todo" for key, _ in PHASES}
    for r in records:
        body = context_core.body_of(r)
        if r.get("type") == "event" and body.get("step") in states and body.get("kind") in ("started", "ended"):
            states[body["step"]] = "doing" if body["kind"] == "started" else "done"
    return states


def _parts(records):
    """The parts of a cut run: `(cut, done, of)`. `cut` is the index of the first record of the part in work
    (0 for a run with no `part` event or with no part ended), `done` the names of the parts that ended, in
    order (an `ended` event of `ship` after the first `part` event ends a part), `of` the count of parts of
    the newest `part` event (0 for a run with no `part` event). The name of an ended part is the newest
    `rename` of the log at its end, else the `after` of the next `part` event, else None."""
    cut, done, of, seen, name, after = 0, [], 0, False, None, {}
    for at, r in enumerate(records):
        if r.get("type") != "event":
            continue
        body = context_core.body_of(r)
        kind = body.get("kind")
        if kind == "rename" and isinstance(body.get("name"), str):
            name = body["name"]
        elif kind == "part":
            seen = True
            if isinstance(body.get("of"), int):
                of = body["of"]
            if isinstance(body.get("number"), int) and isinstance(body.get("after"), str):
                after[body["number"] - 1] = body["after"]
        elif kind == "ended" and body.get("step") == "ship" and seen:
            done.append(name)
            cut = at + 1
    return cut, [n or after.get(i + 1) for i, n in enumerate(done)], of


def _fold_parts(done, todo, others):
    """The steps of the parts before and after the part in work, `done` and `todo` the lists of `(first, last,
    name)`, folded while the list with the `others` steps passes twelve: first the parts that ended, then the
    parts to come, a fold only of two or more parts."""
    def fold(parts):
        if len(parts) > 1:
            return [(parts[0][0], parts[-1][1], None)]
        return parts
    if len(done) + len(todo) + others > LIMIT_OF_STEPS:
        done = fold(done)
    if len(done) + len(todo) + others > LIMIT_OF_STEPS:
        todo = fold(todo)
    return done, todo


def _part_step(part, status):
    first, last, name = part
    if first != last:
        return {"step": "Parts %d to %d" % (first, last), "status": status}
    return {"step": "Part %d: %s" % (first, name) if name else "Part %d" % first, "status": status}


def _slice_name(first, last):
    return "Build: S%d" % first if first == last else "Build: S%d to S%d" % (first, last)


def _fold(entries, progress):
    """Fold the entries `[first, last, status, note]` of the slices until the list, with the `fixed` steps
    of the phases around it, holds no more than twelve steps, each fold only while it is over: each run of
    two or more done slices in a row, wherever it stands, then the open slices furthest ahead. The slice in
    work and the open slice right after it keep a step of their own. `progress["line"](last)` gives the
    note of the last step of done slices."""
    entries = [list(e) for e in entries]

    def merge(start, stop, status):
        entries[start:stop] = [[entries[start][0], entries[stop - 1][1], status, None]]

    def over():
        return len(entries) + progress["fixed"] - LIMIT_OF_STEPS

    last_merged, at = None, 0
    while at < len(entries) and over() > 0:
        stop = at
        while stop < len(entries) and entries[stop][2] == "done":
            stop += 1
        if stop - at > 1:
            merge(at, stop, "done")
            last_merged = entries[at]
            at += 1
        else:
            at = max(stop, at + 1)
    if last_merged is not None:
        last_merged[3] = progress["line"](last_merged[1])
    if over() > 0:  # the open slices furthest ahead, never the slice in work or the open slice after it
        tail = len(entries)
        while tail > 0 and entries[tail - 1][2] == "todo":
            tail -= 1
        if tail > 0 and entries[tail - 1][2] == "doing":
            tail += 1
        take = min(over() + 1, len(entries) - tail)
        if take > 1:
            merge(len(entries) - take, len(entries), "todo")
    return entries


def _checklist(run, records):
    """The checklist of the thread of the run, the list of the objects `{step, status[, note]}` that goes
    into every message: the phases from the events of the log and, from the first `stage` record of the
    build, one step for each slice of the change folder of the run in the checkout of the working folder,
    folded to twelve steps. In a cut run, one step for each part that ended comes first and one for each
    part to come last, and only the records after the newest `ended` event of `ship` count for the part in
    work; the parts fold before the slices."""
    cut, ended, of = _parts(records)
    first = len(ended) + 1
    done = [(n + 1, n + 1, name) for n, name in enumerate(ended)]
    todo = [(n, n, None) for n in range(first + 1, of + 1)]
    records = records[cut:]
    states = _phase_states(records)
    by_id = {r.get("id"): r for r in records}
    stages = [by_id[ident] for ident in context_core.replay(records).stages]
    found = None
    if any(r.get("phase") == "build" for r in stages):
        root = context_key._checkout_root(os.getcwd()) or os.getcwd()
        found = context_slices.read(os.path.join(root, "openspec", "changes",
                                            os.path.basename(os.path.normpath(run))))
    if found is None:
        done, todo = _fold_parts(done, todo, len(PHASES))
        return ([_part_step(p, "done") for p in done]
                + [{"step": name, "status": states[key]} for key, name in PHASES]
                + [_part_step(p, "todo") for p in todo])
    numbers, boxes = found
    current = context_core.body_of(stages[-1]).get("slice") if stages else None
    entries = []
    for number in numbers:
        ticked, count = boxes.get(number, (0, 0))
        if count and ticked == count:
            status = "done"
        else:
            status = "doing" if current == "S%d" % number else "todo"
        entries.append([number, number, status, None])
    every = [boxes.get(n, (0, 0)) for n in numbers]
    finished = [n for n, e in zip(numbers, entries) if e[2] == "done"]
    done, todo = _fold_parts(done, todo, len(entries) + 3)
    fixed = 3 + len(done) + len(todo)  # Idea, Verify, Ship, and the steps of the parts
    both = len(entries) + fixed > LIMIT_OF_STEPS  # `Verify` and `Ship` fold first
    if both:
        fixed -= 1
    progress = {"fixed": fixed, "line": lambda last: "S%d of %d done \u00b7 %d/%d tasks" % (
        max(finished) if finished else last, len(numbers), sum(t for t, _ in every), sum(a for _, a in every))}
    steps = [_part_step(p, "done") for p in done] + [{"step": "Idea", "status": states["idea"]}]
    for first, last, status, note in _fold(entries, progress):
        step = {"step": _slice_name(first, last), "status": status}
        if note:
            step["note"] = note
        steps.append(step)
    if both:
        if states["ship"] == "done":
            state = "done"
        else:
            state = "doing" if "todo" != states["verify"] or states["ship"] == "doing" else "todo"
        steps.append({"step": "Verify and ship", "status": state})
    else:
        steps += [{"step": "Verify", "status": states["verify"]}, {"step": "Ship", "status": states["ship"]}]
    return steps + [_part_step(p, "todo") for p in todo]


def _code_of(why):
    """The code of a failure line `<code>: <message>`, or None."""
    first = why.splitlines()[0] if why else ""
    return first.split(":", 1)[0].strip() if ":" in first else None


def _cards(records):
    """What the log says of the cards of the questions: `{question id: (card, withdrawn, settled)}` for each
    question with a card of the thread of the run (the newest thread that an `event` of the kind `thread` names; a
    card that was sent while an older thread was linked is no card of it), the `ref` `<message id>/<key>` of its
    newest `status` `sent`. `withdrawn`
    is true when a `status` `withdrawn` names the question; `settled` is true when the question was dropped
    (a `status` `dropped`) or its newest `answer` came from outside the Inbox (a source that does not start with
    `inbox:`)."""
    cards, withdrawn, dropped, answered = {}, set(), set(), {}
    current = None  # the thread that was linked when a card was sent
    for record in records:
        kind, body = record.get("type"), context_core.body_of(record)
        if kind == "event" and body.get("kind") == "thread" and body.get("thread"):
            current = body["thread"]
        for target in record.get("about") or []:
            if kind == "status" and body.get("state") == "sent" and "/" in str(body.get("ref") or ""):
                cards[target] = (body["ref"], current)
            elif kind == "status" and body.get("state") == "withdrawn":
                withdrawn.add(target)
            elif kind == "status" and body.get("state") == "dropped":
                dropped.add(target)
            elif kind == "answer":
                answered[target] = str(record.get("source") or "")
    thread = _thread_of(records)
    return {q: (card, q in withdrawn, q in dropped or (q in answered and not answered[q].startswith("inbox:")))
            for q, (card, sent_in) in cards.items() if sent_in == thread}


def _due(records, skip=()):
    """The `(question id, card)` of each question that was settled outside the Inbox or dropped, that holds a card
    of the thread and no `status` `withdrawn`, in log order, but for the ids in `skip`."""
    held = _cards(records)
    order = [r["id"] for r in records if r.get("type") == "question" and r.get("id") in held]
    return [(q, held[q][0]) for q in order if held[q][2] and not held[q][1] and q not in skip]


def _replaced_cards(records, waiting):
    """The question that each waiting question replaces, `{question id: (replaced question id, card)}`, for a
    replaced question that holds a card of the thread and no `status` `withdrawn`."""
    held = _cards(records)
    found = {}
    for question in waiting:
        target = context_core.body_of(question).get("replaces")
        if target in held and not held[target][1]:
            found[question["id"]] = (target, held[target][0])
    return found


def _withdraw(run, pairs, ref=None):
    """Write one `status` `withdrawn` for each `(question id, card)`, with the card in `ref` (`refused: <card>` when
    `ref` says so), once for a question that holds one."""
    seen = {q for q, (_, gone, _) in _cards(context_core.read(run)[0]).items() if gone}
    for question, card in pairs:
        if question in seen:
            continue
        seen.add(question)
        context_core.append(run, "status", {"state": "withdrawn", "ref": ref % card if ref else card}, by="tool",
                            source=SOURCE, about=[question])


def _list_refused(why):
    """True when the failure line refuses the list `steps`: the code `validation_error`, or the code
    `invalid_arguments` with a message that holds the field prefix `steps:` (the refusal of the inbox call command)."""
    code = _code_of(why)
    if code == "validation_error":
        return True
    if code != "invalid_arguments":
        return False
    return "steps:" in why.splitlines()[0].split(":", 1)[1]


def _send(command, message, run, replaced=()):
    """Run the program with `inbox call --session <session> send_message -` and the message, with the
    checklist of the run as its list `steps` and the cards that the command withdraws in its list `supersedes`
    (after the ids of the caller), on standard input. Neither the checklist nor the refs of `supersedes` stop a
    message. When Plannotator refuses the message with the code `validation_error`, or with the code
    `invalid_arguments` and a message that holds `steps:`, the message goes again with no list; this comes
    first. When it refuses the message with the code `invalid_supersedes` (a card that the person ticked and did
    not send is never replaced), the message goes again with no `supersedes`, the rest unchanged. When a send is
    taken after such a fallback, one line on standard error for each says what was dropped, and the message
    counts as sent; when no send is taken, the send has failed with the error of the last call and no such
    line. A refusal with another code is not sent again. After a send that was taken the command writes a
    `status` `withdrawn` for each card it named (`refused: <card>` in `ref` when the list was refused) and for
    each pair `(question id, card)` of `replaced`, the questions whose cards the blocks of the message name in
    `Replaces:`. Returns `(result, None)` or `(None, why)`."""
    records = context_core.read(run)[0]
    due = _due(records, skip={q for q, _ in replaced})
    asked = list(message.get("supersedes") or [])
    named = asked + [card for _, card in due if card not in asked]
    message = dict(message, steps=_checklist(run, records))
    if named:
        message["supersedes"] = named
    notes = []
    for _ in range(3):
        refs = message.get("supersedes")
        result, why = _call(command, "send_message", message)
        if not why:
            break
        refusal = why.splitlines()[0]
        if "steps" in message and _list_refused(why):
            message.pop("steps")
            notes.append("the checklist was refused by Plannotator (%s); the message goes with no checklist"
                         % refusal)
        elif refs and _code_of(why) == "invalid_supersedes":
            message.pop("supersedes")
            notes.append("the supersedes refs %s were not withdrawn: Plannotator refused them (%s); the "
                         "message goes with no supersedes" % (", ".join(refs), refusal))
        else:
            break
    if not why:
        for note in notes:
            print(note, file=sys.stderr)
        _withdraw(run, due, None if "supersedes" in message or not named else "refused: %s")
        _withdraw(run, list(replaced))
    return result, why


def _update_steps(command, run, thread):
    """Replace the checklist of the thread with the list of the log as it stands, with the call
    `inbox call --session <session> steps -` and no message. A refused or failed update writes one line on
    standard error and stops nothing."""
    update = {"thread_id": thread, "steps": _checklist(run, context_core.read(run)[0])}
    _, why = _call(command, "steps", update, answer=False)
    if why:
        print("the checklist of the thread was not updated, Plannotator refused or failed: %s"
              % why.splitlines()[0], file=sys.stderr)


def _call(command, action, message, answer=True):
    session = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    try:
        done = subprocess.run(command + ["inbox", "call", "--session", session, action, "-"],
                              input=json.dumps(message), capture_output=True, text=True)
    except OSError as error:
        return None, "cannot run %s: %s" % (command[0], error.strerror or error)
    if done.returncode != 0:
        return None, done.stderr.strip() or "%s exited %d" % (command[0], done.returncode)
    if not answer:
        return None, None
    try:
        result = json.loads(done.stdout)
    except ValueError:
        return None, "the answer of %s is no JSON" % command[0]
    if not isinstance(result, dict) or not isinstance(result.get("message_id"), str):
        return None, "the answer of %s names no message" % command[0]
    return result, None


def _card_ids(result, waiting):
    """The card id `<message id>/<key>` of each waiting question, by the order of the blocks, else by the
    first line of the prompt; None for a question that the result does not name."""
    entries = [e for e in result.get("questions") or [] if isinstance(e, dict) and e.get("key")]
    if len(entries) == len(waiting):
        return ["%s/%s" % (result["message_id"], e["key"]) for e in entries]
    by_line = {context_core.first_line_key(e.get("prompt", "")): e["key"] for e in entries}
    found = []
    for q in waiting:
        key = by_line.get(context_core.first_line_key(context_core.body_of(q).get("ask", "")))
        found.append("%s/%s" % (result["message_id"], key) if key else None)
    return found


def _intro(path):
    """The text of the file of `--intro-file`, `(text, None)`, or `(None, why)` for a file that cannot be read."""
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().strip(), None
    except (OSError, UnicodeDecodeError) as error:
        return None, "cannot read %s: %s" % (path, getattr(error, "strerror", None) or error)


def ask(args):
    run = args.run
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    items = []
    if args.file is not None:
        items, why = _items(args.file)
        if why:
            return wrong(why)
    intro = ""
    if args.intro_file is not None:
        intro, why = _intro(args.intro_file)
        if why:
            return wrong(why)
    items, why, code = _read_shows_files(items)
    if why:
        print(why, file=sys.stderr)
        return code
    problems = _problems(run, items)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    records = context_core.read(run)[0]
    thread = _thread_of(records)
    switch_on = context_key.plannotator_on(os.getcwd())
    prints = args.print or not os.environ.get("CLAUDE_CODE_SESSION_ID")
    if thread is None and switch_on and not prints:
        print("the run has no thread: link one with `context-record add event --kind thread` first",
              file=sys.stderr)
        return 1
    written = []
    for item in items:
        try:
            written.append(_write_question(run, item))
        except context_core.Refused as error:
            print(error, file=sys.stderr)
            return 1
    records = context_core.read(run)[0]
    waiting = context_cards.unsent_questions(records)
    if not waiting:
        return 0
    replaced = _replaced_cards(records, waiting)
    cards = context_cards.render_round(waiting, replaced={q: card for q, (_, card) in replaced.items()})
    chat = context_cards.render_round(waiting, chat=True)
    body = "%s\n\n%s" % (intro, cards) if intro else cards
    key = context_cards.round_key(waiting)
    if context_core.holds_home_path(cards) or context_core.holds_home_path(chat):
        print("the message would hold a home path", file=sys.stderr)
        return 1
    if not switch_on:
        sys.stdout.write("%s\n\n%s" % (intro, chat) if intro else chat)
        return 0
    if prints:
        sys.stdout.write(body)
        print("idempotency_key: %s" % key, file=sys.stderr)
        return 0
    message = {"body": body, "reply_to": args.reply_to or thread, "idempotency_key": key}
    if args.attach:
        message["attachments"] = list(args.attach)
    if args.pull:
        message["pulls"] = list(args.pull)
    result, why = _send(_program(), message, run, list(replaced.values()))
    if why:
        print(why, file=sys.stderr)
        sys.stdout.write("%s\n\n%s" % (intro, chat) if intro else chat)
        return 1
    held = context_core.read(run)[0]
    statuses, unnamed = [], 0
    shown = context_cards.in_round_order(waiting)  # the cards stand in the order of the body, sections first
    for question, card in zip(shown, _card_ids(result, shown)):
        if context_cards.sent_ref(held, question["id"]) is not None:
            continue
        if card is None:
            unnamed += 1
            continue
        made = context_core.append(run, "status", {"state": "sent", "ref": card}, by="tool", source=SOURCE,
                                   about=[question["id"]])
        statuses.append(made["id"])
    print(" ".join(["ask", result["message_id"]] + written + statuses))
    if unnamed:
        print("the answer of Plannotator names no card for %d question(s): sent, not recorded" % unnamed,
              file=sys.stderr)
        return 1
    return 0


def say(args):
    run = args.run
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    if args.file is None:
        return wrong("context-send say: --file is required")
    try:
        with open(args.file, encoding="utf-8", newline="") as handle:
            text = handle.read()
    except (OSError, UnicodeDecodeError) as error:
        return wrong("cannot read %s: %s" % (args.file, getattr(error, "strerror", None) or error))
    thread = _thread_of(context_core.read(run)[0])
    prints = args.print or not os.environ.get("CLAUDE_CODE_SESSION_ID")
    if not context_key.plannotator_on(os.getcwd()) or prints:
        sys.stdout.write(text)
        return 0
    if thread is None:
        print("the run has no thread: link one with `context-record add event --kind thread` first",
              file=sys.stderr)
        return 1
    message = {"body": text, "reply_to": args.reply_to or thread}
    if args.attach:
        message["attachments"] = list(args.attach)
    if args.pull:
        message["pulls"] = list(args.pull)
    if args.done:
        message["done"] = list(args.done)
    if args.supersedes:
        message["supersedes"] = list(args.supersedes)
    result, why = _send(_program(), message, run)
    if why:
        print(why, file=sys.stderr)
        return 1
    print("say %s" % result["message_id"])
    return 0


def slice_message(args):
    """The word `slice`: `((body, summary), None)` for the message of a finished slice and the text of its
    summary file, else `(None, why)`. The checks run in this order: the slice is one of the change, every box of its
    section of `tasks.md` is ticked, `slices/S<n>.md` of the change folder exists, and its text keeps the limits of
    `context_slices.check_summary` (one line for each cause, joined by newlines in the refusal)."""
    root = context_key._checkout_root(os.getcwd()) or os.getcwd()
    change = os.path.join(root, "openspec", "changes", os.path.basename(os.path.normpath(args.run)))
    found = context_slices.read_or_sections(change)
    number = int(args.name[1:])
    if found is None or number not in found[0]:
        names = ", ".join("S%d" % n for n in found[0]) if found else "none"
        return None, "%s is no slice of the change %s; its slices are %s" % (
            args.name, os.path.basename(change), names)
    numbers, boxes = found
    ticked, count = boxes.get(number, (0, 0))
    if not count or ticked != count:
        return None, "%s is not finished: %d of %d tasks of its section in tasks.md are ticked" % (
            args.name, ticked, count)
    path = os.path.join(change, "slices", "%s.md" % args.name)
    try:
        with open(path, encoding="utf-8") as handle:
            summary = handle.read().strip()
    except (OSError, UnicodeDecodeError):
        return None, "no summary file %s" % os.path.join("slices", "%s.md" % args.name)
    causes = context_slices.check_summary(summary)
    if causes:
        return None, "\n".join(causes)
    progress = "%s of %d done \u00b7 %d/%d tasks" % (
        (args.name, len(numbers)) + context_slices.count_all(change))
    first = "**Slice %s is finished. Nothing is asked.**" % args.name
    drawing = context_slices.diagram(change, context_slices.finished(change), number)
    parts = [first] + ([drawing] if drawing else []) + [summary, progress]
    return ("\n\n".join(parts), summary), None


def slice_word(args):
    run = args.run
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    found, why = slice_message(args)
    if why:
        print(why, file=sys.stderr)
        return 1
    body, summary = found
    if args.print or not os.environ.get("CLAUDE_CODE_SESSION_ID") or not context_key.plannotator_on(os.getcwd()):
        sys.stdout.write(body + "\n")
        return 0
    thread = _thread_of(context_core.read(run)[0])
    if thread is None:
        print("the run has no thread: link one with `context-record add event --kind thread` first",
              file=sys.stderr)
        return 1
    key = hashlib.sha256("\n".join([os.path.basename(os.path.normpath(run)), args.name, summary]).encode("utf-8")
                         ).hexdigest()[:16]
    result, why = _send(_program(), {"body": body, "reply_to": thread, "idempotency_key": key}, run)
    if why:
        print(why, file=sys.stderr)
        return 1
    print("slice %s" % result["message_id"])
    return 0


def _diagram(stages, current):
    """The Mermaid diagram of the stages of a phase in order: the stages before `current` are marked `done`,
    `current` is marked `now`, the later ones carry no mark."""
    place = stages.index(current)
    lines = ["```mermaid", "flowchart LR"]
    ids = [chr(ord("A") + number) for number in range(len(stages))]
    for ident, stage in zip(ids, stages):
        lines.append("    %s[%s]" % (ident, stage))
    lines.append("    " + " --> ".join(ids))
    if place:
        lines.append("    class %s done" % ",".join(ids[:place]))
    lines.append("    class %s now" % ids[place])
    lines.append("    classDef done fill:#d4edda,stroke:#28a745,color:#000")
    lines.append("    classDef now fill:#fff3cd,stroke:#d39e00,stroke-width:3px,color:#000")
    lines.append("```")
    return "\n".join(lines)


def _chat_line(stages, current):
    """One line of the stage names in order, the current one in square brackets."""
    return " > ".join("[%s]" % s if s == current else s for s in stages)


def _line_of(record, ask, given):
    """One line of the list: the first line of the question, the pick or the answer cut at 160 characters, and
    who decided: `(you)` for the owner, `(the agent)` for the agent."""
    first = (str(ask).strip().splitlines() or [""])[0].strip()
    who = "you" if record.get("by") == "owner" else "the agent"
    return "- %s: %s (%s)" % (first, str(given)[:CUT], who)


def _settled_lines(records, scope):
    """The lines of what the level of `scope` settled since the newest `stage` record `Intake` of the Idea phase (the
    start of the log with none), in the order of the log: one for each decision of the scope that no later record replaced,
    and one for each question of the scope that no later record replaced and that was answered since, at the
    place of its newest answer."""
    replaced = context_core.replay(records).replaced_by
    start = 0
    for number, record in enumerate(records):
        if record.get("type") == "stage" and record.get("phase") == "idea" \
                and context_core.body_of(record).get("name") == "Intake":
            start = number
    questions = {r.get("id"): r for r in records if r.get("type") == "question"}
    placed = []
    answered = {}  # question id -> the place of its newest answer
    for number in range(start, len(records)):
        record = records[number]
        body = context_core.body_of(record)
        if record.get("type") == "decision" and body.get("scope") == scope and body.get("pick") \
                and record.get("id") not in replaced:
            placed.append((number, _line_of(record, body.get("ask", ""), body["pick"])))
        elif record.get("type") == "answer":
            for target in record.get("about") or []:
                if target in questions:
                    answered[target] = number
    for target, number in answered.items():
        question = context_core.body_of(questions[target])
        if question.get("scope") != scope or target in replaced:
            continue
        body = context_core.body_of(records[number])
        picks = [p for p in body.get("picks") or [] if isinstance(p, str)]
        given = "; ".join(picks) if picks else body.get("other") or body.get("choice") or ""
        placed.append((number, _line_of(records[number], question.get("ask", ""), given)))
    return [line for _, line in sorted(placed)]


def _settled(run, records, name, sent=True):
    """What the opener of a design level holds after the diagram, as `(text, path, content)`: the heading and the
    lines of what the level before settled, else the sentence that nothing new was settled, else (past twelve
    lines) the sentence of the count, with `path` the file `openers/<stage name in kebab form>.md` under the run
    folder and `content` the heading and the lines for it; then the fixed sentence on what the level settles.
    This function writes no file: the file is the attachment of a message, so `stage` writes it only once the
    thread is checked and removes it again when the send fails. Where no message goes out (`sent` false) the
    heading and every line stand in place of the sentence of the count, and `path` and `content` are None."""
    before, scope, sentence = SETTLED[name]
    lines = _settled_lines(records, scope)
    heading, path, content = "### Settled at %s" % before, None, None
    if not lines:
        text = "Nothing new was settled at %s." % before
    elif len(lines) <= LIMIT_OF_LINES or not sent:
        text = "\n".join([heading, ""] + lines)
    else:
        path = os.path.join(os.path.abspath(run), "openers", name.lower().replace(" ", "-") + ".md")
        content = "\n".join([heading, ""] + lines) + "\n"
        text = "%d decisions were settled at %s; the list is attached." % (len(lines), before)
    return "%s\n\n%s" % (text, sentence), path, content


def stage(args):
    run = args.run
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    words = ""
    if args.file is not None:
        try:
            with open(args.file, encoding="utf-8", newline="") as handle:
                words = handle.read()
        except (OSError, UnicodeDecodeError) as error:
            return wrong("cannot read %s: %s" % (args.file, getattr(error, "strerror", None) or error))
    phase = context_core._newest_started_step(run)
    if phase == "none":
        print("the run has no started event, so no phase: record `started` first", file=sys.stderr)
        return 1
    stages = (context_core.types()["stage"]["fields"]["name"].get("allowed_by_phase") or {}).get(phase, [])
    if args.name not in stages:
        return wrong("%r is no stage of the %s phase; its stages are %s" % (
            args.name, phase, ", ".join(stages)))
    body = {"name": args.name}
    if args.slice:
        body["slice"] = args.slice
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if session:
        body["session"] = session
    try:
        record = context_core.append(run, "stage", body, by="agent", phase=phase, source=SOURCE)
    except context_core.Refused as error:
        print(error, file=sys.stderr)
        return 1
    line = "stage %s" % record["id"]
    if args.name not in OPENERS.get(phase, ()):
        thread = _thread_of(context_core.read(run)[0])
        if (context_key.plannotator_on(os.getcwd()) and os.environ.get("CLAUDE_CODE_SESSION_ID")
                and thread is not None and not args.print):
            _update_steps(_program(), run, thread)
        print(line)
        return 0
    prints = args.print or not os.environ.get("CLAUDE_CODE_SESSION_ID")
    sent = context_key.plannotator_on(os.getcwd()) and not prints
    settled, path, content = _settled(run, context_core.read(run)[0], args.name, sent) if args.name in SETTLED and \
        phase == "idea" else ("", None, None)
    drawing = None
    if phase == "build":
        root = context_key._checkout_root(os.getcwd()) or os.getcwd()
        change = os.path.join(root, "openspec", "changes", os.path.basename(os.path.normpath(run)))
        drawing = context_slices.diagram(change, context_slices.finished(change))
    parts = [drawing or _diagram(stages, args.name)] + [p for p in (settled, words.strip()) if p]
    text = "\n\n".join(parts)
    if not context_key.plannotator_on(os.getcwd()):
        print(_chat_line(stages, args.name))
        if settled:
            print("\n" + "\n\n".join(p for p in (settled, words.strip()) if p))
        print(line)
        return 0
    if prints:
        sys.stdout.write(text + "\n")
        print(line)
        return 0
    thread = _thread_of(context_core.read(run)[0])
    if thread is None:
        print("the run has no thread: link one with `context-record add event --kind thread` first",
              file=sys.stderr)
        return 1
    message = {"body": text, "reply_to": args.reply_to or thread}
    if args.attach or path:
        message["attachments"] = list(args.attach) + ([path] if path else [])
    if args.pull:
        message["pulls"] = list(args.pull)
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
    result, why = _send(_program(), message, run)
    if why:
        if path:
            os.remove(path)
            try:
                os.rmdir(os.path.dirname(path))
            except OSError:
                pass
        print(why, file=sys.stderr)
        return 1
    print("stage %s %s" % (result["message_id"], record["id"]))
    return 0


def run_command(argv):
    if not argv or argv[0] not in WORDS:
        return wrong("unknown word: %s (the words are %s)" % (argv[0] if argv else "", ", ".join(WORDS)))
    try:
        args = _parser(argv[0]).parse_args(argv[1:])
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else 2
    return {"say": say, "stage": stage, "ask": ask, "slice": slice_word}[argv[0]](args)


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
