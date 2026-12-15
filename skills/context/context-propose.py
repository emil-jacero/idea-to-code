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
error. A run folder that does not exist, no text on standard input, or a `--source` that is not `<kind>:<ref>` with a
known kind exits 2, before the log is read or written and before the model is called.

transcript is the net of the end of a phase. It reads the stretch of the session `--session` (default
`CLAUDE_CODE_SESSION_ID`) from `--since` (default the time of the run's newest `started` event, else the whole
file), the owner's and the agent's text of the session and of its sub-agents, as `context-artifacts transcript`
finds them, and asks the model, in `--passes` passes (default 2), for each choice the agent made. The model
answers {"candidates": [{"ask", "summary", "quote", "tags"}]}, the quote a piece of the stretch; a quote that is
none is kept as the model wrote it. The lines of the
file `--rules` (one rule per line) go to the model: a choice that a rule dictates is left out. The passes are
joined, each choice once. Code drops a choice whose ask equals the ask of a `decision` or a `question` of the
run, with case, emphasis marks, spacing and closing punctuation set aside, and a choice that the search picks
with the rerank among the `decision` and `question` records of the run (the choice recorded in other words); each
other choice becomes a `proposal`
of type `decision` by `model` (what the key `global.capture.proposals` makes of it is as for `message`), one
line `<id> proposal decision` printed for each. A session with no transcript, a missing rules file or a run
folder that does not exist exits 2; the exits of the model are as for `message`.
"""
import argparse
import importlib.util
import json
import os
import re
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
    """The body of the record of the proposed type for a proposal body: the fields its type file requires.
    A decision takes its ask from the `body` text of the proposal when it holds one, else from the summary."""
    kind, summary, quote = body["type"], body["summary"], body["quote"]
    if kind == "decision":
        return {"ask": body.get("body") or summary, "choice": [{"label": summary}], "pick": summary, "reason": quote}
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


def ask_model(prompt, text):
    """The reply of the model, or an exit code when it is off or fails: `(reply, None)` or `(None, code)`."""
    try:
        return context_core.model(prompt, text), None
    except context_core.ModelOff:
        return None, "off"
    except subprocess.CalledProcessError as error:
        cause = (error.stderr or "").strip() or "the model command exited with %s" % error.returncode
        print("the model command failed: %s" % cause, file=sys.stderr)
        return None, 1
    except (ValueError, OSError) as error:
        print("the model command cannot run: %s" % error, file=sys.stderr)
        return None, 1


def write_proposal(run, mode, body, source):
    """Write one proposal body as a `proposal`, or as its own record in `direct` mode, and print its line."""
    if mode == "direct" and body["type"] != "unsure":
        record = context_core.append(run, body["type"], record_body(body), by="model", source=source)
        print("%s %s" % (record["id"], body["type"]))
    else:
        record = context_core.append(run, "proposal", body, by="model", source=source)
        print("%s proposal %s" % (record["id"], body["type"]))


def message(run, source, text):
    if not os.path.isdir(run):
        return context_core.wrong("no run folder: %s" % run)
    problem = context_core.source_problem(source)
    if problem:
        return context_core.wrong(problem)
    if not text.strip():
        return context_core.wrong("message needs the owner's text on standard input")
    mode = context_key.capture_proposals(os.getcwd())
    if mode == "off":
        print("off")
        return 0
    reply, failed = ask_model(PROMPT % open_asks(run), text)
    if failed == "off":
        proposer_off(run)
        print("off")
        return 0
    if failed:
        return failed
    try:
        candidates = parse_reply(reply)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    for candidate in candidates:
        if candidate.get("answers_open_question") is True:
            continue
        body = proposal_body(candidate, text)
        if body is not None:
            write_proposal(run, mode, body, source)
    return 0


NET_PROMPT = """You read a stretch of the transcript of a software project's work: the owner's words and the
agent's words, marked [owner] and [agent]. List each choice the agent made that the project should keep: a
question that the agent settled, with the option it took. Skip a choice that one of the rules below dictates, a
routine step, and a one-off order of the owner.

This is pass %d of %d. Read the whole stretch and list every choice you find, also one that a quick reading
passes over.

