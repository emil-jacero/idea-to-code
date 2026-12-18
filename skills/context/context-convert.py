#!/usr/bin/env python3
"""context-convert: turn the old ledger and run file of a run at work into a log.

    context-convert --run <run folder> [--ledger <questions.yaml>] [--dry-run]

Reads `questions.yaml` (the run folder's, or the file `--ledger` names, for a run whose ledger stands in
its change folder) and `run.yaml` of the run folder, and writes `<run folder>/log.jsonl` through
`context_core.append`, once. The map of the old forms to records:

  idea                  a `want` with `idea` true, at the oldest time of the run; each older wording of
                        `idea_history` a later `want`
  entry kind question   a `question` (`thoughts` folded into `background`; `predicted_outcome`, `observed`
                        and `leads_to` dropped); a settled or replaced one with an answer also an `answer`
                        that names it: by owner, by agent with `delegated` for `delegated`, by rule with `rule`,
                        by agent (no mark) for `agent`, whose old `doubt` is the `doubt` of the answer (never its `note`)
  entry kind multi      a card: a `question` of the kind `multi` (options to boxes, `details` to the `detail` of a
                        box, `recommended` and `predicted_answer` as lists of letters to `recommended_picks`
                        and `predicted_picks`, an empty list to `None of these`; a pro or a con is refused);
                        a settled or replaced one also an `answer` by owner, or by agent with `delegated`,
                        whose `picks` are the labels of the answer's letters in the order of the boxes
                        (an empty list is `None of these`) and whose old `why` stays its `why`
  entry kind choice     a `decision` (a `con` for each option not picked), by agent or by rule; the fields the type has no field for
                        (pros, con of the pick, recommended, predicted, thoughts, background, stakes,
                        stopped, holds_up, the answer's why) follow its reason as paragraphs
  asked_in              a `status` `sent` (ref `<message id>/<key>`); a send in the chat has no ref
  replaces, opened_by   the same fields of the new record, as the new ids
  status dropped        a `status` `dropped`
  kept                  a `status` `kept` for each keep, with its why
  second_look           no record: the replay finds the second look from the links
  claim                 a `claim`, at the oldest time of the run
  critical mark         a `critical`; a dropped one also a `status` `dropped` by who dropped it
  event of run.yaml     an `event`; the steps `explore` and `propose` become `idea`
  thread of run.yaml    an `event` of the kind `thread` with `name` and the old id as `thread`
  autonomy of run.yaml  an `event` of the kind `autonomy` with its value
  part of run.yaml      an `event` of the kind `part` with `number`, `of` and `after`, at the oldest time of the run

Each record keeps the old time as its `at` and the old id in its `source` (`tool:questions.yaml#<id>`;
an old item with no id is named `idea`, `idea-history-<n>`, `claim-<n>`, `critical-<n>`;
`tool:run.yaml#event-<n>`, `#thread`, `#autonomy`, `#part`). The old files stay as they are. It prints one line
for each record type, `<type>: <count>`. With `--dry-run` it checks the whole run the same way and
writes nothing.

It keeps every old item or refuses the run and writes nothing: a key of the old files that no record
type holds (a block of the run file of a made-up name, a field this map does not know) is refused by name, never dropped in silence.

It builds every record before it writes any and names each cause of a refusal on a line of its own,
so a run that is refused leaves no log.

Exit 0 done. 1 the run folder already holds a `log.jsonl`, the old ledger does not parse, an old record
maps to no type, an old event names a step it cannot map (standard error lists the steps found), or the
core refused a record. 2 a wrong call, no run folder, no ledger.
"""
import argparse
import datetime
import os
import shutil
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

LEDGER = "questions.yaml"
RUN_FILE = "run.yaml"
OLD_STEPS = {"explore": "idea", "propose": "idea"}
# The keys of the old forms; a key outside them maps to no record and is refused by name.
TOP_KEYS = ("idea", "idea_history", "claims", "critical", "entries")
CLAIM_KEYS = ("id", "claim", "mark", "source", "read_at")
CRITICAL_KEYS = ("behaviour", "criterion", "criterion_from", "why", "by", "at",
                 "dropped_by", "dropped_why", "dropped_at")
ENTRY_KEYS = ("id", "type", "phase", "scope", "kind", "status", "opened_by", "replaces", "asked", "asked_in",
              "question", "background", "options", "details", "pros", "cons", "recommended", "reason", "stakes", "stopped",
              "holds_up", "predicted_answer", "predicted_outcome", "answer", "thoughts", "evidence", "leads_to",
              "doubt", "second_look", "kept", "observed")
