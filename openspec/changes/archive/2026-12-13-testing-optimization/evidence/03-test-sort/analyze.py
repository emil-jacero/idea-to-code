"""Per-file table, shared helpers used only by WORD tests, and cross-file imports."""
import json, csv, collections, ast, pathlib
rows = list(csv.DictReader(open("tests.tsv"), delimiter="\t"))
feat = {(t["file"], t["cls"], t["test"]): t for t in json.load(open("features.json"))}
by = collections.defaultdict(collections.Counter)
for r in rows: by[r["file"]][r["kind"]] += 1
tot = collections.Counter()
lines = ["file | tests | WORD | CODE | CONTRACT | MIXED | whole file deletable"]
lines.append("--- | --- | --- | --- | --- | --- | ---")
for f in sorted(by):
    c = by[f]; n = sum(c.values()); tot.update(c)
    dele = "yes" if c["WORD"] == n else "no"
    lines.append(f"{f} | {n} | {c['WORD']} | {c['CODE']} | {c['CONTRACT']} | {c['MIXED']} | {dele}")
lines.append(f"TOTAL | {sum(tot.values())} | {tot['WORD']} | {tot['CODE']} | {tot['CONTRACT']} | {tot['MIXED']} |")
open("table.md", "w").write("\n".join(lines) + "\n")
# helpers: which kinds of tests reach each helper
users = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    t = feat[(r["file"], r["class"], r["test"])]
    for h in t["helpers"]: users[h][r["kind"]] += 1
word_only = sorted((h, sum(c.values())) for h, c in users.items() if c["WORD"] and not (c["CODE"] or c["CONTRACT"] or c["MIXED"]))
with open("word_only_helpers.txt", "w") as fh:
    for h, n in word_only: fh.write(f"{h}\t{n} tests\n")
# imports between test files
M = pathlib.Path("maintainer")
imp = collections.defaultdict(set)
for p in M.glob("test_*.py"):
    for n in ast.parse(p.read_text()).body:
        if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("maintainer.test_"):
            for a in n.names: imp[n.module.split(".")[1]].add((p.stem, a.name))
deletable = {f[:-3] for f in by if by[f]["WORD"] == sum(by[f].values())}
with open("imports.txt", "w") as fh:
    for mod, s in sorted(imp.items()):
        for user, name in sorted(s):
            fh.write(f"{mod}\t{name}\t<- {user}\t{'user-deletable' if user in deletable else 'user-KEPT'}\t{'mod-deletable' if mod in deletable else 'mod-kept'}\n")
print(open("table.md").read())
print(len(word_only), "word-only helpers")