Answer with one JSON object and nothing else:
{"candidates": [{"ask": "the question the choice decided", "summary": "one sentence", "quote": "the agent's own
words, copied from the stretch", "tags": ["a few nouns"]}]}
A stretch with no choice to keep gives {"candidates": []}.

The rules that dictate choices:
%s

The stretch follows."""

NO_RULES = "(no rule)"
_artifacts = []
_search = []


def artifacts():
    """The module of `context-artifacts.py`, which reads the transcript files, loaded once."""
    if not _artifacts:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "context-artifacts.py")
        spec = importlib.util.spec_from_file_location("context_artifacts", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _artifacts.append(module)
    return _artifacts[0]


def search_module():
    """The module of `context-search.py`, loaded once."""
    if not _search:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "context-search.py")
        spec = importlib.util.spec_from_file_location("context_search", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _search.append(module)
    return _search[0]


def is_recorded(run, body):
    """True when the search, with the types `decision` and `question` of the run and the rerank, picks a record
    for the choice. The query is the ask, the summary and the quote. A model that is off or fails picks none."""
    query = " ".join(str(t) for t in (body.get("body"), body["summary"], body.get("quote")) if t)
    return bool(search_module().picked(run, query, ("decision", "question")))


def stretch_text(run, files, since):
    """The owner's and the agent's text of the transcript files from `since`, one `[author] text` block each."""
    reader = artifacts()
    blocks = []
    for path, agent in files:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for raw in handle:
                try:
                    entry = json.loads(raw)
                except ValueError:
                    continue
                if not isinstance(entry, dict):
                    continue
                when = reader.parse_clock(entry.get("timestamp"))
                if since is not None and when is not None and when < since:
                    continue
                for author, text in reader.line_texts(entry, agent is not None):
                    if author in ("owner", "agent") and text.strip():
                        blocks.append("[%s] %s" % (author, text.strip()))
    return "\n\n".join(blocks)


def norm_ask(ask):
    """An ask with case, emphasis marks, spacing and closing punctuation set aside."""
    text = re.sub(r"[*_`~]", "", ask).casefold()
    return " ".join(text.split()).rstrip(" .,;:!?")


def recorded_asks(run):
    """The normal form of the ask of each `decision` and `question` of the run."""
    asks = set()
    for record in context_core.read(run)[0]:
        if record.get("type") in ("decision", "question"):
            ask = context_core.body_of(record).get("ask")
            if isinstance(ask, str) and norm_ask(ask):
                asks.add(norm_ask(ask))
    return asks


def net_body(candidate, text):
    """The proposal body of a choice of the net, or None when it holds no summary. The quote is the model's
    words, also when they are no exact piece of the stretch; with no quote, it is the summary, never the stretch."""
    quote = candidate.get("quote")
    body = proposal_body({"type": "decision", "summary": candidate.get("summary"), "quote": quote,
                          "tags": candidate.get("tags")}, text)
    if body is not None:
        body["quote"] = quote.strip() if isinstance(quote, str) and quote.strip() else body["summary"]
    ask = candidate.get("ask")
    if body is not None and isinstance(ask, str) and ask.strip():
        body["body"] = " ".join(ask.split())
    return body


def transcript(argv):
    parser = argparse.ArgumentParser(prog="context-propose transcript")
    parser.add_argument("--run", required=True)
    parser.add_argument("--session")
    parser.add_argument("--since")
    parser.add_argument("--passes", type=int, default=2)
    parser.add_argument("--rules")
    args = parser.parse_args(argv)
    if not os.path.isdir(args.run):
        return context_core.wrong("no run folder: %s" % args.run)
    if args.passes < 1:
        return context_core.wrong("--passes is at least 1")
    rules = NO_RULES
    if args.rules:
        try:
            with open(args.rules, encoding="utf-8") as handle:
                lines = [line.strip() for line in handle if line.strip()]
        except OSError as error:
            return context_core.wrong("the rules file cannot be read: %s" % error)
        rules = "\n".join("- " + line for line in lines) or NO_RULES
    reader = artifacts()
    top = reader.checkout_of(os.getcwd())
    session = args.session or os.environ.get("CLAUDE_CODE_SESSION_ID") or ""
    files = reader.transcript_files(session, top or os.getcwd())
    if not files:
        return context_core.wrong("no transcript for the session: %s" % (session or "(none named)"))
    source = "transcript:%s" % session
    problem = context_core.source_problem(source)
    if problem:
        return context_core.wrong(problem)
    if args.since:
        since = reader.parse_clock(args.since)
        if since is None:
            return context_core.wrong("--since is not a time: %s" % args.since)
    else:
        since = reader.started_time(args.run)
    mode = context_key.capture_proposals(os.getcwd())
    if mode == "off":
        print("off")
        return 0
    text = stretch_text(args.run, files, since)
    chosen = []
    for number in range(1, args.passes + 1):
        reply, failed = ask_model(NET_PROMPT % (number, args.passes, rules), text)
        if failed == "off":
            proposer_off(args.run)
            print("off")
            return 0
        if failed:
            return failed
        try:
            chosen.extend(parse_reply(reply))
        except ValueError as error:
            print(error, file=sys.stderr)
            return 1
    seen = recorded_asks(args.run)
    for candidate in chosen:
        body = net_body(candidate, text)
        if body is None:
            continue
        key = norm_ask(body.get("body") or body["summary"])
        if key in seen:
            continue
        if is_recorded(args.run, body):
            continue
        seen.add(key)
        write_proposal(args.run, mode, body, source)
    return 0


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
