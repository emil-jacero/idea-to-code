#!/usr/bin/env python3
"""context-search: find the earlier records that may say the same thing as a text.

    context-search find --run <run folder> [--all] [--type <type>]... [--limit <n>] [--rerank] [<text>]

Each hit is one line, best first: `<id> <run> <type> <score> <summary or first words>`. The records are ranked
by keywords (BM25, with light stemming) over their quote, summary and tags, and the fields that the type file of
the record marks with `search: true`. A hit is a suggestion and enforces nothing. It writes nothing.

`--all` searches every run folder of the project (the folders next to the run folder) in place of the one run.
`--type` keeps the records of the type named and may be repeated. `--limit` is the most hits, five when it is
left out. `--rerank` sends the top 20 keyword hits and the text to the model command in one call and prints only the
hits that the model picks, at most five, each marked `may repeat`; a model that is off or fails gives the keyword hits
and one line on standard error that the rerank is off. The text is read from standard input when the call gives none.

Exit 0 done, with or without hits. Exit 2 a wrong call: an unknown option, a bad `--limit`, no text, or no run
folder.
"""
import json
import math
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

wrong = context_core.wrong
body_of = context_core.body_of

LIMIT = 5
TOP = 20
RERANK_OFF = "rerank is off: no model answered, the keyword hits are shown"
RERANK_PROMPT = (
    "Below is a text, then up to 20 earlier records, one for each line as `<id> <summary>`. Pick the records that "
    "may say the same thing as the text. Answer with one JSON object and nothing else: "
    '{"picks": [<id>, ...]}, the ids of the records that may say the same thing, or {"picks": []} when none does.')
K1, B = 1.5, 0.75
_WORD = re.compile(r"[a-z0-9]+")


