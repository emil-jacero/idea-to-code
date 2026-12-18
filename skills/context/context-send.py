#!/usr/bin/env python3
"""context-send: build, send and record each message of a run to its owner.

    context-send ask --run <run folder> [--file <JSON file> | --file -]
                     [--reply-to <message id>] [--attach <file>]... [--pull <ref>]...

ask writes one `question` record for each item of the file (a JSON list of objects with the fields of a
`question` record), then sends every open question of the run that has no status `sent` as one message to
the thread of the newest `event` of the kind `thread`: one block each, in the form of `context-print cards`,
under the idempotency key that `context-print cards` gives for the same questions. For each question sent it
writes one `status` `sent` with `<message id>/<key>` in `ref`. `--file -` reads standard input; with no
`--file` it writes no question and sends what waits, and with nothing waiting it prints nothing.

For each message sent it prints one line: the word, the message id, then the id of each question written
and of each status written. The program that sends is the value of CONTEXT_PLANNOTATOR, split as a shell
splits it, else `plannotator`; it runs as a list of arguments with no shell (`inbox call send_message -`),
and the message goes to it as JSON on standard input.

Exit 0 when the message was sent or nothing waited, 1 when the command refused or the send failed (an item
that the checks refuse, a run with no thread, a send that Plannotator refused or that could not run), and 2
for a wrong call, a missing file or folder, or a file that is no JSON list.
"""
import argparse
import json
import os
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_cards  # noqa: E402
import context_core  # noqa: E402

wrong = context_core.wrong
SOURCE = "tool:context-send"
WORDS = ("ask",)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(wrong("%s: %s" % (self.prog, message)))


def _parser(word):
    parser = Parser(prog="context-send %s" % word, add_help=False)
    parser.add_argument("--run", required=True)
    parser.add_argument("--file")
    parser.add_argument("--reply-to")
    parser.add_argument("--attach", action="append", default=[])
    parser.add_argument("--pull", action="append", default=[])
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


def _write_question(run, item):
    """Write one item as a `question` record, as `context-record add question` writes it. Returns its id, or
    raises Refused."""
    spec = context_core.types()["question"]
    body = dict(item)
    refusal = context_core.widen_allowed(spec, body)
    if refusal:
        raise context_core.Refused(refusal)
    key = context_core.first_line_key(body["ask"]) if isinstance(body.get("ask"), str) else None
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")

    def guard(records):
        if key is None:
            return None
        open_ids = set(context_core.replay(records).open_questions)
        for record in records:
            if record.get("id") in open_ids and context_core.first_line_key(
                    context_core.body_of(record).get("ask", "")) == key:
                return "an open question of this run has the same first line: %s" % record["id"]
        return None

    record = context_core.append(run, "question", body, by="agent",
                                 source="chat:%s" % session if session else SOURCE, guard=guard)
    return record["id"]


def _send(command, message):
    """Run the program with `inbox call send_message -` and the message on standard input. Returns
    `(result, None)` or `(None, why)`."""
    try:
        done = subprocess.run(command + ["inbox", "call", "send_message", "-"], input=json.dumps(message),
                              capture_output=True, text=True)
    except OSError as error:
        return None, "cannot run %s: %s" % (command[0], error.strerror or error)
    if done.returncode != 0:
        return None, done.stderr.strip() or "%s exited %d" % (command[0], done.returncode)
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


def ask(args):
    run = args.run
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    items = []
    if args.file is not None:
        items, why = _items(args.file)
        if why:
            return wrong(why)
    records = context_core.read(run)[0]
    thread = _thread_of(records)
    if thread is None:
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
    message = {"body": "\n".join(context_cards.render_card(q) for q in waiting),
               "reply_to": args.reply_to or thread,
               "idempotency_key": context_cards.round_key(waiting)}
    if args.attach:
        message["attachments"] = list(args.attach)
    if args.pull:
        message["pulls"] = list(args.pull)
    if context_core.holds_home_path(message["body"]):
        print("the round holds a path under the home folder", file=sys.stderr)
        return 1
    result, why = _send(_program(), message)
    if why:
        print(why, file=sys.stderr)
        return 1
    statuses, unnamed = [], 0
    for question, card in zip(waiting, _card_ids(result, waiting)):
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


def run_command(argv):
    if not argv or argv[0] not in WORDS:
        return wrong("unknown word: %s (the words are %s)" % (argv[0] if argv else "", ", ".join(WORDS)))
    try:
        args = _parser(argv[0]).parse_args(argv[1:])
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else 2
    return ask(args)


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
