#!/usr/bin/env python3
"""context-print: print a view of the context log of a run.

    context-print resume --run <run folder>
    context-print autonomy --run <run folder> [--repo <folder>]
    context-print decisions --run <run folder> [--out <file>]
    context-print cards --run <run folder> [--chat]
    context-print batch --run <run folder> [--phase <phase>] [--chat]
    context-print name --title <title> [--new] [--root <checkout>]
    context-print block --run <run folder> [--after-pr <number>]

resume prints the idea, the autonomy as the autonomy print gives it (the repo is the current folder), the last event, the linked threads, the open questions with where each
was sent, and the decisions with their why and a mark on each second look. It lists the proposals that wait (the type and the summary of each), and then what the
Inbox brought: the records whose source kind is `inbox` that stand after the newest `event` (an answer
with its question, an interaction by its kind, a status by its state and, for a fault, its why), and the last `seq` of `inbox-cursor.json`; with no
cursor file it says that the Inbox was not read.

autonomy prints `<value> (<source>)`: the newest autonomy event of the run, then the workspace
i2c.yaml above the primary checkout of the repo (it counts only with the block `workspace`), then the
i2c.yaml of the repo (it counts whatever blocks it holds), then `step`.

decisions prints the decisions file: Least confident, Changed in the build, the four levels with the
columns Decision, Decided and By, and the block `### Critical behaviours` at the end of Product design.
Least confident lists the doubts of the decisions of the agent and of the answers of the agent, and says `The agent made no decision of
its own.` when none stands (a delegated answer is no decision of the agent). With --out it writes the
file and prints nothing. It exits 1, writing nothing, when decisions of the agent hold no doubt.

cards prints one Inbox question block for each open question not yet sent, with the line
`idempotency_key: <key>` on standard error; with --chat it prints the lettered chat form and no key. It
prints nothing when no question waits. A multi-choice card (a question of the kind `multi`) is printed as a
`:::question-multi` block: a `- [ ] <label>` line for each box, with ` \u2014 <detail>` after a box that holds a
detail, the box `None of these` last, `Recommended: <labels>` (`A`, `A and B`, `A, B and C`, or `None of these`
for a card that recommends no box), `Why:`, `Stakes:`, `Stopped:` and `Holds up:`. Its chat form letters the
boxes, puts the detail on the line under its box, puts `None of these` last with no letter, and ends with the
line `Answer with the letters of the boxes to tick, or with none.`

In `decisions` a settled card stands with its picks (`; ` between two, or `None of these`, or the owner's
own words), a `**Note:**` line with the owner's note or `The owner gave no note.`, a `**Why:**` line only when
the answer holds a why, and `**Not picked:**` with each box not picked. Any other decision whose answer holds a
note carries a `**Note:**` line after its `**Why:**` line.

batch prints one Inbox question block for each proposal of the phase that no `confirm` names (the phase
is `--phase`, by default the step of the newest `started` event). Its first line is `Keep this as a <type>:
<summary>?`, its background is the owner's quote, then a line `May repeat: <what an earlier record says> (run
<run>)` when the keyword search over the records of the project written before the proposal finds one that shares
two words with it (a proposal never counts, no model is called, and a card with no such record has no
line), and it holds the six choices of `context_core.BATCH_CHOICES` and no
record id. It prints nothing when no proposal waits. In the Inbox form it writes `idempotency_key: <key>`
on standard error (the same waiting proposals give the same key); with --chat it prints the lettered chat
form and no key.

resume also lists the lead notes of the run under `Leads:`, one line each in log order: `- <debt>: <text> (<file>)`, or
`- <text> (<file>)` for a lead with no debt id; a lead with a `read_at` commit prints `(<file> at <read_at>)`. A lead takes no state: the debt log holds it.

name reads no log. It accepts a title of at most 3 words (split on white space) and 24 characters (after
trimming) and prints its kebab form: folded to ASCII, lower case, each run of other characters one dash, no
dash at either end. With --new it also refuses a form that a local or remote branch, an active change folder
(openspec/changes/<form>, not the archive) or a run folder of the project holds, and names that place (a run
folder from `<home>/`); --root is the checkout, by default the current folder. A refusal exits 1, names the
limit or the place, and prints no kebab form on standard output.

block prints the note box of the pull request of the run: `> [!NOTE]`, then one line: `> **Thread:** <name>`
from the newest `thread` event that holds a name, else `> **Run:** <name of the run folder>`; then
` · **Part:** <number> of <total>` from the newest `part` event, and `, after #<number>` from --after-pr for a
part above 1. A part above 1 with no --after-pr exits 1 and prints nothing.

Every print checks its output for a home path before it writes, and a print that finds one writes
nothing and exits 1.

Writes nothing to the log. Exit 0 done, 1 a refused print, 2 a wrong call or a missing folder.
"""
import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import unicodedata

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402


