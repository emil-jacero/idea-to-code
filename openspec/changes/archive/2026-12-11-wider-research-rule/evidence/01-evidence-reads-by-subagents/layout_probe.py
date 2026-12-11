"""Probe: how are transcripts laid out under <home>/.claude/projects?

Prints counts and record shapes only, no paths and no transcript text.
Run: python3 -I layout_probe.py --out layout-output.txt
"""
import collections
import json
import os
import re
import sys

if "--out" in sys.argv:
    sys.stdout = open(sys.argv[sys.argv.index("--out") + 1], "w", encoding="utf-8")

ROOT = os.path.join(os.path.expanduser("~"), ".claude", "projects")
ID = re.compile(r"^(wf_)?[0-9a-f]{8}-[0-9a-f-]+$")


def shape_of(parts, fn):
    """Path shape with ids replaced: <project>/<session>/subagents/agent-*.jsonl"""
    out = ["<project>"]
    for i, p in enumerate(parts[1:], 1):
        if i == 1:
            out.append("<session>")
        elif ID.match(p):
            out.append("<wf id>" if p.startswith("wf_") else "<id>")
        else:
            out.append(p)
    if fn.startswith("agent-"):
        out.append("agent-*" + fn[fn.index("."):] if "." in fn else "agent-*")
    elif fn.endswith(".jsonl"):
        out.append("<id>.jsonl")
    else:
        out.append("*" + os.path.splitext(fn)[1])
    return "/".join(out)


shapes = collections.Counter()
samples = {}
for dirpath, dirnames, filenames in os.walk(ROOT):
    rel = os.path.relpath(dirpath, ROOT)
    parts = [] if rel == "." else rel.split(os.sep)
    if not parts:
        continue
    for fn in filenames:
        s = shape_of(parts, fn)
        shapes[s] += 1
        if fn.endswith(".jsonl"):
            samples.setdefault(s, os.path.join(dirpath, fn))

print("transcript file shapes below <home>/.claude/projects (count, shape):")
for k, v in sorted(shapes.items(), key=lambda kv: -kv[1]):
    if k.endswith(".jsonl") or k.endswith(".meta.json"):
        print(" ", v, k)

print()
for shape, path in samples.items():
    types = collections.Counter()
    keys = collections.Counter()
    first = None
    side = collections.Counter()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if not isinstance(r, dict):
                continue
            if first is None and r.get("type") in ("user", "assistant"):
                first = r
            types[r.get("type")] += 1
            side[r.get("isSidechain")] += 1
            for k in r:
                keys[k] += 1
    print("SAMPLE of shape", shape)
    print("  record types", dict(types))
    print("  isSidechain values", dict(side))
    print("  record keys", sorted(keys))
    if first:
        msg = first.get("message")
        c = msg.get("content") if isinstance(msg, dict) else None
        print("  first user/assistant record: type=%s role=%s content=%s has agentId=%s" % (
            first.get("type"), msg.get("role") if isinstance(msg, dict) else None,
            type(c).__name__, "agentId" in first))
    meta = path[:-len(".jsonl")] + ".meta.json"
    if os.path.exists(meta):
        try:
            print("  meta.json keys", sorted(json.load(open(meta, encoding="utf-8"))))
        except Exception as e:
            print("  meta.json unreadable", type(e).__name__)

# Are sub-agent records inlined in the parent transcripts as sidechain records?
n_files = n_with_side = n_side = 0
for proj in os.listdir(ROOT):
    pd = os.path.join(ROOT, proj)
    if not os.path.isdir(pd):
        continue
    for fn in os.listdir(pd):
        if not fn.endswith(".jsonl"):
            continue
        n_files += 1
        hit = 0
        with open(os.path.join(pd, fn), encoding="utf-8", errors="replace") as f:
            for line in f:
                if '"isSidechain":true' in line or '"isSidechain": true' in line:
                    hit += 1
        if hit:
            n_with_side += 1
            n_side += hit
print()
print("top-level transcripts: %d; with isSidechain:true records: %d; such records: %d" % (
    n_files, n_with_side, n_side))
