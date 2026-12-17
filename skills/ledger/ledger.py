"""The ledger tool: the one writer of the question ledger (questions.yaml) and of the events
(run.yaml) of a run.

Run it by its path: python3 skills/ledger/ledger.py <command> --run <run folder> ...
Exit codes: 0 done, 1 a refusal or a failed check, 2 a wrong call or a missing file.
Needs python3 and PyYAML.
"""

import argparse
import copy
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import yaml

LEDGER_NAME = "questions.yaml"
HASH_NAME = "questions.yaml.sha256"
LOCK_NAME = ".ledger.lock"
CALL_TIMEOUT = 60  # seconds to wait for `plannotator inbox call`

PHASES = ("idea", "build", "verify", "ship")  # the phase or step of a new write
# `check` and `run.yaml` also read the values of a run made before the Idea phase existed.
OLD_PHASES = ("explore", "propose")
READ_PHASES = OLD_PHASES + PHASES
SCOPES = ("product", "architecture", "program-design", "flow", "slices")
KINDS = ("question", "choice", "multi")
STATUSES = ("open", "settled", "dropped", "replaced")
TYPES = ("decision",)
LEADS_TO = ("adr", "glossary", "guide", "idea", "rule", "none")
CRITERIA = ("money", "lost-data", "security", "public-contract")  # why a behaviour is critical
MARK_BYS = ("agent", "owner")  # who marks a behaviour as critical
IDEA_PARENT = "idea"  # the parent of an entry that the idea itself opened
BYS = ("owner", "delegated", "agent", "rule")
CARD_BYS = ("owner", "delegated")  # who may answer a multi-choice card
NONE_BOX = "None of these"  # the last box of every card; no option of an entry holds it
DETAIL_DASH = " — "  # the dash with a space on each side: the Inbox reads what follows as the detail

# The key order of the form (skills/grilling/LEDGER.md), with `type` after `id` and `why`
# in the answer. A key that the form does not know goes last, in its own order.
TOP_ORDER = ("idea", "idea_history", "claims", "critical", "entries")
CLAIM_ORDER = ("id", "claim", "mark", "source", "read_at")
CRITICAL_ORDER = ("behaviour", "criterion", "criterion_from", "why", "by", "at", "dropped_by", "dropped_why", "dropped_at")
ENTRY_ORDER = (
    "id", "type", "phase", "scope", "kind", "status", "opened_by", "replaces", "asked",
    "question", "background", "options", "details", "pros", "cons", "recommended", "reason", "stakes", "stopped",
    "holds_up", "predicted_answer", "predicted_outcome",
    "answer", "thoughts", "evidence", "leads_to", "doubt", "second_look", "kept", "observed",
)
ASKED_IN_ORDER = ("via", "message", "key")
ANSWER_ORDER = ("choice", "text", "why", "by", "rule", "at")


class Refusal(Exception):
    """The command is refused or the ledger failed: exit 1."""


class Missing(Exception):
    """A file the command needs is missing: exit 2."""


# ---------------------------------------------------------------------------
# The clock

def now():
    """The time as YYYY-MM-DDTHH:MM:SSZ. The variable LEDGER_NOW overrides the clock."""
    override = os.environ.get("LEDGER_NOW")
    if override:
        return override
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# The strict dump

class Quoted(str):
    """A text value: dumped in double quotes."""


class StrictDumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


StrictDumper.add_representer(
    Quoted, lambda dumper, data: dumper.represent_scalar("tag:yaml.org,2002:str", str(data), style='"')
)