wrong = context_core.wrong
body_of = context_core.body_of


def _first_line(text):
    lines = str(text).strip().splitlines()
    return lines[0] if lines else ""


def _sent_ref(records, ident):
    """The ref of the newest status `sent` on a question, or None."""
    ref = None
    for r in records:
        body = body_of(r)
        if r.get("type") == "status" and ident in (r.get("about") or []) and body.get("state") == "sent":
            ref = body.get("ref") or "sent"
    return ref


def resume(run):
    records, _problems = context_core.read(run)
    if not records:
        print("The run holds no record.")
        return 0
    state = context_core.replay(records)
    by_id = {r.get("id"): r for r in records}

    ideas = [r for r in records if r.get("type") == "want" and body_of(r).get("idea")]
    if ideas:
        print("Idea: %s" % body_of(ideas[-1]).get("text", ""))
    else:
        print("The run holds no idea.")
    print("Autonomy: %s" % autonomy_text(run, os.getcwd()))

    events = [r for r in records if r.get("type") == "event"]
    last = [r for r in events if body_of(r).get("kind") not in ("thread", "autonomy", "rename")]
    if last:
        b = body_of(last[-1])
        line = "Last event: %s" % b.get("kind", "")
        if b.get("step"):
            line += ", step %s" % b["step"]
        if b.get("note"):
            line += ": %s" % b["note"]
        print(line)

    threads = [body_of(r) for r in events if body_of(r).get("kind") == "thread"]
    if threads:
        print("Threads:")
        for b in threads:
            print("- %s %s" % (b.get("thread", ""), b.get("name", "")))

    if state.open_questions:
        print("Open questions:")
        for ident in state.open_questions:
            ref = _sent_ref(records, ident)
            print("- %s (%s)" % (_first_line(body_of(by_id[ident]).get("ask", "")),
                                 ref if ref else "not sent"))

    waiting = [by_id[i] for i in state.waiting if by_id[i].get("type") == "proposal"]
    if waiting:
        print("Proposals that wait:")
        for r in waiting:
            b = body_of(r)
            print("- %s: %s" % (b.get("type", ""), _one_line(b.get("summary"))))

    lead_notes = [r for r in records if r.get("type") == "lead"]
    if lead_notes:
        print("Leads:")
        for r in lead_notes:
            b = body_of(r)
            debt = "%s: " % _one_line(b.get("debt")) if b.get("debt") else ""
            at = " at %s" % _one_line(b.get("read_at")) if b.get("read_at") else ""
            print("- %s%s (%s%s)" % (debt, _one_line(b.get("text")), _one_line(b.get("file")), at))

    decisions = [r for r in records if r.get("type") == "decision" and r.get("id") not in state.replaced_by]
    if decisions:
        print("Decisions:")
        for r in decisions:
            b = body_of(r)
            mark = " [second look]" if r.get("id") in state.second_looks else ""
            print("- %s: %s, because %s%s" % (_first_line(b.get("ask", "")), b.get("pick", ""),
                                             b.get("reason", ""), mark))
    _print_inbox(run, records, by_id)
    return 0


def _inbox_line(r, by_id):
    """One line for a record that the Inbox brought."""
    b = body_of(r)
    if r.get("type") == "answer":
        asked = by_id.get((r.get("about") or [None])[0])
        ask = _first_line(body_of(asked).get("ask", "")) if asked else "(unknown question)"
        given = _one_line("; ".join(b["picks"]) if b.get("picks") else b.get("choice") or b.get("other") or b.get("text"))
        return "- answer to %s: %s" % (ask, given)
    kind = b.get("kind") or b.get("state") or r.get("type")
    detail = _one_line(b.get("reaction") or b.get("text") or b.get("note") or b.get("why"))
    return "- %s %s%s" % (r.get("type"), kind, ": %s" % detail if detail else "")