ANSWER_KEYS = ("choice", "text", "why", "by", "rule", "at")
RUN_KEYS = ("name", "created", "autonomy", "thread", "part", "events")
EVENT_KEYS = ("at", "step", "event", "note", "session")
# A decision holds no field for these (nor for pros, the con of the pick, recommended, predicted):
# their words follow its reason.
CHOICE_FOLDED = ("background", "stakes", "stopped", "holds_up", "thoughts")
# The background of an old question that was written before the field: the type requires one.
NONE_OF_THESE = context_core.types()["question"]["fields"]["choice"]["label_rules"]["reserved"]
NO_BACKGROUND = "The old ledger kept no background for this question."


class Stop(Exception):
    """A run that cannot be converted: the exit code and the cause, one line each."""

    def __init__(self, code, *causes):
        super().__init__("\n".join(causes))
        self.code = code
        self.causes = causes


def clock(value, what):
    """The clock form of an old time (a string or a date that the YAML reader made), or a Stop."""
    if isinstance(value, datetime.datetime):
        if value.tzinfo is not None:
            value = value.astimezone(datetime.timezone.utc)
        return value.strftime(context_core.CLOCK_FORMAT)
    if isinstance(value, str):
        try:
            datetime.datetime.strptime(value, context_core.CLOCK_FORMAT)
        except ValueError:
            raise Stop(1, "%s: the time %r is not in the form YYYY-MM-DDTHH:MM:SSZ" % (what, value))
        return value
    raise Stop(1, "%s: no time" % what)