def to_text(value):
    """A time that the parser made into a date or a datetime goes back to its text."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(value, date):
        return value.isoformat()
    return value


def ordered(mapping, order):
    first = {k: mapping[k] for k in order if k in mapping}
    rest = {k: v for k, v in mapping.items() if k not in first}
    return {**first, **rest}


def normalize(data):
    """The ledger in the strict form: same entries and values, `type` and `why` added."""
    data = {k: v for k, v in data.items()}
    data.setdefault("idea_history", [])
    data["idea_history"] = [to_text(v) for v in (data["idea_history"] or [])]
    data["claims"] = [ordered(c, CLAIM_ORDER) for c in (data.get("claims") or [])]
    if "critical" in data:  # a ledger from before holds no list, and gets none from a write
        data["critical"] = [ordered(m, CRITICAL_ORDER) if isinstance(m, dict) else m
                            for m in (data["critical"] or [])]
    entries = []
    for entry in data.get("entries") or []:
        entry = dict(entry)
        entry.setdefault("type", "decision")
        if isinstance(entry.get("options"), dict):
            # The old form let `b: No` parse as a boolean: an option is always text.
            entry["options"] = {
                str(k): ("Yes" if v is True else "No" if v is False else v)
                for k, v in entry["options"].items()
            }
        if isinstance(entry.get("answer"), dict):
            entry["answer"] = ordered({**entry["answer"]}, ANSWER_ORDER)
            entry["answer"].setdefault("why", None)
            entry["answer"] = ordered(entry["answer"], ANSWER_ORDER)
        if isinstance(entry.get("asked_in"), dict):
            entry["asked_in"] = ordered(entry["asked_in"], ASKED_IN_ORDER)
        entries.append(ordered(entry, ENTRY_ORDER))
    data["entries"] = entries
    return ordered(data, TOP_ORDER)


def quote_values(value):
    value = to_text(value)
    if isinstance(value, dict):
        return {k: quote_values(v) for k, v in value.items()}
    if isinstance(value, list):
        return [quote_values(v) for v in value]
    if isinstance(value, str):
        return Quoted(value)
    return value


def dump(data):
    return yaml.dump(
        quote_values(normalize(data)),
        Dumper=StrictDumper,
        sort_keys=False,
        default_flow_style=False,
        allow_unicode=True,
        width=10**9,
    )


# ---------------------------------------------------------------------------
# The store

def is_archive(path):
    parts = Path(os.path.abspath(path)).resolve().parts
    return any(parts[i:i + 3] == ("openspec", "changes", "archive") for i in range(len(parts) - 2))


def paths(run):
    run = Path(run)
    return run / LEDGER_NAME, run / HASH_NAME


def load(run):
    ledger, _ = paths(run)
    if not ledger.is_file():
        raise Missing("no ledger: %s" % ledger)
    try:
        data = yaml.safe_load(ledger.read_text(encoding="utf-8"))
    except yaml.YAMLError as err:
        raise Refusal("%s does not parse: %s" % (ledger, err))
    if not isinstance(data, dict):
        raise Refusal("%s is not a ledger: its top level is not a mapping" % ledger)
    return data


class Locked:
    """The lock of a run folder: a lock file and fcntl keep two writers apart."""

    def __init__(self, run):
        self.run = Path(run)

    def __enter__(self):
        if not self.run.is_dir():
            raise Missing("no run folder: %s" % self.run)
        self.handle = open(self.run / LOCK_NAME, "a")
        fcntl.flock(self.handle, fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        fcntl.flock(self.handle, fcntl.LOCK_UN)
        self.handle.close()


def write_ledger(run, data):
    """Dump, write a temp file, rename it over the ledger, parse it again, write the hash."""
    ledger, hash_file = paths(run)
    text = dump(data)
    if yaml.safe_load(text) is None:
        raise Refusal("the dump of the ledger does not parse; nothing written")
    fd, temp = tempfile.mkstemp(prefix=".questions-", suffix=".tmp", dir=str(ledger.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        yaml.safe_load(Path(temp).read_text(encoding="utf-8"))
        os.replace(temp, ledger)
    except BaseException:
        if os.path.exists(temp):
            os.unlink(temp)
        raise
    yaml.safe_load(ledger.read_text(encoding="utf-8"))
    digest = hashlib.sha256(ledger.read_bytes()).hexdigest()
    hash_file.write_text(digest + "\n", encoding="utf-8")
    reprint_decisions(run)


def reprint_decisions(run):
    """Print decisions.md again when one stands beside the ledger; a missing doubt is no refusal here."""
    target = Path(run) / DECISIONS_NAME
    if target.is_file():
        write_atomic(target, render_decisions(load(run), need_doubt=False))


def refuse_archive(run):
    if is_archive(run):
        raise Refusal("%s is under openspec/changes/archive/: an archived ledger is never changed" % run)


# ---------------------------------------------------------------------------
# The commands

def cmd_init(args):
    refuse_archive(args.run)
    ledger, _ = paths(args.run)
    Path(args.run).mkdir(parents=True, exist_ok=True)
    with Locked(args.run):
        if ledger.exists():
            raise Refusal("%s exists: init does not replace a ledger" % ledger)
        write_ledger(args.run, {"idea": args.idea, "idea_history": [], "claims": [], "critical": [], "entries": []})
    print("created %s" % ledger)
    return 0


def git_head():
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        raise Refusal("a claim needs a git checkout with a commit: git rev-parse --short HEAD failed")
    return result.stdout.strip()


def cmd_claim_add(args):
    refuse_archive(args.run)
    mark = {"true": True, "false": False, "open": "open"}[args.mark]
    with Locked(args.run):
        data = load(args.run)
        read_at = git_head()
        data.setdefault("claims", [])
        claims = list(data["claims"] or [])
        held = {str(x.get("id")) for x in claims + list(data.get("entries") or []) if isinstance(x, dict)}
        number = len(claims) + 1
        while "c%d" % number in held:
            number += 1
        data["claims"] = claims + [
            {"id": "c%d" % number, "claim": args.claim, "mark": mark,
             "source": args.source, "read_at": read_at}
        ]
        write_ledger(args.run, data)
    print("added claim: %s" % args.claim)
    return 0


def standing(mark):
    """True for a mark that is not dropped."""
    return isinstance(mark, dict) and not mark.get("dropped_at")


def mark_words(args):
    """The behaviour of a mark call with its white space made single, and its stripped why (empty when none)."""
    return " ".join((args.behaviour or "").split()), (args.why or "").strip()


CRITERIA_HEADING = "## Criteria of a critical behaviour"


def project_criteria():
    """The criteria that the test strategy document of this repo lists, with the path as `repo.test_strategy` writes it.

    The repo is the git repo of the folder that the tool runs in. No repo, no `i2c.yaml`, no key, or a key that names a missing file gives no criteria."""
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
        config = yaml.safe_load((Path(top) / "i2c.yaml").read_text(encoding="utf-8"))
        path = config["repo"]["test_strategy"]
        text = (Path(top) / path).read_text(encoding="utf-8")
    except (OSError, subprocess.SubprocessError, yaml.YAMLError, KeyError, TypeError, ValueError):
        return [], None
    names, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.rstrip() == CRITERIA_HEADING
        elif inside and line.startswith("- ") and ":" in line:
            name = line[2:].split(":", 1)[0].strip()
            if name and name not in names:
                names.append(name)
    return names, str(path)


def cmd_critical_add(args):
    """Add a mark: a behaviour that is critical by one criterion, with its why; the list is created if it is missing."""
    refuse_archive(args.run)
    behaviour, why = mark_words(args)
    if not behaviour:
        raise Refusal("critical add needs --behaviour: the name of a requirement of the change")
    if not why:
        raise Refusal("critical add needs --why: one sentence on why the behaviour is critical")
    criterion = " ".join((args.criterion or "").split())
    criterion_from = None
    if criterion not in CRITERIA:
        project, source = project_criteria()
        if criterion not in project:
            raise Refusal("critical add: %r is not a criterion here; the accepted criteria are %s"
                          % (criterion, ", ".join(CRITERIA + tuple(project))))
        criterion_from = source
    with Locked(args.run):
        data = load(args.run)
        marks = list(data.get("critical") or [])
        if any(standing(m) and m.get("behaviour") == behaviour for m in marks):
            raise Refusal("the behaviour %r already holds a mark that stands" % behaviour)
        mark = {
            "behaviour": behaviour, "criterion": criterion, "why": why, "by": args.by,
            "at": now(), "dropped_by": None, "dropped_why": None, "dropped_at": None,
        }
        if criterion_from:
            mark["criterion_from"] = criterion_from
        marks.append(mark)
        data["critical"] = marks
        write_ledger(args.run, data)
    print("marked %s as critical by %s" % (behaviour, criterion))
    return 0


def cmd_critical_drop(args):
    """Drop the mark that stands on a behaviour: the record stays, with who dropped it, why and when."""
    refuse_archive(args.run)
    behaviour, why = mark_words(args)
    if not why:
        raise Refusal("critical drop needs --why: one sentence on why the behaviour is not critical")
    with Locked(args.run):
        data = load(args.run)
        marks = list(data.get("critical") or [])
        found = [m for m in marks if standing(m) and m.get("behaviour") == behaviour]
        if not found:
            raise Refusal("no mark that stands names the behaviour %r" % behaviour)
        found[0]["dropped_by"] = args.by
        found[0]["dropped_why"] = why
        found[0]["dropped_at"] = now()
        data["critical"] = marks
        write_ledger(args.run, data)
    print("dropped the mark on %s" % behaviour)
    return 0


MARK_TEXT = {True: "true", False: "false", "open": "open"}


def cmd_claim_update(args):
    refuse_archive(args.run)
    mark = {"true": True, "false": False, "open": "open"}[args.mark]
    with Locked(args.run):
        data = load(args.run)
        claims = list(data.get("claims") or [])
        if args.index < 1 or args.index > len(claims):
            raise Refusal("no claim at index %d: the ledger holds %d" % (args.index, len(claims)))
        claim = claims[args.index - 1]
        old = claim.get("mark")
        claim["mark"] = mark
        claim["source"] = args.source
        claim["read_at"] = git_head()
        data["claims"] = claims
        write_ledger(args.run, data)
    if old != mark or type(old) is not type(mark):
        print("claim %d changed its mark from %s to %s: %s"
              % (args.index, MARK_TEXT.get(old, old), MARK_TEXT[mark], claim["claim"]))
    else:
        print("claim %d keeps its mark %s: %s" % (args.index, MARK_TEXT[mark], claim["claim"]))
    return 0


def git_ok(*git_args):
    try:
        return subprocess.run(["git", *git_args], capture_output=True).returncode == 0
    except OSError:
        return False


def needs_lookup(claim, run):
    """True when git cannot show that the file source of the claim is unchanged since read_at."""
    source = str(claim.get("source") or "")
    if os.path.isdir(source) or os.path.isdir(os.path.join(run, source)):
        return False  # the folder of a side step (relative to the run folder or the current directory) keeps its mark
    found = re.match(r"(.+?):\d+", source)
    path = found.group(1) if found else source
    read_at = str(claim.get("read_at") or "")
    if not git_ok("ls-files", "--error-unmatch", "--", path):
        return True  # untracked or ignored: git diff cannot show it unchanged
    return not read_at or not git_ok("diff", "--quiet", read_at, "--", path)


def cmd_claims_check(args):
    data = load(args.run)
    listed = 0
    for number, claim in enumerate(data.get("claims") or [], 1):
        if needs_lookup(claim, args.run):
            print("%d: %s" % (number, claim.get("claim")))
            listed += 1
    return 1 if listed else 0


def parse_options(items):
    """The options of `--option <letter>=<text>`, in the order given: {letter: text}."""
    options = {}
    for item in items or []:
        letter, sep, text = item.partition("=")
        if not sep or not re.fullmatch(r"[a-z]", letter) or not text.strip():
            raise Refusal("option %r is not <letter>=<text> with a letter a to z and a text" % item)
        if letter in options:
            raise Refusal("option %s is given twice" % letter)
        options[letter] = text
    if not options:
        raise Refusal("an entry needs at least one --option <letter>=<text>")
    return options


def parse_per_option(items, options, name):
    """`--pro` or `--con` as {letter: text}, one for each option letter, in the order of `options`."""
    found = {}
    for item in items or []:
        letter, sep, text = item.partition("=")
        if not sep or letter not in options or not text.strip():
            raise Refusal("%s %r is not <letter>=<text> with a letter of the options (%s) and a text"
                          % (name, item, ", ".join(options)))
        if letter in found:
            raise Refusal("%s %s is given twice" % (name, letter))
        found[letter] = text
    missing = [k for k in options if k not in found]
    if missing:
        raise Refusal("each option needs a %s: none for option %s" % (name, ", ".join(missing)))
    return {k: found[k] for k in options}


def parse_cons_not_picked(items, options, pick):
    """`--con` of a choice as {letter: text}: one for each option that is not picked, in the order of
    `options`. A choice of one option needs none."""
    found = {}
    for item in items or []:
        letter, sep, text = item.partition("=")
        if not sep or letter not in options or not text.strip():
            raise Refusal("con %r is not <letter>=<text> with a letter of the options (%s) and a text"
                          % (item, ", ".join(options)))
        if letter == pick:
            raise Refusal("con %s names the picked option: a con is for an option that was not picked" % letter)
        if letter in found:
            raise Refusal("con %s is given twice" % letter)
        found[letter] = text
    if len(options) > 1:
        missing = [k for k in options if k != pick and k not in found]
        if missing:
            raise Refusal("a choice needs a con for each option not picked: none for option %s"
                          % ", ".join(missing))
    return {k: found[k] for k in options if k in found} or None


def need_letter(options, letter, what):
    if letter not in options:
        raise Refusal("%s %r is not one of the options: %s" % (what, letter, ", ".join(options)))


def next_id(data):
    """The id q<N> after the highest number that an entry holds."""
    numbers = [
        int(m.group(1))
        for e in data.get("entries") or []
        if isinstance(e, dict) and (m := re.fullmatch(r"q(\d+)", str(e.get("id"))))
    ]
    return "q%d" % (max(numbers, default=0) + 1)


def find_entry(data, entry_id):
    for entry in data.get("entries") or []:
        if isinstance(entry, dict) and entry.get("id") == entry_id:
            return entry
    raise Refusal("no entry %s in the ledger" % entry_id)


def new_entry(data, args, kind):
    return {
        "id": next_id(data),
        "type": "decision",
        "phase": args.phase,
        "scope": args.scope,
        "kind": kind,
        "status": "open",
        "opened_by": None,
        "replaces": None,
        "asked": now(),
        "question": args.question,
        "options": parse_options(args.option),
        "recommended": None,
        "reason": args.reason,
        "predicted_answer": None,
        "predicted_outcome": None,
        "answer": None,
        "thoughts": None,
        "evidence": None,
        "leads_to": "none",
        "doubt": None,
        "observed": None,
    }


def render_chat(entry):
    """The question in the form of skills/grilling/SKILL.md, from the entry."""
    if entry.get("kind") == "multi":
        return render_card_chat(entry)
    lines = ["### %s: %s" % (entry["id"], entry["question"]), ""]
    if entry.get("background"):
        lines += [entry["background"], ""]
    lines += ["**Options:**", ""]
    for letter, text in entry["options"].items():
        mark = " (recommended)" if letter == entry["recommended"] else ""
        lines += ["**%s. %s%s**" % (letter.upper(), text, mark), ""]
        for label, key in (("Pros", "pros"), ("Cons", "cons")):
            if (entry.get(key) or {}).get(letter):
                lines += ["%s: %s" % (label, entry[key][letter]), ""]
    rec = entry["recommended"]
    lines.append("**Recommendation: %s.** %s" % (rec.upper(), entry["reason"]))
    lines.append("")
    for label, key in (("Stakes", "stakes"), ("Stopped", "stopped"), ("Holds up", "holds_up")):
        if entry.get(key):
            lines.append("%s: %s" % (label, entry[key]))
    if entry.get("stakes"):
        lines.append("")
    letters = [k.upper() for k in entry["options"]]
    lines.append("Next: answer %s." % (letters[0] if len(letters) == 1 else ", ".join(letters[:-1]) + " or " + letters[-1]))
    return "\n".join(lines)


def render_inbox(entry):
    """The question as a `:::question` block of the Plannotator Inbox, from the entry."""
    if entry.get("kind") == "multi":
        return render_card_inbox(entry)
    lines = [":::question", entry["question"], ""]
    if entry.get("background"):
        lines += [entry["background"], ""]
    for letter, text in entry["options"].items():
        lines.append("- [ ] %s" % text)
        for label, key in (("Pros", "pros"), ("Cons", "cons")):
            if (entry.get(key) or {}).get(letter):
                lines.append("  %s: %s" % (label, entry[key][letter]))
    lines += ["", "Recommended: %s" % entry["options"][entry["recommended"]]]
    if entry.get("reason"):
        lines.append("Why: %s" % entry["reason"])
    for label, key in (("Stakes", "stakes"), ("Stopped", "stopped"), ("Holds up", "holds_up")):
        if entry.get(key):
            lines.append("%s: %s" % (label, entry[key]))
    lines.append(":::")
    return "\n".join(lines)


def parse_letters(text, options, what):
    """Letters with commas between them, or the word `none`, as a list of letters of `options`."""
    words = [w.strip() for w in str(text or "").split(",")]
    if words == ["none"]:
        return []
    letters = []
    for word in words:
        if word == "none":
            raise Refusal("%s %r holds none together with a letter: give letters, or none alone" % (what, text))
        if not word:
            raise Refusal("%s %r holds an empty letter: give letters with commas between them, or none" % (what, text))
        need_letter(options, word, what)
        if word not in letters:
            letters.append(word)
    return letters


def parse_details(items, options):
    """`--detail <letter>=<text>` as {letter: text or None}, one for each box, in the order of `options`."""
    found = {}
    for item in items or []:
        letter, sep, text = item.partition("=")
        if not sep or letter not in options or not text.strip() or "\n" in text.strip():
            raise Refusal("detail %r is not <letter>=<text> with a letter of the boxes (%s) and a one-line text"
                          % (item, ", ".join(options)))
        if letter in found:
            raise Refusal("detail %s is given twice" % letter)
        found[letter] = text.strip()
    return {k: found.get(k) for k in options}


def check_labels(options):
    """The labels of the boxes of a card: no box for none, no dash of the detail, no label twice."""
    seen = set()
    for label in options.values():
        if label.strip().lower() == NONE_BOX.lower():
            raise Refusal("the label %r is taken: the tool prints the box %s itself" % (label, NONE_BOX))
        if DETAIL_DASH in label:
            raise Refusal("the label %r holds a dash with a space on each side: the Inbox reads what follows as the detail" % label)
        if label in seen:
            raise Refusal("two boxes hold the label %r" % label)
        seen.add(label)


def names_of(entry, letters):
    return [entry["options"][letter] for letter in letters]


def join_names(names):
    """`A`, `A and B`, `A, B and C`."""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def render_card_chat(entry):
    """The card in the chat form: each box with its letter, the box for none last, and the line that asks."""
    lines = ["### %s: %s" % (entry["id"], entry["question"]), ""]
    if entry.get("background"):
        lines += [entry["background"], ""]
    lines += ["**Boxes:**", ""]
    recommended = entry.get("recommended") or []
    for letter, label in entry["options"].items():
        lines += ["**%s. %s**" % (letter.upper(), label), ""]
        if (entry.get("details") or {}).get(letter):
            lines += [entry["details"][letter], ""]
    lines += ["**%s**" % NONE_BOX, ""]
    named = join_names([k.upper() for k in recommended]) if recommended else "none"
    lines += ["**Recommendation: %s.** %s" % (named, entry["reason"]), ""]
    for label, key in (("Stakes", "stakes"), ("Stopped", "stopped"), ("Holds up", "holds_up")):
        if entry.get(key):
            lines.append("%s: %s" % (label, entry[key]))
    if entry.get("stakes"):
        lines.append("")
    lines.append("Next: answer with the letters of the boxes to tick, with commas between them, or with none.")
    return "\n".join(lines)


def render_card_inbox(entry):
    """The card as a `:::question-multi` block of the Plannotator Inbox: plain labels, the box for none last."""
    lines = [":::question-multi", entry["question"], ""]
    if entry.get("background"):
        lines += [entry["background"], ""]
    for letter, label in entry["options"].items():
        detail = (entry.get("details") or {}).get(letter)
        lines.append("- [ ] %s%s" % (label, DETAIL_DASH + detail if detail else ""))
    lines.append("- [ ] %s" % NONE_BOX)
    recommended = entry.get("recommended") or []
    lines += ["", "Recommended: %s" % (join_names(names_of(entry, recommended)) if recommended else NONE_BOX)]
    if entry.get("reason"):
        lines.append("Why: %s" % entry["reason"])
    for label, key in (("Stakes", "stakes"), ("Stopped", "stopped"), ("Holds up", "holds_up")):
        if entry.get(key):
            lines.append("%s: %s" % (label, entry[key]))
    lines.append(":::")
    return "\n".join(lines)


def parent_of(data, opened_by, replaces=None):
    """The parent of a new entry: the id of an entry or the word `idea`.

    A replacing entry that names none takes the parent of the entry it replaces, which may hold
    none. Any other entry that names none is refused."""
    if opened_by is None:
        if replaces is None:
            raise Refusal("--opened-by is needed: the id of the entry whose answer opened this one, or idea")
        return find_entry(data, replaces).get("opened_by")
    known = {e.get("id") for e in data.get("entries") or [] if isinstance(e, dict)}
    if opened_by != IDEA_PARENT and opened_by not in known:
        raise Refusal("--opened-by names %s, which is no entry and not the word idea" % opened_by)
    return opened_by


def need_predictions(args, late_replacement):
    for value, name in ((args.predicted_answer, "predicted answer"), (args.predicted_outcome, "predicted outcome")):
        if not (value or "").strip() and not late_replacement:
            raise Refusal("%s needs the %s (only a replacing entry in build or verify may hold none)" % (args.command, name))


def make_question(data, args, replaces):
    """The new open entry of `ask` or `replace`, checked against the ledger; nothing is written."""
    entry = new_entry(data, args, "question")
    options = entry["options"]
    need_letter(options, args.recommended, "recommended")
    if (args.predicted_answer or "").strip():
        need_letter(options, args.predicted_answer, "predicted answer")
    known = {e.get("id") for e in data.get("entries") or [] if isinstance(e, dict)}
    if replaces is not None and replaces not in known:
        raise Refusal("--replaces names %s, which is no entry" % replaces)
    parent = parent_of(data, args.opened_by, replaces)
    background, stakes = (args.background or "").strip(), (args.stakes or "").strip()
    stopped, holds_up = (args.stopped or "").strip(), (args.holds_up or "").strip()
    if args.command == "ask":
        if not background:
            raise Refusal("ask needs the --background: one to three sentences for a reader who has seen nothing")
        pros = parse_per_option(args.pro, options, "pro")
        cons = parse_per_option(args.con, options, "con")
    else:
        pros = parse_per_option(args.pro, options, "pro") if args.pro else None
        cons = parse_per_option(args.con, options, "con") if args.con else None
    if (stopped or holds_up) and not stakes:
        raise Refusal("--stopped and --holds-up need --stakes: say what hangs on the question")
    entry["background"] = background or None
    entry["pros"], entry["cons"] = pros, cons
    entry["stakes"], entry["stopped"], entry["holds_up"] = stakes or None, stopped or None, holds_up or None
    entry["recommended"] = args.recommended
    entry["replaces"] = replaces
    entry["opened_by"] = parent
    entry["predicted_answer"] = (args.predicted_answer or "").strip() or None
    entry["predicted_outcome"] = (args.predicted_outcome or "").strip() or None
    entry["asked_in"] = {"via": "chat", "message": None, "key": None}
    return entry


def make_card(data, args, replaces):
    """The new open entry of `ask --multi`, checked against the ledger; nothing is written."""
    if args.pro:
        raise Refusal("ask --multi takes no --pro: a box holds a label and a detail only")
    if args.con:
        raise Refusal("ask --multi takes no --con: a box holds a label and a detail only")
    entry = new_entry(data, args, "multi")
    options = entry["options"]
    check_labels(options)
    entry["details"] = parse_details(args.detail, options)
    recommended = parse_letters(args.recommended, options, "recommended")
    predicted = parse_letters(args.predicted_answer, options, "predicted answer")
    known = {e.get("id") for e in data.get("entries") or [] if isinstance(e, dict)}
    if replaces is not None and replaces not in known:
        raise Refusal("--replaces names %s, which is no entry" % replaces)
    parent = parent_of(data, args.opened_by, replaces)
    background, stakes = (args.background or "").strip(), (args.stakes or "").strip()
    stopped, holds_up = (args.stopped or "").strip(), (args.holds_up or "").strip()
    if not background:
        raise Refusal("ask needs the --background: one to three sentences for a reader who has seen nothing")
    if (stopped or holds_up) and not stakes:
        raise Refusal("--stopped and --holds-up need --stakes: say what hangs on the question")
    entry["background"] = background
    entry["stakes"], entry["stopped"], entry["holds_up"] = stakes or None, stopped or None, holds_up or None
    entry["recommended"] = recommended
    entry["replaces"] = replaces
    entry["opened_by"] = parent
    entry["predicted_answer"] = predicted
    entry["predicted_outcome"] = (args.predicted_outcome or "").strip() or None
    entry["asked_in"] = {"via": "chat", "message": None, "key": None}
    return entry


def cmd_ask(args):
    if args.detail and not args.multi:
        raise Refusal("--detail belongs to a card: add --multi")
    refuse_archive(args.run)
    need_predictions(args, args.phase in ("build", "verify") and args.replaces is not None)
    with Locked(args.run):
        data = load(args.run)
        entry = (make_card if args.multi else make_question)(data, args, args.replaces)
        data["entries"] = list(data.get("entries") or []) + [entry]
        write_ledger(args.run, data)
    # The entry is in the ledger: only now is the question shown or sent.
    if args.via == "inbox":
        return send_to_inbox(args, entry)
    print(render_inbox(entry) if args.format == "inbox" else render_chat(entry))
    return 0


def cmd_cards(args):
    """Print one message body: a question block for each open entry that is not yet sent."""
    blocks = []
    for entry in load(args.run).get("entries") or []:
        if not isinstance(entry, dict) or entry.get("status") != "open":
            continue
        if (entry.get("asked_in") or {}).get("via") == "inbox":
            continue
        blocks.append(render_inbox(entry))
    print("\n\n".join(blocks))
    return 0


def cmd_place(args):
    """Record the message and the key that the send of an open entry returned."""
    refuse_archive(args.run)
    with Locked(args.run):
        data = load(args.run)
        entry = find_entry(data, args.id)
        if entry.get("status") != "open":
            raise Refusal("entry %s is %s: only an open entry is placed" % (args.id, entry.get("status")))
        entry["asked_in"] = {"via": "inbox", "message": args.message, "key": args.key}
        write_ledger(args.run, data)
    print("placed %s: message %s, key %s" % (args.id, args.message, args.key))
    return 0


def idempotency_key(run, entry_id):
    """The key of a send: the ledger path and the entry id, so a repeat of the send is one message."""
    ledger = os.path.realpath(paths(run)[0])
    return "ledger-%s-%s" % (hashlib.sha256(ledger.encode("utf-8")).hexdigest()[:16], entry_id)


def call_plannotator(action, payload):
    """Run `plannotator inbox call <action>`; return the JSON reply (a dict), or raise Refusal with the cause."""
    try:
        result = subprocess.run(
            ["plannotator", "inbox", "call", action, json.dumps(payload)],
            capture_output=True, text=True, timeout=CALL_TIMEOUT, stdin=subprocess.DEVNULL,
        )
    except FileNotFoundError:
        raise Refusal("plannotator is not on the PATH")
    except subprocess.TimeoutExpired:
        raise Refusal("plannotator did not answer in %d seconds" % CALL_TIMEOUT)
    except OSError as err:
        raise Refusal("plannotator could not run: %s" % err)
    if result.returncode != 0:
        raise Refusal("plannotator refused %s (exit %d): %s" % (action, result.returncode, result.stderr.strip()))
    try:
        reply = json.loads(result.stdout)
    except ValueError:
        reply = None
    if not isinstance(reply, dict):
        raise Refusal("plannotator gave no JSON object in its reply to %s" % action)
    return reply


def call_send_message(payload):
    """Send a message; the reply must hold the message id."""
    reply = call_plannotator("send_message", payload)
    if not isinstance(reply.get("message_id"), str):
        raise Refusal("plannotator gave no message id in its reply")
    return reply


def send_to_inbox(args, entry):
    """Send the entry as a question to the Inbox and record where it went (`asked_in`).

    The entry is already written with via chat. On a failed send it stays open in the chat:
    the question is printed in the chat form, and the exit code is 1."""
    key = idempotency_key(args.run, entry["id"])
    payload = {
        "body": render_inbox(entry),
        "thread": args.thread or os.path.basename(os.path.abspath(args.run)),
        "project_path": os.path.abspath(args.project or os.getcwd()),
        "idempotency_key": key,
    }
    try:
        reply = call_send_message(payload)
    except Refusal as err:
        print(render_chat(entry))
        raise Refusal("%s; the entry %s stays open, ask this question in the chat" % (err, entry["id"]))
    questions = reply.get("questions")
    first = questions[0] if isinstance(questions, list) and questions and isinstance(questions[0], dict) else {}
    with Locked(args.run):
        data = load(args.run)
        stored = find_entry(data, entry["id"])
        stored["asked_in"] = {"via": "inbox", "message": reply["message_id"], "key": first.get("key")}
        write_ledger(args.run, data)
    print("%s: sent to the Inbox as %s" % (entry["id"], reply["message_id"]))
    return 0


def find_question(reply, entry):
    """The question of the entry in a `read_thread` reply (format full); raises Refusal naming a missing field."""
    asked_in = entry["asked_in"]
    thread = reply.get("thread")
    if not isinstance(thread, dict):
        raise Refusal("the reply for %s has no field `thread`" % entry["id"])
    messages = thread.get("messages")
    if not isinstance(messages, list):
        raise Refusal("the reply for %s has no field `thread.messages`" % entry["id"])
    message = next((m for m in messages if isinstance(m, dict) and m.get("id") == asked_in["message"]), None)
    if message is None:
        raise Refusal("the thread of %s has no message %s in `thread.messages`" % (entry["id"], asked_in["message"]))
    questions = message.get("questions")
    if not isinstance(questions, list):
        raise Refusal("the message of %s has no field `questions`" % entry["id"])
    key = asked_in.get("key")
    field, wanted = ("key", key) if key else ("prompt", entry.get("question"))
    found = [q for q in questions if isinstance(q, dict) and q.get(field) == wanted]
    if not found:
        raise Refusal("the message of %s has no question with %s %r in `questions`" % (entry["id"], field, wanted))
    question = found[0]
    if "answer" not in question:
        raise Refusal("the question of %s has no field `answer`" % entry["id"])
    return question


def picked_time(question, entry_id):
    picked = question.get("picked_at")
    if not isinstance(picked, str) or len(picked) < 19:
        raise Refusal("the answered question of %s has no field `picked_at`" % entry_id)
    return picked[:19] + "Z"


def answer_args(entry, question):
    """The `answer` arguments of an answered question, or None for a skip or no answer."""
    answer = question["answer"]
    if answer is None:
        return None
    if not isinstance(answer, dict):
        raise Refusal("the answer of %s is not a record in `answer`" % entry["id"])
    selected = answer.get("selected") or []
    words = (answer.get("other") or answer.get("text") or "").strip()
    note = (answer.get("note") or "").strip()
    if not selected and not words:
        return None  # a skip, or a note with no pick: nothing to settle
    if entry.get("kind") == "multi" and not words:
        return card_answer_args(entry, selected, note)
    choice, text = "other", words
    if not words:
        label = selected[0]
        letters = [k for k, v in (entry.get("options") or {}).items() if v == label]
        if not letters:
            raise Refusal("the label %r in `answer.selected` for %s matches no option" % (label, entry["id"]))
        choice, text = letters[0], None
    return SimpleNamespace(choice=choice, text=text, why=note or None, by="owner", rule=None, no_note=True)


def card_answer_args(entry, selected, note):
    """The `answer` arguments of a card from its ticked labels: letters, or `none` for the box for none
    alone. A box ticked with the box for none gives the word `contradicts`. A label that is no box is refused."""
    boxes = entry.get("options") or {}
    letters, none_ticked = [], False
    for label in selected:
        if label == NONE_BOX:
            none_ticked = True
            continue
        found = [k for k, v in boxes.items() if v == label]
        if not found:
            raise Refusal("the label %r in `answer.selected` for %s matches no box" % (label, entry["id"]))
        if found[0] not in letters:
            letters.append(found[0])
    if none_ticked and letters:
        return "contradicts"
    choice = ",".join(letters) if letters else "none"
    return SimpleNamespace(choice=choice, text=None, why=note or None, by="owner", rule=None, no_note=True)


def save_thread(run, reply):
    """Save the full read of a thread as <run folder>/inbox/<thread id>.json, over an earlier one."""
    thread = reply.get("thread")
    thread_id = thread.get("thread_id") if isinstance(thread, dict) else None
    if not isinstance(thread_id, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", thread_id) or thread_id.startswith("."):
        return
    folder = Path(run) / "inbox"
    folder.mkdir(exist_ok=True)
    write_atomic(folder / ("%s.json" % thread_id), json.dumps(reply, indent=2, ensure_ascii=False) + "\n")


def parse_pull_leads_to(data, items):
    """The `--leads-to <id>=<value>` items of `pull` as a dict from id to value. Every item is checked
    before the pull reads a thread or writes: a malformed item, an id given twice, an id that is no entry
    and a value that `check` refuses for `leads_to` raise a Refusal."""
    known = {e.get("id") for e in data.get("entries") or [] if isinstance(e, dict)}
    leads = {}
    for item in items or []:
        entry_id, sep, value = item.partition("=")
        if not sep or not entry_id or not value:
            raise Refusal("--leads-to %r is not <id>=<value>" % item)
        if entry_id in leads:
            raise Refusal("--leads-to names %s twice" % entry_id)
        if entry_id not in known:
            raise Refusal("--leads-to names %s, which is no entry of the ledger" % entry_id)
        if value not in LEADS_TO:
            raise Refusal("--leads-to %s=%s: %s is not a value of leads_to (%s)" % (entry_id, value, value, ", ".join(LEADS_TO)))
        leads[entry_id] = value
    return leads


def cmd_pull(args):
    refuse_archive(args.run)
    leads = parse_pull_leads_to(load(args.run), args.leads_to)
    plan, needs_why, contradicts = [], [], []
    # Read every thread first; write once.
    for entry in load(args.run).get("entries") or []:
        asked_in = entry.get("asked_in") if isinstance(entry, dict) else None
        if entry.get("status") != "open" or not isinstance(asked_in, dict) or asked_in.get("via") != "inbox":
            continue
        reply = call_plannotator("read_thread", {"message_id": asked_in.get("message"), "format": "full"})
        save_thread(args.run, reply)
        question = find_question(reply, entry)
        if question.get("state") != "sent":
            continue  # a pick that was saved and not sent may still change
        answer = answer_args(entry, question)
        if answer is None:
            continue
        if answer == "contradicts":
            contradicts.append(entry["id"])
            continue
        try:
            settle(copy.deepcopy(entry), answer)
        except Refusal:
            needs_why.append(entry["id"])
            continue
        plan.append((entry["id"], answer, picked_time(question, entry["id"])))
    if plan:
        with Locked(args.run):
            data = load(args.run)
            for entry_id, answer, at in plan:
                entry = find_entry(data, entry_id)
                settle(entry, answer, at)
                if entry_id in leads:
                    entry["leads_to"] = leads[entry_id]
                mark_second_look(data, entry)
            write_ledger(args.run, data)
    for entry_id, answer, _ in plan:
        print("%s: settled %s" % (entry_id, answer.choice))
    settled_ids = {entry_id for entry_id, _, _ in plan}
    for entry_id in leads:
        if entry_id not in settled_ids:
            print("%s: not settled by this pull, so its leads_to stays as it was" % entry_id)
    for entry_id in needs_why:
        print("%s: needs a why; ask the owner why, then run answer --id %s --by owner --why ..." % (entry_id, entry_id))
    for entry_id in contradicts:
        print("%s: the pick contradicts itself (None of these with a box); it stays open, ask the owner again" % entry_id)
    return 1 if needs_why or contradicts else 0


def apply_fields(entry, args):
    """Write --thoughts, --evidence and --leads-to onto the entry that holds the answer (check_evidence ran first)."""
    entry["thoughts"] = (args.thoughts or "").strip() or None
    entry["evidence"] = (args.evidence or "").strip() or None
    entry["leads_to"] = args.leads_to or "none"


def check_evidence(args):
    """Refuse a bad --evidence before the ledger is read or locked."""
    if args.evidence and os.path.isabs(args.evidence.strip()):
        raise Refusal("--evidence is a path relative to the folder that holds the ledger, not %s" % args.evidence)


def cmd_choice(args):
    refuse_archive(args.run)
    check_evidence(args)
    if not (args.predicted_outcome or "").strip():
        raise Refusal("choice needs the predicted outcome")
    if args.by == "rule" and not (args.rule or "").strip():
        raise Refusal("choice --by rule needs --rule, the file that holds the rule")
    with Locked(args.run):
        data = load(args.run)
        entry = new_entry(data, args, "choice")
        entry["opened_by"] = parent_of(data, args.opened_by)
        need_letter(entry["options"], args.pick, "pick")
        entry["cons"] = parse_cons_not_picked(args.con, entry["options"], args.pick)
        entry["status"] = "settled"
        entry["recommended"] = args.pick
        entry["predicted_outcome"] = args.predicted_outcome
        entry["answer"] = {
            "choice": args.pick, "text": None, "why": None, "by": args.by,
            "rule": args.rule if args.by == "rule" else None, "at": entry["asked"],
        }
        apply_fields(entry, args)
        data["entries"] = list(data.get("entries") or []) + [entry]
        write_ledger(args.run, data)
    print("recorded choice %s: %s" % (entry["id"], args.pick))
    return 0


def cmd_doubt(args):
    refuse_archive(args.run)
    text = (args.text or "").strip()
    if not text:
        raise Refusal("doubt needs --text: one sentence on what could make the choice wrong")
    with Locked(args.run):
        data = load(args.run)
        entry = find_entry(data, args.id)
        answer = entry.get("answer")
        if entry.get("status") != "settled" or not isinstance(answer, dict) or answer.get("by") != "agent":
            raise Refusal("entry %s is not a settled choice of the agent: only that takes a doubt" % args.id)
        entry["doubt"] = text
        write_ledger(args.run, data)
    print("doubt on %s: %s" % (args.id, text))
    return 0


def check_answer_args(args):
    if args.by is None:
        raise Refusal("%s --choice needs --by, who answered" % args.command)
    if args.choice == "other" and not (args.text or "").strip():
        raise Refusal("the choice other needs --text, the words of the answer")
    if args.by == "rule" and not (args.rule or "").strip():
        raise Refusal("%s --by rule needs --rule, the file that holds the rule" % args.command)


def settle(entry, args, at=None):
    """Record the answer of `answer` or `replace` on an open entry; raises before it changes it."""
    if entry.get("status") != "open":
        raise Refusal("entry %s is %s: only an open entry is answered" % (entry.get("id"), entry.get("status")))
    if entry.get("kind") == "multi":
        return settle_card(entry, args, at)
    if args.choice != "other":
        need_letter(entry.get("options") or {}, args.choice, "choice")
    why = args.why if (args.why or "").strip() else None
    if args.by == "owner" and not why:
        if args.no_note and args.choice == entry.get("recommended") and entry.get("reason"):
            why = "recommendation: %s" % entry["reason"]
        else:
            raise Refusal(
                "an owner answer needs a why: give --why, or --no-note when the owner took the "
                "recommended option with no note"
            )
    entry["status"] = "settled"
    entry["answer"] = {
        "choice": args.choice, "text": args.text if args.choice == "other" else None,
        "why": why, "by": args.by, "rule": args.rule if args.by == "rule" else None, "at": at or now(),
    }


def settle_card(entry, args, at=None):
    """Record the answer of `answer` on an open card: the letters of the picked boxes, or `other`.
    The note is the why and may be missing."""
    if args.by not in CARD_BYS:
        raise Refusal("a card is answered by the owner or as delegated, not --by %s" % args.by)
    choice = "other" if args.choice == "other" else parse_letters(args.choice, entry.get("options") or {}, "choice")
    why = args.why if (args.why or "").strip() else None
    entry["status"] = "settled"
    entry["answer"] = {
        "choice": choice, "text": args.text if choice == "other" else None,
        "why": why, "by": args.by, "rule": None, "at": at or now(),
    }


def replaced_entry(data, entry):
    """The entry that `entry` replaces, or None when it replaces none."""
    replaces = entry.get("replaces")
    if replaces is None:
        return None
    return next((e for e in data.get("entries") or [] if isinstance(e, dict) and e.get("id") == replaces), None)


def answer_words(entry):
    """The pick of an answer and its words: what a second answer is compared on (the why is not).
    The words are the text of the picked option, or the text of the owner for `other`."""
    answer = entry["answer"]
    choice = answer.get("choice")
    if isinstance(choice, list):
        return tuple(choice), " ".join(" ".join(names_of(entry, choice)).split())
    source = answer.get("text") if choice == "other" else (entry.get("options") or {}).get(choice)
    return choice, " ".join(str(source or "").split())


def check_owner_replacement(data, entry, args):
    """An entry that replaces an answer of the owner is settled only by the owner or as delegated."""
    old = replaced_entry(data, entry)
    old_answer = old.get("answer") if old else None
    if isinstance(old_answer, dict) and old_answer.get("by") == "owner" and args.by in ("agent", "rule"):
        raise Refusal(
            "entry %s replaces an answer of the owner: only the owner (--by owner) or a delegation "
            "(--by delegated) settles it, not --by %s" % (entry.get("id"), args.by)
        )


def decision_ids(data, entry):
    """The ids of `entry` and of each entry that it replaced, back through every earlier replacement."""
    ids, seen = [], set()
    while entry is not None and entry.get("id") not in seen:
        seen.add(entry.get("id"))
        ids.append(entry.get("id"))
        entry = replaced_entry(data, entry)
    return ids


def mark_second_look(data, entry):
    """After `entry` was settled: when it replaces an entry and its answer differs (another pick, or
    another text of the picked option), write its id to `second_look` of each settled entry that the
    replaced entry, or an entry that it replaced in turn, opened. Status, answer and the list `kept` stay."""
    old = replaced_entry(data, entry)
    if old is None or not isinstance(old.get("answer"), dict) or not isinstance(entry.get("answer"), dict):
        return
    if answer_words(old) == answer_words(entry):
        return
    opened = set(decision_ids(data, old))
    for below in data.get("entries") or []:
        if (isinstance(below, dict) and below.get("status") == "settled"
                and below.get("opened_by") in opened and below is not entry):
            below["second_look"] = entry["id"]


def cmd_answer(args):
    refuse_archive(args.run)
    check_answer_args(args)
    check_evidence(args)
    with Locked(args.run):
        data = load(args.run)
        entry = find_entry(data, args.id)
        if entry.get("status") == "open":
            check_owner_replacement(data, entry, args)
        settle(entry, args)
        apply_fields(entry, args)
        mark_second_look(data, entry)
        write_ledger(args.run, data)
    print("answered %s: %s" % (args.id, args.choice))
    return 0


def cmd_replace(args):
    refuse_archive(args.run)
    late = args.phase in ("build", "verify")
    need_predictions(args, late)
    if args.choice is not None:
        check_answer_args(args)
    elif args.thoughts or args.evidence or args.leads_to:
        raise Refusal("--thoughts, --evidence and --leads-to need --choice: they belong to the answer of the new entry")
    check_evidence(args)
    with Locked(args.run):
        data = load(args.run)
        old = find_entry(data, args.id)
        if old.get("status") != "settled":
            raise Refusal("entry %s is %s: only a settled entry is replaced" % (args.id, old.get("status")))
        if old.get("kind") == "multi":
            raise Refusal("entry %s is a card: replace takes no card, ask it again with ask --multi --replaces %s"
                          % (args.id, args.id))
        entry = make_question(data, args, args.id)
        if args.choice is not None:
            check_owner_replacement(data, entry, args)
            settle(entry, args)
            apply_fields(entry, args)
        old["status"] = "replaced"
        data["entries"] = list(data.get("entries") or []) + [entry]
        if args.choice is not None:
            mark_second_look(data, entry)
        write_ledger(args.run, data)
    print("replaced %s with %s" % (args.id, entry["id"]))
    return 0


def cmd_drop(args):
    refuse_archive(args.run)
    with Locked(args.run):
        data = load(args.run)
        entry = find_entry(data, args.id)
        if entry.get("status") != "open":
            raise Refusal("entry %s is %s: only an open entry is dropped" % (args.id, entry.get("status")))
        entry["status"] = "dropped"
        write_ledger(args.run, data)
    print("dropped %s: %s" % (args.id, "dropped"))
    return 0


def cmd_keep(args):
    """Take the mark off a marked entry and add a record (after, why, at) to its list `kept`, after the older ones."""
    refuse_archive(args.run)
    if not (args.why or "").strip():
        raise Refusal("keep needs --why: one sentence on why the choice still stands")
    with Locked(args.run):
        data = load(args.run)
        entry = find_entry(data, args.id)
        after = entry.get("second_look")
        if entry.get("status") != "settled" or not after:
            raise Refusal("entry %s waits for no second look: keep takes the mark off a marked entry only" % args.id)
        if (entry.get("answer") or {}).get("by") == "owner":
            raise Refusal(
                "entry %s holds an answer of the owner: the owner answers it again; "
                "run replace with the same options and the earlier answer as the recommendation" % args.id
            )
        entry.pop("second_look")
        records = entry.get("kept")
        if not isinstance(records, list):
            records = []
        records.append({"after": str(after), "why": args.why.strip(), "at": now()})
        entry["kept"] = records
        write_ledger(args.run, data)
    print("kept %s after %s" % (args.id, after))
    return 0


def cmd_check(args):
    ledger, hash_file = paths(args.run)
    data = load(args.run)
    failures, warnings = [], []

    if not hash_file.is_file():
        failures.append("the hash file %s is missing" % HASH_NAME)
    else:
        words = hash_file.read_text(encoding="utf-8").split()
        digest = hashlib.sha256(ledger.read_bytes()).hexdigest()
        if not words or words[0].lower() != digest:
            failures.append("%s changed outside the tool: it does not match %s" % (LEDGER_NAME, HASH_NAME))

    entries = data.get("entries") or []
    ids = [e.get("id") for e in entries if isinstance(e, dict)]
    seen = set()
    for entry_id in ids:
        if entry_id in seen:
            failures.append("dup: the id %s stands more than once" % entry_id)
        seen.add(entry_id)
    replaced_by = {e.get("replaces") for e in entries if isinstance(e, dict)}

    def enum(entry, key, allowed):
        if entry.get(key) not in allowed:
            failures.append(
                "entry %s: %s %r is not one of %s" % (entry.get("id"), key, entry.get(key), ", ".join(allowed))
            )

    for entry in entries:
        if not isinstance(entry, dict):
            failures.append("an entry is not a mapping")
            continue
        eid = entry.get("id")
        enum(entry, "phase", READ_PHASES)
        enum(entry, "scope", SCOPES)
        enum(entry, "kind", KINDS)
        enum(entry, "status", STATUSES)
        if entry.get("type") not in TYPES:
            failures.append(
                "entry %s: type %r is not accepted; the accepted type is decision" % (eid, entry.get("type"))
            )
        enum(entry, "leads_to", LEADS_TO)
        for key in ("opened_by", "replaces"):
            if entry.get(key) is not None and entry[key] not in seen and not (
                    key == "opened_by" and entry[key] == IDEA_PARENT):
                failures.append("entry %s: %s names %s, which is no entry" % (eid, key, entry[key]))
        status, answer = entry.get("status"), entry.get("answer")
        if status == "replaced" and eid not in replaced_by:
            failures.append("orphan: entry %s is replaced and no entry replaces it" % eid)
        if status == "open" and answer is not None:
            failures.append("entry %s: status open holds an answer" % eid)
        if status == "settled" and not isinstance(answer, dict):
            failures.append("entry %s: status settled holds no answer" % eid)
        if status == "dropped" and answer is not None:
            failures.append("entry %s: status dropped holds an answer; only an open entry is dropped" % eid)
        if isinstance(answer, dict):
            at, asked = to_text(answer.get("at")), to_text(entry.get("asked"))
            if at and asked and str(at) < str(asked):
                failures.append("entry %s: the answer time %s is earlier than the time asked %s" % (eid, at, asked))
            if answer.get("by") not in BYS:
                failures.append("entry %s: answer by %r is not one of %s" % (eid, answer.get("by"), ", ".join(BYS)))
            if answer.get("by") == "rule" and not answer.get("rule"):
                failures.append("entry %s: answer by rule holds no rule" % eid)
            if answer.get("by") == "owner" and not answer.get("why") and entry.get("kind") != "multi":
                warnings.append("entry %s: the owner answer holds no why" % eid)
        if entry.get("kind") == "multi":
            boxes = entry.get("options") if isinstance(entry.get("options"), dict) else {}
            lists = [("recommended", entry.get("recommended")), ("predicted answer", entry.get("predicted_answer"))]
            if isinstance(answer, dict) and answer.get("choice") != "other":
                lists.append(("picked", answer.get("choice")))
            for name, letters in lists:
                if not isinstance(letters, list):
                    failures.append("entry %s: the %s letters are not a list" % (eid, name))
                    continue
                for letter in letters:
                    if letter not in boxes:
                        failures.append("entry %s: the %s letter %s is no box of the card" % (eid, name, letter))
        if entry.get("kind") == "question":
            replacing_late = entry.get("phase") in ("build", "verify") and entry.get("replaces") is not None
            if not replacing_late and (entry.get("predicted_answer") is None or entry.get("predicted_outcome") is None):
                warnings.append("entry %s: a prediction is missing" % eid)
        if "evidence" not in entry:
            warnings.append("entry %s: the evidence key is missing" % eid)

    for place, mark in enumerate(data.get("critical") or [], 1):
        if not isinstance(mark, dict):
            failures.append("critical: mark %d is not a mapping" % place)
            continue
        name = one_line(mark.get("behaviour"))
        if name:
            label = "the mark on %s" % name
        else:
            label = "mark %d" % place
            failures.append("critical: mark %d holds no behaviour" % place)
        if mark.get("criterion") not in CRITERIA and not mark.get("criterion_from"):
            failures.append("critical: %s holds the criterion %r, which is not one of %s and names no criterion_from"
                            % (label, mark.get("criterion"), ", ".join(CRITERIA)))
        if mark.get("by") not in MARK_BYS:
            failures.append("critical: %s is by %r, which is not one of %s"
                            % (label, mark.get("by"), ", ".join(MARK_BYS)))

    decisions = Path(args.run) / DECISIONS_NAME
    if decisions.is_file():
        try:
            printed = render_decisions(data, need_doubt=False)
        except Exception as err:
            failures.append("%s: the print from the ledger failed: %s" % (DECISIONS_NAME, err))
        else:
            if decisions.read_bytes().decode("utf-8", "replace") != printed:
                failures.append("%s differs from the print of the ledger: run decisions to print it again, and never edit it" % DECISIONS_NAME)

    for warning in warnings:
        print("warning: %s" % warning)
    if failures:
        for failure in failures:
            print("fail: %s" % failure)
        return 1
    print("The ledger is sound (%d warning%s)." % (len(warnings), "" if len(warnings) == 1 else "s"))
    return 0


# ---------------------------------------------------------------------------
# The lint of a change folder

CHANGE_FILES = ("proposal.md", "design.md", "tasks.md")
DECISIONS_NAME = "decisions.md"


def change_files(folder):
    """The files a lint reads: the three change files, decisions.md when it stands there, and each spec."""
    files = [folder / name for name in CHANGE_FILES + (DECISIONS_NAME,)]
    files += sorted((folder / "specs").glob("**/spec.md"))
    return [f for f in files if f.is_file()]


def cmd_settled(args):
    data = load(args.run)
    listed = 0
    for entry in data.get("entries") or []:
        if not isinstance(entry, dict):
            continue
        text = " ".join(str(entry.get("question") or "").split())
        if entry.get("status") == "open":
            print("%s: open (%s) %s" % (entry.get("id"), entry.get("phase"), text))
        elif entry.get("status") == "settled" and entry.get("second_look"):
            print("%s: second look after %s (%s) %s" % (entry.get("id"), entry.get("second_look"), entry.get("phase"), text))
        else:
            continue
        listed += 1
    return 1 if listed else 0


def cmd_lint(args):
    folder = Path(args.folder)
    data = load(folder)  # a folder with no questions.yaml exits 2 and names it
    ids = [str(e["id"]) for e in (data.get("entries") or []) if isinstance(e, dict) and e.get("id")]
    ids += [str(c["id"]) for c in (data.get("claims") or []) if isinstance(c, dict) and c.get("id")]
    patterns = [(i, re.compile(r"(?<!\w)%s(?!\w)" % re.escape(i))) for i in dict.fromkeys(ids)]
    hits = 0
    for path in change_files(folder):
        text = path.read_text(encoding="utf-8")
        for number, line in enumerate(text.splitlines(), 1):
            for found, pattern in patterns:
                if pattern.search(line):
                    print("%s:%d %s" % (path.relative_to(folder).as_posix(), number, found))
                    hits += 1
    hits += lint_design(folder, data)
    hits += lint_marks(folder, data)
    return 1 if hits else 0


DESIGN_SECTIONS = ("## Seam map", "## Interface sheet", "## Libraries", "## Docs")


def outside_code_blocks(lines):
    """The lines of the design with each line of a fenced code block blanked, so that the line numbers stay.
    A block runs from a line that starts with three backticks or three tildes, after any spaces, to the
    next line that starts with the same mark; an unclosed block runs to the end."""
    out = []
    mark = None
    for line in lines:
        start = line.lstrip()[:3]
        if mark is None and start in ("```", "~~~"):
            mark = start
            out.append("")
        elif mark is not None:
            if start == mark:
                mark = None
            out.append("")
        else:
            out.append(line)
    return out


def seam_map_names(lines):
    """The names of the rows of the seam map: the first cell of each table row under `## Seam map`, the header and the separator rows left out."""
    names = []
    inside = False
    header_seen = False
    for line in lines:
        if line.startswith("## "):
            inside = line.strip() == "## Seam map"
            continue
        text = line.strip()
        if not inside or not text.startswith("|"):
            continue
        cells = [c.strip() for c in text.strip("|").split("|")]
        if not header_seen:
            header_seen = True
            continue
        if cells[0] and not set(cells[0]) <= set("-: "):
            names.append(cells[0])
    return names


def lint_seam_lines(lines):
    """Each name of a `Seam:` line of a slice block that is no row of the seam map, as one line of output."""
    rows = set(seam_map_names(lines))
    out = []
    slices = False
    block = ""
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            slices = line.strip() == "## Slices"
        elif slices and line.startswith("### "):
            block = line[4:].split(":")[0].strip()
        found = re.match(r"Seam:\s*(.*)$", line) if slices and block else None
        if not found:
            continue
        for name in (n.strip() for n in found.group(1).split(";")):
            if name and name not in rows:
                out.append("design.md:%d %s: the name %s is no row of the seam map" % (number, block, name))
    return out


def lint_sections(lines):
    """Each of the four sections of a new plan that is missing, out of order or after `## Slices`, as one line of output."""
    headings = [line.strip() for line in lines]
    if "## Slices" not in headings:
        return []
    slices_at = headings.index("## Slices")
    out = []
    last = -1
    for section in DESIGN_SECTIONS:
        if section not in headings:
            out.append("design.md: the section %s is missing" % section)
            continue
        at = headings.index(section)
        if at > slices_at:
            out.append("design.md:%d the section %s stands after ## Slices" % (at + 1, section))
        elif at < last:
            out.append("design.md:%d the section %s is out of order" % (at + 1, section))
        else:
            last = at
    return out


def requirement_names(folder):
    """The names of the requirements of the specs of a change folder: the text after `### Requirement:`."""
    names = set()
    for spec in sorted((Path(folder) / "specs").glob("*/spec.md")):
        for line in spec.read_text(encoding="utf-8").splitlines():
            found = re.match(r"###\s+Requirement:\s*(.*?)\s*$", line)
            if found:
                names.add(" ".join(found.group(1).split()))
    return names


def lint_marks(folder, data):
    """Each mark that stands on a name that is no requirement of the change folder, as one line of output."""
    marks = [m for m in data.get("critical") or [] if standing(m)]
    if not marks:
        return 0
    names = requirement_names(folder)
    found = [m for m in marks if m.get("behaviour") not in names]
    for mark in found:
        print("critical: the mark on %s names no requirement of the change folder" % mark.get("behaviour"))
    return len(found)


def lint_design(folder, data):
    """The two checks of the design: the `Seam:` lines against the seam map, and the four sections of a new plan, which only a ledger with the list `critical` has."""
    path = Path(folder) / "design.md"
    if not path.is_file():
        return 0
    lines = outside_code_blocks(path.read_text(encoding="utf-8").splitlines())
    found = []
    if "## Seam map" in (line.strip() for line in lines):
        found += lint_seam_lines(lines)
    if "critical" in data:
        found += lint_sections(lines)
    for line in found:
        print(line)
    return len(found)


# ---------------------------------------------------------------------------
# The decisions file (decisions.md)

LEVELS = (
    ("product", "Product design"),
    ("architecture", "Architecture design"),
    ("program-design", "Program design"),
    ("slices", "Slices and tests"),
)


def one_line(text):
    return " ".join(str(text or "").split())


def cell(text):
    return one_line(text).replace("|", "\\|")


def decided_text(entry):
    """The words of what an answer decided: the picked option, or the words of `other`."""
    answer = entry.get("answer") or {}
    if answer.get("choice") == "other":
        return one_line(answer.get("text"))
    if isinstance(answer.get("choice"), list):
        return one_line("; ".join(names_of(entry, answer["choice"])) or NONE_BOX)
    return one_line((entry.get("options") or {}).get(answer.get("choice")))


def why_text(entry):
    """The why of an answer; a choice of the agent has none of its own: its reason is the why.

    A card has the note of the owner only: with no note, the line says that the owner gave none."""
    answer = entry.get("answer") or {}
    if entry.get("kind") == "multi":
        return one_line(answer.get("why")) or "The owner gave no note."
    return one_line(answer.get("why") or entry.get("reason"))


def not_chosen(entry):
    """One line for each option that the answer did not pick, with its con."""
    picked = (entry.get("answer") or {}).get("choice")
    cons = entry.get("cons") or {}
    items = []
    for letter, text in (entry.get("options") or {}).items():
        if letter == picked:
            continue
        item = "- %s" % one_line(text)
        if one_line(cons.get(letter)):
            item += ": %s" % one_line(cons[letter])
        items.append(item)
    return items


def printed_entries(data):
    """The settled entries of the four levels that no settled entry replaces, in the order of the ledger."""
    entries = [e for e in data.get("entries") or [] if isinstance(e, dict)]
    superseded = {e.get("replaces") for e in entries if e.get("status") == "settled" and e.get("replaces")}
    scopes = [scope for scope, _ in LEVELS]
    return [e for e in entries if e.get("status") == "settled" and e.get("scope") in scopes
            and isinstance(e.get("answer"), dict) and e.get("id") not in superseded]


def is_agent_choice(entry):
    return entry["answer"].get("by") == "agent"


def least_confident_section(printed):
    choices = [e for e in printed if is_agent_choice(e)]
    lines = ["## Least confident", ""]
    if not choices:
        return lines + ["The agent made no choice of its own."]
    if not any(one_line(e.get("doubt")) for e in choices):
        return lines + ["No choice of the agent holds a doubt."]
    for entry in (e for e in choices if one_line(e.get("doubt"))):
        lines += ["### %s" % one_line(entry["question"]), "",
                  "> %s" % decided_text(entry), "",
                  "**Doubt:** %s" % one_line(entry["doubt"]), ""]
    return lines[:-1]


def changed_section(data, printed):
    """The settled entries of the phase build or verify that replace an entry: before, now and by whom."""
    by_id = {e.get("id"): e for e in data.get("entries") or [] if isinstance(e, dict)}
    lines = []
    for entry in printed:
        old = by_id.get(entry.get("replaces"))
        if entry.get("phase") not in ("build", "verify") or not isinstance(old, dict):
            continue
        before = decided_text(old) if isinstance(old.get("answer"), dict) else ""
        if one_line(old.get("question")) != one_line(entry["question"]):
            before = "%s: %s" % (one_line(old.get("question")), before)
        lines += ["### %s" % one_line(entry["question"]), "",
                  "- **Before:** %s" % before,
                  "- **Now:** %s" % decided_text(entry),
                  "- **Decided by:** %s" % entry["answer"].get("by"), ""]
    return ["## Changed in the build", ""] + lines[:-1] if lines else []


def not_picked(entry):
    """One line for each box of a card that the answer did not pick."""
    picked = (entry.get("answer") or {}).get("choice")
    picked = picked if isinstance(picked, list) else []
    return ["- %s" % one_line(text) for letter, text in (entry.get("options") or {}).items() if letter not in picked]


def decision_block(entry):
    lines = ["### %s" % one_line(entry["question"]), "", "> %s" % decided_text(entry), "",
             "**Why:** %s" % why_text(entry)]
    kept = entry.get("kept")
    if isinstance(kept, list) and kept and isinstance(kept[-1], dict) and one_line(kept[-1].get("why")):
        lines += ["", "**Kept:** %s" % one_line(kept[-1]["why"])]
    card = entry.get("kind") == "multi"
    items = not_picked(entry) if card else not_chosen(entry)
    if items:
        lines += ["", "**Not picked:**" if card else "**Not chosen:**", ""] + items
    return lines


def critical_block(marks):
    """The block `### Critical behaviours`: a row for each mark that stands, or the line that says there is none."""
    lines = ["### Critical behaviours", ""]
    rows = [m for m in marks if standing(m)]
    if not rows:
        return lines + ["No behaviour of this change is marked as critical."]
    lines += ["| Behaviour | Criterion | Why | Marked by |", "| --- | --- | --- | --- |"]
    for mark in rows:
        lines.append("| %s | %s | %s | %s |" % (cell(mark.get("behaviour")), cell(mark.get("criterion")),
                                               cell(mark.get("why")), cell(mark.get("by"))))
    return lines


def level_section(printed, scope, title, marks=None):
    """A level of the file; `marks` (a list, maybe empty) adds the block of critical behaviours at its end."""
    entries = [e for e in printed if e["scope"] == scope]
    lines = ["## %s" % title, ""]
    if not entries:
        lines.append("This level holds no decision.")
    else:
        lines += ["| Decision | Decided | By |", "| --- | --- | --- |"]
        for entry in entries:
            lines.append("| %s | %s | %s |" % (cell(entry["question"]), cell(decided_text(entry)), entry["answer"].get("by")))
        for number, entry in enumerate(entries):
            lines += [""] + (["---", ""] if number else []) + decision_block(entry)
    if marks is not None:
        lines += [""] + (["---", ""] if entries else []) + critical_block(marks)
    return lines


def render_decisions(data, need_doubt=True):
    """The text of decisions.md from the ledger; with need_doubt it refuses when the agent made choices and none holds a doubt."""
    printed = printed_entries(data)
    choices = [e for e in printed if is_agent_choice(e)]
    if need_doubt and choices and not any(one_line(e.get("doubt")) for e in choices):
        raise Refusal("no choice of the agent holds a doubt: run doubt on the choices that are least sure")
    sections = [least_confident_section(printed), changed_section(data, printed)]
    marks = [m for m in data.get("critical") or []] if "critical" in data else None
    sections += [level_section(printed, scope, title, marks if scope == "product" else None)
                 for scope, title in LEVELS]
    lines = ["# Decisions", "",
             "The ledger tool printed this file from %s. Do not edit it: the next print writes it again." % LEDGER_NAME]
    for section in sections:
        if section:
            lines += [""] + section
    return "\n".join(lines) + "\n"


def cmd_decisions(args):
    refuse_archive(args.run)
    with Locked(args.run):
        text = render_decisions(load(args.run))
        write_atomic(Path(args.run) / DECISIONS_NAME, text)
    print("printed %s" % DECISIONS_NAME)
    return 0


# ---------------------------------------------------------------------------
# The events of a run (run.yaml)

RUN_NAME = "run.yaml"
EVENT_KINDS = ("started", "ended", "stopped")


def text_value(value):
    """A text in double quotes; a JSON string is a valid YAML double-quoted scalar."""
    return json.dumps(value, ensure_ascii=False)


def session_id():
    """The id of the session that runs the tool, or None when the variable is absent or empty."""
    return os.environ.get("CLAUDE_CODE_SESSION_ID") or None


def event_block(at, step, kind, note, session, indent):
    lines = [
        "%s- at: %s" % (indent, at),
        "%s  step: %s" % (indent, step),
        "%s  event: %s" % (indent, kind),
        "%s  note: %s" % (indent, "null" if note is None else text_value(note)),
        "%s  session: %s" % (indent, "null" if session is None else text_value(session)),
    ]
    return "\n".join(lines) + "\n"


def read_run(path):
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as err:
        raise Refusal("%s does not parse: %s" % (path, err))
    if not isinstance(data, dict) or not isinstance(data.get("events"), list):
        raise Refusal("%s is not a run file: it has no list of events" % path)
    return data


def write_atomic(path, text):
    fd, temp = tempfile.mkstemp(prefix=".run-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.replace(temp, path)
    except BaseException:
        if os.path.exists(temp):
            os.unlink(temp)
        raise


def cmd_event(args):
    if args.event == "stopped" and not (args.note or "").strip():
        raise Refusal("a stopped event needs a note: say what the run waits for (--note)")
    run = Path(args.run)
    if not run.is_dir():
        raise Missing("no run folder: %s" % run)
    path = run / RUN_NAME
    at = now()
    session = session_id()
    # The lock is on the run folder itself, so that no file is added to it.
    fd = os.open(str(run), os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        if path.exists():
            old = path.read_bytes().decode("utf-8")
            old_data = read_run(path)
            match = re.search(r"^([ \t]*)- ", old[old.find("events:"):], re.M)
            indent = match.group(1) if match else "  "
            base = old if old.endswith("\n") else old + "\n"
            text = base + event_block(at, args.step, args.event, args.note, session, indent)
            new_data = yaml.safe_load(text)
            expected = {"at": at, "step": args.step, "event": args.event, "note": args.note,
                        "session": session}
            if (not isinstance(new_data, dict)
                    or {k: v for k, v in new_data.items() if k != "events"}
                    != {k: v for k, v in old_data.items() if k != "events"}
                    or new_data["events"][:-1] != old_data["events"]
                    or to_text_event(new_data["events"][-1]) != expected):
                raise Refusal("%s cannot take an appended event in its form; nothing written" % path)
        else:
            name = args.name or run.resolve().name
            text = "name: %s\ncreated: %s\nevents:\n" % (text_value(name), at)
            text += event_block(at, args.step, args.event, args.note, session, "  ")
            yaml.safe_load(text)
        write_atomic(path, text)
        read_run(path)
    finally:
        os.close(fd)
    print("%s %s: %s" % (args.step, args.event, path))
    return 0


def cmd_rename(args):
    if not (args.name or "").strip():
        raise Refusal("rename needs a name: give --name")
    run = Path(args.run)
    path = run / RUN_NAME
    if not path.is_file():
        raise Missing("no %s in %s" % (RUN_NAME, run))
    fd = os.open(str(run), os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        old = path.read_bytes().decode("utf-8")
        old_data = read_run(path)
        text, count = re.subn(r"^name:.*$", lambda _: "name: %s" % text_value(args.name), old, count=1, flags=re.M)
        new_data = yaml.safe_load(text) if count else None
        if (not isinstance(new_data, dict) or new_data.get("name") != args.name
                or {k: v for k, v in new_data.items() if k != "name"}
                != {k: v for k, v in old_data.items() if k != "name"}):
            raise Refusal("%s cannot take a new name in its form; nothing written" % path)
        write_atomic(path, text)
        read_run(path)
    finally:
        os.close(fd)
    print("named %s: %s" % (path, args.name))
    return 0


def cmd_idea(args):
    refuse_archive(args.run)
    if not (args.text or "").strip():
        raise Refusal("idea needs the new wording: give --text")
    with Locked(args.run):
        data = load(args.run)
        data["idea_history"] = list(data.get("idea_history") or []) + [data["idea"]]
        data["idea"] = args.text
        write_ledger(args.run, data)
    print(args.text)
    return 0


AUTONOMY_VALUES = ("step", "run")


def cmd_autonomy_set(args):
    if args.value not in AUTONOMY_VALUES:
        raise Refusal("autonomy is step or run, not %r; nothing written" % args.value)
    run = Path(args.run)
    path = run / RUN_NAME
    if not path.is_file():
        raise Missing("no %s in %s" % (RUN_NAME, run))
    block = "autonomy:\n  value: %s\n  source: %s\n" % (args.value, args.source)
    fd = os.open(str(run), os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        old = path.read_bytes().decode("utf-8")
        old_data = read_run(path)
        if "autonomy" in old_data:
            text, count = re.subn(r"^autonomy:[^\n]*\n(?:[ \t]+[^\n]*\n)*", lambda _: block, old, count=1, flags=re.M)
        else:
            text, count = re.subn(r"^events:", lambda _: block + "events:", old, count=1, flags=re.M)
        new_data = yaml.safe_load(text) if count else None
        wanted = {"value": args.value, "source": args.source}
        if (not isinstance(new_data, dict) or new_data.get("autonomy") != wanted
                or list(new_data)[-1] != "events"
                or new_data["events"] != old_data["events"]
                or {k: v for k, v in new_data.items() if k != "autonomy"}
                != {k: v for k, v in old_data.items() if k != "autonomy"}):
            raise Refusal("%s cannot take the autonomy in its form; nothing written" % path)
        write_atomic(path, text)
        read_run(path)
    finally:
        os.close(fd)
    print("autonomy %s (%s): %s" % (args.value, args.source, path))
    return 0


def core_worktree(config):
    """The value of `core.worktree` in a git config file, or None (as check_config.py reads it)."""
    if not config.is_file():
        return None
    value = None
    in_core = False
    for line in config.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        section = re.match(r"^\[\s*([A-Za-z0-9.-]+)\s*(\"[^\"]*\")?\s*\]", line)
        if section:
            in_core = section.group(1).lower() == "core" and section.group(2) is None
            line = line[section.end():].strip()
        key = in_core and re.match(r"^worktree\s*=\s*(.*)$", line, re.IGNORECASE)
        if key:
            text = key.group(1)
            if text.startswith('"'):
                text = text[1:].split('"', 1)[0]
            else:
                text = re.split(r"\s[#;]", text, 1)[0].strip()
            value = text
    return value or None


def primary_checkout(root):
    """The root of the primary checkout that `root` belongs to, as `primary_checkout` in
    skills/setup/check_config.py finds it: the ledger tool is a program of its own skill, so it
    repeats the lookup. The `.git` file of a linked worktree names a folder with a file `commondir`
    that holds the shared git folder. Any other root is returned as it is."""
    root = root.resolve()
    try:
        first = (root / ".git").read_text(encoding="utf-8").splitlines()[0]
        if not first.startswith("gitdir:"):
            return root
        git_dir = root / first[len("gitdir:"):].strip()
        common = (git_dir / (git_dir / "commondir").read_text(encoding="utf-8").strip()).resolve()
        worktree = core_worktree(common / "config")
    except (OSError, UnicodeDecodeError, IndexError):
        return root
    if worktree:
        return (common / worktree).resolve()
    return common.parent if common.name == ".git" else common


def global_autonomy(config, kind):
    """`global.autonomy` of an i2c.yaml, or None. `kind` is the block that the file must hold
    (`workspace`), or None for no demand. The file is not checked: the check script does that."""
    if not config.is_file():
        return None
    try:
        data = yaml.safe_load(config.read_text(encoding="utf-8"))
    except yaml.YAMLError as err:
        raise Refusal("%s does not parse: %s" % (config, err))
    if not isinstance(data, dict) or (kind and kind not in data):
        return None
    block = data.get("global")
    value = block.get("autonomy") if isinstance(block, dict) else None
    return value if value in AUTONOMY_VALUES or value == "chief" else None


def cmd_autonomy_show(args):
    path = Path(args.run) / RUN_NAME
    if path.is_file():
        held = read_run(path).get("autonomy")
        if isinstance(held, dict) and held.get("value") in AUTONOMY_VALUES:
            print("%s run.yaml (source %s)" % (held["value"], held.get("source")))
            return 0
    root = Path(args.root or ".")
    # The workspace file is the i2c.yaml above the main checkout, and counts only with the block
    # `workspace`: a file above with the block `repo` is another repo.
    places = (
        (primary_checkout(root).parent / "i2c.yaml", "workspace"),
        (root / "i2c.yaml", None),
    )
    for config, kind in places:
        value = global_autonomy(config, kind)
        if value is None:
            continue
        shown = config if kind else "i2c.yaml"
        place = "%s (global.autonomy)" % shown
        if value == "chief":
            print("run %s (global.autonomy chief)" % shown)
        else:
            print("%s %s" % (value, place))
        return 0
    print("step default")
    return 0


# ---------------------------------------------------------------------------
# The name of a run and the thread of a run

NAME_WORDS = 3
NAME_CHARS = 24


def kebab(title):
    """The kebab form of a title: folded to ASCII, lower case, each run of other characters one dash."""
    folded = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", folded.lower()).strip("-")


def branch_names(root):
    """The names of the local and the remote branches of the checkout; none when `root` is no repo."""
    result = subprocess.run(
        ["git", "-C", str(root), "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        return set()
    names = set()
    for ref in result.stdout.split():
        if ref.startswith("refs/heads/"):
            names.add(ref[len("refs/heads/"):])
        else:
            names.add(ref[len("refs/remotes/"):].partition("/")[2])
    return names


def place_of_name(root, form):
    """The place that holds the name `form`, as one phrase, or None when the name is free."""
    if form in branch_names(root):
        return "branch %s" % form
    if (root / "openspec" / "changes" / form).is_dir():
        return "change folder openspec/changes/%s" % form
    project = str(primary_checkout(root)).replace("/", "-")
    run = Path.home() / ".i2c" / "runs" / project / form
    if run.exists():
        return "run folder %s" % run
    return None


def cmd_name(args):
    title = args.title.strip()
    if len(title.split()) > NAME_WORDS:
        raise Refusal("%r has more than %d words" % (title, NAME_WORDS))
    if len(title) > NAME_CHARS:
        raise Refusal("%r has more than %d characters" % (title, NAME_CHARS))
    form = kebab(title)
    if not form:
        raise Refusal("%r gives no name: it holds no letter or digit" % title)
    if args.new:
        place = place_of_name(Path(args.root or "."), form)
        if place:
            raise Refusal("%r is taken: %s holds it" % (form, place))
    print(form)
    return 0


def write_block(run, key, block, wanted):
    """Write the block of the key into run.yaml before the events, over an earlier one; every other key and event stay."""
    path = run / RUN_NAME
    if not path.is_file():
        raise Missing("no %s in %s" % (RUN_NAME, run))
    fd = os.open(str(run), os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        old = path.read_bytes().decode("utf-8")
        old_data = read_run(path)
        if key in old_data:
            text, count = re.subn(r"^%s:[^\n]*\n(?:[ \t]+[^\n]*\n)*" % key, lambda _: block, old, count=1, flags=re.M)
        else:
            text, count = re.subn(r"^events:", lambda _: block + "events:", old, count=1, flags=re.M)
        new_data = yaml.safe_load(text) if count else None
        if (not isinstance(new_data, dict) or new_data.get(key) != wanted
                or list(new_data)[-1] != "events"
                or new_data["events"] != old_data["events"]
                or {k: v for k, v in new_data.items() if k != key}
                != {k: v for k, v in old_data.items() if k != key}):
            raise Refusal("%s cannot take the %s in its form; nothing written" % (path, key))
        write_atomic(path, text)
        read_run(path)
    finally:
        os.close(fd)
    return path


def cmd_thread(args):
    name = (args.name or "").strip()
    if not name:
        raise Refusal("thread needs a name: give --name")
    run = Path(args.run)
    if not (run / RUN_NAME).is_file():
        raise Missing("no %s in %s" % (RUN_NAME, run))
    block = "thread:\n  name: %s\n  id: %s\n" % (
        text_value(name), "null" if args.id is None else text_value(args.id))
    path = write_block(run, "thread", block, {"name": name, "id": args.id})
    print("thread %s: %s" % (name, path))
    return 0


def cmd_part(args):
    number, total, after = args.number, args.of, args.after
    if after is not None and not after.strip():
        after = None
    if total < 2:
        raise Refusal("a cut run has at least 2 parts: --of %d" % total)
    if number < 1 or number > total:
        raise Refusal("the number of a part is from 1 to %d: --number %d" % (total, number))
    if number > 1 and after is None:
        raise Refusal("part %d needs the change before it: give --after" % number)
    run = Path(args.run)
    if not (run / RUN_NAME).is_file():
        raise Missing("no %s in %s" % (RUN_NAME, run))
    block = "part:\n  number: %d\n  of: %d\n  after: %s\n" % (
        number, total, "null" if after is None else text_value(after.strip()))
    wanted = {"number": number, "of": total, "after": None if after is None else after.strip()}
    path = write_block(run, "part", block, wanted)
    print("part %d of %d: %s" % (number, total, path))
    return 0


def cmd_block(args):
    run = Path(args.run)
    path = run / RUN_NAME
    if not path.is_file():
        raise Missing("no %s in %s" % (RUN_NAME, run))
    data = read_run(path)
    thread = data.get("thread")
    thread_name = thread.get("name") if isinstance(thread, dict) else None
    if isinstance(thread_name, str) and thread_name.strip():
        line = "> **Thread:** %s" % thread_name.strip()
    else:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            raise Refusal("%s holds no thread and no name for the box" % path)
        line = "> **Run:** %s" % name.strip()
    part = data.get("part")
    if isinstance(part, dict):
        line += " \u00b7 **Part:** %s of %s" % (part.get("number"), part.get("of"))
        if isinstance(part.get("number"), int) and part["number"] > 1:
            if args.after_pr is None:
                raise Refusal("part %s needs the pull request before it: give --after-pr" % part["number"])
            line += ", after #%d" % args.after_pr
    print("> [!NOTE]")
    print(line)
    return 0


def to_text_event(event):
    return {k: to_text(v) for k, v in event.items()} if isinstance(event, dict) else event


# ---------------------------------------------------------------------------
# The command line

class Parser(argparse.ArgumentParser):
    """argparse with exit 2 on a wrong call, which is its default; it writes no file."""


def build_parser():
    parser = Parser(prog="ledger.py", description="The writer of the question ledger of a run.")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)

    def run_option(sub):
        sub.add_argument("--run", required=True, help="the run folder that holds %s" % LEDGER_NAME)

    sub = commands.add_parser("init", help="create a new ledger")
    run_option(sub)
    sub.add_argument("--idea", required=True, help="the idea, in its current wording")
    sub.set_defaults(func=cmd_init)

    claim = commands.add_parser("claim", help="write the claims of the ledger")
    claim_commands = claim.add_subparsers(dest="claim_command", required=True, parser_class=Parser)
    sub = claim_commands.add_parser("add", help="add a claim with the commit of the checkout")
    run_option(sub)
    sub.add_argument("--claim", required=True, help="the text of the claim")
    sub.add_argument("--mark", required=True, choices=("true", "false", "open"), help="the mark of the lookup")
    sub.add_argument("--source", required=True, help="a file and a line, or the folder of a side step")
    sub.set_defaults(func=cmd_claim_add)

    sub = claim_commands.add_parser("update", help="record a new lookup of a claim with the commit of the checkout")
    run_option(sub)
    sub.add_argument("--index", required=True, type=int, help="the 1-based position of the claim in claims")
    sub.add_argument("--mark", required=True, choices=("true", "false", "open"), help="the new mark")
    sub.add_argument("--source", required=True, help="a file and a line, or the folder of a side step")
    sub.set_defaults(func=cmd_claim_update)

    claims = commands.add_parser("claims", help="check the claims against the git checkout")
    claims_commands = claims.add_subparsers(dest="claims_command", required=True, parser_class=Parser)
    sub = claims_commands.add_parser(
        "check", help="list each claim that needs a new lookup; exit 1 when it lists one; writes nothing")
    run_option(sub)
    sub.set_defaults(func=cmd_claims_check)

    sub = commands.add_parser(
        "lint", help="list each ledger id (entry or claim) found in the change files of a change folder, "
        "each mark of the ledger that stands on a name that is no requirement of a spec of the change folder, "
        "each name on a Seam line of design.md that is no row of its seam map, and each of the four sections "
        "of a new plan that is missing, out of order or after the Slices section; "
        "the checks of design.md read no line inside a fenced code block; "
        "exit 1 when it lists one, 2 with no questions.yaml; writes nothing")
    sub.add_argument("folder", help="the change folder: it holds questions.yaml and the change files")
    sub.set_defaults(func=cmd_lint)

    def field_options(sub):
        sub.add_argument("--thoughts", help="what the answer taught you that the options did not say")
        sub.add_argument("--evidence", help="the folder of the side step that settled it, relative to the ledger folder")
        sub.add_argument("--leads-to", choices=LEADS_TO, help="the document that the answer led to; default none")

    def entry_options(sub):
        sub.add_argument("--phase", required=True, choices=PHASES)
        sub.add_argument("--scope", required=True, choices=SCOPES)
        sub.add_argument("--question", required=True, help="the question, as a question")
        sub.add_argument("--option", action="append", required=True, metavar="LETTER=TEXT",
                         help="an option; repeat it, in the order to show")
        sub.add_argument("--reason", required=True, help="the reason of the recommendation or the pick")
        sub.add_argument("--background", help="one to three sentences that a reader who has seen nothing needs; ask needs it")
        sub.add_argument("--pro", action="append", metavar="LETTER=TEXT", help="a pro of an option; repeat it, one per option; ask needs one for each")
        sub.add_argument("--con", action="append", metavar="LETTER=TEXT", help="a con of an option; repeat it, one per option; ask needs one for each; choice needs one for each option not picked")
        sub.add_argument("--stakes", help="what hangs on the question; --stopped and --holds-up need it")
        sub.add_argument("--stopped", help="what the question stops")
        sub.add_argument("--holds-up", help="what the question holds up")

    sub = commands.add_parser("ask", help="write an open question, or with --multi a card of several boxes, then print it or send it to the Inbox")
    run_option(sub)
    entry_options(sub)
    sub.add_argument("--recommended", required=True,
                     help="the letter of the recommended option; with --multi, letters with commas between them, or none")
    sub.add_argument("--predicted-answer",
                     help="the letter that the owner is predicted to pick; with --multi, letters with commas between them, or none")
    sub.add_argument("--predicted-outcome", help="what the predicted answer causes, or none")
    sub.add_argument("--replaces", help="the entry that this one replaces")
    sub.add_argument("--opened-by", help="the entry whose answer opened this one, or idea; needed unless --replaces is given")
    sub.add_argument("--format", choices=("chat", "inbox"), default="chat", help="the printed form")
    sub.add_argument("--via", choices=("chat", "inbox"), default="chat",
                     help="where the question is asked; inbox sends it with plannotator")
    sub.add_argument("--thread", help="the Inbox thread, for --via inbox; default: the base name of the run folder")
    sub.add_argument("--project", help="the project path of the Inbox message; default: the current directory")
    sub.add_argument("--multi", action="store_true", help="write a multi-choice card")
    sub.add_argument("--detail", action="append", metavar="LETTER=TEXT", help="the detail of a box of a card")
    sub.set_defaults(func=cmd_ask)

    sub = commands.add_parser("cards", help="print the question blocks of the open entries not yet sent")
    run_option(sub)
    sub.set_defaults(func=cmd_cards)

    sub = commands.add_parser("place", help="record the message and the key that the send of an entry returned")
    run_option(sub)
    sub.add_argument("--id", required=True, help="the id of the open entry")
    sub.add_argument("--message", required=True, help="the message id that the send returned")
    sub.add_argument("--key", required=True, help="the question key that the send returned")
    sub.set_defaults(func=cmd_place)

    sub = commands.add_parser("choice", help="write a settled choice of the agent or of a rule; a --con for each option not picked")
    run_option(sub)
    entry_options(sub)
    sub.add_argument("--pick", required=True, help="the letter of the picked option")
    sub.add_argument("--opened-by", help="the entry whose answer opened this one, or idea; needed")
    sub.add_argument("--predicted-outcome", help="what the pick causes, or none")
    field_options(sub)
    sub.add_argument("--by", choices=("agent", "rule"), default="agent")
    sub.add_argument("--rule", help="the file that holds the rule, for --by rule")
    sub.set_defaults(func=cmd_choice)

    sub = commands.add_parser("doubt", help="mark a settled choice of the agent with what could make it wrong")
    run_option(sub)
    sub.add_argument("--id", required=True, help="the id of the settled choice of the agent")
    sub.add_argument("--text", required=True, help="one sentence on what could make the choice wrong")
    sub.set_defaults(func=cmd_doubt)

    sub = commands.add_parser("answer", help="settle an open entry with an answer")
    run_option(sub)
    sub.add_argument("--id", required=True, help="the id of the entry")
    sub.add_argument("--choice", required=True, help="a letter of the options, or other; on a card, letters with commas between them, none, or other")
    sub.add_argument("--text", help="the words of the owner, for the choice other")
    sub.add_argument("--why", help="why the answer was given")
    sub.add_argument("--by", required=True, choices=BYS,
                     help="who answered; an entry that replaces an answer of the owner takes owner or delegated only")
    sub.add_argument("--rule", help="the file that holds the rule, for --by rule")
    field_options(sub)
    sub.add_argument("--no-note", action="store_true",
                     help="the owner took the recommended option with no note: the why is the reason")
    sub.set_defaults(func=cmd_answer)

    sub = commands.add_parser("pull", help="settle the open Inbox entries that the owner answered")
    run_option(sub)
    sub.add_argument("--leads-to", action="append", metavar="ID=VALUE",
                     help="the document that the answer of the entry led to, for an entry this pull settles; "
                     "repeat for more entries; the value is one of adr, glossary, guide, idea, rule, none")
    sub.set_defaults(func=cmd_pull)

    sub = commands.add_parser(
        "replace", help="replace the answer of a settled entry with a new entry; an answer that differs "
        "marks the settled entries that the old entry opened")
    run_option(sub)
    sub.add_argument("--id", required=True, help="the id of the settled entry to replace")
    entry_options(sub)
    sub.add_argument("--recommended", required=True, help="the letter of the recommended option")
    sub.add_argument("--predicted-answer", help="the letter that the owner is predicted to pick")
    sub.add_argument("--predicted-outcome", help="what the predicted answer causes, or none")
    sub.add_argument("--opened-by", help="the entry whose answer opened this one, or idea; default: the parent of the replaced entry")
    sub.add_argument("--format", choices=("chat", "inbox"), default="chat", help="unused: replace prints the new id")
    sub.add_argument("--choice", help="the answer to the new entry: a letter of the options, or other")
    sub.add_argument("--text", help="the words of the owner, for the choice other")
    sub.add_argument("--why", help="why the answer was given")
    sub.add_argument("--by", choices=BYS, help="who answered; needed with --choice")
    sub.add_argument("--rule", help="the file that holds the rule, for --by rule")
    field_options(sub)
    sub.add_argument("--no-note", action="store_true",
                     help="the owner took the recommended option with no note: the why is the reason")
    sub.set_defaults(func=cmd_replace)

    sub = commands.add_parser("drop", help="drop an open entry")
    run_option(sub)
    sub.add_argument("--id", required=True, help="the id of the open entry")
    sub.set_defaults(func=cmd_drop)

    sub = commands.add_parser("keep", help="keep a marked choice after a second look, with a reason")
    run_option(sub)
    sub.add_argument("--id", required=True, help="the id of the settled entry that holds a second_look")
    sub.add_argument("--why", help="one sentence on why the choice still stands; needed")
    sub.set_defaults(func=cmd_keep)

    sub = commands.add_parser(
        "settled", help="list each open entry and each settled entry that waits for a second look; "
        "exit 1 when it lists one, 2 with no questions.yaml; writes nothing")
    run_option(sub)
    sub.set_defaults(func=cmd_settled)

    sub = commands.add_parser(
        "decisions", help="print decisions.md beside the ledger from its settled decisions; "
        "exit 1 and write nothing when choices of the agent hold no doubt (a write prints it with no such refusal)")
    run_option(sub)
    sub.set_defaults(func=cmd_decisions)

    critical = commands.add_parser("critical", help="mark the behaviours of the change that are critical")
    critical_commands = critical.add_subparsers(dest="critical_command", required=True, parser_class=Parser)
    sub = critical_commands.add_parser(
        "add", help="add a mark: a behaviour, one criterion and one sentence why; exit 1 for an empty behaviour, "
        "an empty why or a behaviour that holds a mark already")
    run_option(sub)
    sub.add_argument("--behaviour", required=True, help="the name of a requirement of the change")
    sub.add_argument("--criterion", required=True, help="why the behaviour is critical: one of the four, or a criterion of the test strategy document")
    sub.add_argument("--why", required=True, help="one sentence on why the behaviour meets the criterion")
    sub.add_argument("--by", choices=MARK_BYS, default="agent", help="who marks the behaviour; agent when left out")
    sub.set_defaults(func=cmd_critical_add)

    sub = critical_commands.add_parser(
        "drop", help="drop the mark that stands on a behaviour, with a why; the record stays; exit 1 for an empty why "
        "or a behaviour that holds no mark that stands")
    run_option(sub)
    sub.add_argument("--behaviour", required=True, help="the name of a requirement of the change")
    sub.add_argument("--why", required=True, help="one sentence on why the behaviour is not critical")
    sub.add_argument("--by", choices=MARK_BYS, default="agent", help="who drops the mark; agent when left out")
    sub.set_defaults(func=cmd_critical_drop)

    sub = commands.add_parser("check", help="check the ledger, its hash and its history")
    run_option(sub)
    sub.set_defaults(func=cmd_check)

    sub = commands.add_parser("event", help="append an event to run.yaml of the run folder")
    sub.add_argument("--run", required=True, help="the run folder that holds %s" % RUN_NAME)
    sub.add_argument("--step", required=True, choices=PHASES, help="the step command")
    sub.add_argument("--event", required=True, choices=EVENT_KINDS)
    sub.add_argument("--note", help="what the run waits for; needed for stopped")
    sub.add_argument("--name", help="the name of a new run.yaml; default: the base name of the run folder")
    sub.set_defaults(func=cmd_event)

    sub = commands.add_parser("idea", help="change the idea; the old wording goes last into idea_history")
    run_option(sub)
    sub.add_argument("--text", required=True, help="the new wording of the idea")
    sub.set_defaults(func=cmd_idea)

    sub = commands.add_parser("rename", help="set the name in run.yaml; nothing else changes")
    run_option(sub)
    sub.add_argument("--name", required=True, help="the new name of the run")
    sub.set_defaults(func=cmd_rename)

    autonomy = commands.add_parser("autonomy", help="write or print the autonomy of a run")
    autonomy_commands = autonomy.add_subparsers(dest="autonomy_command", required=True, parser_class=Parser)
    sub = autonomy_commands.add_parser("set", help="write the autonomy of a run into run.yaml")
    run_option(sub)
    sub.add_argument("--value", required=True, help="step or run")
    sub.add_argument("--source", required=True, choices=["owner", "thread"])
    sub.set_defaults(func=cmd_autonomy_set)
    sub = autonomy_commands.add_parser("show", help="print the autonomy that holds and its place")
    run_option(sub)
    sub.add_argument("--root", help="the root of the checkout; default: the current directory")
    sub.set_defaults(func=cmd_autonomy_show)
    sub = commands.add_parser("name", help="check a title as the name of a run and print its kebab form")
    sub.add_argument("--title", required=True, help="the title of the run: at most 3 words and 24 characters")
    sub.add_argument("--new", action="store_true", help="also refuse a name that a branch, a change folder or a run folder holds")
    sub.add_argument("--root", help="the checkout; default: the current directory")
    sub.set_defaults(func=cmd_name)

    sub = commands.add_parser("thread", help="write the thread of the run into run.yaml, before the events")
    sub.add_argument("--run", required=True, help="the run folder that holds %s" % RUN_NAME)
    sub.add_argument("--name", required=True, help="the name of the thread")
    sub.add_argument("--id", help="the id of the thread, when it is known")
    sub.set_defaults(func=cmd_thread)

    sub = commands.add_parser("block", help="print the note box that starts the body of the pull request of a run")
    sub.add_argument("--run", required=True, help="the run folder that holds %s" % RUN_NAME)
    sub.add_argument("--after-pr", type=int, help="the number of the pull request of the part before; needed for a part after the first")
    sub.set_defaults(func=cmd_block)

    sub = commands.add_parser("part", help="write the part of a cut run into run.yaml, before the events")
    sub.add_argument("--run", required=True, help="the run folder that holds %s" % RUN_NAME)
    sub.add_argument("--number", required=True, type=int, help="the number of this change in the cut run, from 1")
    sub.add_argument("--of", required=True, type=int, help="the total of changes in the cut run, at least 2")
    sub.add_argument("--after", help="the change before this one; needed for a number above 1")
    sub.set_defaults(func=cmd_part)

    return parser


def run_cli(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except Missing as err:
        print("error: %s" % err, file=sys.stderr)
        return 2
    except Refusal as err:
        print("refused: %s" % err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(run_cli())
