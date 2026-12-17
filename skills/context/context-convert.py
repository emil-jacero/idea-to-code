#!/usr/bin/env python3
"""context-convert: turn the old ledger and run file of a run at work into a log.

    context-convert --run <run folder> [--ledger <questions.yaml>] [--dry-run]

Reads `questions.yaml` (the run folder's, or the file `--ledger` names, for a run whose ledger stands in
its change folder) and `run.yaml` of the run folder, and writes `<run folder>/log.jsonl` through
`context_core.append`, once. The records of this version of the map:

  idea                  a `want` with `idea` true, at the `created` time of `run.yaml`
  entry kind question   a `question`; a settled one also an `answer` that names it
  event of run.yaml     an `event`; the steps `explore` and `propose` become `idea`

Each record keeps the old time as its `at` and the old id in its `source` (`tool:questions.yaml#<id>`,
`tool:run.yaml#event-<n>`). The old files stay as they are. It prints one line for each record type,
`<type>: <count>`. With `--dry-run` it checks the whole run the same way and writes nothing.

It keeps every old item or refuses the run and writes nothing: a part of the old files that this version
does not map (another kind of entry, a claim, a critical mark, an older wording of the idea, a link or a
keep of an entry, the autonomy) is refused by name, never dropped in silence.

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
# Entry keys that hold nothing worth a record when they are empty, and are not mapped when they are not.
UNMAPPED_ENTRY_KEYS = ("replaces", "asked_in", "kept", "second_look", "thoughts")
# Keys of the old ledger that this version does not map.
UNMAPPED_TOP_KEYS = ("idea_history", "claims", "critical")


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


def plan_question(plan, entry, idea_index, ids):
    what = "%s#%s" % (LEDGER, entry.get("id"))
    if entry.get("kind") != "question":
        raise Stop(1, "%s: an entry of the kind %r maps to no record in this version" % (what, entry.get("kind")))
    for key in UNMAPPED_ENTRY_KEYS:
        if entry.get(key):
            raise Stop(1, "%s: the field %s maps to no record in this version" % (what, key))
    status = entry.get("status")
    if status not in ("open", "settled"):
        raise Stop(1, "%s: the status %r maps to no record in this version" % (what, status))
    asked = clock(entry.get("asked"), what)
    options = entry.get("options") or {}
    pros = entry.get("pros") or {}
    cons = entry.get("cons") or {}
    body = {"ask": entry.get("question"), "background": entry.get("background")}
    if options:
        body["choice"] = []
        for letter, text in options.items():
            item = {"label": str(text)}
            if text_of(pros.get(letter)):
                item["pro"] = pros[letter]
            if text_of(cons.get(letter)):
                item["con"] = cons[letter]
            body["choice"].append(item)
    if text_of(entry.get("recommended")):
        body["recommended"] = label_of(entry, entry["recommended"], what)
    if text_of(entry.get("predicted_answer")):
        body["predicted"] = label_of(entry, entry["predicted_answer"], what)
    for old, new in (("reason", "why"), ("stakes", "stakes"), ("stopped", "stopped"),
                     ("holds_up", "holds_up"), ("scope", "scope")):
        if text_of(entry.get(old)):
            body[new] = entry[old]
    if entry.get("evidence"):
        body["evidence"] = [str(item) for item in entry["evidence"]]
    opened = entry.get("opened_by")
    if opened == "idea":
        body["opened_by"] = ("key", idea_index)
    elif text_of(opened):
        if opened not in ids:
            raise Stop(1, "%s: opened_by names %r, which is no earlier entry" % (what, opened))
        body["opened_by"] = ("key", ids[opened])
    phase = phase_of(entry.get("phase"), what)
    index = plan.add("question", body, "agent", asked, "tool:%s#%s" % (LEDGER, entry["id"]), phase)
    ids[entry["id"]] = index
    if status == "settled":
        answer = entry.get("answer")
        if not isinstance(answer, dict):
            raise Stop(1, "%s: a settled entry holds no answer" % what)
        if answer.get("by") != "owner":
            raise Stop(1, "%s: an answer by %r maps to no record in this version" % (what, answer.get("by")))
        at = max(clock(answer.get("at"), what + " answer"), asked)
        reply = {}
        if answer.get("choice") == "other":
            if not text_of(answer.get("text")):
                raise Stop(1, "%s: the answer other holds no words" % what)
            reply["other"] = answer["text"]
        elif text_of(answer.get("choice")):
            reply["choice"] = label_of(entry, answer["choice"], what)
        else:
            raise Stop(1, "%s: the answer holds no choice" % what)
        if text_of(answer.get("why")):
            reply["why"] = answer["why"]
        plan.add("answer", reply, "owner", at, "tool:%s#%s" % (LEDGER, entry["id"]), phase, [index])
    return index


def plan_run(run_dir, ledger_path):
    """Every record of the old files, in the order of their old times, or a Stop."""
    ledger = load_yaml(ledger_path, LEDGER)
    run_path = os.path.join(run_dir, RUN_FILE)
    run_file = load_yaml(run_path, RUN_FILE) if os.path.isfile(run_path) else {}
    for key in UNMAPPED_TOP_KEYS:
        if ledger.get(key):
            raise Stop(1, "%s: the key %s maps to no record in this version" % (LEDGER, key))
    if run_file.get("autonomy"):
        raise Stop(1, "%s: the key autonomy maps to no record in this version" % RUN_FILE)
    entries = ledger.get("entries") or []
    events = run_file.get("events") or []
    steps = sorted({str(e.get("step")) for e in events if isinstance(e, dict)})
    bad = [s for s in steps if OLD_STEPS.get(s, s) not in ("idea", "build", "verify", "ship")]
    if bad:
        raise Stop(1, "%s: an event names a step that maps to no step: %s" % (RUN_FILE, ", ".join(bad)),
                   "steps found: %s" % ", ".join(steps))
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
    ids = {}
    for entry in entries:
        if not isinstance(entry, dict) or not text_of(entry.get("id")):
            raise Stop(1, "%s: an entry with no id maps to no record" % LEDGER)
        plan_question(plan, entry, idea_index, ids)
    for number, event in enumerate(events, 1):
        what = "%s#event-%d" % (RUN_FILE, number)
        if not isinstance(event, dict):
            raise Stop(1, "%s: an event that is no mapping" % RUN_FILE)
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
    # Old time order; the order of the plan keeps an answer after its question at one time.
    return sorted(plan.items, key=lambda item: item["at"]), plan.items


def resolve(value, made):
    """A body value with each ('key', n) mark replaced by the id of item n."""
    if isinstance(value, tuple):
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
        record = context_core.append(run_dir, item["type"], body, by=item["by"], phase=item["phase"],
                                     source=item["source"], about=about, at=item["at"])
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
