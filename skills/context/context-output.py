#!/usr/bin/env python3
"""context-output: turn the owner's answers into drafts.

    context-output draft --run <run folder>

draft writes one file into `<run folder>/captures/` for each `confirm` with `keep` true that names an output of
`rule`, `check`, `decision-record` or `glossary-term`, and prints its path. The file starts with its `Target:` line
(the repo guide `AGENTS.md`, else `CLAUDE.md`, for a rule or a check; the file of `repo.glossary`, else
`GLOSSARY.md`, for a glossary term; `ADR folder` for a decision record), then holds the summary and the quote of
the proposal the confirm names. It is named after the summary in kebab case, with a number added when that name
exists. It then appends a `status` `drafted` by `tool`, with the source `tool:context-output`, on the confirm, with the path in `ref`; a confirm that has
one, or names no output, gets no draft. A draft that would hold a home path exits 1 and writes nothing.

Exit 0 done. Exit 1: a draft would hold a home path. Exit 2: a wrong call or no run folder.
"""
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

wrong = context_core.wrong
body_of = context_core.body_of

DRAFT_OUTPUTS = ("rule", "check", "decision-record", "glossary-term")
GUIDES = ("AGENTS.md", "CLAUDE.md")
DEFAULT_GLOSSARY = "GLOSSARY.md"


def _repo_root():
    """The folder above the current one that holds `.git`, else the current folder."""
    here = os.getcwd()
    folder = here
    while True:
        if os.path.exists(os.path.join(folder, ".git")):
            return folder
        parent = os.path.dirname(folder)
        if parent == folder:
            return here
        folder = parent


def _repo_glossary(root):
    """`repo.glossary` of the i2c.yaml of the repo, or the default glossary file."""
    try:
        with open(os.path.join(root, "i2c.yaml"), encoding="utf-8") as f:
            found = ((yaml.safe_load(f) or {}).get("repo") or {}).get("glossary")
    except (OSError, ValueError, AttributeError, yaml.YAMLError):
        found = None
    return found.strip() if isinstance(found, str) and found.strip() else DEFAULT_GLOSSARY


def target_of(output, root):
    """The text after `Target: ` for an output."""
    if output == "decision-record":
        return "ADR folder"
    if output == "glossary-term":
        return _repo_glossary(root)
    for guide in GUIDES:
        if os.path.isfile(os.path.join(root, guide)):
            return guide
    return GUIDES[0]


def kebab(summary):
    return re.sub(r"[^a-z0-9]+", "-", str(summary).lower()).strip("-") or "draft"


def draft_text(output, target, proposal):
    body = body_of(proposal)
    quote = str(body.get("quote", "")).strip()
    quoted = "\n".join("> " + line if line else ">" for line in quote.splitlines())
    return "Target: %s\n\n# %s\n\nOutput: %s\n\n%s\n" % (target, str(body.get("summary", "")).strip(),
                                                          output, quoted)


def _free_name(folder, stem):
    """The first `<stem>.md`, `<stem>-2.md`, ... that does not exist in the folder."""
    name, number = stem + ".md", 1
    while os.path.exists(os.path.join(folder, name)):
        number += 1
        name = "%s-%d.md" % (stem, number)
    return name


def _drafted_ids(records):
    """The ids of the records that a status `drafted` names."""
    named = set()
    for record in records:
        if record.get("type") == "status" and body_of(record).get("state") == "drafted":
            named.update(record.get("about") or [])
    return named


def draft(run):
    records, _problems = context_core.read(run)
    proposals = {r.get("id"): r for r in records if r.get("type") == "proposal"}
    marked = _drafted_ids(records)
    root = _repo_root()
    folder = os.path.join(os.path.abspath(run), "captures")
    planned = []
    for confirm in records:
        body = body_of(confirm)
        if confirm.get("type") != "confirm" or body.get("keep") is not True \
                or body.get("output") not in DRAFT_OUTPUTS or confirm.get("id") in marked:
            continue
        proposal = next((proposals[i] for i in confirm.get("about") or [] if i in proposals), None)
        if proposal is None:
            continue
        text = draft_text(body["output"], target_of(body["output"], root), proposal)
        if context_core.holds_home_path(text):
            print("the draft of proposal %s would hold a home path: nothing is written" % proposal.get("id"),
                  file=sys.stderr)
            return 1
        planned.append((confirm, proposal, text))
    for confirm, proposal, text in planned:
        os.makedirs(folder, exist_ok=True)
        stem = kebab(body_of(proposal).get("summary", ""))
        while True:
            path = os.path.join(folder, _free_name(folder, stem))
            try:
                with open(path, "x", encoding="utf-8") as f:
                    f.write(text)
                break
            except FileExistsError:
                continue
        context_core.append(run, "status", {"state": "drafted", "ref": path}, by="tool",
                            source="tool:context-output", about=[confirm["id"]])
        print(path)
    return 0


def run_command(argv):
    if argv and argv[0] == "draft":
        rest = argv[1:]
        if len(rest) != 2 or rest[0] != "--run":
            return wrong("draft needs --run <run folder>")
        if not os.path.isdir(rest[1]):
            return wrong("no run folder: %s" % rest[1])
        try:
            return draft(rest[1])
        except context_core.Refused as error:
            print(error, file=sys.stderr)
            return 1
    return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
