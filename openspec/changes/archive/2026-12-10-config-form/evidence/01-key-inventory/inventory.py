"""Count the mentions of the keys of i2c.yaml in a checkout of the kit.

Usage: python3 inventory.py <root> [keys|files|blocks|groups]
"""
import os
import re
import sys
from collections import Counter

ROOT = sys.argv[1]
MODE = sys.argv[2] if len(sys.argv) > 2 else "keys"
SKIP_DIRS = {".git", ".claude", "node_modules", "__pycache__", "site", "_site"}
SKIP_PREFIX = ("openspec/changes/archive",)
EXT = {".md", ".py", ".yaml", ".yml", ".json", ".html", ".svg", ".txt", ".css", ".toml"}

KEY = re.compile(
    r"(?<![\w./-])(?:"
    r"(?:parts|gates|agents|workspace)\.[a-z_]+(?:\.[a-z_]+)*"
    r"|commands\.(?:check|test|test_files|slice_check|test_check)\b"
    r"|rules\.(?:commit|release|pull_request|merge|decision_records|written_standards|tracking|own|text)(?:\.[a-z_]+)*"
    r")"
)
BLOCK = re.compile(r"`(parts|gates|commands|rules|agents|workspace)`(?:\s+block)?|(parts|gates|commands|rules|agents|workspace):\s*$", re.M)

keys = Counter()
files = Counter()
blocks = Counter()
groups = Counter()
group_files = {}

for dirpath, dirnames, filenames in os.walk(ROOT):
    rel_dir = os.path.relpath(dirpath, ROOT)
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    if any(rel_dir.startswith(p) for p in SKIP_PREFIX):
        dirnames[:] = []
        continue
    for name in filenames:
        if os.path.splitext(name)[1] not in EXT:
            continue
        path = os.path.join(dirpath, name)
        rel = os.path.relpath(path, ROOT)
        try:
            text = open(path, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        found = KEY.findall(text)
        # a file extension after a key-like word is no key: skip "rules.md"-like hits
        found = [k for k in found if not re.search(r"\.(md|py|yaml|yml|json|html)$", k)]
        if found:
            files[rel] += len(found)
            top = rel.split(os.sep)
            if top[0] == "maintainer":
                group = "maintainer/fixtures" if len(top) > 1 and top[1] == "fixtures" else "maintainer (tests, scripts)"
            elif top[0] == "openspec":
                group = "/".join(top[:2])
            elif top[0] == "docs":
                group = "/".join(top[:2])
            else:
                group = top[0]
            groups[group] += len(found)
            group_files.setdefault(group, set()).add(rel)
            for k in found:
                keys[k] += 1
        for m in BLOCK.finditer(text):
            blocks[(m.group(1) or m.group(2))] += 1

if MODE == "keys":
    for k, n in sorted(keys.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{n:5d}  {k}")
    print(f"total mentions: {sum(keys.values())}, distinct keys: {len(keys)}")
elif MODE == "files":
    for f, n in sorted(files.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{n:5d}  {f}")
    print(f"total mentions: {sum(files.values())}, files: {len(files)}")
elif MODE == "groups":
    for g, n in sorted(groups.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{n:5d}  {len(group_files[g]):3d} files  {g}")
    print(f"total mentions: {sum(groups.values())}, files: {len(files)}")
elif MODE == "blocks":
    for b, n in sorted(blocks.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{n:5d}  {b}")
