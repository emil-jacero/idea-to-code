#!/usr/bin/env python3
"""context-inbox: read the Plannotator Inbox of a run's linked threads into its log.

    context-inbox read --run <run folder> [--data-dir <folder>] [--budget <seconds>]

`read` finds the Plannotator project whose `project.json` names the root of the primary checkout, found
as the run folder is found (RUN.md of the `idea-to-code:grilling` skill: the folder that `core.worktree`
of the shared git folder names, else the folder that holds the shared `.git` folder, else the top of the
checkout), keeps the lines of the threads that the run linked with an `event` of kind `thread`, copies
each new raw line of those threads to `inbox/<thread id>.jsonl` in the run folder (a question line goes
to the thread of its message), and writes an `interaction` record of kind `reaction`, with the message that holds the reaction in `of`, for each
reaction that was settled and delivered. It also matches each card of a linked thread (a question line of the Inbox) to
an open question of the run by the normalized first line (`context_core.first_line_key`), and writes
a `status` `sent` that names the question, with `<message id>/<key>` in `ref`, once for each card, unless a
`status` `sent` with that card id in `ref` already names the question (the send command writes one).
When the card's answer was sent (`sent_reply_id` set, not skipped), it also writes one `answer` by
`owner` for the question: the pick in `choice` or the owner's own words in `other`, the owner's note as `note`
and `quote` (never as `why`, the reason, on any kind of question), and `inbox:<message id>/<key>#<seq>` as
source. A ticked `:::question-multi` card is matched in the same way, by its first line, and its answer holds
`picks`: the ticked labels in the order of the boxes, or `None of these` alone. A ticked label that is no box,
or `None of these` beside a box, is an unclear card: the reader writes a `status` `fault` with part `inbox`
that names the card, writes no answer, leaves the card open and exits 1. A saved pick or a skipped card writes none.
For a thread it links, it also writes an `interaction` for each annotation line that was sent and not
removed (a `comment` on message text with the selected words in `words`, or an `annotation` of a file of an
attachment or of a guided review, with the file and lines in `of`), once for each annotation id, and a
`verdict` for each target of a reply of the owner (its review, and each attachment it judges), once
for each target. A draft, a removed comment and a
reaction that was undone or never settled give none.
For each attachment of a message of a linked thread it writes one `artifact` of kind `attachment`, with
`author` `owner` or `agent`, the path as `location` and `normalized` (the home folder is written
`<home>/`), and `name`, `subkind` (the attachment's own kind), `size`, `media_type` and `sha256` (Plannotator's
`sent_sha256`) of the attachment, and no content of the file. A later snapshot of the same message writes no second artifact for an
attachment that the log already names (`inbox:<message id>/<attachment id>#<seq>` as source).
For each new message of a linked thread it also hands the subject and the body to
`context-artifacts scan --no-stamp`, with the source `inbox:<message id>` and the author `owner` for a person
and `agent` otherwise, so the artifacts that the message names reach the log once (the extractor keeps one
record for each location and source, also over a later snapshot or a read from the start).
A scan that exits other than 0 writes one `status` `fault` with part `inbox`, the message id in `ref` and the
exit in `why`, once for each message (source `inbox:<message id>`); it does not change the exit of the read.
The record lines that the failed scan printed before it failed are printed beside the fault.
With `--budget` a scan starts only while the budget is not spent, and a scan that has started runs to its end.
The ids of the messages not handed over are kept as `unscanned` in `inbox-cursor.json`; the next read hands them
over first, from their newest line in the run folder's `inbox/<thread id>.jsonl`, then the new messages of its
own read; with nothing kept no file of `inbox/` is read. A kept id with no line there is a fault: one `status`
`fault` with part `inbox`, the message id in `ref` and a `why` that says the line is gone, source
`inbox:<message id>`, once for each message, since the id leaves the kept list; it does not change the exit of
the read.
It prints one line for each record it writes, `<id> <type> <kind>` and, from the extractor,
`<id> artifact <kind> <normalized>`, then
`cursor <seq>`, and writes `inbox-cursor.json` (the last `seq`, the floor of `seq.json`, the size
of each file read, the Plannotator version and `unscanned`, the ids kept for the next read). It only reads Plannotator's files. A run with no
linked thread gets no write at all, so a thread linked later is read from the start.

A card whose first line is the batch card of a proposal of the run (`Keep this as a <type>: <summary>?`, as
`context-print batch` prints it) is matched to that proposal, never a fault: its sent answer writes one `confirm`
by `owner` that names a proposal that still waits, once for each card. A pick gives `keep` true and `output`
`none` (keep as it is), `rule`, `check`, `decision-record` or `glossary-term`, or `keep` false (drop), with the
note as `why`; the owner's own words give `keep` true, the words as `why` and `type` when they name exactly one
of `want`, `like`, `correction`, `decision`, `claim`.

A card is matched to the open question of its first line first, else to the newest question of that line
that the run settled (an answer in the chat, a drop or a replace). A card whose answer was sent after its
question was settled writes one `interaction` of kind `late-answer` that names the question, with the card in
`of`, the pick in `pick` and the owner's note in `text`, and no `answer`. When the pick differs from the answer that
settled the question (the picks of a card are compared as a set), or the question holds no answer, it also writes a `status` `fault` with part `inbox`
that names the settled answer (when there is one) and the late answer, lists both on standard error and
exits 1; the cursor moves past the line, so the fault is written once. A card whose answer the reader
wrote from the Inbox is no late answer, also on a later line of that card.
A card answered earlier in the same read settles its question for the later cards of that read, so a
second card of the same first line is a late answer there too.

A card whose answer was sent and whose first line matches no question of the run, open or settled,
is a fault: the reader writes a `status` `fault` with part `inbox` and the card's id `<message id>/<key>`
in `card`, lists the card on standard error and exits 1. The records before it stay and the cursor
moves past its line, so the fault is written once for the card, not again for a later line of it.

A line that ends with a line break and is not a JSON object with a whole-number `seq` is malformed: the
reader writes one `status` `fault` with part `inbox` that names the file and the sha256 of the line,
lists both on standard error, skips the line, reads on and exits 1; the same line gets no second fault.
A last line with no line break may still be written: it is read once it is whole, and skipped before
with no fault.

Before it writes a record it checks each new line: a `v` other than 1, a kind that its file does not
hold, or a known record without a field the reader relies on is a format break. A field it does not
know is ignored. On a format break it writes no record, leaves the cursor as it was, prints the
`seq`, the kind and the field on standard error, and exits 1; the lines of linked threads up to the
break line are still copied raw.

A file smaller than at the last read, or a `seq.json` below the cursor, makes the read start from the
first line again. On every read one key for each Plannotator record and target (a reaction, a card's
status, answer, late answer or fault, a verdict on the review or on one attachment, an attachment, a
malformed line) is checked against the sources of the log, so a later line of the same record, and a
read that stopped before it wrote the cursor, write nothing twice.
`--budget <seconds>`: once it is spent the reader reads no further line, writes the cursor for the
lines consumed and exits like any read; each record it wrote is whole. The reader reads every file whole,
so a malformed line past the stop counts too. The lines of every project that names the
root are read in one `seq` order, so the stop leaves no unread line below the cursor.

`--data-dir` defaults to `PLANNOTATOR_DATA_DIR`, else `<home>/.plannotator`.
Exit 0 done, 1 a format break, a malformed line, an unmatched answered card, a late answer that differs or a
record that the core refused, 2 a wrong call: no run folder, or a `--data-dir` that does not exist.
No data folder by default (no `--data-dir`) is not a wrong call: with a linked thread the reader writes one
`status` `off` with part `inbox` per run, prints `cursor <seq>` (the `seq` of `inbox-cursor.json`, or 0) and
exits 0; with no linked thread it writes nothing.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

CURSOR = "inbox-cursor.json"
FILES = ("messages.jsonl", "questions.jsonl", "annotations.jsonl")
KIND_OF_FILE = {"messages.jsonl": "message", "questions.jsonl": "question",
                "annotations.jsonl": "annotation"}
# Who writes each type of record the reader makes.
BY = {"interaction": "owner", "answer": "owner", "confirm": "owner", "artifact": "tool", "status": "tool"}
# The fields of the line and of its record that the reader relies on, by kind.
RELIES_ON = {"message": (("id",), ("record", "thread_id")),
             "question": (("id",), ("record", "message_id"), ("record", "key"), ("record", "prompt")),
             "annotation": (("id",), ("record", "thread_id"))}


def primary_root():
    """The root of the primary checkout, found as the run folder is found (RUN.md of the `idea-to-code:grilling` skill):
    the folder that `core.worktree` of the shared git folder names, else the folder that holds the
    shared `.git` folder, else the top of the checkout, else the working folder."""
    done = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                          capture_output=True, text=True)
    common = done.stdout.strip().rstrip("/") if done.returncode == 0 else ""
    if not common:
        return os.getcwd()
    named = subprocess.run(["git", "config", "--file", os.path.join(common, "config"), "core.worktree"],
                           capture_output=True, text=True)
    if named.returncode == 0 and named.stdout.strip():
        return os.path.realpath(os.path.join(common, named.stdout.strip()))
    if os.path.basename(common) == ".git":
        return os.path.dirname(common)
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return top.stdout.strip() if top.returncode == 0 and top.stdout.strip() else os.getcwd()


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def projects_of(data, root):
    """The folders of the Plannotator projects whose root is `root`."""
    base = os.path.join(data, "inbox", "projects")
    want = os.path.realpath(root)
    found = []
    if not os.path.isdir(base):
        return found
    for name in sorted(os.listdir(base)):
        try:
            with open(os.path.join(base, name, "project.json"), encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    record = json.loads(line).get("record") or {}
                    named = record.get("root")
                    if isinstance(named, str) and os.path.realpath(named) == want:
                        found.append(os.path.join(base, name))
                        break
        except (OSError, ValueError, AttributeError):
            continue
    return found


def linked_threads(records):
    return {r["body"]["thread"] for r in records
            if r.get("type") == "event" and isinstance(r.get("body"), dict)
            and r["body"].get("kind") == "thread" and r["body"].get("thread")}


def read_lines(folder):
    """The lines of the three files of a project, each file's size and its malformed lines.

    The lines are (seq, raw bytes, parsed, file name) in `seq` order. A malformed line is a line that ends
    with a line break and is not a JSON object with a whole-number `seq`: (file name, sha256 of the line).
    A last line with no line break may still be written, so it is read when it is whole and skipped
    otherwise, with no fault."""
    lines, sizes, malformed = [], {}, []
    for name in FILES:
        path = os.path.join(folder, name)
        try:
            with open(path, "rb") as f:
                data = f.read()
        except OSError:
            continue
        sizes[os.path.join(os.path.basename(folder), name)] = len(data)
        pieces = data.split(b"\n")
        for number, raw in enumerate(pieces):
            if not raw.strip():
                continue
            try:
                parsed = json.loads(raw)
            except ValueError:
                parsed = None
            if isinstance(parsed, dict) and isinstance(parsed.get("seq"), int) \
                    and not isinstance(parsed["seq"], bool):
                lines.append((parsed["seq"], raw, parsed, name))
            elif number < len(pieces) - 1:
                malformed.append((name, hashlib.sha256(raw).hexdigest()))
    lines.sort(key=lambda item: item[0])
    return lines, sizes, malformed


def format_break(parsed, name):
    """The field that makes a line a format break, or None: `v`, `kind`, or a field it relies on."""
    if parsed.get("v") != 1:
        return "v"
    if parsed.get("kind") != KIND_OF_FILE[name]:
        return "kind"
    for path in RELIES_ON[parsed["kind"]]:
        here = parsed
        for step in path:
            here = here.get(step) if isinstance(here, dict) else None
        if here is None or here == "":
            return path[-1]
    return None


def settled(record):
    """The label of a reaction that is settled and delivered, else None."""
    ack = record.get("ack")
    if not isinstance(ack, dict) or ack.get("settled_seq") is None or ack.get("not_sent"):
        return None
    label = ack.get("label")
    return label if isinstance(label, str) and label else None


class UnclearCard(Exception):
    """A ticked card whose ticks name no clear set of boxes: the cause, in one line."""


def card_labels(question):
    """The labels of the boxes of a card (a question of the kind `multi`), or None for any other question."""
    body = context_core.body_of(question)
    if body.get("kind") != "multi":
        return None
    return context_core.group_labels(context_core.types()["question"]["fields"]["choice"], body.get("choice"))


def card_picks(selected, labels):
    """The `picks` of a ticked card: the ticked labels in the order of the boxes, or `None of these` alone.

    Raises UnclearCard for a ticked label that is no box, and for `None of these` beside a box."""
    none = context_core.types()["question"]["fields"]["choice"]["label_rules"]["reserved"]
    stray = [label for label in selected if label != none and label not in labels]
    if stray:
        raise UnclearCard("the ticks of the card name %s, which no box of the card holds; its boxes are: %s" % (
            ", ".join(repr(label) for label in stray), "; ".join(repr(label) for label in labels)))
    if none in selected and len(selected) > 1:
        raise UnclearCard("the ticks of the card hold %r beside a box" % none)
    return [none] if none in selected else [label for label in labels if label in selected]


def sent_answer(record, labels=None):
    """The body of the answer record of a question line whose answer was sent, else None.

    A pick that is saved and not sent (`sent_reply_id` null) and a skipped question give None. The ticks
    of a card (`labels` are its boxes) are its `picks`, in the order of the boxes (UnclearCard when they
    are not a clear set); any other ticks are the `choice`. The owner's own words are `other`, and the
    owner's note is `note` and `quote`, never `why`."""
    answer = record.get("answer")
    if not isinstance(answer, dict) or not record.get("sent_reply_id") or answer.get("skipped"):
        return None
    body = {}
    picked = [label for label in answer.get("selected") or [] if isinstance(label, str) and label]
    words = answer.get("other") or answer.get("text")
    if picked and labels is not None:
        body["picks"] = card_picks(picked, labels)
    elif picked:
        body["choice"] = ", ".join(picked)
    elif isinstance(words, str) and words:
        body["other"] = words
    else:
        return None
    note = answer.get("note")
    if isinstance(note, str) and note:
        body["note"] = note
        body["quote"] = note
    return body


