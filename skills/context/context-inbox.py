#!/usr/bin/env python3
"""context-inbox: read the Plannotator Inbox of a run's linked threads into its log.

    context-inbox read --run <run folder> [--data-dir <folder>]

`read` finds the Plannotator project whose `project.json` names the root of the primary checkout
(the git folder of the current directory), keeps the lines of the threads that the run linked with
an `event` of kind `thread`, copies each new raw line of those threads to `inbox/<thread id>.jsonl`
in the run folder, and writes an `interaction` record of kind `reaction` for each reaction that was
settled and delivered. It also matches each card of a linked thread (a question line of the Inbox) to
an open question of the run by the normalized first line (`context_core.first_line_key`), and writes
a `status` `sent` that names the question, with `<message id>/<key>` in `ref`, once for each card.
When the card's answer was sent (`sent_reply_id` set, not skipped), it also writes one `answer` by
`owner` for the question: the pick in `choice` or the owner's own words in `other`, the note as `why`
and `quote`, and `inbox:<message id>/<key>#<seq>` as source. A saved pick or a skipped card writes none.
For a thread it links, it also writes an `interaction` for each annotation line that was sent and not
removed (a `comment` on message text with the selected words in `words`, or an `annotation` of a file of an
attachment or of a guided review, with the file and lines in `of`), once for each annotation id, and a
`verdict` for each review or attachment verdict on a reply of the owner. A draft, a removed comment and a
reaction that was undone or never settled give none.
For each attachment of a message of a linked thread it writes one `artifact` of kind `attachment`, with
`author` `owner` or `agent`, the path as `location` and `normalized` (the home folder is written
`<home>/`), and `name`, `size`, `media_type` and `sha256` (Plannotator's `sent_sha256`) of the attachment,
and no content of the file. A later snapshot of the same message writes no second artifact for an
attachment that the log already names (`inbox:<message id>/<attachment id>#<seq>` as source).
It prints one line `<id> <type> <kind>` for each record it writes, then
`cursor <seq>`, and writes `inbox-cursor.json` (the last `seq`, the floor of `seq.json`, the size
of each file read and the Plannotator version). It only reads Plannotator's files. A run with no
linked thread gets no write at all, so a thread linked later is read from the start.

A card is matched to the open question of its first line first, else to the newest question of that line
that the run settled (an answer in the chat, a drop or a replace). A card whose answer was sent after its
question was settled writes one `interaction` of kind `late-answer` that names the question, with the card in
`of`, the pick in `pick` and the note in `text`, and no `answer`. When the pick differs from the answer that
settled the question, or the question holds no answer, it also writes a `status` `fault` with part `inbox`
that names the settled answer (when there is one) and the late answer, lists both on standard error and
exits 1; the cursor moves past the line, so the fault is written once.

A card whose answer was sent and whose first line matches no question of the run, open or settled,
is a fault: the reader writes a `status` `fault` with part `inbox` and the card's id `<message id>/<key>`
in `card`, lists the card on standard error and exits 1. The records before it stay and the cursor
moves past its line, so the fault is written once.

Before it writes a record it checks each new line: a `v` other than 1, a kind that its file does not
hold, or a known record without a field the reader relies on is a format break. A field it does not
know is ignored. On a format break it writes no record, leaves the cursor as it was, prints the
`seq`, the kind and the field on standard error, and exits 1; the lines of linked threads up to the
break line are still copied raw.

A file smaller than at the last read, or a `seq.json` below the cursor, makes the read start from the
first line again. On every read a line whose `seq` and id a record of the log already names in its
source gives no second record, so a read that stopped before it wrote the cursor writes nothing twice.
`--budget <seconds>`: once it is spent the reader reads no further line, writes the cursor for the
lines consumed and exits 0; each record it wrote is whole.

`--data-dir` defaults to `PLANNOTATOR_DATA_DIR`, else `<home>/.plannotator`.
Exit 0 done, 1 a format break, an unmatched answered card or a late answer that differs, 2 a wrong call: no run folder, or a `--data-dir` that does not exist.
No data folder by default (no `--data-dir`) is not a wrong call: with a linked thread the reader writes one
`status` `off` with part `inbox` per run and exits 0; with no linked thread it writes nothing.
"""
import argparse
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

