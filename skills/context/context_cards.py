"""The forms of the question blocks of a round and the key of a round: what `context-print cards` prints and
what `context-send` sends, so that the two give the same block and the same key for the same questions."""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

body_of = context_core.body_of


def one_line(text):
    return " ".join(str(text or "").split())


def replaces_line(card):
    """The line of a block that names the card that the question replaces, or an empty list."""
    return ["Replaces: %s" % card] if card else []


def sent_ref(records, ident):
    """The ref of the newest status `sent` on a question, or None."""
    ref = None
    for r in records:
        body = body_of(r)
        if r.get("type") == "status" and ident in (r.get("about") or []) and body.get("state") == "sent":
            ref = body.get("ref") or "sent"
    return ref



def unsent_questions(records):
    """The open questions that have no status `sent`, as records in log order."""
    state = context_core.replay(records)
    by_id = {r.get("id"): r for r in records}
    return [by_id[i] for i in state.open_questions if sent_ref(records, i) is None]


def choices_of(question):
    choices = body_of(question).get("choice")
    if body_of(question).get("kind") == "text" or not isinstance(choices, list):
        return []
    return [c for c in choices if isinstance(c, dict) and one_line(c.get("label"))]


def none_label():
    """The label of the box for none, which the prints add last: the type file of `question` holds it."""
    return context_core.types()["question"]["fields"]["choice"]["label_rules"]["reserved"]


def join_names(names):
    """`A`, `A and B`, `A, B and C`."""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def recommended_picks(question):
    """The line `Recommended: ...` of a card: its recommended labels, or the box for none."""
    picks = [one_line(x) for x in body_of(question).get("recommended_picks") or [] if one_line(x)]
    return "Recommended: %s" % join_names(picks or [none_label()])


def render_multi_card(question, replaces=None):
    """One Inbox `:::question-multi` block: the ask, the background, a box for each choice (`- [ ] <label>`, or
    `- [ ] <label> \u2014 <detail>`), the box for none, `Recommended:`, `Why:`, then Stakes, Stopped and Holds up,
    and the line `Replaces: <card>` when `replaces` names the card of the question that this one replaces."""
    b = body_of(question)
    lines = [":::question-multi", one_line(b.get("ask")), ""]
    if one_line(b.get("background")):
        lines += [str(b["background"]).strip(), ""]
    for c in choices_of(question):
        detail = one_line(c.get("detail"))
        lines.append("- [ ] %s%s" % (one_line(c["label"]), " \u2014 " + detail if detail else ""))
    lines += ["- [ ] %s" % none_label(), "", recommended_picks(question)]
    if one_line(b.get("why")):
        lines.append("Why: %s" % one_line(b["why"]))
    for label, key in (("Stakes", "stakes"), ("Stopped", "stopped"), ("Holds up", "holds_up")):
        if one_line(b.get(key)):
            lines.append("%s: %s" % (label, one_line(b[key])))
    lines += replaces_line(replaces) + [":::"]
    return "\n".join(lines) + "\n"


CHAT_CARD_LAST = "Answer with the letters of the boxes to tick, or with none."


def render_multi_chat_card(question):
    """A card in the chat form: the boxes lettered from a with the detail on the line under, the box for none last
    with no letter, `Recommended:` and `Why:`, and the line that asks for letters or none."""
    b = body_of(question)
    lines = [one_line(b.get("ask")), ""]
    if one_line(b.get("background")):
        lines += [str(b["background"]).strip(), ""]
    for number, c in enumerate(choices_of(question)):
        lines.append("%s. %s" % (chr(ord("a") + number % 26), one_line(c["label"])))
        if one_line(c.get("detail")):
            lines.append("   %s" % one_line(c["detail"]))
    lines += [none_label(), "", recommended_picks(question)]
    if one_line(b.get("why")):
        lines.append("Why: %s" % one_line(b["why"]))
    lines += ["", CHAT_CARD_LAST]
    return "\n".join(lines) + "\n"


QUICK_HEADING = "### Quick questions"


