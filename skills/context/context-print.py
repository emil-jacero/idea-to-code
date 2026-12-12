#!/usr/bin/env python3
"""context-print: print a view of the context log of a run.

    context-print resume --run <run folder>
    context-print autonomy --run <run folder> [--repo <folder>]
    context-print decisions --run <run folder> [--out <file>]
    context-print cards --run <run folder> [--chat]

resume prints the idea, the autonomy as the autonomy print gives it (the repo is the current folder), the last event, the linked threads, the open questions with where each
was sent, and the decisions with their why and a mark on each second look.

autonomy prints `<value> (<source>)`: the newest autonomy event of the run, then the workspace
i2c.yaml above the primary checkout of the repo, then the i2c.yaml of the repo, then `step`.

decisions prints the decisions file: Least confident, Changed in the build, the four levels with the
columns Decision, Decided and By, and the block `### Critical behaviours` at the end of Product design. With --out it writes the file and prints
nothing. It exits 1, writing nothing, when decisions of the agent hold no doubt.

cards prints one Inbox question block for each open question not yet sent, with the line
`idempotency_key: <key>` on standard error; with --chat it prints the lettered chat form and no key. It
prints nothing when no question waits.

Every print checks its output for a home path before it writes, and a print that finds one writes
nothing and exits 1.

Writes nothing to the log. Exit 0 done, 1 a refused print, 2 a wrong call or a missing folder.
"""
import contextlib
import hashlib
import io
import os
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402


def wrong(message):
    print(message, file=sys.stderr)
    return 2


def _first_line(text):
    lines = str(text).strip().splitlines()
    return lines[0] if lines else ""


def _sent_ref(records, ident):
    """The ref of the newest status `sent` on a question, or None."""
    ref = None
    for r in records:
        body = r.get("body") if isinstance(r.get("body"), dict) else {}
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

    def body_of(r):
        return r.get("body") if isinstance(r.get("body"), dict) else {}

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

    replaced = {body_of(r).get("replaces") for r in records if r.get("type") == "decision"}
    decisions = [r for r in records if r.get("type") == "decision" and r.get("id") not in replaced]
    if decisions:
        print("Decisions:")
        for r in decisions:
            b = body_of(r)
            mark = " [second look]" if r.get("id") in state.second_looks else ""
            print("- %s: %s, because %s%s" % (_first_line(b.get("ask", "")), b.get("pick", ""),
                                             b.get("reason", ""), mark))
    return 0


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


def _file_autonomy(folder, block):
    """global.autonomy of the i2c.yaml in a folder when the file holds the block, else None."""
    try:
        with open(os.path.join(folder, "i2c.yaml"), encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, yaml.YAMLError):
        return None
    if not isinstance(data, dict) or block not in data:
        return None
    section = data.get("global")
    value = section.get("autonomy") if isinstance(section, dict) else None
    return value if value in AUTONOMY_VALUES else None


def autonomy_text(run, repo):
    """The autonomy as `<value> (<source>)`: the run, the workspace, the repo, else `step (default)`."""
    records, _problems = context_core.read(run)
    value = None
    for r in records:
        body = r.get("body") if isinstance(r.get("body"), dict) else {}
        if r.get("type") == "event" and body.get("kind") == "autonomy" and body.get("value") in AUTONOMY_VALUES:
            value = body["value"]
    if value:
        return "%s (run)" % value
    primary = _primary_checkout(repo)
    for folder, block, source in ((os.path.dirname(primary), "workspace", "workspace"),
                                  (repo, "repo", "repo")):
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


def _body(r):
    return r.get("body") if isinstance(r.get("body"), dict) else {}


def _settled(records, state):
    """The settled items that stand: each a dict with ask, scope, decided, by, why, doubt, others, before, phase."""
    by_id = {r.get("id"): r for r in records}
    answers = {}
    for r in records:
        if r.get("type") == "answer":
            for target in r.get("about") or []:
                answers.setdefault(target, []).append(r)
    replaced = {_body(r).get("replaces") for r in records if r.get("type") in ("question", "decision")}
    kept = {}
    for r in records:
        if r.get("type") == "status" and _body(r).get("state") == "kept" and _one_line(_body(r).get("why")):
            for target in r.get("about") or []:
                kept[target] = _one_line(_body(r).get("why"))

    def label(answer):
        b = _body(answer)
        return _one_line(b.get("choice") or b.get("other"))

    items = []
    for r in records:
        b, ident = _body(r), r.get("id")
        if ident in replaced or b.get("scope") not in dict(LEVELS):
            continue
        item = {"ask": _one_line(b.get("ask")), "kept": kept.get(ident, ""), "scope": b["scope"], "phase": r.get("phase"),
                "options": b.get("choice") if isinstance(b.get("choice"), list) else [], "doubt": "", "before": None, "is_decision": False}
        if r.get("type") == "question" and answers.get(ident):
            newest = answers[ident][-1]
            item["kept"] = kept.get(newest.get("id"), item["kept"])
            item.update(decided=label(newest), by=newest.get("by"), why=_one_line(_body(newest).get("why")),
                        picked=label(newest))
        elif r.get("type") == "decision":
            item["is_decision"] = True
            item.update(decided=_one_line(b.get("pick")), by=r.get("by"), why=_one_line(b.get("reason")),
                        picked=_one_line(b.get("pick")), doubt=_one_line(b.get("doubt")))
        else:
            continue
        old = by_id.get(b.get("replaces"))
        if old is not None and answers.get(old.get("id")):
            item["before"] = label(answers[old["id"]][-1])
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
        b = _body(r)
        lines.append("| %s | %s | %s | %s |" % (_cell(b.get("behaviour")), _cell(b.get("criterion")),
                                               _cell(b.get("why")), r.get("by")))
    return lines


def render_decisions(records):
    """The text of the decisions file, or raises ValueError when agent decisions hold no doubt."""
    state = context_core.replay(records)
    items = _settled(records, state)
    agent = [i for i in items if i["by"] == "agent"]
    if any(i["is_decision"] for i in agent) and not any(i["doubt"] for i in agent):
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
            lines += ["### %s" % i["ask"], "", "> %s" % i["decided"], "", "**Why:** %s" % i["why"]]
            if i["kept"]:
                lines += ["", "**Kept:** %s" % i["kept"]]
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
    choices = _body(question).get("choice")
    if _body(question).get("kind") == "text" or not isinstance(choices, list):
        return []
    return [c for c in choices if isinstance(c, dict) and _one_line(c.get("label"))]


def render_card(question):
    """One Inbox question block in the form of the inbox skill: the ask first, then the background,
    each label with its Pros and Cons, Recommended and Why, then the Stakes, Stopped and Holds up lines."""
    b = _body(question)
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
    b = _body(question)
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


def run_command(argv):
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
