#!/usr/bin/env python3
"""Build the public site of the `idea-to-code` plugin repo.

Run:  python3 maintainer/build_site.py --out DIR [--tree DIR]

The script reads the tree (default: the repo root, the parent of `maintainer/`) and
writes only into DIR. It needs the packages of `maintainer/requirements-site.txt`
(`markdown-it-py` and `mdurl`). Without them it prints one SKIP line, writes no site and
exits 0; when the environment variable `CI` is set it exits 1 and names that file.

The site keeps the paths of the repo. The 13 reader documents (PAGES) are rendered with
the preset `gfm-like2` and written at their own path with `.html`. `workflow.html` is
written as `index.html`. `diagrams/*.svg` are copied. Each page gets the top bar (Walkthrough, Reference, Set up) and the title of its first heading;
`site.css` is the token blocks of `workflow.html` followed by `maintainer/site.css`. No other file of the tree gets a
page: a link to one goes to the file on the `main` branch of the repository.

Heading ids are the anchors of `maintainer/check_tree.py` (its `heading_anchors`), so the
anchors that check validates in the sources are the anchors of the site.

After writing, the script checks each link of the output that points into the site: the
file must exist, and so must the anchor. A broken link fails the build (exit 1).
"""

import argparse
import html
import json
import os
import posixpath
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True  # importing check_tree must not write into the repo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:
    from markdown_it import MarkdownIt
except ImportError:
    if os.environ.get("CI"):
        sys.exit("FAIL  build_site.py: markdown-it-py is not installed; install the packages of "
                 "maintainer/requirements-site.txt (maintainer/README.md)")
    print("SKIP  build_site.py: markdown-it-py is not installed (maintainer/requirements-site.txt)")
    sys.exit(0)

import check_tree  # noqa: E402

PAGES = (["README.md"]
         + ["docs/reference/%s.md" % name for name in
            "README explore propose build verify pull-request-and-archive other-roads "
            "optional-parts setup".split()]
         + ["examples/project-rules.md", "examples/verify.md", "profiles/TEMPLATE.md"])
WALKTHROUGH = "workflow.html"
SITE_NAME = "idea-to-code"
MANIFEST = ".claude-plugin/plugin.json"
SCHEME = re.compile(r"^([a-z][a-z0-9+.-]*:|//|/)", re.I)
ATTRIBUTE = re.compile(r'\b(href|src)="([^"]*)"')

