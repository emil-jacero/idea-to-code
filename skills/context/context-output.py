#!/usr/bin/env python3
"""context-output: turn the owner's answers into drafts, and a lead into the text of an issue.

    context-output issue --run <run folder> --lead <id>

issue prints a title line, a blank line and the body of a tracker issue for a lead, for `gh issue create`. It
prints a lead that is open, `planned` or `kept`, and a `sent` lead whose status holds no issue in `ref` yet. It
creates nothing.

Exit 0 done. Exit 1: the lead is `fixed` or `dropped`, or `sent` with an issue in `ref`; the text would hold a home
path. Exit 2: a wrong call, no run folder, or no such id.
"""
import os
import sys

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
        print("the lead is %s: no issue is printed" % state, file=sys.stderr)
        return 1
    if state == "sent" and status.get("ref"):
        print("the lead was sent already: %s" % status["ref"], file=sys.stderr)
        return 1
    text = issue_text(lead)
    if context_core.holds_home_path(text):
        print("the issue text would hold a home path: nothing is printed", file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


def run_command(argv):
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
