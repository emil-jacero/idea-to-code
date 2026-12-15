#!/usr/bin/env python3
"""context-search: find the earlier records that may say the same thing as a text.

    context-search find --run <run folder> [--all] [--type <type>]... [--limit <n>] [<text>]

Each hit is one line, best first: `<id> <run> <type> <score> <summary or first words>`. The records are ranked
by keywords (BM25, with light stemming) over their quote, summary and tags, and the fields that the type file of
the record marks with `search: true`. A hit is a suggestion and enforces nothing. It writes nothing.

`--all` searches every run folder of the project (the folders next to the run folder) in place of the one run.
`--type` keeps the records of the type named and may be repeated. `--limit` is the most hits, five when it is
left out. The text is read from standard input when the call gives none.

Exit 0 done, with or without hits. Exit 2 a wrong call: an unknown option, a bad `--limit`, no text, or no run
folder.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

wrong = context_core.wrong
body_of = context_core.body_of

LIMIT = 5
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


def find(run, query, every=False, kinds=(), limit=LIMIT):
    records = _records_of(run, every)
    if kinds:
        records = [r for r in records if r.get("type") in kinds]
    for score, record, spec in rank(records, query, context_core.types())[:limit]:
        print("%s %s %s %.2f %s" % (record["id"], record.get("run", ""), record.get("type"), score,
                                    _first_words(record, spec)))
    return 0


def run_command(argv):
    if not argv or argv[0] != "find":
        return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    rest = argv[1:]
    run, text, every, kinds, limit = None, [], False, [], LIMIT
    i = 0
    while i < len(rest):
        arg = rest[i]
        if arg == "--all":
            every = True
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
    return find(run, query, every, kinds, limit)


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