def pick_of(body):
    """What an answer body picked, to compare two answers: the set of the picks of a card, else the label or words."""
    if body.get("picks"):
        return frozenset(body["picks"])
    return body.get("choice") or body.get("other")


def shown(pick):
    """A pick as text: the picks of a card with `; ` between two."""
    return "; ".join(sorted(pick)) if isinstance(pick, frozenset) else str(pick)


PROPOSAL_TYPES = ("want", "like", "correction", "decision", "claim")


def batch_first_line(proposal):
    """The normalized first line of the batch card of a proposal, as `context-print batch` prints it."""
    body = proposal.get("body") or {}
    return context_core.first_line_key(context_core.batch_first_line(body.get("type", ""), body.get("summary")))


def named_type(words):
    """The one proposal type that the owner's words name, else None (no type, or more than one)."""
    found = {t for t in PROPOSAL_TYPES if re.search(r"\b%s\b" % t, words.lower())}
    return found.pop() if len(found) == 1 else None


def batch_confirm(answer):
    """The body of the `confirm` that the sent answer body of a batch card gives: the pick gives `keep` and
    `output`; the owner's own words give `keep` true, the words as `why` and the type they name."""
    pick = answer.get("choice")
    if pick in context_core.BATCH_PICKS:
        output = context_core.BATCH_PICKS[pick]
        body = {"keep": output is not None}
        if output is not None:
            body["output"] = output
        if answer.get("note"):
            body["why"] = answer["note"]
        return body
    words = answer.get("other") or pick
    body = {"keep": True, "why": words}
    kind = named_type(words)
    if kind:
        body["type"] = kind
    return body