def _print_inbox(run, records, by_id):
    """What the Inbox brought after the newest event, and the last seq of the cursor file."""
    cursor_path = os.path.join(run, "inbox-cursor.json")
    if not os.path.isfile(cursor_path):
        print("The Inbox was not read.")
        return
    newest = max((n for n, r in enumerate(records) if r.get("type") == "event"), default=-1)
    brought = [r for r in records[newest + 1:] if str(r.get("source", "")).partition(":")[0] == "inbox"]
    print("Inbox brought:")
    for r in brought:
        print(_inbox_line(r, by_id))
    if not brought:
        print("- nothing after the last event")
    try:
        with open(cursor_path, encoding="utf-8") as handle:
            seq = json.load(handle).get("seq")
    except (OSError, ValueError, AttributeError):
        seq = None
    print("Inbox seq: %s" % (seq if isinstance(seq, int) else "unknown"))


AUTONOMY_VALUES = ("step", "run", "chief")


def _primary_checkout(repo):
    """The primary checkout of a repo folder: itself, or the owner of the git dir of a worktree."""
    repo = os.path.abspath(repo)
    dot_git = os.path.join(repo, ".git")
    if not os.path.isfile(dot_git):
        return repo
    try:
        with open(dot_git, encoding="utf-8") as handle:
            first = handle.readline().strip()
        if not first.startswith("gitdir:"):
            return repo
        gitdir = os.path.normpath(os.path.join(repo, first[len("gitdir:"):].strip()))
        with open(os.path.join(gitdir, "commondir"), encoding="utf-8") as handle:
            common = os.path.normpath(os.path.join(gitdir, handle.read().strip()))
    except OSError:
        return repo
    return os.path.dirname(common) if os.path.basename(common) == ".git" else repo


def _file_autonomy(folder, block=None):
    """global.autonomy of the i2c.yaml in a folder, when the file holds the block (any blocks when none is
    named), else None."""
    try:
        with open(os.path.join(folder, "i2c.yaml"), encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError):
        return None
    if not isinstance(data, dict) or (block is not None and block not in data):
        return None
    section = data.get("global")
    value = section.get("autonomy") if isinstance(section, dict) else None
    return value if value in AUTONOMY_VALUES else None


def autonomy_text(run, repo):
    """The autonomy as `<value> (<source>)`: the run, the workspace file (with the block `workspace`), the
    repo file (whatever blocks it holds), else `step (default)`."""
    records, _problems = context_core.read(run)
    value = None
    for r in records:
        body = body_of(r)
        if r.get("type") == "event" and body.get("kind") == "autonomy" and body.get("value") in AUTONOMY_VALUES:
            value = body["value"]
    if value:
        return "%s (run)" % value
    primary = _primary_checkout(repo)
    for folder, block, source in ((os.path.dirname(primary), "workspace", "workspace"),
                                  (repo, None, "repo")):
        found = _file_autonomy(folder, block)
        if found:
            return "%s (%s)" % (found, source)
    return "step (default)"


def autonomy(run, repo):
    print(autonomy_text(run, repo))
    return 0


LEVELS = (("product", "Product design"), ("architecture", "Architecture design"),
          ("program-design", "Program design"), ("slices", "Slices and tests"))


def _one_line(text):
    return " ".join(str(text or "").split())


def _cell(text):
    return _one_line(text).replace("|", "\\|")


def _settled(records, state):
    """The settled items that stand: each a dict with ask, scope, decided, by, why, note, doubt, others, before, phase."""
    by_id = {r.get("id"): r for r in records}

    def answers_of(ident):
        return state.named.get(ident, {}).get("answer", [])

    kept = {}
    for r in records:
        if r.get("type") == "status" and body_of(r).get("state") == "kept" and _one_line(body_of(r).get("why")):
            for target in r.get("about") or []:
                kept[target] = _one_line(body_of(r).get("why"))

    def label(answer):
        b = body_of(answer)
        if isinstance(b.get("picks"), list) and b["picks"]:
            return "; ".join(_one_line(x) for x in b["picks"])
        return _one_line(b.get("choice") or b.get("other"))

    items = []
    for r in records:
        b, ident = body_of(r), r.get("id")
        if ident in state.replaced_by or b.get("scope") not in dict(LEVELS):
            continue
        item = {"ask": _one_line(b.get("ask")), "kept": kept.get(ident, ""), "scope": b["scope"], "phase": r.get("phase"),
                "options": b.get("choice") if isinstance(b.get("choice"), list) else [], "doubt": "", "before": None, "is_decision": False,
                "card": False, "note": "", "picks": []}
        if r.get("type") == "question" and answers_of(ident):
            newest = answers_of(ident)[-1]
            answer = body_of(newest)
            item.update(decided=label(newest), by=newest.get("by"), why=_one_line(answer.get("why")),
                        picked=label(newest), note=_one_line(answer.get("note")),
                        card=b.get("kind") == "multi",
                        picks=[_one_line(x) for x in answer.get("picks") or []],
                        doubt=_one_line(answer.get("doubt")) if newest.get("by") == "agent" else "")
        elif r.get("type") == "decision":
            item["is_decision"] = True
            item.update(decided=_one_line(b.get("pick")), by=r.get("by"), why=_one_line(b.get("reason")),
                        picked=_one_line(b.get("pick")), doubt=_one_line(b.get("doubt")))
        else:
            continue
        old = by_id.get(b.get("replaces"))
        if old is not None and answers_of(old.get("id")):
            item["before"] = label(answers_of(old["id"])[-1])
        elif old is not None and old.get("type") == "decision":
            item["before"] = _one_line(body_of(old).get("pick"))
        item["replaces"] = old is not None
        items.append(item)
    return items


