"""Throwaway: render the 13 site pages with markdown-it-py. Run: .venv/bin/python render.py <repo root>"""
import posixpath, re, json, sys
from pathlib import Path
from markdown_it import MarkdownIt
from markdown_it.presets import gfm_like2

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()  # the repo root
OUT = Path(__file__).parent / "out"
PAGES = ["README.md"] + ["docs/reference/%s.md" % n for n in
    "README explore propose build verify pull-request-and-archive other-roads optional-parts setup".split()] + \
    ["examples/project-rules.md", "examples/verify.md", "profiles/TEMPLATE.md"]
GH = "https://github.com/emil-jacero/idea-to-code/blob/main/"

# --- copied from maintainer/check_tree.py lines 1355-1376 (+ Doc.fenced, line 633) ---
def slug(heading):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"[`*]", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")

def fenced(lines):
    inside, marker, result = False, "", set()
    for number, line in enumerate(lines, 1):
        stripped = line.lstrip()
        match = re.match(r"(`{3,}|~{3,})", stripped)
        if not inside and match:
            inside, marker = True, match.group(1)[0] * 3
            result.add(number)
        elif inside:
            result.add(number)
            if stripped.startswith(marker) and stripped.strip(marker[0] + " \t") == "":
                inside = False
    return result

def heading_anchors(lines):
    found = {}
    fen, seen = fenced(lines), {}
    for number, line in enumerate(lines, 1):
        match = re.match(r" {0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
        if number in fen or not match:
            continue
        base = slug(match.group(1))
        count = seen.get(base, 0)
        seen[base] = count + 1
        found[number] = base if count == 0 else "%s-%d" % (base, count)
    return found
# --- end copy ---

def rewrite(href, page):
    """Return (new_href, kind, target_page, anchor)."""
    if re.match(r"^([a-z][a-z0-9+.-]*:|//|#)", href, re.I):
        return href, None, None, None
    path, _, anchor = href.partition("#")
    if not path:
        return href, None, None, None
    target = posixpath.normpath(posixpath.join(posixpath.dirname(page), path))
    if target in PAGES:
        new = posixpath.relpath(target[:-3] + ".html", posixpath.dirname(page) or ".")
        return new + ("#" + anchor if anchor else ""), "page", target, anchor
    if target.endswith(".html") or target.endswith(".svg") and target.startswith("diagrams/"):
        return href, "keep", target, anchor
    return GH + target + ("#" + anchor if anchor else ""), "github", target, anchor

def make_md():
    md = MarkdownIt("gfm-like2", {"linkify": False})
    return md

stats = {"alerts_src": 0, "alerts_out": 0, "tables": 0, "details": 0, "rewritten": [], "images": [], "gh": [], "keep": []}
anchors_by_page, html_by_page = {}, {}
md = make_md()
OUT.mkdir(exist_ok=True)
for page in PAGES:
    src = (ROOT / page).read_text()
    lines = src.splitlines()
    anchors = heading_anchors(lines)
    stats["alerts_src"] += len(re.findall(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", src, re.M))
    tokens = md.parse(src)
    for t in tokens:
        if t.type == "heading_open" and t.map:
            t.attrSet("id", anchors[t.map[0] + 1])
        if t.type == "inline" and t.children:
            for c in t.children:
                if c.type == "link_open":
                    new, kind, target, anc = rewrite(c.attrGet("href"), page)
                    if kind:
                        c.attrSet("href", new)
                        rec = (page, c.attrGet("href"), kind, target, anc)
                        if kind == "page": stats["rewritten"].append(rec)
                        elif kind == "github": stats["gh"].append(rec)
                        else: stats["keep"].append(rec)
                elif c.type == "image":
                    stats["images"].append((page, c.attrGet("src")))
    html = md.renderer.render(tokens, md.options, {})
    html_by_page[page] = html
    anchors_by_page[page] = set(re.findall(r'\bid="([^"]+)"', html))
    stats["alerts_out"] += len(re.findall(r'class="markdown-alert markdown-alert-', html))
    stats["tables"] += html.count("<table")
    stats["details"] += html.count("<details")
    o = OUT / (page[:-3] + ".html")
    o.parent.mkdir(parents=True, exist_ok=True)
    o.write_text(html)

misses = []
for page, href, kind, target, anc in stats["rewritten"]:
    if anc and anc not in anchors_by_page[target]:
        misses.append((page, href, target, anc))
left_md = [(p, m) for p, h in html_by_page.items() for m in re.findall(r'href="([^"]*\.md[^"]*)"', h)]
print("alerts source/out:", stats["alerts_src"], stats["alerts_out"])
print("per-page alerts:", {p: h.count("markdown-alert markdown-alert-") for p, h in html_by_page.items()})
print("tables:", stats["tables"], " details:", stats["details"], " <details src:", sum((ROOT/p).read_text().count("<details") for p in PAGES))
print("page links rewritten:", len(stats["rewritten"]), " with anchor:", sum(1 for r in stats["rewritten"] if r[4]))
print("github links:", len(stats["gh"]), sorted({r[3] for r in stats["gh"]}))
print("kept links:", stats["keep"])
print("anchor misses:", misses)
print(".md hrefs left:", left_md)
print("images:", stats["images"])
print("raw html img/a/src refs:", sorted({m for h in html_by_page.values() for m in re.findall(r'<(?:img|a)\b[^>]*(?:src|href)="([^"]+)"', h) if not m.startswith(("http","#"))} - {r[1] for r in stats["rewritten"]}))