def annotation_body(record):
    """The body of the interaction of a sent, not removed annotation line, else None.

    The target is chosen by the optional field that is set: a guide (the file and lines in `of`), an
    attachment (the attachment and the path), else a comment on message text (the message, the selected
    words in `words`). A live-site comment and a draft or removed comment give None."""
    if not record.get("sent_reply_id") or record.get("removed_at"):
        return None
    note = record.get("annotation") if isinstance(record.get("annotation"), dict) else {}
    text = note.get("text")
    body = {}
    guide = record.get("guide")
    if isinstance(guide, dict):
        name = guide.get("file") or note.get("filePath")
        first, last = guide.get("line_start"), guide.get("line_end")
        if not name:
            return None
        body = {"kind": "annotation", "of": "%s:%s-%s" % (name, first, last) if first is not None else name}
    elif record.get("attachment_id"):
        body = {"kind": "annotation", "of": "%s:%s" % (record["attachment_id"], record.get("path") or "")}
    elif isinstance(record.get("message"), dict) and record.get("message_id"):
        body = {"kind": "comment", "of": record["message_id"]}
        words = note.get("originalText")
        if isinstance(words, str) and words:
            body["words"] = words
    else:
        return None
    if isinstance(text, str) and text:
        body["text"] = text
    return body