def _critical_lines(records, state):
    """The block `### Critical behaviours`: a row for each mark that stands, or the line that says there is none."""
    lines = ["", "### Critical behaviours", ""]
    marks = [r for r in records if r.get("id") in state.critical]
    if not marks:
        return lines + ["No behaviour of this change is marked as critical."]
    lines += ["| Behaviour | Criterion | Why | Marked by |", "| --- | --- | --- | --- |"]
    for r in marks:
        b = body_of(r)
        lines.append("| %s | %s | %s | %s |" % (_cell(b.get("behaviour")), _cell(b.get("criterion")),
                                               _cell(b.get("why")), r.get("by")))
    return lines


def render_decisions(records):
    """The text of the decisions file, or raises ValueError when agent decisions hold no doubt."""
    state = context_core.replay(records)
    items = _settled(records, state)
    # A decision of the agent, or a question that an answer by the agent settled with a doubt.
    agent = [i for i in items if i["by"] == "agent" and (i["is_decision"] or i["doubt"])]
    if agent and not any(i["doubt"] for i in agent):
        raise ValueError("no decision of the agent holds a doubt: record a doubt on the decisions that are least sure")
    lines = ["# Decisions", "",
             "The context tool printed this file from the log. Do not edit it: the next print writes it again."]

    lines += ["", "## Least confident", ""]
    doubts = [i for i in agent if i["doubt"]]
    if not agent:
        lines.append("The agent made no decision of its own.")
    for i in doubts:
        lines += ["### %s" % i["ask"], "", "> %s" % i["decided"], "", "**Doubt:** %s" % i["doubt"], ""]
    if doubts:
        lines.pop()

    changed = [i for i in items if i["replaces"] and i["phase"] in ("build", "verify")]
    if changed:
        lines += ["", "## Changed in the build", ""]
        for i in changed:
            lines += ["### %s" % i["ask"], ""]
            if i["before"]:
                lines.append("- **Before:** %s" % i["before"])
            lines += ["- **Now:** %s" % i["decided"], "- **Decided by:** %s" % i["by"], ""]
        lines.pop()

    for scope, title in LEVELS:
        rows = [i for i in items if i["scope"] == scope]
        lines += ["", "## %s" % title, ""]
        if not rows:
            lines.append("This level holds no decision.")
            if scope == "product":
                lines += _critical_lines(records, state)
            continue
        lines += ["| Decision | Decided | By |", "| --- | --- | --- |"]
        for i in rows:
            lines.append("| %s | %s | %s |" % (_cell(i["ask"]), _cell(i["decided"]), i["by"]))
        for number, i in enumerate(rows):
            lines += [""] + (["---", ""] if number else [])
            lines += ["### %s" % i["ask"], "", "> %s" % i["decided"]]
            if i["card"]:
                # A card needs no why: its Why line stands only when the answer holds one.
                lines += ["", "**Note:** %s" % (i["note"] or "The owner gave no note.")]
                if i["why"]:
                    lines += ["", "**Why:** %s" % i["why"]]
            else:
                lines += ["", "**Why:** %s" % i["why"]]
                if i["note"]:
                    lines += ["", "**Note:** %s" % i["note"]]
            if i["kept"]:
                lines += ["", "**Kept:** %s" % i["kept"]]
            if i["card"]:
                others = [o for o in i["options"] if isinstance(o, dict) and _one_line(o.get("label"))
                          and _one_line(o.get("label")) not in i["picks"]]
                if others:
                    lines += ["", "**Not picked:**", ""] + ["- %s" % _one_line(o["label"]) for o in others]
                continue
            others = [o for o in i["options"] if isinstance(o, dict) and _one_line(o.get("label")) != i["picked"]]
            if others:
                lines += ["", "**Not chosen:**", ""]
                for o in others:
                    line = "- %s" % _one_line(o.get("label"))
                    if _one_line(o.get("con")):
                        line += ": %s" % _one_line(o["con"])
                    lines.append(line)
        if scope == "product":
            lines += _critical_lines(records, state)

    return "\n".join(lines) + "\n"


