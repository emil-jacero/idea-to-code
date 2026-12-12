"""Extract per-test features: transitive closure of helpers (same file, imported test modules,
base classes) and signals. Usage: python3 features.py > features.json (run from repo root)."""
import ast, json, sys, pathlib, collections
M = pathlib.Path("maintainer")
files = sorted(M.glob("test_*.py"))
mods = {}
for f in files:
    mods[f.stem] = ast.parse(f.read_text())

def index(tree):
    funcs, classes = {}, {}
    for n in tree.body:
        if isinstance(n, ast.FunctionDef): funcs[n.name] = n
        if isinstance(n, ast.ClassDef):
            classes[n.name] = n
    return funcs, classes
idx = {k: index(v) for k, v in mods.items()}
imports = {}
for k, t in mods.items():
    d = {}
    for n in t.body:
        if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("maintainer.test_"):
            for a in n.names: d[a.asname or a.name] = (n.module.split(".")[1], a.name)
    imports[k] = d

def methods_of(mod, cname, seen=None):
    out = {}
    funcs, classes = idx[mod]
    c = classes.get(cname)
    if not c: 
        imp = imports[mod].get(cname)
        if imp: return methods_of(imp[0], imp[1])
        return out
    for b in c.bases:
        bn = b.id if isinstance(b, ast.Name) else None
        if bn: out.update(methods_of(mod, bn))
    for n in c.body:
        if isinstance(n, ast.FunctionDef): out[n.name] = (mod, n)
        if isinstance(n, ast.Assign):
            pass
    return out

def closure(mod, cname, fn):
    seen = set(); stack = [(mod, fn)]; nodes = []
    meths = methods_of(mod, cname)
    while stack:
        m, f = stack.pop()
        if id(f) in seen: continue
        seen.add(id(f)); nodes.append((m, f))
        for n in ast.walk(f):
            if isinstance(n, ast.Call):
                fu = n.func
                if isinstance(fu, ast.Attribute) and isinstance(fu.value, ast.Name) and fu.value.id in ("self", "cls"):
                    t = meths.get(fu.attr)
                    if t: stack.append(t)
                elif isinstance(fu, ast.Name):
                    nm = fu.id
                    if nm in idx[m][0]: stack.append((m, idx[m][0][nm]))
                    elif nm in imports[m]:
                        im, on = imports[m][nm]
                        if on in idx[im][0]: stack.append((im, idx[im][0][on]))
                        elif on in idx[im][1]:  # class constructor: __init__
                            for k, v in methods_of(im, on).items():
                                if k in ("__init__",): stack.append(v)
                    elif nm in idx[m][1]:
                        for k, v in methods_of(m, nm).items():
                            if k == "__init__": stack.append(v)
    return nodes

def signals(nodes):
    s = collections.Counter(); calls = set(); strs = set()
    for m, f in nodes:
        for n in ast.walk(f):
            if isinstance(n, ast.Call):
                fu = n.func
                nm = fu.attr if isinstance(fu, ast.Attribute) else getattr(fu, "id", "")
                calls.add(nm)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) < 120:
                strs.add(n.value)
    return calls, strs

res = []
for mod, tree in mods.items():
    for c in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        ms = methods_of(mod, c.name)
        for n in c.body:
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"):
                nodes = closure(mod, c.name, n)
                calls, strs = signals(nodes)
                helpers = sorted({m[5:] + ":" + f.name for m, f in nodes if f is not n})
                res.append(dict(file=mod + ".py", cls=c.name, test=n.name, line=n.lineno,
                    calls=sorted(calls), strs=sorted(s for s in strs if any(x in s for x in (".md", ".py", ".yaml", ".yml", ".json", ".html", ".txt", "SKILL", "check_tree", "ledger"))),
                    helpers=helpers, nlines=n.end_lineno - n.lineno + 1))
json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else "features.json", "w"), indent=0)
print(len(res))