def verdict_bodies(record):
    """The bodies of the verdict interactions of a reply of the owner: a review and an attachment verdict."""
    author = record.get("author")
    if not isinstance(author, dict) or author.get("kind") != "person":
        return []
    found = []
    review, attached = record.get("review_verdict"), record.get("attachment_verdict")
    if isinstance(review, dict) and review.get("verdict") in ("approved", "changes_requested") and review.get("of"):
        found.append({"kind": "verdict", "of": review["of"], "verdict": review["verdict"]})
    if isinstance(attached, dict) and attached.get("verdict") in ("approved", "changes_requested") \
            and attached.get("attachment_id"):
        found.append({"kind": "verdict", "of": attached["attachment_id"], "verdict": attached["verdict"]})
    return found


def message_hand_over(record, ident):
    """The `(source, author, text)` of a message record for the artifact extractor, or None when it has no text.

    The text is the subject and the body; the author is `owner` for a message of a person and `agent` otherwise."""
    text = "\n".join(part for part in (record.get("subject"), record.get("body"))
                     if isinstance(part, str) and part)
    if not text:
        return None
    kind = (record.get("author") or {}).get("kind") if isinstance(record.get("author"), dict) else None
    return ("inbox:%s" % ident, "owner" if kind == "person" else "agent", text)