CURSOR = "inbox-cursor.json"
FILES = ("messages.jsonl", "questions.jsonl", "annotations.jsonl")
KIND_OF_FILE = {"messages.jsonl": "message", "questions.jsonl": "question",
                "annotations.jsonl": "annotation"}
# The fields of the line and of its record that the reader relies on, by kind.
RELIES_ON = {"message": (("id",), ("record", "thread_id")),
             "question": (("id",), ("record", "message_id"), ("record", "key"), ("record", "prompt")),
             "annotation": (("id",), ("record", "thread_id"))}


def primary_root():
    """The root of the primary checkout of the current folder, or the folder itself."""
    done = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                          capture_output=True, text=True)
    if done.returncode == 0 and done.stdout.strip():
        return os.path.dirname(done.stdout.strip().rstrip("/"))
    return os.getcwd()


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
    """Every line of the three files of a project as (seq, raw bytes, parsed, file name), and each file's size."""
    lines, sizes = [], {}
    for name in FILES:
        path = os.path.join(folder, name)
        try:
            with open(path, "rb") as f:
                data = f.read()
        except OSError:
            continue
        sizes[os.path.join(os.path.basename(folder), name)] = len(data)
        for raw in data.split(b"\n"):
            if not raw.strip():
                continue
            try:
                parsed = json.loads(raw)
            except ValueError:
                continue
            if isinstance(parsed, dict) and isinstance(parsed.get("seq"), int):
                lines.append((parsed["seq"], raw, parsed, name))
    lines.sort(key=lambda item: item[0])
    return lines, sizes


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


