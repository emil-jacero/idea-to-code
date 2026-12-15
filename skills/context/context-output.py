#!/usr/bin/env python3
"""context-output: turn the owner's answers into drafts, and a lead into the text of an issue.

    context-output draft --run <run folder>
    context-output issue --run <run folder> --lead <id>

draft writes one file into `<run folder>/captures/` for each `confirm` with `keep` true that names an output of
`rule`, `check`, `decision-record` or `glossary-term`, and prints its path. The file starts with its `Target:` line
(the repo guide `AGENTS.md`, else `CLAUDE.md`, for a rule or a check; the file of `repo.glossary`, else
`GLOSSARY.md`, for a glossary term; `ADR folder` for a decision record), then holds the summary and the quote of
the proposal the confirm names. It is named after the summary in kebab case, with a number added when that name
exists. It then appends a `status` `drafted` by `tool`, with the source `tool:context-output`, on the confirm, with the path in `ref`; a confirm that has
one, or names no output, gets no draft. A draft that would hold a home path exits 1 and writes nothing.

issue prints a title line, a blank line and the body of a tracker issue for a lead, for `gh issue create`. It
prints a lead that is open, `planned` or `kept`, and a `sent` lead whose status holds no issue in `ref` yet. It
creates nothing.

Exit 0 done. Exit 1: a draft would hold a home path; the lead is `fixed` or `dropped`, or `sent` with an issue in `ref`; the text would hold a home
path. Exit 2: a wrong call, no run folder, or no such id.
"""
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

wrong = context_core.wrong
body_of = context_core.body_of

TITLE_LENGTH = 72


def _newest_status(records, lead):
    """The newest status that sets a state of a lead on it, or None."""
    listed = context_core.types()[lead["type"]]["states"]
    newest = None
    for record in records:
        body = body_of(record)
        if record.get("type") == "status" and lead["id"] in (record.get("about") or []) \
                and not body.get("part") and body.get("state") in listed:
            newest = body
    return newest


def issue_text(lead):
    body = body_of(lead)
    first = " ".join(str(body.get("text", "")).split())
    title = first if len(first) <= TITLE_LENGTH else first[:TITLE_LENGTH - 3].rstrip() + "..."
    lines = [title, "", str(body.get("text", "")).strip(), "", "File: %s" % body.get("file", ""),
             "Found by: %s" % body.get("found_by", "")]
    if body.get("why_left"):
        lines.append("Why it was left: %s" % body["why_left"])
    return "\n".join(lines) + "\n"


def issue(run, ident):
    records, _problems = context_core.read(run)
    lead = next((r for r in records if r.get("id") == ident and r.get("type") == "lead"), None)
    if lead is None:
        return wrong("no such lead: %s" % ident)
    status = _newest_status(records, lead) or {}
    state = status.get("state")
    if state in ("fixed", "dropped"):
        print("the lead is not open, it is %s: no issue is printed" % state, file=sys.stderr)
        return 1
    if state == "sent" and status.get("ref"):
        print("the lead is not open, it was sent already: %s" % status["ref"], file=sys.stderr)
        return 1
    text = issue_text(lead)
    if context_core.holds_home_path(text):
        print("the issue text would hold a home path: nothing is printed", file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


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
    if not argv or argv[0] != "issue":
        return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    rest = argv[1:]
    given = {}
    i = 0
    while i < len(rest):
        if rest[i] in ("--run", "--lead"):
            if i + 1 >= len(rest):
                return wrong("%s needs a value" % rest[i])
            given[rest[i]] = rest[i + 1]
            i += 2
        else:
            return wrong("unknown option: %s" % rest[i])
    if "--run" not in given or "--lead" not in given:
        return wrong("issue needs --run <run folder> --lead <id>")
    if not os.path.isdir(given["--run"]):
        return wrong("no run folder: %s" % given["--run"])
    return issue(given["--run"], given["--lead"])


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