def refuse_home_path(text):
    """True, after a line on standard error, when the text holds a home path."""
    if context_core.holds_home_path(text):
        print("the print would hold a home path: nothing is written", file=sys.stderr)
        return True
    return False


def decisions(run, out):
    records, _problems = context_core.read(run)
    try:
        text = render_decisions(records)
    except ValueError as err:
        print(str(err), file=sys.stderr)
        return 1
    if refuse_home_path(text):
        return 1
    if out is None:
        sys.stdout.write(text)
        return 0
    with open(out, "w", encoding="utf-8") as handle:
        handle.write(text)
    return 0


def _unsent_questions(records):
    """The open questions that have no status `sent`, as records in log order."""
    state = context_core.replay(records)
    by_id = {r.get("id"): r for r in records}
    return [by_id[i] for i in state.open_questions if _sent_ref(records, i) is None]


def _choices(question):
    choices = body_of(question).get("choice")
    if body_of(question).get("kind") == "text" or not isinstance(choices, list):
        return []
    return [c for c in choices if isinstance(c, dict) and _one_line(c.get("label"))]


def _none_label():
    """The label of the box for none, which the prints add last: the type file of `question` holds it."""
    return context_core.types()["question"]["fields"]["choice"]["label_rules"]["reserved"]


def _join_names(names):
    """`A`, `A and B`, `A, B and C`."""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _recommended_picks(question):
    """The line `Recommended: ...` of a card: its recommended labels, or the box for none."""
    picks = [_one_line(x) for x in body_of(question).get("recommended_picks") or [] if _one_line(x)]
    return "Recommended: %s" % _join_names(picks or [_none_label()])


def render_multi_card(question):
    """One Inbox `:::question-multi` block: the ask, the background, a box for each choice (`- [ ] <label>`, or
    `- [ ] <label> \u2014 <detail>`), the box for none, `Recommended:`, `Why:`, then Stakes, Stopped and Holds up."""
    b = body_of(question)
    lines = [":::question-multi", _one_line(b.get("ask")), ""]
    if _one_line(b.get("background")):
        lines += [str(b["background"]).strip(), ""]
    for c in _choices(question):
        detail = _one_line(c.get("detail"))
        lines.append("- [ ] %s%s" % (_one_line(c["label"]), " \u2014 " + detail if detail else ""))
    lines += ["- [ ] %s" % _none_label(), "", _recommended_picks(question)]
    if _one_line(b.get("why")):
        lines.append("Why: %s" % _one_line(b["why"]))
    for label, key in (("Stakes", "stakes"), ("Stopped", "stopped"), ("Holds up", "holds_up")):
        if _one_line(b.get(key)):
            lines.append("%s: %s" % (label, _one_line(b[key])))
    lines.append(":::")
    return "\n".join(lines) + "\n"


CHAT_CARD_LAST = "Answer with the letters of the boxes to tick, or with none."


def render_multi_chat_card(question):
    """A card in the chat form: the boxes lettered from a with the detail on the line under, the box for none last
    with no letter, `Recommended:` and `Why:`, and the line that asks for letters or none."""
    b = body_of(question)
    lines = [_one_line(b.get("ask")), ""]
    if _one_line(b.get("background")):
        lines += [str(b["background"]).strip(), ""]
    for number, c in enumerate(_choices(question)):
        lines.append("%s. %s" % (chr(ord("a") + number % 26), _one_line(c["label"])))
        if _one_line(c.get("detail")):
            lines.append("   %s" % _one_line(c["detail"]))
    lines += [_none_label(), "", _recommended_picks(question)]
    if _one_line(b.get("why")):
        lines.append("Why: %s" % _one_line(b["why"]))
    lines += ["", CHAT_CARD_LAST]
    return "\n".join(lines) + "\n"


