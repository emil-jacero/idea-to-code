#!/usr/bin/env python3
"""Check the guide of the try-out against its patch and the text rules.

Usage: check_guide.py [<guide.json>] [<body.md>]

Prints ALL OK, or one line per problem, and exits 1 on a problem.
"""
import json
import re
import sys
from pathlib import Path

import patchlib

HERE = Path(__file__).parent
PATCH = HERE / "out" / "review.patch"

# The ten chapters of the try-out, each with the path prefixes of its files.
CHAPTERS = [
    ["S1/"], ["S2/"], ["S3/"], ["S4/", "S5/"], ["S6/", "S7/"], ["S8/"], ["S9/"],
    ["S10/", "S11/", "docs-pass/"], ["text-pass/", "fix-1/", "fix-2/"], ["openspec/"],
]


def main():
    guide_path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "guide.json"
    raw = guide_path.read_text(encoding="utf-8")
    g = json.loads(raw)
    files = patchlib.parse(PATCH)
    bad = []
    seen = {}
    if len(g["sections"]) != len(CHAPTERS):
        bad.append("%d chapters, not %d" % (len(g["sections"]), len(CHAPTERS)))
    for i, s in enumerate(g["sections"], 1):
        prefixes = CHAPTERS[i - 1] if i <= len(CHAPTERS) else []
        sentences = len(re.findall(r"[.!?](\s|$)", re.sub(r"`[^`]*`", "x", s["overview"])))
        if not s["diffs"]:
            bad.append("chapter %d holds no file" % i)
        if sentences > 9:
            bad.append("chapter %d: overview of about %d sentences" % (i, sentences))
        for df in s["diffs"]:
            f = df["file"]
            if f not in files:
                bad.append("not in patch: " + f)
            if f in seen:
                bad.append("twice: %s (chapters %d and %d)" % (f, seen[f], i))
            seen[f] = i
            if prefixes and not any(f.startswith(p) for p in prefixes):
                bad.append("chapter %d holds a file of another part: %s" % (i, f))
            if not df.get("summary", "").strip():
                bad.append("no summary: " + f)
            for nt in df.get("notes", []):
                side = nt.get("side", "new")
                ok = False
                for (o0, o1, n0, n1) in files.get(f, {"hunks": []})["hunks"]:
                    lo, hi = (n0, n1) if side == "new" else (o0, o1)
                    if lo <= nt["lineStart"] <= nt["lineEnd"] <= hi:
                        ok = True
                if not ok:
                    bad.append("note outside one hunk: %s %s-%s %s" % (f, nt["lineStart"], nt["lineEnd"], side))
    for f in files:
        if f not in seen and f not in g.get("unplacedFiles", []):
            bad.append("file of the patch not placed: " + f)
    body = Path(sys.argv[2]).read_text(encoding="utf-8") if len(sys.argv) > 2 else ""
    for name, text in (("guide", raw), ("body", body)):
        if "@" in text:
            bad.append("at-sign in " + name)
        if "—" in text or "–" in text:
            bad.append("dash character in " + name)
        prose = re.sub(r"`[^`]*`", "", text)
        if name == "guide":
            prose = "\n".join(v for v in strings(g, skip=("source", "file")))
            prose = re.sub(r"`[^`]*`", "", prose)
        if re.search(r"(?<![-\w])--(?![-\w>])", prose):
            bad.append("double hyphen as a dash in " + name)
        for short in (r"\bProduct\b(?! design)", r"\bArchitecture\b(?! design)", r"\bProgram\b(?! design)"):
            for m in re.finditer(short, prose):
                bad.append("short level form in %s: %r" % (name, prose[max(0, m.start() - 25):m.end() + 25]))
        if re.search(r"\bq\d+\b", prose):
            bad.append("ledger id in " + name)
    notes = sum(len(df.get("notes", [])) for s in g["sections"] for df in s["diffs"])
    print("chapters: %d, files placed: %d of %d, notes: %d, diagrams: %d, overview words: %d" % (
        len(g["sections"]), len(seen), len(files), notes,
        sum(1 for s in g["sections"] if s.get("diagram")), len(g.get("overview", {}).get("text", "").split())))
    print("\n".join(bad) or "ALL OK")
    return 1 if bad else 0


def strings(node, skip=()):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for item in node:
            yield from strings(item, skip)
    elif isinstance(node, dict):
        for key, value in node.items():
            if key not in skip:
                yield from strings(value, skip)


if __name__ == "__main__":
    sys.exit(main())