def kept_hand_overs(run, kept):
    """The `(hand-overs, gone)` of the message ids `kept` from the earlier read: the hand-overs from the newest
    line of each in the files of the run folder's `inbox/`, and `gone`, the kept ids with no line there. A line
    with no text gives no hand-over. With nothing kept no file is read."""
    if not kept:
        return [], []
    newest = {}
    folder = os.path.join(run, "inbox")
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        try:
            with open(os.path.join(folder, name), "rb") as f:
                data = f.read()
        except OSError:
            continue
        for raw in data.split(b"\n"):
            try:
                parsed = json.loads(raw)
            except ValueError:
                continue
            if isinstance(parsed, dict) and parsed.get("kind") == "message" and parsed.get("id") in kept \
                    and isinstance(parsed.get("seq"), int) and isinstance(parsed.get("record"), dict) \
                    and parsed["seq"] >= newest.get(parsed["id"], (-1, None))[0]:
                newest[parsed["id"]] = (parsed["seq"], parsed["record"])
    found = []
    gone = []
    for ident in kept:
        if ident not in newest:
            gone.append(ident)
            continue
        item = message_hand_over(newest[ident][1], ident)
        if item is not None:
            found.append(item)
    return found, gone


def write_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def attachment_bodies(record):
    """The (attachment id, author, body) of each attachment of a message record: the structured fields only."""
    kind = (record.get("author") or {}).get("kind") if isinstance(record.get("author"), dict) else None
    author = {"person": "owner", "agent": "agent"}.get(kind)
    found = []
    attachments = record.get("attachments")
    if author is None or not isinstance(attachments, list):
        return found
    for item in attachments:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str) or not item["path"] \
                or not isinstance(item.get("id"), str):
            continue
        body = {"kind": "attachment", "author": author, "location": item["path"], "normalized": item["path"]}
        for key, field in (("name", "name"), ("kind", "subkind"), ("size", "size"),
                           ("media_type", "media_type"), ("sent_sha256", "sha256")):
            value = item.get(key)
            if isinstance(value, bool) or not isinstance(value, (str, int)):
                continue
            if (key == "size") == isinstance(value, int):
                body[field] = value
        found.append((item["id"], author, body))
    return found


def dedupe_key(type_, source, body):
    """The one key of a record of the reader: its type, its kind or state, the Plannotator record it
    comes from (the source without its `#<seq>`) and the target that one record holds more than once
    (the label of a reaction, the `of` of a verdict). A later line of the same record gives the same key."""
    kind = body.get("kind") or body.get("state")
    target = body.get("of") if kind == "verdict" else body.get("reaction") if kind == "reaction" else None
    return (type_, kind, source.split("#")[0], target)