def sent_answer(record):
    """The body of the answer record of a question line whose answer was sent, else None.

    A pick that is saved and not sent (`sent_reply_id` null) and a skipped question give None."""
    answer = record.get("answer")
    if not isinstance(answer, dict) or not record.get("sent_reply_id") or answer.get("skipped"):
        return None
    body = {}
    picked = [label for label in answer.get("selected") or [] if isinstance(label, str) and label]
    words = answer.get("other") or answer.get("text")
    if picked:
        body["choice"] = ", ".join(picked)
    elif isinstance(words, str) and words:
        body["other"] = words
    else:
        return None
    note = answer.get("note")
    if isinstance(note, str) and note:
        body["why"] = note
        body["quote"] = note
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
        for key, field in (("name", "name"), ("size", "size"), ("media_type", "media_type"),
                           ("sent_sha256", "sha256")):
            value = item.get(key)
            if isinstance(value, bool) or not isinstance(value, (str, int)):
                continue
            if (key == "size") == isinstance(value, int):
                body[field] = value
        found.append((item["id"], author, body))
    return found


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

    threads = linked_threads(context_core.read(run)[0])
    if not threads:
        print("cursor %d" % cursor)
        return 0
    if not os.path.isdir(data):
        # No Plannotator data folder (not a wrong call): one `off` note per run, then exit 0.
        records = context_core.read(run)[0]
        if not any(r.get("type") == "status" and (r.get("body") or {}).get("part") == "inbox"
                   and (r.get("body") or {}).get("state") == "off" for r in records):
            made = context_core.append(run, "status", {"state": "off", "part": "inbox"}, by="tool")
            print("%s status off" % made["id"])
        return 0
    started = time.monotonic()
    spent = False
    loaded = [read_lines(folder) for folder in projects_of(data, primary_root())]
    # A file smaller than at the last read, or a `seq.json` below the cursor, tells of a rewrite
    # (a deleted thread): read from the start, and let the log's sources keep each line to one record.
    seq_file = load_json(os.path.join(data, "inbox", "seq.json"), {})
    floor = seq_file.get("seq") if isinstance(seq_file.get("seq"), int) else None
    before = previous.get("sizes") if isinstance(previous.get("sizes"), dict) else {}
    shrunk = any(isinstance(before.get(key), int) and size < before[key]
                 for _, found in loaded for key, size in found.items())
    if shrunk or (floor is not None and floor < cursor):
        cursor = 0
    newest, sizes = cursor, {}
    pending = []
    broke = None
    records = context_core.read(run)[0]
    known_sources = {r.get("source") for r in records}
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
    chat_answers = {}  # question id -> its newest answer record
    for r in records:
        if r.get("type") == "answer":
            for about in r.get("about") or []:
                chat_answers[about] = r
    late_done = {(r.get("body") or {}).get("of") for r in records
                 if r.get("type") == "interaction" and (r.get("body") or {}).get("kind") == "late-answer"}
    sent_refs = {(about, (r.get("body") or {}).get("ref"))
                 for r in records if r.get("type") == "status" and (r.get("body") or {}).get("state") == "sent"
                 for about in r.get("about") or []}
    answered = set()
    seen_attachments = {src.split("#")[0] for src in known_sources if isinstance(src, str)}
    written_pairs = {(r.get("source"), (r.get("body") or {}).get("kind")) for r in records
                     if r.get("type") == "interaction"}
    was_sent = {}
    removed = {}
    thread_of = {}
    raw_by_thread = {}
    was_settled = {}
    for lines, found in loaded:
        sizes.update(found)
        for seq, raw, parsed, name in lines:
            if args.budget is not None and time.monotonic() - started >= args.budget:
                spent = True
                break
            fresh = seq > cursor
            if fresh and broke is None:
                field = format_break(parsed, name)
                if field is not None:
                    broke = (seq, parsed.get("kind"), field, name)
            elif fresh:
                continue
            record = parsed.get("record") if isinstance(parsed.get("record"), dict) else {}
            thread = record.get("thread_id")
            label = settled(record) if parsed.get("kind") == "message" else None
            newest = max(newest, seq)
            if parsed.get("kind") == "message":
                thread_of[parsed.get("id")] = thread
            if parsed.get("kind") == "question" and fresh and broke is None \
                    and thread_of.get(record.get("message_id")) in threads:
                match = open_by_line.get(context_core.first_line_key(record.get("prompt", "")))
                if match is not None and (match, parsed.get("id")) not in sent_refs:
                    sent_refs.add((match, parsed.get("id")))
                    pending.append(("sent", "inbox:%s#%d" % (parsed.get("id"), seq), match, parsed.get("id")))
                body = sent_answer(record)
                if match is not None and body is not None and match not in answered:
                    answered.add(match)
                    pending.append(("answer", "inbox:%s#%d" % (parsed.get("id"), seq), match, body))
                line = context_core.first_line_key(record.get("prompt", ""))
                if body is not None and match is None and line not in known_lines:
                    pending.append(("fault", "inbox:%s#%d" % (parsed.get("id"), seq), None, parsed.get("id")))
                elif body is not None and match is None and parsed.get("id") not in late_done \
                        and "inbox:%s#%d" % (parsed.get("id"), seq) not in known_sources:
                    late_done.add(parsed.get("id"))
                    pending.append(("late", "inbox:%s#%d" % (parsed.get("id"), seq), known_lines[line],
                                    (parsed.get("id"), body)))
            if thread in threads:
                if fresh:
                    raw_by_thread.setdefault(thread, []).append(raw)
                ident = parsed.get("id")
                if broke is None and label is not None and not was_settled.get(ident) and fresh:
                    source = "inbox:%s#%d" % (ident, seq)
                    if source not in known_sources:
                        pending.append(("reaction", source, thread, label))
                if parsed.get("kind") == "message":
                    was_settled[ident] = label is not None
                    if fresh and broke is None:
                        for attached, _, body in attachment_bodies(record):
                            stem = "inbox:%s/%s" % (ident, attached)
                            if stem not in seen_attachments:
                                seen_attachments.add(stem)
                                pending.append(("artifact", "%s#%d" % (stem, seq), None, body))
                        for body in verdict_bodies(record):
                            source = "inbox:%s#%d" % (ident, seq)
                            if (source, "verdict") not in written_pairs:
                                written_pairs.add((source, "verdict"))
                                pending.append(("interaction", source, None, body))
                if parsed.get("kind") == "annotation":
                    removed[ident] = bool(record.get("removed_at"))
                    body = annotation_body(record)
                    if body is not None and fresh and broke is None and not was_sent.get(ident):
                        source = "inbox:%s#%d" % (ident, seq)
                        if (source, body["kind"]) not in written_pairs:
                            written_pairs.add((source, body["kind"]))
                            pending.append(("interaction", source, ident, body))
                    if record.get("sent_reply_id"):
                        was_sent[ident] = True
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
    written = []
    faulted = []
    named = {(r.get("source"), r.get("type"), (r.get("body") or {}).get("kind") or (r.get("body") or {}).get("state"))
             for r in records if isinstance(r.get("source"), str) and r["source"].startswith("inbox:")}
    for item in pending:
        if (item[1], *{"sent": ("status", "sent"), "answer": ("answer", None), "fault": ("status", "fault"),
                       "late": ("interaction", "late-answer"), "artifact": ("artifact", "attachment")}.get(
                           item[0], ("interaction", item[3].get("kind") if isinstance(item[3], dict) else "reaction"))) in named:
            continue
        if item[0] == "interaction":
            _, source, annotation, body = item
            if annotation is not None and removed.get(annotation):
                continue
            made = context_core.append(run, "interaction", body, by="owner", source=source)
            written.append("%s interaction %s" % (made["id"], body["kind"]))
            continue
        if item[0] == "artifact":
            _, source, _, body = item
            made = context_core.append(run, "artifact", body, by="tool", source=source)
            written.append("%s artifact attachment" % made["id"])
            continue
        if item[0] == "fault":
            _, source, _, card = item
            made = context_core.append(run, "status", {"state": "fault", "part": "inbox", "card": card},
                                       by="tool", source=source)
            written.append("%s status fault" % made["id"])
            faulted.append("answered card matches no question of the run: %s" % card)
            continue
        if item[0] == "late":
            _, source, question, (card, body) = item
            pick = body.get("choice") or body.get("other")
            late = {"kind": "late-answer", "of": card, "pick": pick}
            if body.get("why"):
                late["text"] = body["why"]
            made = context_core.append(run, "interaction", late, by="owner", source=source, about=[question])
            written.append("%s interaction late-answer" % made["id"])
            settled_answer = chat_answers.get(question)
            settled_pick = ((settled_answer or {}).get("body") or {}).get("choice") \
                or ((settled_answer or {}).get("body") or {}).get("other")
            if settled_answer is None or settled_pick != pick:
                if settled_answer is None:
                    why = "late answer %s on card %s (%s); the question holds no answer" % (made["id"], card, pick)
                else:
                    why = "late answer %s on card %s (%s) differs from answer %s (%s)" % (
                        made["id"], card, pick, settled_answer["id"], settled_pick)
                fault = context_core.append(
                    run, "status", {"state": "fault", "part": "inbox", "card": card, "why": why},
                    by="tool", source=source, about=[question] + ([settled_answer["id"]] if settled_answer else []))
                written.append("%s status fault" % fault["id"])
                faulted.append(why)
            continue
        if item[0] == "answer":
            _, source, question, body = item
            made = context_core.append(run, "answer", body, by="owner", source=source, about=[question])
            written.append("%s answer" % made["id"])
            continue
        if item[0] == "sent":
            _, source, question, ref = item
            made = context_core.append(run, "status", {"state": "sent", "ref": ref},
                                       by="tool", source=source, about=[question])
            written.append("%s status sent" % made["id"])
            continue
        _, source, thread, label = item
        made = context_core.append(run, "interaction",
                                   {"kind": "reaction", "of": thread, "reaction": label},
                                   by="owner", source=source)
        written.append("%s interaction reaction" % made["id"])

    version = load_json(os.path.join(data, "inbox", "inbox.json"), {}).get("version")
    write_atomic(cursor_path, json.dumps(
        {"seq": newest, "seq_floor": seq_file.get("seq"), "sizes": sizes, "version": version},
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
