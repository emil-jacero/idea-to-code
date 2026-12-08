"""Check the form and the guardrails of workflow.html, the walkthrough of one change.
Reads only; writes nothing.

Usage: python3 -I maintainer/check_page.py [page]

By default the script reads workflow.html at the repo root, the parent of
`maintainer/`. An optional path names another page. The script reads no file of
docs/reference/ or diagrams/: it only checks that each relative link of the page
names a file of the tree.

The form of the walkthrough is found by data attributes, not by class names:

- `<section data-screen id>`: the screens start, idea, build, verify, ship and try-it,
  in this order and once each. A screen of a retired phase (explore, propose,
  pull-request-and-archive) is named as one that is not a screen of the walkthrough.
- try-it holds a link to README.md and a link to docs/reference/README.md.
- Each phase screen holds one `<ol data-panel>` with at least one step
  `<li data-step id="<phase>-<n>">`, `n` from 1 without a gap, each with text; one
  element with `data-owner`; one `<details data-what-if>` with a `<summary>`; and one
  `<details data-loop>` with a `<summary>` and one `<svg>`.

The guardrails: under 2,500 words outside SVG, no id twice, every in-page link
resolves, every `<details>` has a `<summary>`, every popovertarget names a popover,
colours only in the token blocks, no dash, no private word, no version number, and
the page frame with one small inline script.

An optional file, `maintainer/private-words.txt` (git-ignored), adds a
maintainer's own search words to the leak check. One line per word:
`<label><TAB><regex>`. A line that starts with `#` is a comment. A label that
starts with `tree:` is for the tree checker only. The label `allow` marks a hit
that is fine: its regex matches the page text around the hit marked `<<hit>>`.

Prints one line per check (PASS or FAIL with the details) and exits 1 if any
check fails.
"""

import posixpath
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
PAGE = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "workflow.html"
PRIVATE = HERE / "private-words.txt"
LIMIT = 2500
STYLE = re.compile(r"<style>.*?</style>", re.S)