def render_section(question):
    """The words above the block of an explained question, or an empty string for a question with no yes.

    The heading is the first line of the question; then one part for each test that is yes, in the order `new`,
    `shape`, `weight`, `fork`: what the question is about, the fenced block of `shows`, what a wrong pick costs,
    and one line for each choice on what it leads to."""
    b = body_of(question)
    tests = b.get("tests")
    if not isinstance(tests, dict) or "yes" not in tests.values():
        return ""
    lines = ["### %s" % one_line(str(b.get("ask") or "").strip().split("\n")[0]), ""]
    if tests.get("new") == "yes" and one_line(b.get("topic")):
        lines += ["**What this is about.** %s" % one_line(b["topic"]), ""]
    if tests.get("shape") == "yes" and str(b.get("shows") or "").strip():
        lines += [str(b["shows"]).strip("\n"), ""]
    if tests.get("weight") == "yes" and one_line(b.get("cost")):
        lines += ["**What a wrong pick costs.** %s" % one_line(b["cost"]), ""]
    if tests.get("fork") == "yes":
        leads = [c for c in choices_of(question) if one_line(c.get("leads"))]
        if leads:
            lines += ["**What each choice leads to.**", ""]
            lines += ["- **%s:** %s" % (one_line(c["label"]), one_line(c["leads"])) for c in leads]
            lines.append("")
    return "\n".join(lines) + "\n"


def render_card(question, replaces=None):
    """One question of a round: its section, when it has a yes, then its block."""
    return render_section(question) + render_block(question, replaces)


def in_round_order(questions):
    """The questions of a round in the order of its body: the explained questions first, then the quick ones, each
    group in the order of the log."""
    explained = [q for q in questions if render_section(q)]
    return explained + [q for q in questions if not render_section(q)]


def render_round(questions, chat=False, replaced=None):
    """The body of a round: the section and card of each explained question, then, when a section stands, the
    heading `### Quick questions` with the blocks of the quick questions. With `chat` each block is in the
    lettered chat form. A round of quick questions alone has no heading. `replaced` maps the id of a question to
    the card that it replaces: its block holds the line `Replaces: <card>` (never in the chat form)."""
    replaced = replaced or {}

    def card(q):
        return render_chat_card(q) if chat else render_block(q, replaced.get(q.get("id")))
    explained = [q for q in questions if render_section(q)]
    quick = [q for q in questions if not render_section(q)]
    parts = [render_section(q) + card(q) for q in explained]
    if quick:
        blocks = "\n".join(card(q) for q in quick)
        parts.append("%s\n\n%s" % (QUICK_HEADING, blocks) if explained else blocks)
    return "\n".join(parts)


def render_block(question, replaces=None):
    """One Inbox question block in the form of the inbox skill: the ask first, then the background,
    each label with its Pros and Cons, Recommended and Why, then the Stakes, Stopped and Holds up lines, and
    the line `Replaces: <card>` when `replaces` names the card of the question that this one replaces."""
    b = body_of(question)
    if b.get("kind") == "multi":
        return render_multi_card(question, replaces)
    lines = [":::question", one_line(b.get("ask")), ""]
    if one_line(b.get("background")):
        lines += [str(b["background"]).strip(), ""]
    choices = choices_of(question)
    for c in choices:
        lines.append("- [ ] %s" % one_line(c["label"]))
        for word, key in (("Pros", "pro"), ("Cons", "con")):
            if one_line(c.get(key)):
                lines.append("  %s: %s" % (word, one_line(c[key])))
    if choices and one_line(b.get("recommended")):
        lines += ["", "Recommended: %s" % one_line(b["recommended"])]
        if one_line(b.get("why")):
            lines.append("Why: %s" % one_line(b["why"]))
    for label, key in (("Stakes", "stakes"), ("Stopped", "stopped"), ("Holds up", "holds_up")):
        if one_line(b.get(key)):
            lines.append("%s: %s" % (label, one_line(b[key])))
    lines += replaces_line(replaces) + [":::"]
    return "\n".join(lines) + "\n"


def render_chat_card(question):
    """One question in the chat form: the ask, the background and the choices lettered from a."""
    b = body_of(question)
    if b.get("kind") == "multi":
        return render_multi_chat_card(question)
    lines = [one_line(b.get("ask")), ""]
    if one_line(b.get("background")):
        lines += [str(b["background"]).strip(), ""]
    choices = choices_of(question)
    for number, c in enumerate(choices):
        lines.append("%s. %s" % (chr(ord("a") + number % 26), one_line(c["label"])))
        for word, key in (("Pros", "pro"), ("Cons", "con")):
            if one_line(c.get(key)):
                lines.append("   %s: %s" % (word, one_line(c[key])))
    if choices and one_line(b.get("recommended")):
        lines += ["", "Recommended: %s" % one_line(b["recommended"])]
        if one_line(b.get("why")):
            lines.append("Why: %s" % one_line(b["why"]))
    return "\n".join(lines) + "\n"


def round_key(waiting):
    """The idempotency key of a round: the ids of its questions, in log order."""
    return hashlib.sha256("\n".join(q["id"] for q in waiting).encode("utf-8")).hexdigest()[:16]
