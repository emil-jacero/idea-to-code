#!/usr/bin/env python3
"""context-propose: propose records that no one wrote, from an owner message or a transcript.

    context-propose message --run <run folder> --source <kind>:<ref>
    context-propose transcript --run <run folder> [--session <id>] [--since <time>]
                               [--passes <n>] [--rules <file>]

message reads the owner's text on standard input and asks the model, through the command in
`CONTEXT_MODEL`, for the lasting wants, likes, corrections, decisions and facts in it. The text goes to
the model on standard input only, and no shell runs. The model answers one JSON object
{"candidates": [{"type", "summary", "quote", "tags", "general"}]}. Each candidate becomes one `proposal`
record by `model` with the given source, and one line `<id> proposal <type>` is printed. A proposal waits
for a `confirm` of the owner.

The key `global.capture.proposals` of the checkout of the current folder (its workspace file first) sets
what a candidate becomes. With `confirm`, the default, a proposal that waits. With `direct`, the record of the
proposed type itself, by `model`, printed as `<id> <type>`; a candidate of type `unsure` stays a proposal. With
`off`, nothing is written, the model is not called and `off` is printed.

The open questions of the run go to the model with the message, and a candidate that answers one is dropped: the
agent records that answer with its why. A type the model cannot tell is written as `unsure`. With no model command
the proposer is off: one `status` of `part` `proposer` and `state` `off` per run, `off` printed, exit 0. A model
command that fails, or a reply that is not the JSON asked for, writes nothing: exit 1 with the cause on standard
error. A run folder that does not exist, or no text on standard input, exits 2.

Built so far: `message` and the key. `transcript` is not built yet.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402
import context_key  # noqa: E402

TYPES = ("want", "like", "correction", "decision", "claim", "unsure")

PROMPT = """You sort one message of the owner of a software project.
List each want, like, correction, decision or fact in the message that reaches past this one task and that
the project should keep. Skip a one-off order. When you cannot tell the type of an item, give the type
"unsure".

Answer with one JSON object and nothing else:
{"candidates": [{"type": "want|like|correction|decision|claim|unsure", "summary": "one sentence",
"quote": "the owner's own words", "tags": ["a few nouns"], "general": true, "answers_open_question": false}]}
A message with nothing to keep gives {"candidates": []}.

The run has the open questions listed below. The agent records the answer to an open question with its why, so
leave out each item of the message that answers one of them, or set "answers_open_question" to true on it.

%s

The message follows."""

NO_QUESTIONS = "(no open question)"


def open_asks(run):
    """The ask of each open question of the run, one bullet line each, or a note that there is none."""
    records = context_core.read(run)[0]
    open_ids = set(context_core.replay(records).open_questions)
    asks = []
    for record in records:
        if record.get("id") in open_ids:
            ask = context_core.body_of(record).get("ask")
            if isinstance(ask, str) and ask.strip():
                asks.append("- " + " ".join(ask.split()))
    return "\n".join(asks) if asks else NO_QUESTIONS


def parse_reply(reply):
    """The list of candidates in the reply of the model, or a ValueError."""
    text = reply.strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("the model reply is not JSON")
    value = json.loads(text[start:end + 1])
    candidates = value.get("candidates") if isinstance(value, dict) else None
    if not isinstance(candidates, list):
        raise ValueError("the model reply holds no list `candidates`")
    return [c for c in candidates if isinstance(c, dict)]


def proposal_body(candidate, text):
    """The body of a `proposal` for a candidate, or None when it holds no summary."""
    summary = candidate.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        return None
    kind = candidate.get("type")
    quote = candidate.get("quote")
    # The quote holds the owner's words: the model's quote when it is a piece of the text, else the text.
    if not isinstance(quote, str) or not quote.strip() or quote not in text:
        quote = text.strip()
    body = {"type": kind if kind in TYPES else "unsure", "summary": " ".join(summary.split()), "quote": quote}
    tags = candidate.get("tags")
    if isinstance(tags, list) and tags and all(isinstance(t, str) for t in tags):
        body["tags"] = tags
    if isinstance(candidate.get("general"), bool):
        body["general"] = candidate["general"]
    return body


def record_body(body):
    """The body of the record of the proposed type for a proposal body: the fields its type file requires."""
    kind, summary, quote = body["type"], body["summary"], body["quote"]
    if kind == "decision":
        return {"ask": summary, "choice": {"label": summary}, "pick": summary, "reason": quote}
    if kind == "claim":
        return {"claim": summary, "mark": "open", "source": quote}
    return {"text": summary, "quote": quote}


def proposer_off(run):
    """Write the one status that says the proposer is off, once per run."""
    def guard(records):
        for record in records:
            body = context_core.body_of(record)
            if record.get("type") == "status" and body.get("part") == "proposer" and body.get("state") == "off":
                return "the proposer is already marked off"
        return None
    try:
        context_core.append(run, "status", {"part": "proposer", "state": "off",
                                            "why": "no model command: no CONTEXT_MODEL and no claude on the PATH"},
                            by="tool", guard=guard)
    except context_core.Refused:
        pass


def message(run, source, text):
    if not os.path.isdir(run):
        return context_core.wrong("no run folder: %s" % run)
    if not text.strip():
        return context_core.wrong("message needs the owner's text on standard input")
    mode = context_key.capture_proposals(os.getcwd())
    if mode == "off":
        print("off")
        return 0
    try:
        reply = context_core.model(PROMPT % open_asks(run), text)
    except context_core.ModelOff:
        proposer_off(run)
        print("off")
        return 0
    except subprocess.CalledProcessError as error:
        cause = (error.stderr or "").strip() or "the model command exited with %s" % error.returncode
        print("the model command failed: %s" % cause, file=sys.stderr)
        return 1
    except (ValueError, OSError) as error:
        print("the model command cannot run: %s" % error, file=sys.stderr)
        return 1
    try:
        candidates = parse_reply(reply)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    for candidate in candidates:
        if candidate.get("answers_open_question") is True:
            continue
        body = proposal_body(candidate, text)
        if body is None:
            continue
        if mode == "direct" and body["type"] != "unsure":
            record = context_core.append(run, body["type"], record_body(body), by="model", source=source)
            print("%s %s" % (record["id"], body["type"]))
            continue
        record = context_core.append(run, "proposal", body, by="model", source=source)
        print("%s proposal %s" % (record["id"], body["type"]))
    return 0


def transcript(argv):
    raise NotImplementedError("context-propose transcript")


def run_command(argv):
    if argv[:1] == ["transcript"]:
        return transcript(argv[1:])
    if argv[:1] != ["message"]:
        return context_core.wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    rest = argv[1:]
    if len(rest) != 4 or rest[0] != "--run" or rest[2] != "--source":
        return context_core.wrong("message needs --run <run folder> --source <kind>:<ref>")
    run, source = rest[1], rest[3]
    return message(run, source, sys.stdin.read())


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