def render_card(question):
    """One Inbox question block in the form of the inbox skill: the ask first, then the background,
    each label with its Pros and Cons, Recommended and Why, then the Stakes, Stopped and Holds up lines."""
    b = body_of(question)
    if b.get("kind") == "multi":
        return render_multi_card(question)
    lines = [":::question", _one_line(b.get("ask")), ""]
    if _one_line(b.get("background")):
        lines += [str(b["background"]).strip(), ""]
    choices = _choices(question)
    for c in choices:
        lines.append("- [ ] %s" % _one_line(c["label"]))
        for word, key in (("Pros", "pro"), ("Cons", "con")):
            if _one_line(c.get(key)):
                lines.append("  %s: %s" % (word, _one_line(c[key])))
    if choices and _one_line(b.get("recommended")):
        lines += ["", "Recommended: %s" % _one_line(b["recommended"])]
        if _one_line(b.get("why")):
            lines.append("Why: %s" % _one_line(b["why"]))
    for label, key in (("Stakes", "stakes"), ("Stopped", "stopped"), ("Holds up", "holds_up")):
        if _one_line(b.get(key)):
            lines.append("%s: %s" % (label, _one_line(b[key])))
    lines.append(":::")
    return "\n".join(lines) + "\n"


def render_chat_card(question):
    """One question in the chat form: the ask, the background and the choices lettered from a."""
    b = body_of(question)
    if b.get("kind") == "multi":
        return render_multi_chat_card(question)
    lines = [_one_line(b.get("ask")), ""]
    if _one_line(b.get("background")):
        lines += [str(b["background"]).strip(), ""]
    choices = _choices(question)
    for number, c in enumerate(choices):
        lines.append("%s. %s" % (chr(ord("a") + number % 26), _one_line(c["label"])))
        for word, key in (("Pros", "pro"), ("Cons", "con")):
            if _one_line(c.get(key)):
                lines.append("   %s: %s" % (word, _one_line(c[key])))
    if choices and _one_line(b.get("recommended")):
        lines += ["", "Recommended: %s" % _one_line(b["recommended"])]
        if _one_line(b.get("why")):
            lines.append("Why: %s" % _one_line(b["why"]))
    return "\n".join(lines) + "\n"


def cards(run, chat):
    records, _problems = context_core.read(run)
    waiting = _unsent_questions(records)
    if not waiting:
        return 0
    text = "\n".join((render_chat_card if chat else render_card)(q) for q in waiting)
    if refuse_home_path(text):
        return 1
    sys.stdout.write(text)
    if not chat:
        key = hashlib.sha256("\n".join(q["id"] for q in waiting).encode("utf-8")).hexdigest()[:16]
        print("idempotency_key: %s" % key, file=sys.stderr)
    return 0


def _checked(command, *args):
    """Run a print that writes to standard output, and write that output only when it holds no home path."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = command(*args)
    text = buffer.getvalue()
    if refuse_home_path(text):
        return 1
    sys.stdout.write(text)
    return code


REPEAT_WORDS = 2
STOP_WORDS = frozenset("the a an and or of to in on at for with by is are was be it its this that not no but as "
                       "from they them you your we our i".split())
REPEAT_WIDTH = 100


def may_repeat_line(proposal, project_records):
    """The `May repeat` line for a proposal, or None. The search runs over the records of the project that were
    written before the proposal, never a proposal (a suggestion that no one has kept); the best hit that shares at
    least two words with the proposal is named by what it says and the run it was written in. The stop words are
    set aside before any word is stemmed, so `this` does not count as `thi`."""
    search = context_core.load_command("search")
    b = body_of(proposal)
    query = " ".join(str(b.get(k)) for k in ("summary", "quote") if isinstance(b.get(k), str))
    before = [r for r in project_records
              if r.get("type") != "proposal" and str(r.get("at", "")) < str(proposal.get("at", ""))]
    wanted = set(search.words(query, STOP_WORDS))
    for _score, record, spec in search.rank(before, query, context_core.types()):
        shared = wanted & set(search.words(" ".join(search.texts(record, spec)), STOP_WORDS))
        if len(shared) >= REPEAT_WORDS:
            said = " ".join(search.first_words(record, spec).split())
            if len(said) > REPEAT_WIDTH:
                said = said[:REPEAT_WIDTH - 3].rstrip() + "..."
            return "May repeat: %s (run %s)" % (said, record.get("run", ""))
    return None


def _batch_head(proposal, project_records=()):
    """The first line and the background of a batch card: the type and the summary, then the owner's quote, then
    a `May repeat` line when the search finds an earlier record, and for an `unsure` proposal the line that says
    the owner's own words set the type."""
    b = body_of(proposal)
    head = [context_core.batch_first_line(b.get("type", ""), b.get("summary")), "", _one_line(b.get("quote")), ""]
    repeat = may_repeat_line(proposal, project_records)
    if repeat:
        head += [repeat, ""]
    if b.get("type") == "unsure":
        head += [context_core.BATCH_UNSURE_LINE, ""]
    return head


