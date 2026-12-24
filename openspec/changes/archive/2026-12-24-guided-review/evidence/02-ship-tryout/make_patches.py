#!/usr/bin/env python3
"""Build the patches of the try-out from the commits of the change idea-stages-and-ledger.

Usage: make_patches.py <repo checkout> <out folder>

It only reads the repo (git diff, git log). It writes into <out folder>:
- review.patch     one diff per part of the build, each under its own path prefix, then the plan
- parts.json       each part with its files and their added and removed lines
- overlap.txt      which files more than one part changed
- S2.diff          the full diff of slice S2 as plain git output (the attached file, form 1)
- S2-diff.md       the same diff as Markdown, one fenced diff block per file (form 2)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

CHANGE = "openspec/changes/idea-stages-and-ledger"
PLAN_GATE = "d96a5e5"
LAST = "88aee04"

# (prefix, name, from, to): the code commits of the build, in its order.
PARTS = [
    ("S1", "Every new entry names its parent", "d96a5e5", "8adf1d6"),
    ("S2", "A second look after a replacement", "8adf1d6", "52397a4"),
    ("S3", "A choice with its reasons and its doubt", "52397a4", "c851447"),
    ("S4", "The printed decisions file", "c851447", "9493398"),
    ("S5", "The decisions file follows the ledger", "9493398", "6829dc6"),
    ("S6", "The eight stages of the Idea phase", "6829dc6", "0363d2d"),
    ("S7", "The second look, the doubts, the refine", "0363d2d", "b429a7a"),
    ("S8", "The cut and the May affect field", "b429a7a", "80723ba"),
    ("S9", "The write stage, the plan gate, the briefs", "80723ba", "f40b9e5"),
    ("S10", "The reference documents and the stage map", "f40b9e5", "a7e4cb9"),
    ("text-pass", "The skill text pass", "a7e4cb9", "eaa4714"),
    ("S11", "No word limit on the reference documents", "eaa4714", "49f0f9e"),
    ("docs-pass", "The docs pass", "49f0f9e", "46ba48b"),
    ("fix-1", "The first fix round", "46ba48b", "1a134c6"),
    ("fix-2", "The second fix round", "1a134c6", "53c62fb"),
]
NOT_PLAN = [".", ":(exclude)%s" % CHANGE]


def git(repo, *args):
    run = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if run.returncode != 0:
        sys.exit("git %s failed: %s" % (" ".join(args), run.stderr))
    return run.stdout


def numstat(repo, a, b, paths):
    out = []
    for line in git(repo, "diff", "--numstat", "%s..%s" % (a, b), "--", *paths).splitlines():
        added, removed, path = line.split("\t")
        out.append({"file": path, "added": int(added), "removed": int(removed)})
    return out


def kind(path):
    name = path.rsplit("/", 1)[-1]
    if re.match(r"test_.*\.py$", name):
        return "Tests"
    if path.startswith("skills/") or path.endswith(".py"):
        return "Code"
    return "Other"


def fence(text):
    longest = max([len(m) for m in re.findall(r"`+", text)] or [0])
    return "`" * max(3, longest + 1)


def main():
    repo = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    patch = []
    parts = []
    seen = {}
    for prefix, name, a, b in PARTS:
        files = numstat(repo, a, b, NOT_PLAN)
        parts.append({"prefix": prefix, "name": name, "from": a, "to": b, "files": files})
        for f in files:
            seen.setdefault(f["file"], []).append(prefix)
        patch.append(git(repo, "diff", "--src-prefix=a/%s/" % prefix, "--dst-prefix=b/%s/" % prefix,
                         "%s..%s" % (a, b), "--", *NOT_PLAN))
    plan_files = numstat(repo, PLAN_GATE, LAST, [CHANGE])
    parts.append({"prefix": "", "name": "The plan since the plan gate", "from": PLAN_GATE, "to": LAST,
                  "files": plan_files})
    patch.append(git(repo, "diff", "%s..%s" % (PLAN_GATE, LAST), "--", CHANGE))
    (out / "review.patch").write_text("".join(patch))
    (out / "parts.json").write_text(json.dumps(parts, indent=1))

    net = numstat(repo, PLAN_GATE, LAST, NOT_PLAN)
    lines = ["Files outside the change folder, plan gate to the last commit: %d" % len(net),
             "Files that more than one part changed: %d" % len([f for f in seen if len(seen[f]) > 1]),
             "Added lines, net: %d; added lines, the parts summed: %d" % (
                 sum(f["added"] for f in net), sum(f["added"] for p in parts[:-1] for f in p["files"])),
             ""]
    for p in parts[:-1]:
        own = [f["file"] for f in p["files"] if len(seen[f["file"]]) == 1]
        lines.append("%-9s %2d files, %2d of them changed by no other part" % (p["prefix"], len(p["files"]), len(own)))
    lines.append("")
    for path in sorted(seen, key=lambda f: (-len(seen[f]), f)):
        if len(seen[path]) > 1:
            lines.append("%2d parts  %s  (%s)" % (len(seen[path]), path, ", ".join(seen[path])))
    (out / "overlap.txt").write_text("\n".join(lines) + "\n")

    prefix, name, a, b = PARTS[1]
    raw = git(repo, "diff", "%s..%s" % (a, b), "--", *NOT_PLAN)
    (out / "S2.diff").write_text(raw)
    md = ["# Slice S2: %s" % name, "",
          "The full diff of this slice: the commits after `%s` up to `%s`." % (a, b), ""]
    files = numstat(repo, a, b, NOT_PLAN)
    for group in ("Code", "Tests", "Other"):
        mine = [f for f in files if kind(f["file"]) == group]
        if not mine:
            continue
        md += ["## %s" % group, ""]
        for f in mine:
            body = git(repo, "diff", "%s..%s" % (a, b), "--", f["file"])
            body = body[body.index("@@"):] if "@@" in body else body
            mark = fence(body)
            md += ["### `%s` (+%d, -%d)" % (f["file"], f["added"], f["removed"]), "",
                   mark + "diff", body.rstrip("\n"), mark, ""]
    (out / "S2-diff.md").write_text("\n".join(md))
    print((out / "overlap.txt").read_text())


if __name__ == "__main__":
    main()