def read(args):
    run = args.run
    if not os.path.isdir(run):
        return context_core.wrong("run folder %s does not exist" % run)
    if args.data_dir and not os.path.isdir(args.data_dir):
        return context_core.wrong("data folder %s does not exist" % args.data_dir)
    data = args.data_dir or os.environ.get("PLANNOTATOR_DATA_DIR") \
        or os.path.join(os.path.expanduser("~"), ".plannotator")

    cursor_path = os.path.join(run, CURSOR)
    previous = load_json(cursor_path, {})
    cursor = previous.get("seq", 0) if isinstance(previous.get("seq"), int) else 0

    records = context_core.read(run)[0]
    threads = linked_threads(records)
    if not threads:
        print("cursor %d" % cursor)
        return 0
    if not os.path.isdir(data):
        # No Plannotator data folder (not a wrong call): one `off` note per run, then the cursor, exit 0.
        if not any(r.get("type") == "status" and (r.get("body") or {}).get("part") == "inbox"
                   and (r.get("body") or {}).get("state") == "off" for r in records):
            made = context_core.append(run, "status", {"state": "off", "part": "inbox"}, by="tool")
            print("%s status off" % made["id"])
        print("cursor %d" % cursor)
        return 0
    started = time.monotonic()
    loaded = [read_lines(folder) for folder in projects_of(data, primary_root())]
    # The lines of every project of the root, in one `seq` order (`seq` runs across the Inbox), so a read
    # that its budget stops leaves no unread line below the cursor.
    every_line = sorted((line for lines, _, _ in loaded for line in lines), key=lambda item: item[0])
    # A file smaller than at the last read, or a `seq.json` below the cursor, tells of a rewrite
    # (a deleted thread): read from the start, and let the log's sources keep each line to one record.
    seq_file = load_json(os.path.join(data, "inbox", "seq.json"), {})
    floor = seq_file.get("seq") if isinstance(seq_file.get("seq"), int) else None
    before = previous.get("sizes") if isinstance(previous.get("sizes"), dict) else {}
    shrunk = any(isinstance(before.get(key), int) and size < before[key]
                 for _, found, _ in loaded for key, size in found.items())
    if shrunk or (floor is not None and floor < cursor):
        cursor = 0
    newest, sizes = cursor, {}
    pending = []
    broke = None
    by_id = {r["id"]: r for r in records if isinstance(r.get("id"), str)}
    open_by_line = {}
    for ident in context_core.replay(records).open_questions:
        ask = (by_id.get(ident, {}).get("body") or {}).get("ask")
        if ask is not None:
            open_by_line.setdefault(context_core.first_line_key(ask), ident)
    known_lines = {}  # first line -> the newest question of the run with it, open or settled
    for r in records:
        ask = (r.get("body") or {}).get("ask") if r.get("type") == "question" else None
        if isinstance(ask, str):
            known_lines[context_core.first_line_key(ask)] = r["id"]
    # The batch cards of the run: first line -> its newest proposal, and the proposals that still wait.
    proposal_lines = {}
    for r in records:
        if r.get("type") == "proposal":
            proposal_lines[batch_first_line(r)] = r["id"]
    still_waiting = set(context_core.replay(records).waiting)
    # The cards that a status `sent` already names, whoever wrote it (the send command, or an earlier read):
    # (question id, `<message id>/<key>` of the card).
    sent_cards = {(about, (r.get("body") or {}).get("ref")) for r in records
                  if r.get("type") == "status" and (r.get("body") or {}).get("state") == "sent"
                  for about in r.get("about") or []}
    chat_answers = {}  # question id -> its newest answer record, or the answer this read queued
    for r in records:
        if r.get("type") == "answer":
            for about in r.get("about") or []:
                chat_answers[about] = r
    # The one dedupe: a key for each record of the log that an earlier read wrote, and for each
    # record this read queues, so a later line of a Plannotator record writes nothing twice.
    done = {dedupe_key(r["type"], r["source"], r.get("body") or {}) for r in records
            if isinstance(r.get("source"), str) and r["source"].startswith("inbox:")
            and isinstance(r.get("type"), str)}

    def queue(type_, source, body, about=(), annotation=None, late=None, settles=None, by=None):
        key = dedupe_key(type_, source, body)
        if key not in done:
            done.add(key)
            pending.append({"type": type_, "source": source, "body": body, "about": list(about),
                            "annotation": annotation, "late": late, "settles": settles, "by": by})

    removed = {}
    thread_of = {}
    raw_by_thread = {}
    handed = []  # (source, author, text) of each new message of a linked thread, for the artifact extractor
    for _, found, _ in loaded:
        sizes.update(found)
    for seq, raw, parsed, name in every_line:
        if args.budget is not None and time.monotonic() - started >= args.budget:
            break
        fresh = seq > cursor
        if fresh and broke is None:
            field = format_break(parsed, name)
            if field is not None:
                broke = (seq, parsed.get("kind"), field, name)
        elif fresh:
            continue
        record = parsed.get("record") if isinstance(parsed.get("record"), dict) else {}
        ident = parsed.get("id")
        if parsed.get("kind") == "message":
            thread_of[ident] = record.get("thread_id")
        # A question line has no `thread_id`: it belongs to the thread of its message.
        thread = thread_of.get(record.get("message_id")) if parsed.get("kind") == "question" \
            else record.get("thread_id")
        newest = max(newest, seq)
        source = "inbox:%s#%d" % (ident, seq)
        writable = fresh and broke is None
        if parsed.get("kind") == "question" and writable and thread in threads:
            match = open_by_line.get(context_core.first_line_key(record.get("prompt", "")))
            line = context_core.first_line_key(record.get("prompt", ""))
            # The card is read as the question it names reads it (the open question, else the newest one of its
            # first line that the run settled): a card of boxes gives `picks`, compared as a set. Ticks that are
            # no clear set leave an open card open with a fault; on a settled question they stay as ticked and
            # differ from its answer.
            target = match if match is not None else known_lines.get(line)
            labels = card_labels(by_id[target]) if target in by_id else None
            try:
                body = sent_answer(record, labels)
                unclear = None
            except UnclearCard as error:
                unclear = str(error)
                body = sent_answer(record, None) if match is None else None
            if match is not None:
                if (match, ident) not in sent_cards:
                    queue("status", source, {"state": "sent", "ref": ident}, about=[match])
                if unclear is not None:
                    # An unclear card stays open: a fault names it, and no answer is written.
                    queue("status", source, {"state": "fault", "part": "inbox", "card": ident,
                                             "why": "card %s: %s" % (ident, unclear)}, about=[match])
                elif body is not None:
                    # This card's answer settles the question for the rest of the read: a later card
                    # of the same first line is a late answer, as it is over two reads.
                    queued = {"id": None, "body": body}
                    queue("answer", source, body, about=[match], settles=queued)
                    chat_answers[match] = queued
                    del open_by_line[line]
            elif line in proposal_lines:
                # A batch card is matched, never a fault: its answer is the owner's word on a proposal.
                target = proposal_lines[line]
                if body is not None and target in still_waiting:
                    still_waiting.discard(target)
                    queue("confirm", source, batch_confirm(body), about=[target])
            elif body is not None and line not in known_lines:
                queue("status", source, {"state": "fault", "part": "inbox", "card": ident})
            elif body is not None and ("answer", None, "inbox:" + ident, None) not in done:
                # The card's question was settled, and not by this card's own answer: a late answer.
                pick = pick_of(body)
                late = {"kind": "late-answer", "of": ident, "pick": shown(pick)}
                if body.get("note"):
                    late["text"] = body["note"]
                queue("interaction", source, late, about=[known_lines[line]],
                      late=(known_lines[line], ident, pick))
        if thread in threads:
            if fresh:
                raw_by_thread.setdefault(thread, []).append(raw)
            label = settled(record) if parsed.get("kind") == "message" else None
            if writable and label is not None:
                queue("interaction", source, {"kind": "reaction", "of": ident, "reaction": label})
            if parsed.get("kind") == "message" and writable:
                item = message_hand_over(record, ident)
                if item is not None:
                    handed.append(item)
                for attached, _, body in attachment_bodies(record):
                    queue("artifact", "inbox:%s/%s#%d" % (ident, attached, seq), body)
                for body in verdict_bodies(record):
                    queue("interaction", source, body)
            if parsed.get("kind") == "annotation":
                removed[ident] = bool(record.get("removed_at"))
                body = annotation_body(record)
                if body is not None and writable:
                    queue("interaction", source, body, annotation=ident)
    if raw_by_thread:
        folder = os.path.join(run, "inbox")
        os.makedirs(folder, exist_ok=True)
        for thread, raws in raw_by_thread.items():
            path = os.path.join(folder, thread + ".jsonl")
            try:
                with open(path, "rb") as f:
                    have = set(f.read().split(b"\n"))
            except OSError:
                have = set()
            with open(path, "ab") as f:
                f.write(b"".join(raw + b"\n" for raw in raws if raw not in have))
    if broke is not None:
        print("format break in %s: seq %d, kind %s, field %s" % (broke[3], broke[0], broke[1], broke[2]),
              file=sys.stderr)
        return 1
    for _, _, malformed in loaded:
        for name, digest in malformed:
            queue("status", "inbox:%s/%s" % (name, digest),
                  {"state": "fault", "part": "inbox",
                   "why": "malformed line in %s, sha256 %s" % (name, digest)})
    written = []
    faulted = []
    for item in pending:
        if item["annotation"] is not None and removed.get(item["annotation"]):
            continue
        made = context_core.append(run, item["type"], item["body"], by=item["by"] or BY[item["type"]],
                                   source=item["source"], about=item["about"])
        written.append(" ".join(part for part in (made["id"], item["type"],
                                                  item["body"].get("kind") or item["body"].get("state")) if part))
        if item["body"].get("part") == "inbox":
            faulted.append(item["body"].get("why") or
                           "answered card matches no question of the run: %s" % item["body"]["card"])
        if item["settles"] is not None:
            item["settles"]["id"] = made["id"]
        if item["late"] is not None:
            question, card, pick = item["late"]
            settled_answer = chat_answers.get(question)
            settled_pick = pick_of((settled_answer or {}).get("body") or {})
            if settled_answer is None or settled_pick != pick:
                if settled_answer is None:
                    why = "late answer %s on card %s (%s); the question holds no answer" % (
                        made["id"], card, shown(pick))
                else:
                    why = "late answer %s on card %s (%s) differs from answer %s (%s)" % (
                        made["id"], card, shown(pick), settled_answer["id"], shown(settled_pick))
                fault = context_core.append(
                    run, "status", {"state": "fault", "part": "inbox", "card": card, "why": why},
                    by="tool", source=item["source"],
                    about=[question] + ([settled_answer["id"]] if settled_answer else []))
                written.append("%s status fault" % fault["id"])
                faulted.append(why)

    # The messages kept by an earlier read go to the artifact extractor first, then each new message. The extractor
    # writes one record for each location and source, so a later snapshot of a message or a read from the start
    # writes nothing twice. A scan starts only while the budget is not spent; the ids not handed over are kept.
    kept = previous.get("unscanned") if isinstance(previous.get("unscanned"), list) else []
    waiting = []
    kept_items, gone = kept_hand_overs(run, [ident for ident in kept if isinstance(ident, str)])
    for ident in gone:
        # A kept message whose line is gone from the run folder is a fault, once: its id leaves the kept list, and
        # the one dedupe stops a second fault when a read starts again from the same cursor.
        key = dedupe_key("status", "inbox:%s" % ident, {"state": "fault"})
        if key in done:
            continue
        done.add(key)
        fault = context_core.append(
            run, "status", {"state": "fault", "part": "inbox", "ref": ident,
                            "why": "the line of kept message %s is gone from the run folder's inbox" % ident},
            by="tool", source="inbox:%s" % ident)
        written.append("%s status fault" % fault["id"])
    for item in kept_items + handed:
        if item[0] not in (other[0] for other in waiting):
            waiting.append(item)
    unscanned = []
    for source, author, text in waiting:
        if args.budget is not None and time.monotonic() - started >= args.budget:
            unscanned.append(source[len("inbox:"):])
            continue
        done_scan = subprocess.run(
            [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "context-artifacts.py"),
             "scan", "--run", run, "--source", source, "--author", author, "--no-stamp"],
            input=text, capture_output=True, text=True)
        written.extend(line for line in done_scan.stdout.splitlines() if line)
        if done_scan.returncode == 0:
            continue
        # A failed scan is a fault, once for each message, and it does not fail the read; the record lines that it
        # printed before it failed are printed beside the fault.
        key = dedupe_key("status", source, {"state": "fault"})
        if key not in done:
            done.add(key)
            fault = context_core.append(
                run, "status", {"state": "fault", "part": "inbox", "ref": source[len("inbox:"):],
                                "why": "the artifact scan of message %s exited %d"
                                % (source[len("inbox:"):], done_scan.returncode)},
                by="tool", source=source)
            written.append("%s status fault" % fault["id"])

    version = load_json(os.path.join(data, "inbox", "inbox.json"), {}).get("version")
    write_atomic(cursor_path, json.dumps(
        {"seq": newest, "seq_floor": seq_file.get("seq"), "sizes": sizes, "version": version,
         "unscanned": unscanned},
        indent=2) + "\n")
    for line in written:
        print(line)
    print("cursor %d" % newest)
    for text in faulted:
        print(text, file=sys.stderr)
    return 1 if faulted else 0


def run_cli(argv):
    parser = argparse.ArgumentParser(prog="context-inbox")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("read")
    one.add_argument("--run", required=True)
    one.add_argument("--data-dir")
    one.add_argument("--budget", type=float, help="seconds after which no further line is read")
    args = parser.parse_args(argv)
    try:
        return read(args)
    except context_core.Refused as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(run_cli(sys.argv[1:]))