def render_batch_card(proposal, project_records=()):
    """One Inbox question block for a proposal: the first line names the type and the summary, the
    background is the owner's quote, then the six choices."""
    choices = ["- [ ] %s" % c for c in context_core.BATCH_CHOICES]
    lines = [":::question"] + _batch_head(proposal, project_records) + choices + [":::"]
    return "\n".join(lines) + "\n"


def render_batch_chat_card(proposal, project_records=()):
    """One proposal in the chat form: the first line, the quote and the six choices lettered from a."""
    choices = ["%s. %s" % (chr(ord("a") + n), c) for n, c in enumerate(context_core.BATCH_CHOICES)]
    lines = _batch_head(proposal, project_records) + choices
    return "\n".join(lines) + "\n"


def batch(run, phase, chat=False):
    records, _problems = context_core.read(run)
    state = context_core.replay(records)
    by_id = {r.get("id"): r for r in records}
    phase = phase or context_core._newest_started_step(run)
    waiting = [by_id[i] for i in state.waiting
               if by_id[i].get("type") == "proposal" and by_id[i].get("phase") == phase]
    if not waiting:
        return 0
    project = context_core.project_records(run)
    text = "\n".join((render_batch_chat_card if chat else render_batch_card)(p, project) for p in waiting)
    if refuse_home_path(text):
        return 1
    sys.stdout.write(text)
    if not chat:
        key = hashlib.sha256("\n".join(p["id"] for p in waiting).encode("utf-8")).hexdigest()[:16]
        print("idempotency_key: %s" % key, file=sys.stderr)
    return 0


NAME_WORDS = 3
NAME_CHARS = 24


def kebab(title):
    """The kebab form of a title: folded to ASCII, lower case, each run of other characters one dash."""
    folded = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", folded.lower()).strip("-")