def load_yaml(path, what):
    """The mapping of a YAML file, or a Stop."""
    try:
        with open(path, encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        raise Stop(1, "%s does not parse: %s" % (what, str(error).splitlines()[0] if str(error) else error))
    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise Stop(1, "%s does not parse: it is no mapping" % what)
    return data


def text_of(value):
    """A string value, stripped, or None when it is empty."""
    if isinstance(value, str) and value.strip():
        return value
    return None


class Plan:
    """The records to write, in the order of their old times."""

    def __init__(self):
        self.items = []

    def add(self, type_, body, by, at, source, phase, about=()):
        """`about` holds keys of earlier items; `key` of the new item is its index."""
        self.items.append({"type": type_, "body": body, "by": by, "at": at, "source": source,
                           "phase": phase, "about": list(about)})
        return len(self.items) - 1


def phase_of(value, what):
    """The phase of an old record: the old names explore and propose are idea."""
    value = OLD_STEPS.get(value, value)
    if value is None:
        return "none"
    if value not in context_core.PHASES:
        raise Stop(1, "%s: the phase %r maps to no phase" % (what, value))
    return value


def label_of(entry, letter, what):
    """The label of the option `letter` of an old entry: its text."""
    options = entry.get("options")
    if not isinstance(options, dict) or letter not in options:
        raise Stop(1, "%s: the letter %r names no option" % (what, letter))
    return str(options[letter])


def only_keys(item, allowed, what):
    """A Stop when `item` holds a key that the old form does not know: no record would hold it."""
    for key in item:
        if key not in allowed:
            raise Stop(1, "%s: the field %s maps to no record in this version" % (what, key))


def evidence_of(value):
    """The evidence folders of an old entry: one path as a string, or a list of them."""
    if isinstance(value, str):
        return [value] if value.strip() else []
    return [str(item) for item in (value or [])]


def status_item(plan, state, about, by, at, source, phase, why=None, ref=None):
    body = {"state": state}
    if text_of(why):
        body["why"] = why
    if ref:
        body["ref"] = ref
    plan.add("status", body, by, at, source, phase, [about])


def asked_in_of(value, what):
    """(why, ref) of the `asked_in` of an old entry, or None: the card id `<message id>/<key>`; a send in the
    chat has no ref and says so in the why."""
    if not value:
        return None
    if not isinstance(value, dict) or set(value) - {"via", "message", "key"}:
        raise Stop(1, "%s: asked_in holds a field that maps to no record in this version" % what)
    if value.get("via") not in ("inbox", "chat"):
        raise Stop(1, "%s: asked_in names the way %r, which maps to no record" % (what, value.get("via")))
    parts = [str(value[k]) for k in ("message", "key") if text_of(value.get(k))]
    return ("asked in the chat" if value["via"] == "chat" else None, "/".join(parts) or None)


def card_labels(entry, letters, what):
    """The labels of the letters of a card, in the order of its boxes, or `None of these` alone for an empty list."""
    if not isinstance(letters, list) or not all(isinstance(x, str) for x in letters):
        raise Stop(1, "%s: the letters of a card are no list" % what)
    options = entry.get("options")
    if not isinstance(options, dict):
        raise Stop(1, "%s: a card holds no boxes" % what)
    for letter in letters:
        label_of(entry, letter, what)
    if len(set(letters)) != len(letters):
        raise Stop(1, "%s: the letters of a card name a box twice" % what)
    return [str(text) for letter, text in options.items() if letter in letters] or [NONE_OF_THESE]


def plan_answer(plan, entry, index, asked, phase, source, what):
    """The `answer` of a settled or replaced question, or None when the entry holds no answer."""
    answer = entry.get("answer")
    if answer is None:
        return
    if not isinstance(answer, dict):
        raise Stop(1, "%s: the answer is no mapping" % what)
    only_keys(answer, ANSWER_KEYS, what + " answer")
    by = answer.get("by")
    if by not in ("owner", "delegated", "rule", "agent"):
        raise Stop(1, "%s: an answer by %r maps to no record in this version" % (what, by))
    at = max(clock(answer.get("at"), what + " answer"), asked)
    reply = {}
    if entry.get("kind") == "multi":
        if by == "rule":
            raise Stop(1, "%s: a card answered by a rule maps to no record: only the owner or a delegated answer "
                          "settles a card" % what)
        reply["picks"] = card_labels(entry, answer.get("choice"), what + " answer")
    elif answer.get("choice") == "other":
        if not text_of(answer.get("text")):
            raise Stop(1, "%s: the answer other holds no words" % what)
        reply["other"] = answer["text"]
    elif text_of(answer.get("choice")):
        reply["choice"] = label_of(entry, answer["choice"], what)
    else:
        raise Stop(1, "%s: the answer holds no choice" % what)
    if text_of(answer.get("why")):
        reply["why"] = answer["why"]
    if by == "rule":
        if not text_of(answer.get("rule")):
            raise Stop(1, "%s: an answer by a rule holds no file of the rule" % what)
        reply["rule"] = answer["rule"]
    if by == "delegated":
        reply["delegated"] = True
    if by == "agent" and text_of(entry.get("doubt")):
        reply["doubt"] = entry["doubt"]
    plan.add("answer", reply, "agent" if by == "delegated" else by, at, source, phase, [index])


def plan_entry(plan, entry, idea_index, ids):
    what = "%s#%s" % (LEDGER, entry.get("id"))
    only_keys(entry, ENTRY_KEYS, what)
    kind = entry.get("kind")
    if kind not in ("question", "choice", "multi"):
        raise Stop(1, "%s: an entry of the kind %r maps to no record in this version" % (what, kind))
    status = entry.get("status")
    if status not in ("open", "settled", "replaced", "dropped"):
        raise Stop(1, "%s: the status %r maps to no record in this version" % (what, status))
    asked = clock(entry.get("asked"), what)
    source = "tool:%s#%s" % (LEDGER, entry["id"])
    phase = phase_of(entry.get("phase"), what)
    options = entry.get("options") or {}
    cons = entry.get("cons") or {}
    asked_in = asked_in_of(entry.get("asked_in"), what)
    answer = entry.get("answer")
    is_decision = kind == "choice"
    if is_decision:
        index = plan_choice(plan, entry, what, asked, source, phase, options, cons, asked_in)
    elif kind == "multi":
        index = plan_card(plan, entry, what, asked, source, phase, options, cons)
    else:
        index = plan_question(plan, entry, what, asked, source, phase, options, cons)
    # The links: opened_by and replaces name the new record of the old entry.
    body = plan.items[index]["body"]
    opened = entry.get("opened_by")
    if opened == "idea":
        body["opened_by"] = ("key", idea_index)
    elif text_of(opened):
        if opened not in ids:
            raise Stop(1, "%s: opened_by names %r, which is no earlier entry" % (what, opened))
        body["opened_by"] = ("key", ids[opened])
    replaced = entry.get("replaces")
    if text_of(replaced):
        if replaced not in ids:
            raise Stop(1, "%s: replaces names %r, which is no earlier entry" % (what, replaced))
        body["replaces"] = ("key", ids[replaced])
    ids[entry["id"]] = index
    if asked_in and not is_decision:
        status_item(plan, "sent", index, "tool", asked, source, phase, asked_in[0], asked_in[1])
    if status == "dropped":
        status_item(plan, "dropped", index, "tool", asked, source, phase)
    kept = entry.get("kept")
    if kept:
        if not isinstance(kept, list):
            raise Stop(1, "%s: kept is no list" % what)
        for keep in kept:
            if not isinstance(keep, dict) or set(keep) - {"after", "why", "at"}:
                raise Stop(1, "%s: a keep holds a field that maps to no record in this version" % what)
            at = max(clock(keep.get("at"), what + " keep"), asked)
            after = keep.get("after")
            status_item(plan, "kept", index, "agent", at, source, phase, keep.get("why"),
                        "%s#%s" % (LEDGER, after) if text_of(after) else None)
    # The mark `second_look` has no record: the replay finds the second look from the links.
    if kind in ("question", "multi") and status in ("settled", "replaced"):
        if not isinstance(answer, dict):
            raise Stop(1, "%s: a settled entry holds no answer" % what)
    if not is_decision:
        plan_answer(plan, entry, index, asked, phase, source, what)
    return index


def plan_card(plan, entry, what, asked, source, phase, options, cons):
    """A card: a `question` of the kind `multi`, with the boxes, the details and the picks as labels."""
    if not isinstance(options, dict) or not options:
        raise Stop(1, "%s: a card holds no boxes" % what)
    if any(text_of(x) for x in (entry.get("pros") or {}).values()) or any(text_of(x) for x in cons.values()):
        raise Stop(1, "%s: a card holds a pro or a con, which maps to no record in this version" % what)
    details = entry.get("details") or {}
    background = "\n\n".join(t for t in (entry.get("background"), entry.get("thoughts")) if text_of(t))
    body = {"ask": entry.get("question"), "background": background or NO_BACKGROUND, "kind": "multi", "choice": []}
    for letter, text in options.items():
        item = {"label": str(text)}
        if text_of(details.get(letter)):
            item["detail"] = details[letter]
        body["choice"].append(item)
    body["recommended_picks"] = card_labels(entry, entry.get("recommended") or [], what + " recommended")
    if entry.get("predicted_answer") is not None:
        body["predicted_picks"] = card_labels(entry, entry["predicted_answer"] or [], what + " predicted_answer")
    for old, new in (("reason", "why"), ("stakes", "stakes"), ("stopped", "stopped"),
                     ("holds_up", "holds_up"), ("scope", "scope")):
        if text_of(entry.get(old)):
            body[new] = entry[old]
    if entry.get("evidence"):
        body["evidence"] = evidence_of(entry["evidence"])
    return plan.add("question", body, "agent", asked, source, phase)


def plan_question(plan, entry, what, asked, source, phase, options, cons):
    pros = entry.get("pros") or {}
    background = "\n\n".join(t for t in (entry.get("background"), entry.get("thoughts")) if text_of(t))
    body = {"ask": entry.get("question"), "background": background or NO_BACKGROUND}
    if options:
        body["choice"] = []
        for letter, text in options.items():
            item = {"label": str(text)}
            if text_of(pros.get(letter)):
                item["pro"] = pros[letter]
            if text_of(cons.get(letter)):
                item["con"] = cons[letter]
            body["choice"].append(item)
    else:
        body["kind"] = "text"
    if text_of(entry.get("recommended")):
        body["recommended"] = label_of(entry, entry["recommended"], what)
    if text_of(entry.get("predicted_answer")):
        body["predicted"] = label_of(entry, entry["predicted_answer"], what)
    for old, new in (("reason", "why"), ("stakes", "stakes"), ("stopped", "stopped"),
                     ("holds_up", "holds_up"), ("scope", "scope")):
        if text_of(entry.get(old)):
            body[new] = entry[old]
    if entry.get("evidence"):
        body["evidence"] = evidence_of(entry["evidence"])
    return plan.add("question", body, "agent", asked, source, phase)


def plan_choice(plan, entry, what, asked, source, phase, options, cons, asked_in):
    """A `decision`: a choice of the agent or of a rule. The type holds no
    field for the why of the answer, the pros, the con of the pick, `recommended`, `predicted_answer`,
    background, stakes, stopped, holds_up or thoughts, and lists no `sent` status: their words follow the
    reason, one paragraph each (`Pro of <label>: ...` for each pro, `Con of the pick: ...`, `Recommended:
    <label>`, `Predicted: <label>`), and the Inbox message and key of the send last. The con of an option not
    picked stays a `con` of its choice."""
    answer = entry.get("answer")
    if not isinstance(answer, dict):
        raise Stop(1, "%s: a choice holds no answer" % what)
    only_keys(answer, ANSWER_KEYS, what + " answer")
    by = answer.get("by")
    if by not in ("agent", "rule"):
        raise Stop(1, "%s: a choice by %r maps to no record in this version" % (what, by))
    letter = answer.get("choice")
    pick = label_of(entry, letter, what)
    sent = ["Asked in the Inbox: %s." % asked_in[1]] if asked_in and asked_in[1] else []
    pros = entry.get("pros") or {}
    folded = ["Pro of %s: %s" % (text, pros[old]) for old, text in options.items() if text_of(pros.get(old))]
    if text_of(cons.get(letter)):
        folded.append("Con of the pick: %s" % cons[letter])
    if text_of(entry.get("recommended")):
        folded.append("Recommended: %s" % label_of(entry, entry["recommended"], what))
    if text_of(entry.get("predicted_answer")):
        folded.append("Predicted: %s" % label_of(entry, entry["predicted_answer"], what))
    reason = "\n\n".join(t for t in [entry.get("reason"), answer.get("why")] + folded
                          + [entry.get(k) for k in CHOICE_FOLDED] + sent if text_of(t))
    body = {"ask": entry.get("question"), "choice": [], "pick": pick, "reason": reason or None}
    for old, text in options.items():
        item = {"label": str(text)}
        if old != letter and text_of(cons.get(old)):
            item["con"] = cons[old]
        body["choice"].append(item)
    if text_of(entry.get("doubt")):
        body["doubt"] = entry["doubt"]
    if text_of(entry.get("scope")):
        body["scope"] = entry["scope"]
    if entry.get("evidence"):
        body["evidence"] = evidence_of(entry["evidence"])
    if by == "rule":
        if not text_of(answer.get("rule")):
            raise Stop(1, "%s: a choice by a rule holds no file of the rule" % what)
        body["rule"] = answer["rule"]
    return plan.add("decision", body, by, asked, source, phase)


def mark_text(value, what):
    """The mark of an old claim as the word of the type: the YAML reader made `true` and `false` booleans."""
    if value is True:
        return "true"
    if value is False:
        return "false"
    if value == "open":
        return "open"
    raise Stop(1, "%s: the mark %r maps to no mark" % (what, value))


def plan_claim(plan, claim, number, at):
    old = text_of(claim.get("id")) if isinstance(claim, dict) else None
    what = "%s#%s" % (LEDGER, old or "claim-%d" % number)
    if not isinstance(claim, dict):
        raise Stop(1, "%s: a claim that is no mapping maps to no record" % LEDGER)
    only_keys(claim, CLAIM_KEYS, what)
    body = {"claim": claim.get("claim"), "mark": mark_text(claim.get("mark"), what), "source": claim.get("source")}
    if text_of(claim.get("read_at")):
        body["read_at"] = str(claim["read_at"])
    plan.add("claim", body, "agent", at, "tool:" + what, "idea")


def plan_critical(plan, mark, number, at):
    what = "%s#critical-%d" % (LEDGER, number)
    if not isinstance(mark, dict):
        raise Stop(1, "%s: a mark that is no mapping maps to no record" % LEDGER)
    only_keys(mark, CRITICAL_KEYS, what)
    body = {"behaviour": mark.get("behaviour"), "criterion": mark.get("criterion"), "why": mark.get("why")}
    if text_of(mark.get("criterion_from")):
        body["criterion_from"] = mark["criterion_from"]
    made = clock(mark.get("at"), what) if mark.get("at") else at
    index = plan.add("critical", body, mark.get("by") or "agent", made, "tool:" + what, "idea")
    if mark.get("dropped_by"):
        dropped = clock(mark["dropped_at"], what + " drop") if mark.get("dropped_at") else made
        status_item(plan, "dropped", index, mark["dropped_by"], max(dropped, made), "tool:" + what, "idea",
                    mark.get("dropped_why"))


def plan_run(run_dir, ledger_path):
    """Every record of the old files, in the order of their old times, or a Stop."""
    ledger = load_yaml(ledger_path, LEDGER)
    run_path = os.path.join(run_dir, RUN_FILE)
    run_file = load_yaml(run_path, RUN_FILE) if os.path.isfile(run_path) else {}
    only_keys(ledger, TOP_KEYS, LEDGER)
    only_keys(run_file, RUN_KEYS, RUN_FILE)
    entries = ledger.get("entries") or []
    events = run_file.get("events") or []
    steps = sorted({str(e.get("step")) for e in events if isinstance(e, dict)})
    bad = [s for s in steps if OLD_STEPS.get(s, s) not in ("idea", "build", "verify", "ship", "None")]
    # Every cause is collected, so that one run names each of them; the records are built before any is written.
    problems = []
    if bad:
        problems += ["%s: an event names a step that maps to no step: %s" % (RUN_FILE, ", ".join(bad)),
                     "steps found: %s" % ", ".join(steps)]
    plan = Plan()
    idea = text_of(ledger.get("idea"))
    if idea is None:
        raise Stop(1, "%s: no idea" % LEDGER)
    # The idea is as old as the run: the `created` time of the run file, or the oldest time of any
    # record when the file has none (and never later than a record that names it).
    times = [clock(e.get("asked"), LEDGER) for e in entries if isinstance(e, dict) and e.get("asked")]
    times += [clock(e.get("at"), RUN_FILE) for e in events if isinstance(e, dict) and e.get("at")]
    if run_file.get("created") is not None:
        times.append(clock(run_file["created"], RUN_FILE + " created"))
    idea_at = min(times) if times else datetime.datetime.now(datetime.timezone.utc).strftime(
        context_core.CLOCK_FORMAT)
    idea_index = plan.add("want", {"text": idea, "idea": True}, "tool", idea_at,
                          "tool:%s#idea" % LEDGER, "idea")
    for number, older in enumerate(ledger.get("idea_history") or [], 1):
        if not text_of(older):
            raise Stop(1, "%s: an older wording of the idea holds no words" % LEDGER)
        plan.add("want", {"text": older}, "tool", idea_at, "tool:%s#idea-history-%d" % (LEDGER, number), "idea")
    for number, claim in enumerate(ledger.get("claims") or [], 1):
        collect(problems, plan_claim, plan, claim, number, idea_at)
    for number, mark in enumerate(ledger.get("critical") or [], 1):
        collect(problems, plan_critical, plan, mark, number, idea_at)
    ids = {}
    for entry in entries:
        if not isinstance(entry, dict) or not text_of(entry.get("id")):
            problems.append("%s: an entry with no id maps to no record" % LEDGER)
            continue
        collect(problems, plan_entry, plan, entry, idea_index, ids)
    thread = run_file.get("thread")
    if thread:
        if not isinstance(thread, dict) or set(thread) - {"name", "id"}:
            raise Stop(1, "%s: the thread block holds a field that maps to no record" % RUN_FILE)
        body = {"kind": "thread"}
        if text_of(thread.get("name")):
            body["name"] = thread["name"]
        if text_of(thread.get("id")):
            body["thread"] = str(thread["id"])
        plan.add("event", body, "tool", idea_at, "tool:%s#thread" % RUN_FILE, "none")
    autonomy = run_file.get("autonomy")
    if autonomy:
        if not isinstance(autonomy, dict) or set(autonomy) - {"value", "source"}:
            raise Stop(1, "%s: the autonomy block holds a field that maps to no record" % RUN_FILE)
        body = {"kind": "autonomy", "value": autonomy.get("value")}
        if text_of(autonomy.get("source")):
            body["note"] = "source: %s" % autonomy["source"]
        plan.add("event", body, "tool", idea_at, "tool:%s#autonomy" % RUN_FILE, "none")
    part = run_file.get("part")
    if part:
        if not isinstance(part, dict) or set(part) - {"number", "of", "after"}:
            raise Stop(1, "%s: the part block holds a field that maps to no record" % RUN_FILE)
        body = {"kind": "part", "number": part.get("number"), "of": part.get("of")}
        if text_of(part.get("after")):
            body["after"] = str(part["after"])
        plan.add("event", body, "tool", idea_at, "tool:%s#part" % RUN_FILE, "none")
    for number, event in enumerate(events, 1):
        what = "%s#event-%d" % (RUN_FILE, number)
        try:
            plan_event(plan, event, what, idea_at)
        except Stop as stop:
            problems += stop.causes
    if problems:
        raise Stop(1, *problems)
    # Old time order; the order of the plan keeps a later record of one time after the earlier one.
    order = sorted(range(len(plan.items)), key=lambda n: (plan.items[n]["at"], n))
    return [plan.items[n] for n in order], plan.items


def collect(problems, function, *args):
    """Run one planning function; add the causes of a Stop to `problems` and go on to the next item."""
    try:
        function(*args)
    except Stop as stop:
        problems += stop.causes


def plan_event(plan, event, what, idea_at):
    """The record of one old event of the run file, or a Stop."""
    if not isinstance(event, dict):
        raise Stop(1, "%s: an event that is no mapping" % RUN_FILE)
    only_keys(event, EVENT_KEYS, what)
    kind = event.get("event")
    if kind not in ("started", "ended", "stopped"):
        raise Stop(1, "%s: the event %r maps to no record" % (what, kind))
    step = OLD_STEPS.get(event.get("step"), event.get("step"))
    body = {"kind": kind}
    if step is not None:
        body["step"] = step
    if text_of(event.get("note")):
        body["note"] = event["note"]
    if text_of(event.get("session")):
        body["session"] = str(event["session"])
    plan.add("event", body, "tool", clock(event.get("at"), what), "tool:" + what, phase_of(step, what))


def resolve(value, made):
    """A body value with each ('key', n) mark replaced by the id of item n."""
    if isinstance(value, tuple):
        if value[1] not in made:
            raise Stop(1, "a record names one that is written later")
        return made[value[1]]
    return value


def write(run_dir, ordered, original):
    """Append each planned record to the log of `run_dir`; return the counts per type."""
    position = {id(item): index for index, item in enumerate(original)}
    made = {}
    counts = {}
    for item in ordered:
        body = {key: resolve(value, made) for key, value in item["body"].items()}
        about = []
        for key in item["about"]:
            if key not in made:
                raise Stop(1, "%s: a record names one that is written later" % item["source"])
            about.append(made[key])
        try:
            record = context_core.append(run_dir, item["type"], body, by=item["by"], phase=item["phase"],
                                         source=item["source"], about=about, at=item["at"])
        except context_core.Refused as error:
            raise Stop(1, *["%s: %s" % (item["source"], line) for line in str(error).splitlines()])
        made[position[id(item)]] = record["id"]
        counts[item["type"]] = counts.get(item["type"], 0) + 1
    return counts


def convert(run_dir, ledger_path, dry_run):
    if os.path.exists(os.path.join(run_dir, context_core.LOG)):
        raise Stop(1, "%s already holds a %s: a run is converted once" % (run_dir, context_core.LOG))
    ordered, original = plan_run(run_dir, ledger_path)
    target = run_dir
    scratch = None
    if dry_run:
        scratch = tempfile.mkdtemp(prefix="context-convert-")
        target = os.path.join(scratch, os.path.basename(os.path.abspath(run_dir)))
        os.mkdir(target)
    try:
        return write(target, ordered, original)
    except (context_core.Refused, Stop) as error:
        cleanup(target)
        if isinstance(error, Stop):
            raise
        raise Stop(1, *str(error).splitlines())
    finally:
        if scratch:
            shutil.rmtree(scratch, ignore_errors=True)


def cleanup(run_dir):
    """Take away the files of a conversion that stopped half way: the run held no log before."""
    for name in (context_core.LOG, context_core.LOCK):
        try:
            os.remove(os.path.join(run_dir, name))
        except OSError:
            pass


def main(argv):
    parser = argparse.ArgumentParser(prog="context-convert", add_help=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--ledger")
    parser.add_argument("--dry-run", action="store_true")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 2 if stop.code else 0
    if not os.path.isdir(args.run):
        return context_core.wrong("context-convert: no run folder %s" % args.run)
    ledger = args.ledger or os.path.join(args.run, LEDGER)
    if not os.path.isfile(ledger):
        return context_core.wrong("context-convert: no ledger %s" % ledger)
    try:
        counts = convert(args.run, ledger, args.dry_run)
    except Stop as stop:
        for cause in stop.causes:
            print("context-convert: %s" % cause, file=sys.stderr)
        return stop.code
    for type_ in sorted(counts):
        print("%s: %d" % (type_, counts[type_]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
