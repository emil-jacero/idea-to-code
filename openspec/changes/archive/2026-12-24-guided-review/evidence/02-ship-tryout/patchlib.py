"""Read a unified diff: its files, their hunks and their lines with line numbers."""
import re


def parse(path):
    files = {}
    cur = None
    new = old = 0
    for line in open(path, encoding="utf-8").read().split("\n"):
        if line.startswith("diff --git "):
            cur = line.split(" b/", 1)[1]
            files[cur] = {"hunks": [], "lines": []}
            continue
        m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
        if m and cur:
            old, new = int(m.group(1)), int(m.group(3))
            ol = int(m.group(2) or 1)
            nl = int(m.group(4) or 1)
            files[cur]["hunks"].append((old, old + ol - 1, new, new + nl - 1))
            continue
        if cur is None or not files[cur]["hunks"]:
            continue
        if line.startswith("+") and not line.startswith("+++"):
            files[cur]["lines"].append(("new", new, line[1:]))
            new += 1
        elif line.startswith("-") and not line.startswith("---"):
            files[cur]["lines"].append(("old", old, line[1:]))
            old += 1
        elif line.startswith(" "):
            files[cur]["lines"].append(("ctx", new, line[1:]))
            new += 1
            old += 1
    return files