def _branch_names(root):
    """The names of the local and the remote branches of the checkout; none when `root` is no repo."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    done = subprocess.run(["git", "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"],
                          capture_output=True, text=True, cwd=root, env=env)
    if done.returncode != 0:
        return set()
    names = set()
    for ref in done.stdout.split():
        if ref.startswith("refs/heads/"):
            names.add(ref[len("refs/heads/"):])
        else:
            names.add(ref[len("refs/remotes/"):].partition("/")[2])
    return names


def _place_of_name(root, form):
    """The place that holds the name `form`, as one phrase, or None when the name is free."""
    if form in _branch_names(root):
        return "branch %s" % form
    if os.path.isdir(os.path.join(root, "openspec", "changes", form)):
        return "change folder openspec/changes/%s" % form
    runs = os.path.join(os.path.expanduser("~"), ".i2c", "runs", _primary_checkout(root).replace("/", "-"))
    run = os.path.join(runs, form)
    if os.path.exists(run):
        home = os.path.expanduser("~")
        shown = "<home>" + run[len(home):] if run.startswith(home + os.sep) else run
        return "run folder %s" % shown
    return None


def name(title, new=False, root="."):
    """The kebab form of a title that passes the limits (and, with `new`, is free), else a refusal."""
    title = title.strip()
    refusal = None
    if len(title.split()) > NAME_WORDS:
        refusal = "%r has more than %d words" % (title, NAME_WORDS)
    elif len(title) > NAME_CHARS:
        refusal = "%r has more than %d characters" % (title, NAME_CHARS)
    form = kebab(title)
    if refusal is None and not form:
        refusal = "%r gives no name: it holds no letter or digit" % title
    if refusal is None and new:
        place = _place_of_name(os.path.realpath(root), form)
        if place:
            refusal = "%r is taken: %s holds it" % (form, place)
    if refusal is not None:
        print(refusal, file=sys.stderr)
        return 1
    print(form)
    return 0


def _name_command(rest):
    usage = "name needs --title <title> [--new] [--root <checkout>]"
    title = root = None
    new = False
    i = 0
    while i < len(rest):
        if rest[i] == "--new":
            new = True
            i += 1
        elif rest[i] in ("--title", "--root") and i + 1 < len(rest):
            if rest[i] == "--title":
                title = rest[i + 1]
            else:
                root = rest[i + 1]
            i += 2
        else:
            return wrong(usage)
    if title is None:
        return wrong(usage)
    root = root or os.getcwd()
    if new and not os.path.isdir(root):
        return wrong("no checkout folder: %s" % root)
    return name(title, new, root)


def block(run, after_pr=None):
    """The note box of the pull request of the run, from its newest `thread` and `part` events."""
    records, _problems = context_core.read(run)
    events = [body_of(r) for r in records if r.get("type") == "event"]
    thread = next((e["name"] for e in reversed(events)
                   if e.get("kind") == "thread" and isinstance(e.get("name"), str) and e["name"].strip()), None)
    part = next((e for e in reversed(events) if e.get("kind") == "part"), None)
    line = "> **Thread:** %s" % thread if thread else "> **Run:** %s" % os.path.basename(os.path.abspath(run))
    if part is not None:
        line += " \u00b7 **Part:** %s of %s" % (part.get("number"), part.get("of"))
        if isinstance(part.get("number"), int) and part["number"] > 1:
            if after_pr is None:
                print("part %s of %s needs the number of the pull request before it: give --after-pr"
                      % (part.get("number"), part.get("of")), file=sys.stderr)
                return 1
            line += ", after #%s" % after_pr
    text = "> [!NOTE]\n%s\n" % line
    if refuse_home_path(text):
        return 1
    sys.stdout.write(text)
    return 0


def _block_command(rest):
    usage = "block needs --run <run folder> [--after-pr <number>]"
    if len(rest) not in (2, 4) or rest[0] != "--run" or (len(rest) == 4 and rest[2] != "--after-pr"):
        return wrong(usage)
    if not os.path.isdir(rest[1]):
        return wrong("no run folder: %s" % rest[1])
    after = rest[3] if len(rest) == 4 else None
    if after is not None and not re.fullmatch(r"[0-9]+", after):
        return wrong("--after-pr is a pull request number: %s" % after)
    return block(rest[1], after)


def run_command(argv):
    if argv and argv[0] == "name":
        return _name_command(argv[1:])
    if argv and argv[0] == "block":
        return _block_command(argv[1:])
    if argv and argv[0] == "batch":
        rest = argv[1:]
        chat = "--chat" in rest
        rest = [a for a in rest if a != "--chat"]
        phase = None
        usage = "batch needs --run <run folder> [--phase <phase>] [--chat]"
        if len(rest) == 4 and rest[2] == "--phase":
            phase = rest[3]
        elif len(rest) != 2:
            return wrong(usage)
        if rest[0] != "--run":
            return wrong(usage)
        if not os.path.isdir(rest[1]):
            return wrong("no run folder: %s" % rest[1])
        return batch(rest[1], phase, chat)
    if argv and argv[0] == "cards":
        rest = argv[1:]
        chat = "--chat" in rest
        rest = [a for a in rest if a != "--chat"]
        if len(rest) != 2 or rest[0] != "--run":
            return wrong("cards needs --run <run folder> [--chat]")
        if not os.path.isdir(rest[1]):
            return wrong("no run folder: %s" % rest[1])
        return cards(rest[1], chat)
    if argv and argv[0] == "autonomy":
        rest = argv[1:]
        if len(rest) not in (2, 4) or rest[0] != "--run" or (len(rest) == 4 and rest[2] != "--repo"):
            return wrong("autonomy needs --run <run folder> [--repo <folder>]")
        if not os.path.isdir(rest[1]):
            return wrong("no run folder: %s" % rest[1])
        repo = rest[3] if len(rest) == 4 else os.getcwd()
        if not os.path.isdir(repo):
            return wrong("no repo folder: %s" % repo)
        return _checked(autonomy, rest[1], repo)
    if argv and argv[0] == "decisions":
        rest = argv[1:]
        if len(rest) not in (2, 4) or rest[0] != "--run" or (len(rest) == 4 and rest[2] != "--out"):
            return wrong("decisions needs --run <run folder> [--out <file>]")
        if not os.path.isdir(rest[1]):
            return wrong("no run folder: %s" % rest[1])
        out = rest[3] if len(rest) == 4 else None
        if out is not None and not os.path.isdir(os.path.dirname(os.path.abspath(out))):
            return wrong("no folder for --out: %s" % out)
        return decisions(rest[1], out)
    if not argv or argv[0] != "resume":
        return wrong("unknown subcommand: %s" % (argv[0] if argv else ""))
    rest = argv[1:]
    if len(rest) != 2 or rest[0] != "--run":
        return wrong("resume needs --run <run folder>")
    if not os.path.isdir(rest[1]):
        return wrong("no run folder: %s" % rest[1])
    return _checked(resume, rest[1])


if __name__ == "__main__":
    sys.exit(run_command(sys.argv[1:]))