SKIP = {"svg", "style", "script", "title"}
VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class Counter(HTMLParser):
    """Count the words outside SVG, style, script and title; inside <main> when it exists."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.in_main = 0
        self.saw_main = False
        self.all_text = []
        self.main_text = []

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        if tag == "main":
            self.in_main += 1
            self.saw_main = True

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in SKIP and self.skip:
            self.skip -= 1
        if tag == "main" and self.in_main:
            self.in_main -= 1

    def handle_data(self, data):
        if self.skip:
            return
        self.all_text.append(data)
        if self.in_main:
            self.main_text.append(data)


def count_words(path):
    parser = Counter()
    with open(path, encoding="utf-8") as handle:
        parser.feed(handle.read())
    text = parser.main_text if parser.saw_main else parser.all_text
    return len(" ".join(text).split())


def load_private():
    """Read the private file. Returns (patterns, allow rules, info line)."""
    if not PRIVATE.is_file():
        return [], [], ("# private words: none (%s is absent), only the generic checks run"
                        % PRIVATE.name)
    patterns, allow = [], []
    for number, line in enumerate(PRIVATE.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        label, _, regex = line.partition("\t")
        if not regex:
            print(f"FAIL  private  {PRIVATE.name}:{number} is not `<label><TAB><regex>`")
            sys.exit(1)
        try:
            re.compile(regex, re.I)
        except re.error as error:
            print(f"FAIL  private  {PRIVATE.name}:{number} bad regex: {error}")
            sys.exit(1)
        if label == "allow":
            allow.append(regex)
        elif not label.startswith("tree:"):
            patterns.append((label.removeprefix("page:"), regex))
    return patterns, allow, f"# private words: {len(patterns)} patterns, {len(allow)} allow rules from {PRIVATE.name}"


PRIVATE_PATTERNS, PRIVATE_ALLOW, PRIVATE_INFO = load_private()
print(PRIVATE_INFO)

page = PAGE.read_text(encoding="utf-8")
results = []


def report(name, problems, info=""):
    results.append(not problems)
    head = "PASS" if not problems else "FAIL"
    print(f"{head}  {name}" + (f"  ({info})" if info else ""))
    for p in problems[:40]:
        print("      -", p)


class Node:
    """An element of the page: its tag, its attributes and its children (nodes and text)."""

    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.children = tag, attrs, []

    def all(self, test):
        """The elements below this one, in document order, for which test(node) is true."""
        out = []
        for child in self.children:
            if isinstance(child, Node):
                if test(child):
                    out.append(child)
                out.extend(child.all(test))
        return out

    def text(self):
        return " ".join("".join(c if isinstance(c, str) else c.text() for c in self.children).split())


class Walker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.hrefs, self.links, self.tags = [], [], [], []
        self.root = Node("", {})
        self.nodes = [self.root]
        self.svg_depth = 0
        self.popover_ids = set()
        self.popovertargets = []
        self.tag_stack = []
        self.details_stack = []
        self.details_without_summary = []
        self.details_count = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == "svg":
            self.svg_depth += 1
        if "id" in a:
            self.ids.append((a["id"], self.svg_depth > 0))
            if a["id"] and "popover" in a:
                self.popover_ids.add(a["id"])
        if a.get("href", "").startswith("#"):
            self.hrefs.append(a["href"][1:])
        for attr in ("href", "src"):
            if a.get(attr) and not a[attr].startswith("#"):
                self.links.append(a[attr])
        if "popovertarget" in a:
            self.popovertargets.append(a["popovertarget"] or "")
        if tag == "summary" and self.tag_stack and self.tag_stack[-1] == "details" and self.details_stack:
            self.details_stack[-1]["has_summary"] = True
        if tag == "details":
            self.details_count += 1
            self.details_stack.append({"id": a.get("id", ""), "line": self.getpos()[0], "has_summary": False})
        node = Node(tag, a)
        self.nodes[-1].children.append(node)
        if tag not in VOID:
            self.tag_stack.append(tag)
            self.nodes.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in self.tag_stack:
            while self.tag_stack:
                popped = self.tag_stack.pop()
                self.nodes.pop()
                if popped == "svg" and self.svg_depth:
                    self.svg_depth -= 1
                if popped == "details" and self.details_stack:
                    entry = self.details_stack.pop()
                    if not entry["has_summary"]:
                        self.details_without_summary.append(entry)
                if popped == tag:
                    break

    def handle_data(self, data):
        self.nodes[-1].children.append(data)


w = Walker()
w.feed(page)
w.close()
ids = [i for i, _ in w.ids]

# 1. words outside SVG
words = count_words(str(PAGE))
report("words outside SVG", [] if words < LIMIT else [f"{words} words, under {LIMIT} required"],
       f"{words} of {LIMIT}")

# 2. no id twice anywhere (page and inline SVG)
dup = sorted({i for i in ids if ids.count(i) > 1})
report("no id used twice", [f"{i}: {ids.count(i)} times" for i in dup], f"{len(ids)} ids")

# 3. every in-page link resolves
idset = set(ids)
report("every href=\"#...\" resolves", sorted({h for h in w.hrefs if h not in idset}), f"{len(w.hrefs)} links")

# 5. every <details> has a <summary> child
missing_summary = list(w.details_without_summary) + [e for e in w.details_stack if not e["has_summary"]]
probs = [
    f"details#{e['id']} (line {e['line']}): missing <summary> child" if e["id"]
    else f"details (line {e['line']}): missing <summary> child"
    for e in missing_summary
]
report("every <details> has a <summary>", probs, f"{w.details_count} details")

# 5b. every popovertarget resolves to an existing element id with a popover attribute
probs = []
for target in w.popovertargets:
    if not target:
        probs.append("empty popovertarget attribute")
    elif target not in idset:
        probs.append(f"popovertarget={target!r}: no element with id {target!r}")
    elif target not in w.popover_ids:
        probs.append(f"popovertarget={target!r}: target has no popover attribute")
report("every popovertarget resolves to a popover", probs, f"{len(w.popovertargets)} targets")

# 6. no colour outside the token blocks
styles = re.findall(r"<style>(.*?)</style>", page, re.S)
probs = []
if len(styles) != 1:
    probs.append(f"{len(styles)} style elements")
css = styles[0] if styles else ""
css_wo = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
blocks = [
    re.compile(r"^:root \{[^}]*\}", re.M),
    re.compile(r"@media \(prefers-color-scheme: dark\) \{\s*:root:not\(\[data-theme=\"light\"\]\) \{[^}]*\}\s*\}"),
    re.compile(r":root\[data-theme=\"dark\"\] \{[^}]*\}"),
]
rest = css_wo
for b in blocks:
    found = b.findall(rest)
    if len(found) != 1:
        probs.append(f"token block {b.pattern[:40]!r} found {len(found)} times")
    rest = b.sub("", rest)
NAMED = ("white black red green blue gray grey silver maroon purple fuchsia lime olive yellow navy "
         "teal aqua orange pink brown gold beige ivory tan crimson coral salmon khaki violet indigo "
         "plum orchid lavender cyan magenta").split()
colour = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(|(?<![-\w])(?:" +
                    "|".join(NAMED) + r")(?![-\w])", re.I)
for m in colour.finditer(rest):
    line = rest[:m.start()].count("\n")
    probs.append(f"style: {m.group(0)!r} near {rest[max(0, m.start() - 40):m.end() + 10]!r}")
body = STYLE.sub("", page)
for m in re.finditer(r"\b(fill|stroke|color|stop-color|bgcolor)=\"([^\"]*)\"", body):
    if m.group(2) not in ("none", "currentColor"):
        probs.append(f"attribute {m.group(0)}")
if re.search(r"\sstyle=", body):
    probs.append("a style attribute")
report("no colour outside the token blocks", probs)

# 7. no em-dash or en-dash
probs = []
for ch, name in (("\u2014", "em-dash"), ("\u2013", "en-dash")):
    if ch in page:
        probs.append(f"{name} x{page.count(ch)}")
for ent in ("&mdash;", "&ndash;", "&#8212;", "&#8211;", "&#x2014;", "&#x2013;"):
    if ent in page.lower():
        probs.append(ent)
report("no em-dash or en-dash", probs)

# 8. no private word: local paths, email addresses, and the words of the private file
LOCAL_PATH = r"/var/home|/home/|(?-i:/Users/)|(?<![\w.])~/|file://|\b[A-Za-z]:\\"
EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
scan = re.sub(r"/\*.*?\*/", " ", page, flags=re.S)
probs = []
for label, source in [("local path", LOCAL_PATH), ("email address", EMAIL)] + PRIVATE_PATTERNS:
    for m in re.finditer(source, scan, re.I):
        marked = f"{scan[max(0, m.start() - 40):m.start()]}<<{m.group(0)}>>{scan[m.end():m.end() + 40]}"
        if any(re.search(rule, marked, re.I) for rule in PRIVATE_ALLOW):
            continue
        probs.append(f"{label}: {m.group(0)!r}")
report("no private word", sorted(set(probs)))

# 8b. no version number outside SVG except the date of the status line and OpenSpec 2.x
outside = re.sub(r"<svg\b.*?</svg>", " ", body, flags=re.S)
outside_text = re.sub(r"<[^>]+>", " ", outside)
vers = [v for v in re.findall(r"\b\d+\.\d+(?:\.\d+)?\b", outside_text)]
report("no version number", vers, "OpenSpec 2.x allowed")

# 9. the page frame: a full document, and one small script last inside the body
probs = []
if not page.startswith("<!doctype html>\n"):
    probs.append("does not start with <!doctype html>")
for t in ("html", "head", "body"):
    n = len(re.findall(r"<\s*" + t + r"\b", page, re.I))
    c = len(re.findall(r"<\s*/\s*" + t + r"\s*>", page, re.I))
    if n != 1 or c != 1:
        probs.append(f"<{t}> opens {n} times and closes {c} times, once each is required")
if len(re.findall(r"<!doctype", page, re.I)) != 1:
    probs.append("not exactly one doctype")
if not re.search(r'<html lang="[a-z-]+">', page):
    probs.append("<html> has no lang")
m_head = re.search(r"<head>(.*?)</head>", page, re.S)
head = m_head.group(1) if m_head else ""
if not re.search(r'<meta charset="utf-8">', head):
    probs.append('head has no <meta charset="utf-8">')
if not re.search(r'<meta name="viewport" content="width=device-width, initial-scale=1">', head):
    probs.append("head has no viewport meta")
if len(re.findall(r"<title>[^<]+</title>", head)) != 1:
    probs.append("head does not hold exactly one title")
if re.search(r"<meta\b[^>]*\bclaude:", page, re.I):
    probs.append("a claude: meta tag")
if not re.match(r'<!doctype html>\n<html lang="[a-z-]+">\n<head>\n', page):
    probs.append("the page does not start with the doctype, <html lang> and <head> on lines of their own")
if "</head>\n<body>\n" not in page:
    probs.append("</head> is not followed directly by <body>")
# one small inline script is allowed (for views, marks and disclosure): it is the last
# thing inside the body, has no attribute, is under 120 lines and uses no network or storage
scripts = re.findall(r"<script\b([^>]*)>(.*?)</script>", page, re.S | re.I)
if len(scripts) != 1 or len(re.findall(r"<script\b", page, re.I)) != len(scripts):
    probs.append(f"{len(re.findall(r'<script\b', page, re.I))} script elements, exactly one required")
if not re.search(r"</script>\n</body>\n</html>\n?$", page):
    probs.append("the script is not the last thing inside the body")
for attrs, code in scripts:
    if attrs.strip():
        probs.append(f"script with attributes {attrs.strip()!r}")
    if len(code.strip().splitlines()) >= 120:
        probs.append(f"script of {len(code.strip().splitlines())} lines, under 120 allowed")
    for api in ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "sendBeacon", "import(",
                "localStorage", "sessionStorage", "indexedDB", "document.cookie", "src="):
        if api in code:
            probs.append(f"script uses {api}")
for m in re.finditer(r"\b(?:href|src)=\"(https?:[^\"]+)\"", page):
    u = m.group(1)
    if not (u.startswith("https://fonts.googleapis.com/") or u == "https://github.com/mattpocock/skills"):
        probs.append(f"external {u}")
report("page frame: doctype, html lang, head with charset, viewport and title, body, one small script last", probs)

# 10. the screens, once each and in order
SCREENS = ("start", "idea", "build", "verify", "ship", "try-it")
PHASES = SCREENS[1:-1]
screens = w.root.all(lambda n: "data-screen" in n.attrs)
found = [n.attrs.get("id") or "" for n in screens]
probs = [f"{s}: no screen <section data-screen id=\"{s}\">" for s in SCREENS if s not in found]
probs += [f"{s or '(no id)'}: not a screen of the walkthrough" for s in found if s not in SCREENS]
probs += [f"{s}: {found.count(s)} screens" for s in sorted({s for s in found if found.count(s) > 1})]
probs += [f"data-screen on <{n.tag}>, <section> required" for n in screens if n.tag != "section"]
got = [s for s in dict.fromkeys(found) if s in SCREENS]
want = [s for s in SCREENS if s in got]
for g, x in zip(got, want):
    if g != x:
        probs.append(f"{g}: stands where {x} belongs, the order is {', '.join(SCREENS)}")
        break
report("the screens in order: " + ", ".join(SCREENS), probs, f"{len(screens)} screens")
by_id = {}
for n in screens:
    by_id.setdefault(n.attrs.get("id"), n)

# 11. the closing screen links to the install steps of README.md and to docs/reference/README.md
probs = []
if "try-it" in by_id:
    paths = {posixpath.normpath(unquote(urlsplit(n.attrs.get("href", "")).path) or ".")
             for n in by_id["try-it"].all(lambda n: n.tag == "a")}
    for target, what in (("README.md", "the install steps"), ("docs/reference/README.md", "the reference")):
        if target not in paths:
            probs.append(f"try-it: no link to {target} ({what})")
else:
    probs.append("try-it: no closing screen")
report("the closing screen links to README.md and docs/reference/README.md", probs)

# 12. each phase screen: one panel of steps <phase>-1, <phase>-2, ..., each with text
probs = []
for phase in (p for p in PHASES if p in by_id):
    panels = by_id[phase].all(lambda n: "data-panel" in n.attrs)
    if len(panels) != 1:
        probs.append(f"{phase}: {len(panels)} panels <ol data-panel>, one required")
        continue
    if panels[0].tag != "ol":
        probs.append(f"{phase}: the panel is <{panels[0].tag}>, <ol data-panel> required")
    steps = panels[0].all(lambda n: "data-step" in n.attrs)
    if not steps:
        probs.append(f"{phase}: the panel holds no step <li data-step>")
    for number, node in enumerate(steps, 1):
        sid, want_id = node.attrs.get("id") or "(no id)", f"{phase}-{number}"
        if sid != want_id:
            probs.append(f"{sid}: step {number} of the panel of {phase}, the id {want_id} required")
        if node.tag != "li":
            probs.append(f"{sid}: a step on <{node.tag}>, <li data-step> required")
        if not node.text():
            probs.append(f"{sid}: the step holds no text")
report("each phase screen holds a panel of steps", probs, f"{len(PHASES)} phases")

# 13. each phase screen: one owner note, one What if, one loop diagram with one svg
probs = []
for phase in (p for p in PHASES if p in by_id):
    screen = by_id[phase]
    owners = screen.all(lambda n: "data-owner" in n.attrs)
    if len(owners) != 1:
        probs.append(f"{phase}: {len(owners)} owner notes (data-owner), one required")
    for attr, name in (("data-what-if", "What if"), ("data-loop", "loop diagram")):
        parts = screen.all(lambda n: attr in n.attrs)
        if len(parts) != 1:
            probs.append(f"{phase}: {len(parts)} {name} <details {attr}>, one required")
            continue
        node = parts[0]
        if node.tag != "details":
            probs.append(f"{phase}: the {name} is <{node.tag}>, <details {attr}> required")
        if not any(isinstance(c, Node) and c.tag == "summary" for c in node.children):
            probs.append(f"{phase}: the {name} has no <summary>")
        if attr == "data-loop":
            svgs = node.all(lambda n: n.tag == "svg")
            if len(svgs) != 1:
                probs.append(f"{phase}: the loop diagram holds {len(svgs)} <svg>, one required")
report("each phase screen holds an owner note, a What if and a loop diagram", probs)

# 14. each relative link of the page names a file of the tree
probs = []
for link in sorted(set(w.links)):
    parts = urlsplit(link)
    if parts.scheme or parts.netloc or not parts.path:
        continue
    target = (PAGE.resolve().parent / unquote(parts.path)).resolve()
    if not target.is_relative_to(REPO) or not target.is_file():
        probs.append(f"{link}: names no file of the tree")
report("every relative link names a file of the tree", probs, f"{len(set(w.links))} links")

ok = all(results)
print("ALL PASS" if ok else "SOME CHECKS FAIL")
sys.exit(0 if ok else 1)