def stem(word):
    """A light stem: the endings `ing`, `ed`, `es` and `s` come off a word that stays at least three letters long."""
    for ending in ("ing", "ed", "es", "s"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[:-len(ending)]
    return word


def words(text):
    return [stem(w) for w in _WORD.findall(str(text).lower())]


def _texts(record, spec):
    """The strings of a record that the search reads: quote, summary, tags and the marked fields."""
    body = body_of(record)
    names = ["quote", "summary", "tags"] + [n for n, f in spec.get("fields", {}).items() if f.get("search")]
    found = []
    for name in dict.fromkeys(names):
        value = body.get(name)
        if isinstance(value, list):
            found.extend(str(v) for v in value)
        elif isinstance(value, str):
            found.append(value)
    return found


def _first_words(record, spec):
    body = body_of(record)
    for name in ["summary", "text", "quote"] + [n for n, f in spec.get("fields", {}).items() if f.get("search")]:
        if isinstance(body.get(name), str) and body[name].strip():
            return " ".join(body[name].split())
    return ""


def rank(records, query, known):
    """The records that share a word with the query, as (score, record), best first."""
    wanted = set(words(query))
    docs = []
    for record in records:
        spec = known.get(record.get("type"))
        if spec is None or not isinstance(record.get("id"), str):
            continue
        tokens = words(" ".join(_texts(record, spec)))
        if tokens:
            docs.append((record, spec, tokens))
    if not docs or not wanted:
        return []
    average = sum(len(t) for _r, _s, t in docs) / len(docs)
    containing = {w: sum(1 for _r, _s, t in docs if w in t) for w in wanted}
    scored = []
    for number, (record, spec, tokens) in enumerate(docs):
        score = 0.0
        for w in wanted:
            tf = tokens.count(w)
            if tf:
                idf = math.log((len(docs) - containing[w] + 0.5) / (containing[w] + 0.5) + 1)
                score += idf * tf * (K1 + 1) / (tf + K1 * (1 - B + B * len(tokens) / average))
        if score > 0:
            scored.append((-score, number, record, spec))
    scored.sort(key=lambda item: item[:2])
    return [(-s, r, spec) for s, _n, r, spec in scored]


def _records_of(run, every):
    """The records of the run folder, or of every run folder next to it."""
    if not every:
        return context_core.read(run)[0]
    project = os.path.dirname(os.path.abspath(run))
    records = []
    for name in sorted(os.listdir(project)):
        folder = os.path.join(project, name)
        if os.path.isdir(folder):
            records.extend(context_core.read(folder)[0])
    return records


def _print_hit(score, record, spec, mark=""):
    print("%s %s %s %.2f %s%s" % (record["id"], record.get("run", ""), record.get("type"), score,
                                  _first_words(record, spec), mark))


def _picks(reply):
    """The list of ids in the first JSON object of a model reply; ValueError when there is none."""
    start = reply.find("{")
    if start < 0:
        raise ValueError("no JSON object in the reply")
    value, _end = json.JSONDecoder().raw_decode(reply[start:])
    picks = value.get("picks") if isinstance(value, dict) else None
    if not isinstance(picks, list):
        raise ValueError("no list picks in the reply")
    return [p for p in picks if isinstance(p, str)]


def _rerank(ranked, query, limit):
    """The hits of `ranked` (the top 20) that the model picks, in keyword order, at most `limit`; None when the
    model is off, fails or answers in no form that is asked for."""
    top = ranked[:TOP]
    if not top:
        return []
    listing = "\n".join("%s %s" % (r["id"], _first_words(r, spec)) for _s, r, spec in top)
    try:
        reply = context_core.model(RERANK_PROMPT, "Text:\n%s\n\nRecords:\n%s" % (query, listing))
        picked = set(_picks(reply))
    except (context_core.ModelOff, subprocess.CalledProcessError, OSError, ValueError):
        return None
    return [hit for hit in top if hit[1]["id"] in picked][:limit]


def find(run, query, every=False, kinds=(), limit=LIMIT, rerank=False):
    records = _records_of(run, every)
    if kinds:
        records = [r for r in records if r.get("type") in kinds]
    ranked = rank(records, query, context_core.types())
    if rerank:
        picks = _rerank(ranked, query, min(limit, LIMIT))
        if picks is not None:
            for score, record, spec in picks:
                _print_hit(score, record, spec, " [may repeat]")
            return 0
        print(RERANK_OFF, file=sys.stderr)
    for score, record, spec in ranked[:limit]:
        _print_hit(score, record, spec)
    return 0


def picked(run, query, kinds=()):
    """The records of the run, of the types `kinds`, that the rerank picks for the text: a list of records, empty
    when none matches, and None when the model is off or fails (the caller then has no match to act on)."""
    records = [r for r in _records_of(run, False) if not kinds or r.get("type") in kinds]
    ranked = rank(records, query, context_core.types())
    picks = _rerank(ranked, query, LIMIT)
    return None if picks is None else [record for _score, record, _spec in picks]


def run_command(argv):
    if not argv or argv[0] != "find":
        return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    rest = argv[1:]
    run, text, every, kinds, limit, rerank = None, [], False, [], LIMIT, False
    i = 0
    while i < len(rest):
        arg = rest[i]
        if arg == "--all":
            every = True
            i += 1
        elif arg == "--rerank":
            rerank = True
            i += 1
        elif arg in ("--run", "--type", "--limit"):
            if i + 1 >= len(rest):
                return wrong("%s needs a value" % arg)
            value = rest[i + 1]
            if arg == "--run":
                run = value
            elif arg == "--type":
                kinds.append(value)
            else:
                if not value.isdigit() or int(value) < 1:
                    return wrong("--limit needs a whole number of at least 1, not: %s" % value)
                limit = int(value)
            i += 2
        elif arg.startswith("--"):
            return wrong("unknown option: %s" % arg)
        else:
            text.append(arg)
            i += 1
    if run is None:
        return wrong("find needs --run <run folder>")
    if not os.path.isdir(run):
        return wrong("no run folder: %s" % run)
    query = " ".join(text) if text else sys.stdin.read()
    if not query.strip():
        return wrong("find needs the text to match")
    return find(run, query, every, kinds, limit, rerank)


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
