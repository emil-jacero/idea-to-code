"""Count the files of each part of the debt-skill build by Plannotator's kinds."""
import re, subprocess, sys, json
REPO = sys.argv[1]
PARTS = [  # name, from (exclusive), to (inclusive)
    ("S1 pick and release", "5985842", "0e8edd7"),
    ("S2 sorted list", "0e8edd7", "d7fd392"),
    ("S3 issue from an entry", "d7fd392", "2cfa816"),
    ("S4 proposals for picked entries", "2cfa816", "980fbb2"),
    ("S5 the debt skill text", "980fbb2", "607b782"),
    ("S6 the thread of the skill", "607b782", "e38c6ca"),
    ("docs pass", "e38c6ca", "fe5a332"),
    ("fix round 1", "393e7c3", "3621208"),
    ("fix round 2", "788cb43", "ba8b439"),
    ("fix round 3", "1aedcde", "1969134"),
    ("fix round 4", "6a25526", "e995513"),
    ("fix round 5", "113f18c", "8cd2ab4"),
]
TEST_DIRS = {"__tests__", "__snapshots__", "__fixtures__", "__mocks__", "test", "tests", "spec", "e2e", "fixtures", "testdata", "testfixtures"}
DOC_DIRS = {"docs", "doc", "documentation"}
def kind(path):
    parts = path.split("/"); base = parts.pop()
    if re.match(r"^test_.+\.py$|^.+_test\.py$|^conftest\.py$", base) or any(p.lower() in TEST_DIRS for p in parts):
        return "test"
    if re.search(r"\.(md|mdx|markdown|rst|adoc)$", base, re.I) or re.match(r"^(readme|changelog|license|licence)", base, re.I) or any(p.lower() in DOC_DIRS for p in parts):
        return "docs"
    return "code"
def own_kind(path):  # the repo's own view: a skill text is product, not documentation
    k = kind(path)
    if k == "docs" and path.startswith("skills/"):
        return "skill text"
    return k
rows = []; seen = {}
for name, a, b in PARTS:
    out = subprocess.run(["git", "-C", REPO, "diff", "--numstat", f"{a}..{b}", "--", ".", ":(exclude)openspec/changes"], capture_output=True, text=True).stdout
    agg = {}
    for line in out.splitlines():
        add, rem, path = line.split("\t")
        k = own_kind(path); pk = kind(path)
        x = agg.setdefault(k, [0, 0, 0]); x[0] += 1; x[1] += int(add) if add != "-" else 0; x[2] += int(rem) if rem != "-" else 0
        seen.setdefault(path, []).append(name.split()[0] if name.startswith("S") else name)
    rows.append((name, agg))
print("| Part | code | tests | skill text | docs |"); print("| --- | --- | --- | --- | --- |")
tot = {}
for name, agg in rows:
    def c(k):
        v = agg.get(k)
        if v:
            t = tot.setdefault(k, [0, 0]); t[0] += v[0]; t[1] += v[1]
        return f"{v[0]} files, +{v[1]}" if v else "-"
    print(f"| {name} | {c('code')} | {c('test')} | {c('skill text')} | {c('docs')} |")
print("| **All parts** | " + " | ".join(f"{tot.get(k,[0,0])[0]} files, +{tot.get(k,[0,0])[1]}" for k in ("code", "test", "skill text", "docs")) + " |")
multi = {p: v for p, v in seen.items() if len(v) > 1}
print(); print(len(seen), "files in all;", len(multi), "changed by more than one part")
for p, v in sorted(multi.items(), key=lambda kv: -len(kv[1]))[:8]:
    print(" ", p, "<-", ", ".join(v))