FRAME = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<link rel="stylesheet" href="%(font)s">
<link rel="stylesheet" href="%(css)s">
</head>
<body>
<nav class="top">
<a href="%(home)s">Walkthrough</a>
<a href="%(reference)s">Reference</a>
<a href="%(setup)s">Set up</a>
</nav>
<main>
%(body)s</main>
</body>
</html>
"""

SITE_CSS = HERE / "site.css"
FONT_LINK = re.compile(r'<link\b[^>]*\bhref="(https://[^"]*)"')
LIGHT_BLOCK = re.compile(r"^:root\s*\{.*?^\}", re.S | re.M)
DARK_BLOCK = re.compile(
    r"^@media \(prefers-color-scheme: dark\) \{\s*:root:not\(\[data-theme=\"light\"\]\) \{.*?\n  \}\n\}",
    re.S | re.M)


def walkthrough_parts(text):
    """The font link and the token blocks (light, dark) of the walkthrough: their one home."""
    font, light, dark = FONT_LINK.search(text), LIGHT_BLOCK.search(text), DARK_BLOCK.search(text)
    if not (font and light and dark):
        sys.exit("build_site.py: %s has no font link or no light and dark token blocks" % WALKTHROUGH)
    return font.group(1), light.group(0) + "\n" + dark.group(0) + "\n"


def page_title(tokens):
    """The text of the first `# ` heading, inline markup removed (the site name when none)."""
    for i, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h1":
            parts = [c.content for c in tokens[i + 1].children or []
                     if c.type in ("text", "code_inline")]
            return "".join(parts).strip() or SITE_NAME
    return SITE_NAME


def repository(tree):
    """The address of the `main` branch files: `<repository>/blob/main/`."""
    try:
        address = json.loads((tree / MANIFEST).read_text(encoding="utf-8"))["repository"]
    except (OSError, ValueError, KeyError, TypeError):
        sys.exit("build_site.py: %s has no readable `repository` field" % MANIFEST)
    return str(address).strip().rstrip("/") + "/blob/main/"


def relative(target, page):
    """The relative link from `page` to the path `target` of the site."""
    return posixpath.relpath(target, posixpath.dirname(page) or ".")


def rewrite(href, page, blob):
    """The link of the site for a link of the source at `page` (a path of the tree)."""
    if href.startswith(blob):
        path, _, anchor = href[len(blob):].partition("#")
        if unquote(path) not in PAGES:
            return href
    elif SCHEME.match(href) or href.startswith("#"):
        return href
    else:
        path, _, anchor = href.partition("#")
        if not path:
            return href
        path = posixpath.normpath(posixpath.join(posixpath.dirname(page), unquote(path)))
        if path.startswith("../"):
            return href
    suffix = "#" + anchor if anchor else ""
    path = unquote(path)
    if path in PAGES:
        return relative(path[:-3] + ".html", page) + suffix
    if path == WALKTHROUGH:
        return relative("index.html", page) + suffix
    if path.startswith("diagrams/") and path.endswith(".svg"):
        return href
    return blob + path + suffix


def rewrite_html(text, page, blob):
    """Rewrite each `href` and `src` of a piece of HTML."""
    return ATTRIBUTE.sub(
        lambda m: '%s="%s"' % (m.group(1), rewrite(m.group(2), page, blob)), text)


def render_page(md, tree, page, blob):
    """The HTML body and the title of one Markdown page, with heading ids and rewritten links."""
    doc = check_tree.Doc(page, tree / page)
    anchors = check_tree.heading_anchors(doc)
    tokens = md.parse(doc.text)
    for token in tokens:
        if token.type == "heading_open" and token.map and token.map[0] + 1 in anchors:
            token.attrSet("id", anchors[token.map[0] + 1])
        elif token.type == "html_block":
            token.content = rewrite_html(token.content, page, blob)
        for child in token.children or []:
            if child.type == "link_open":
                child.attrSet("href", rewrite(child.attrGet("href"), page, blob))
            elif child.type == "image":
                child.attrSet("src", rewrite(child.attrGet("src"), page, blob))
            elif child.type == "html_inline":
                child.content = rewrite_html(child.content, page, blob)
    return md.renderer.render(tokens, md.options, {}), page_title(tokens)


def write(out, rel, text):
    path = out / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build(tree, out):
    """Write the site of `tree` into `out`."""
    blob = repository(tree)
    md = MarkdownIt("gfm-like2", {"linkify": False})
    walkthrough = (tree / WALKTHROUGH).read_text(encoding="utf-8")
    font, tokens = walkthrough_parts(walkthrough)
    for page in PAGES:
        body, title = render_page(md, tree, page, blob)
        write(out, page[:-3] + ".html", FRAME % {
            "title": html.escape(title, quote=False), "font": font,
            "css": relative("site.css", page), "home": relative("index.html", page),
            "reference": relative("docs/reference/README.html", page),
            "setup": relative("README.html", page) + "#set-up", "body": body})
    write(out, "index.html", rewrite_html(walkthrough, WALKTHROUGH, blob))
    for svg in sorted((tree / "diagrams").glob("*.svg")):
        (out / "diagrams").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(svg, out / "diagrams" / svg.name)
    write(out, "site.css", tokens + SITE_CSS.read_text(encoding="utf-8"))


def check_links(out):
    """The problems of the output: a link into the site whose file or anchor is missing."""
    problems, ids = [], {}
    for page in sorted(out.rglob("*.html")):
        name = page.relative_to(out).as_posix()
        text = page.read_text(encoding="utf-8")
        ids[name] = set(re.findall(r'\b(?:id|name)="([^"]+)"', text))
    for name in sorted(ids):
        text = (out / name).read_text(encoding="utf-8")
        for _, link in ATTRIBUTE.findall(text):
            if SCHEME.match(link):
                continue
            path, _, anchor = link.partition("#")
            target = name if not path else posixpath.normpath(
                posixpath.join(posixpath.dirname(name), unquote(path.split("?")[0])))
            if not (out / target).is_file() or target.startswith("../"):
                problems.append("%s: link %s: no file %s" % (name, link, target))
            elif anchor and target in ids and unquote(anchor) not in ids[target]:
                problems.append("%s: link %s: no anchor #%s in %s" % (name, link, anchor, target))
    return problems


def main(argv):
    parser = argparse.ArgumentParser(description="Build the public site of the repo.")
    parser.add_argument("--out", required=True, help="folder to write the site into")
    parser.add_argument("--tree", default=str(HERE.parent), help="the tree to read (default: the repo root)")
    args = parser.parse_args(argv[1:])
    tree, out = Path(args.tree).resolve(), Path(args.out).resolve()
    if not tree.is_dir():
        print("build_site.py: %s is not a folder" % tree)
        return 2
    build(tree, out)
    problems = check_links(out)
    for problem in problems:
        print("FAIL  " + problem)
    print("# site: %s, %d broken links" % (out, len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
