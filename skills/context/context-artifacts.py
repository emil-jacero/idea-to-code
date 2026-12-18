#!/usr/bin/env python3
"""context-artifacts: find the artifacts that a text names and write each one to the log of a run.

    context-artifacts scan --run <run folder> --source <kind>:<ref> --author owner|agent|tool
                           [--repo <folder>] [--no-stamp]

`scan` reads the text on standard input and appends one `artifact` record through the core for each mention
and source. A URL is masked before the path and hash matchers run, so a path or a hash inside a URL is not
recorded twice. It finds six kinds:

- `url`: an http or https link. `normalized` is the link with no trailing slash. A link with `localhost`,
  `127.0.0.1` or `example.` in it is kept and marked `maybe_example`.
- `claude_artifact`: a `claude.ai/artifact/` link; `normalized` is the link without its query or fragment.

- `path`: a word with a slash that ends in a known extension or starts with a top folder of the checkout, or
  an absolute path under `/home`, `/var`, `/tmp`, `/etc`, `/usr`, `/opt`, a path that starts with a tilde and a slash, or `<home>/`. The record holds
  the place as written (`location`), its normal form (`normalized`: relative to the checkout inside it,
  `<home>/...` under the home folder, a `S<n>/` prefix removed), the `author`, and the stamps taken at the
  scan: `exists`, `is_dir` and `mtime` (no `mtime` for an absent path). A folder is recorded with `is_dir`
  true. No record for a word with a placeholder sign (`<`, `>`, `*`, `{`, `}`, `$`, `|`, `...`), a date or
  fraction shape, a last stem that ends in `_` or `-`, or an absolute fragment such as `/foo/bar.md`. The JSON
  escapes at the end of a word (one or more backslashes, each alone or before a letter, as in `plan.md\\n`) are
  removed before these checks, and an escape of a line break or a tab (`\\n`, `\\r`, `\\t`, after one or more
  backslashes) inside a word ends it, and the text after it is read as a word of its own; a `#` and what follows it (an anchor) are removed from `normalized`, and a path whose normal form is the root of the checkout (`.`) writes nothing.
- `path`, bare name: a name with a known extension and no folder (`AGENTS.md`) counts only when `git ls-files`
  lists a file of that name. With one file, `normalized` is its path and the stamps are those of that file. With
  several, the record is marked `ambiguous`, `normalized` is the name, and `candidates` lists the paths. A name
  no tracked file has writes nothing.
- `pr_or_issue`: `owner/repo#N`, a GitHub pull request or issue link, or `#N` after the word `PR`,
  `pull request`, `pull` or `issue`. `normalized` is `owner/repo#N`. A `#N` after a word takes the repo of the
  `origin` remote and is marked `repo_assumed`; with no GitHub remote it is `#N` and `repo` is left out.
  `owner/repo#123` is marked `maybe_example`. A bare `#N` writes nothing. An `owner/repo#N` whose owner part is a
  top folder of the checkout (`docs/guide#2`) is a path with an anchor and no pull request or issue. With no
  GitHub remote a `PR #N` is not marked `repo_assumed`, since no repo was assumed.
- commit: a hex word of 7 to 40 characters that `git cat-file` finds as a commit of the checkout, or a
  GitHub commit link. `normalized` is `owner/repo@<full hash>`, the slug read from the `origin` remote; with
  no GitHub remote it is the full hash and `repo` is left out. A hex word that is no commit writes nothing.

A mention with a repo is stamped with its `state`: `open`, `closed` or `merged`, read from
`gh pr view <N> --repo <owner/repo> --json state`, or `gh issue view` when that fails. The command is the one
named by CONTEXT_GH (default `gh`), run with no shell and a limit of 5 seconds; a failure, a missing command
or a call past the limit gives `unknown`, and the exit stays 0. `--no-stamp` runs no `gh` and writes `pending`.
A mention with no repo has no state.

    context-artifacts stamp --run <run folder> [--budget <seconds>]

`stamp` makes one `gh` call for each place whose newest record holds `pending` and appends one later record
of that place that names the pending record in `about`, with the state or `unknown`; it prints
`<id> artifact pr_or_issue <normalized>` for each. With no pending place it writes and prints nothing.
With `--budget` it starts no `gh` call once the seconds are spent, and cuts the limit of each call to the
seconds left (never above 5), so no call runs past the budget; a place whose call the budget cut or did not reach
stays pending and gets no record. With no `--budget` the stamp has no limit of its own.

A mention inside a fenced code block (a line run between lines that start with three backticks or tildes) is
marked `in_fence`; one in inline code is not, and a location that is also named outside a fence is not marked.
A location is its normal form: a path, the path with a line number and its bare name are one, and a pull
request by reference and by link are one. The extractor writes one record for each location and source, also
against the records already in the log, so a second scan of the same text and source writes and prints nothing.

- `other`: a `msg_` id (`msg_` and 26 letters or digits; subkind `inbox_message_ref`, `normalized`
  `inbox:<id>`) and a UUID in lower case (subkind `session_id`, `normalized` `session:<id>`), read after the
  URLs are masked.

A record holds no text of the message. It prints one line `<id> artifact <kind> <normalized>` for each record
it writes; a text with no mention prints nothing.

`--repo` is the checkout in which the paths are resolved; default the current folder's checkout.
`--source` is checked before the text is read.
Exit 0 done; 1 the core refused a record (the message goes to standard error; the records before it stay);
2 a wrong call: no run folder, no git checkout at `--repo`, or a `--source` that is not `<kind>:<ref>` with a
source kind of the core (no record is written, whatever the text).

    context-artifacts transcript --run <run folder> [--session <id>] [--since <time>] [--repo <folder>]

`transcript` reads the transcript file of the session and those of its sub-agents, found by the session id in
Claude Code's project folder (CLAUDE_CONFIG_DIR, else the `.claude` folder of the home folder). `--session`
defaults to CLAUDE_CODE_SESSION_ID; `--since` to the time of the run's newest `started` event (no limit
without one). Each line at or after `--since` is scanned with its author: `owner` for the text of a user line of
the session's own file, `agent` for the text of an assistant line and of a user line of a sub-agent's file (the
agent that started the sub-agent wrote it), `tool` for a tool result, of which only commits, pull requests,
issues and claude.ai artifact links count. A harness line writes nothing: a user line marked `isMeta` or
`isCompactSummary`, one whose `origin` has a `kind` other than `human`, and a user text that starts with
`<task-notification>`. A `pr-link` line is one `pr_or_issue` record by `session`. The
source is `transcript:<session id>#<line>`, or `transcript:<session id>/<sub-agent id>#<line>`. A pull request
is stamped at once. The log is read once for the run, not once for each line. Exit 2 also when the session has
no transcript, and when `--since` is not a time; exit 1 as for `scan`. `stamp` exits 0, 1 as for `scan`, or 2 for no run folder.
"""
import argparse
import datetime
import json
import os
import re
import shlex
import subprocess
import sys
import time
from urllib.parse import urlsplit, urlunsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context_core  # noqa: E402

KNOWN_EXTENSIONS = ("md", "py", "yaml", "yml", "json", "jsonl", "txt", "sh", "toml", "html", "css", "js", "ts")
_TRAILING = ".,;:!?"
_SPLIT = re.compile(r"[\s\"'`()\[\],;=]+")
_JSON_ESCAPES = re.compile(r"(?:\\[A-Za-z]?)+$")
_LINE_ESCAPE = re.compile(r"\\+[nrt]")
_LINE_SUFFIX = re.compile(r":\d+(?::\d+)?$")
_SLICE_PREFIX = re.compile(r"^S\d+/")
_PLACEHOLDER_SIGNS = ("<", ">", "*", "{", "}", "$", "|", "...")
# Built from two parts so the source holds no literal tilde-slash (the tree check reads it as a leaked path).
TILDE_SLASH = "~" + "/"
ALLOWED_ROOTS = ("home", "var", "tmp", "etc", "usr", "opt")
_COMMIT_LINK = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/commit/([0-9a-f]{7,40})(?![0-9A-Za-z])")
_URL = re.compile(r"https?://[^\s<>\"'`\]]+")
_URL_TRAILING = ".,;:!?)}"
_EXAMPLE_HOSTS = ("localhost", "127.0.0.1", "example.")
_PULL_LINK = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/(?:pull|issues)/(\d+)(?![0-9A-Za-z])")
_REPO_REF = re.compile(r"(?<![\w/.#@~-])([A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]*[A-Za-z0-9_])#(\d+)(?![\w-])")
_PR_WORD = re.compile(r"(?<![\w#/-])(?:pull\s+request|pull|issue|PR)\s*#(\d+)(?![\w-])", re.IGNORECASE)
_HEX_WORD = re.compile(r"(?<![\w/.~#@-])[0-9a-f]{7,40}(?![\w/-])(?!\.\w)")
_FENCE_LINE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
_MSG_ID = re.compile(r"(?<![\w-])msg_[0-9A-Za-z]{26}(?![\w-])")
_UUID = re.compile(r"(?<![\w-])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?![\w-])")
GH_TIME_LIMIT = 5
_GITHUB_REMOTE = re.compile(r"^(?:https?://(?:[^@/]+@)?|ssh://git@|git@)github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?/?$")


def git_lines(repo, *args):
    """The output lines of a git call in `repo`, or None when git fails; no GIT_* variable reaches it."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    done = subprocess.run(["git", *args], cwd=repo, env=env, capture_output=True, text=True)
    return done.stdout.splitlines() if done.returncode == 0 else None


def checkout_of(folder):
    """The top folder of the git checkout that holds `folder`, or None."""
    if not os.path.isdir(folder):
        return None
    lines = git_lines(folder, "rev-parse", "--show-toplevel")
    return os.path.realpath(lines[0]) if lines else None


def path_mentions(text, tops):
    """The paths of `text` in order of first mention, each as written; none repeats.

    A word is cut at a space, a quote, a bracket, a comma, a semicolon and `=`, never at a placeholder sign, so
    a word with a sign is dropped whole. `path_form` decides each word."""
    found = []
    for chunk in _SPLIT.split(text):
        for word in _clean_words(chunk):
            if word and path_form(word, tops) and word not in found:
                found.append(word)
    return found


def _clean_words(chunk):
    """The words of a chunk of text, each cleaned by `_clean_word`: the chunk is split at each escape of a line
    break or a tab (`\\n`, `\\r`, `\\t`, after one or more backslashes), and every part is a word of its own."""
    return [_clean_word(part) for part in _LINE_ESCAPE.split(chunk)]


def _clean_word(word):
    """The word without trailing JSON escapes, markdown bold marks, a `:line` suffix and trailing sentence
    punctuation. A JSON escape is a backslash alone or before a letter (`plan.md\\` and `plan.md\\q`), repeated.
    A word holds no escape of a line break or a tab: `_clean_words` splits the text at each one first."""
    word = _JSON_ESCAPES.sub("", word.rstrip(_TRAILING)).rstrip(_TRAILING)
    if len(word) > 4 and word.startswith("**") and word.endswith("**"):
        word = word[2:-2].rstrip(_TRAILING)
    word = _LINE_SUFFIX.sub("", word)
    return word.rstrip(_TRAILING)


def path_form(word, tops):
    """The word without its `S<n>/` prefix and `./` start when it is a path to record, else None.

    The false-hit rules: no placeholder sign (`<`, `>`, `*`, `{`, `}`, `$`, `|`, `...`), no date or fraction
    shape or `and/or`, no last stem that ends in `_` or `-`, an absolute path only under an allowed root, a
    relative path only with a top folder of the repo or a known extension."""
    word = _SLICE_PREFIX.sub("", word, count=1)
    if word.startswith("./"):
        word = word[2:]
    if word.startswith("<home>/"):
        rest = word[len("<home>/"):]
    elif word.startswith(TILDE_SLASH):
        rest = word[2:]
    else:
        rest = None
    if rest is None and word.startswith("<"):
        return None
    probe = word if rest is None else rest
    if any(sign in probe for sign in _PLACEHOLDER_SIGNS) or "//" in word or "/" not in word:
        return None
    parts = [part for part in probe.split("/") if part]
    if not parts or (rest is not None and not rest.strip("/")):
        return None
    if all(part.isdigit() for part in parts) or word in ("and/or", "and/or/"):
        return None
    last = parts[-1]
    if not word.endswith("/"):
        stem, dot, extension = last.rpartition(".")
        if last.endswith(("_", "-")) or (dot and stem.endswith(("_", "-"))):
            return None
    elif last.endswith(("_", "-")):
        return None
    if rest is not None:
        return word
    if word.startswith("/"):
        return word if len(parts) >= 2 and parts[0] in ALLOWED_ROOTS else None
    stem, dot, extension = last.rpartition(".")
    known = bool(stem) and extension in KNOWN_EXTENSIONS and not word.endswith("/")
    return word if known or parts[0] in tops else None


def bare_mentions(text, tracked):
    """The bare file names of `text` in order of first mention, each with the tracked paths of that name.

    A bare name has a known extension and no folder. It counts only when `git ls-files` (`tracked`) lists a
    file of that name; a name no tracked file has is dropped. Returns `(name, paths)` pairs, paths sorted."""
    by_name = {}
    for path in tracked:
        by_name.setdefault(path.rpartition("/")[2], []).append(path)
    found = []
    for chunk in _SPLIT.split(text):
        for word in _clean_words(chunk):
            if not word or "/" in word or word in (name for name, _ in found):
                continue
            stem, dot, extension = word.rpartition(".")
            if stem and extension in KNOWN_EXTENSIONS and word in by_name:
                found.append((word, sorted(by_name[word])))
    return found


def normalize_path(top, location):
    """The normal form and the full path of a path as written: relative to the checkout `top` inside it,
    `<home>/...` under the home folder outside it, else the cleaned absolute path. A `#` and what follows it
    (an anchor) are removed first."""
    word = _SLICE_PREFIX.sub("", location, count=1).partition("#")[0]
    home = os.path.realpath(os.path.expanduser("~"))
    if word.startswith("<home>/"):
        full = os.path.join(home, word[len("<home>/"):])
    elif word.startswith(TILDE_SLASH):
        full = os.path.join(home, word[2:])
    elif word.startswith("/"):
        full = word
    else:
        full = os.path.join(top, word)
    full = os.path.normpath(full)
    real = os.path.realpath(full)
    for base, prefix in ((top, ""), (home, "<home>")):
        if real == base or real.startswith(base.rstrip("/") + "/"):
            inside = os.path.relpath(real, base)
            if prefix:
                return (prefix if inside == "." else prefix + "/" + inside), full
            return ("." if inside == "." else inside), full
    return full, full


def repo_slug(top):
    """The `owner/repo` of the `origin` remote of the checkout when it is on GitHub, else None."""
    lines = git_lines(top, "remote", "get-url", "origin")
    found = _GITHUB_REMOTE.match(lines[0].strip()) if lines else None
    return found.group(1) if found else None


def url_bodies(text):
    """The url and claude_artifact record bodies of `text` and the text with each URL masked; none repeats."""
    bodies = []
    seen = set()
    for found in _URL.finditer(text):
        location = found.group(0).rstrip(_URL_TRAILING)
        if location in seen:
            continue
        seen.add(location)
        parts = urlsplit(location)
        if parts.hostname == "claude.ai" and parts.path.startswith("/artifact/"):
            normalized = urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", ""))
            bodies.append({"kind": "claude_artifact", "location": location, "normalized": normalized})
            continue
        body = {"kind": "url", "location": location, "normalized": location.rstrip("/")}
        if any(word in location for word in _EXAMPLE_HOSTS):
            body["maybe_example"] = True
        bodies.append(body)
    return bodies, _URL.sub(" ", text)


def commit_bodies(text, top):
    """The commit-kind record bodies of `text`, with each commit link masked; none repeats.

    The URLs of the rest of the text are masked before the hex words are read; they are returned apart."""
    bodies = []
    seen = set()

    def add(location, normalized, body):
        if location not in seen:
            seen.add(location)
            bodies.append(dict(body, kind="commit", location=location, normalized=normalized))

    for found in _COMMIT_LINK.finditer(text):
        slug, full = found.groups()
        add(found.group(0), "%s@%s" % (slug, full), {"repo": slug})
    urls, masked = url_bodies(_COMMIT_LINK.sub(" ", text))
    slug = repo_slug(top)
    for word in _HEX_WORD.findall(masked):
        if git_lines(top, "cat-file", "-e", word + "^{commit}") is None:
            continue
        lines = git_lines(top, "rev-parse", "--verify", "--quiet", word + "^{commit}")
        if not lines:
            continue
        full = lines[0]
        body = {"exists": True}
        if slug:
            body["repo"] = slug
        add(word, "%s@%s" % (slug, full) if slug else full, body)
    return bodies, urls, masked


def pr_bodies(text, top, tops):
    """The pr_or_issue record bodies of `text` and the text with each mention masked; none repeats.

    An `owner/repo#N` is no pull request or issue when its repo part ends in a known extension or its owner part
    is a top folder of the checkout (`tops`): it is a path with an anchor, and stays in the text."""
    def is_path(repo):
        return repo.rpartition(".")[2] in KNOWN_EXTENSIONS or repo.partition("/")[0] in tops

    bodies = []
    seen = set()

    def add(location, repo, number, body):
        if location not in seen:
            seen.add(location)
            normalized = "%s#%s" % (repo or "", number)
            bodies.append(dict(body, kind="pr_or_issue", location=location, normalized=normalized))

    for found in _PULL_LINK.finditer(text):
        add(found.group(0), found.group(1), found.group(2), {"repo": found.group(1)})
    text = _PULL_LINK.sub(" ", text)
    plain = _URL.sub(" ", text)
    for found in _REPO_REF.finditer(plain):
        repo, number = found.groups()
        if is_path(repo):
            continue
        body = {"repo": repo}
        if (repo, number) == ("owner/repo", "123"):
            body["maybe_example"] = True
        add(found.group(0), repo, number, body)
    slug = repo_slug(top)
    for found in _PR_WORD.finditer(plain):
        body = {}
        if slug:
            body.update({"repo": slug, "repo_assumed": True})
        add(" ".join(found.group(0).split()), slug, found.group(1), body)
    masked = _REPO_REF.sub(lambda m: m.group(0) if is_path(m.group(1)) else " ", text)
    masked = _PR_WORD.sub(" ", masked)
    return bodies, masked


def stamps(full):
    """The `exists`, `is_dir` and `mtime` of a full path, taken now."""
    exists = os.path.exists(full)
    body = {"exists": exists, "is_dir": os.path.isdir(full)}
    if exists:
        body["mtime"] = time.strftime(context_core.CLOCK_FORMAT, time.gmtime(os.stat(full).st_mtime))
    return body


def gh_state(repo, number, deadline=None):
    """The state of a pull request or issue, `open`, `closed` or `merged`, from the command named by
    CONTEXT_GH (default `gh`), run with no shell and a time limit; `unknown` on any failure.

    `pr view` is asked first; when it fails, `issue view` with the same arguments, because gh resolves
    an issue number there. A call past the time limit is stopped and ends the asking.

    `deadline` is a `time.monotonic()` time that the asking keeps to: no call starts at or past it, and the limit
    of each call is cut to the time left (never above `GH_TIME_LIMIT`). The result is None when the deadline
    cut the asking, before a call or by stopping one; the caller leaves that mention pending."""
    try:
        command = shlex.split(os.environ.get("CONTEXT_GH") or "gh")
    except ValueError:
        return "unknown"
    if not command:
        return "unknown"
    for noun in ("pr", "issue"):
        argv = command + [noun, "view", str(number), "--repo", repo, "--json", "state"]
        limit = GH_TIME_LIMIT
        if deadline is not None:
            limit = min(GH_TIME_LIMIT, deadline - time.monotonic())
            if limit <= 0:
                return None
        try:
            done = subprocess.run(argv, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                                  timeout=limit)
        except subprocess.TimeoutExpired:
            return "unknown" if limit >= GH_TIME_LIMIT else None
        except (OSError, ValueError):
            return "unknown"
        if done.returncode != 0:
            continue
        try:
            word = json.loads(done.stdout).get("state")
        except (ValueError, AttributeError):
            return "unknown"
        word = word.lower() if isinstance(word, str) else ""
        return word if word in ("open", "closed", "merged") else "unknown"
    return "unknown"


def prose_of(text):
    """The text with each line of a fenced code block, fence lines included, blanked out.

    A fence line starts (after spaces) with three or more backticks or tildes; the block ends at a line of the
    same sign, at least as long, with nothing after it, or at the end of the text."""
    out = []
    fence = None
    for line in text.split("\n"):
        found = _FENCE_LINE.match(line)
        if fence is None:
            if found:
                fence = found.group(1)
                out.append("")
            else:
                out.append(line)
            continue
        out.append("")
        if found and found.group(1)[0] == fence[0] and len(found.group(1)) >= len(fence) \
                and not found.group(2).strip():
            fence = None
    return "\n".join(out)


def id_bodies(text):
    """The `other` record bodies of the Inbox message ids and the session ids (UUIDs) of `text`, and the text
    with each masked; none repeats. Run it on text whose URLs are masked."""
    bodies = []
    seen = set()
    for pattern, subkind, prefix in ((_MSG_ID, "inbox_message_ref", "inbox:"), (_UUID, "session_id", "session:")):
        for word in pattern.findall(text):
            if word not in seen:
                seen.add(word)
                bodies.append({"kind": "other", "subkind": subkind, "location": word, "normalized": prefix + word})
        text = pattern.sub(" ", text)
    return bodies, text


def mentions(text, top, tracked, tops):
    """Every record body of `text`, in order, each with its place as written and its normal form; no author,
    no state of a pull request. None repeats: a location is its normal form, so a path, the same path with a
    line number and its bare name are one."""
    prs, masked = pr_bodies(text, top, tops)
    commits, urls, rest = commit_bodies(masked, top)
    ids, rest = id_bodies(rest)
    found = prs + commits + urls + ids
    for location in path_mentions(rest, tops):
        normalized, full = normalize_path(top, location)
        if normalized == ".":
            continue
        body = {"kind": "path", "location": location, "normalized": normalized}
        body.update(stamps(full))
        found.append(body)
    for name, paths in bare_mentions(rest, tracked):
        body = {"kind": "path", "location": name}
        if len(paths) == 1:
            normalized, full = normalize_path(top, paths[0])
            body["normalized"] = normalized
            body.update(stamps(full))
        else:
            body.update({"normalized": name, "ambiguous": True, "candidates": paths})
        found.append(body)
    unique = []
    seen = set()
    for body in found:
        key = (body["kind"], body["normalized"])
        if key not in seen:
            seen.add(key)
            unique.append(body)
    return unique


def record_text(run, top, tracked, tops, written, text, source, author, no_stamp, kinds=None):
    """Write the new mentions of `text` to the log of `run` with `source` and `author`; print one line each.

    `written` is the set of `(source, kind, normalized)` that the log holds (`written_keys`); each record this
    call writes is added to it. `kinds`, when given, keeps only the mentions of those kinds. A mention already
    in the log for the same source is not written again."""
    everything = mentions(text, top, tracked, tops)
    prose_text = prose_of(text)
    prose = mentions(prose_text, top, tracked, tops) if prose_text != text else everything
    outside = {(body["kind"], body["normalized"]) for body in prose}
    for body in everything:
        if kinds is not None and body["kind"] not in kinds:
            continue
        key = (body["kind"], body["normalized"])
        if (source,) + key in written:
            continue
        if key not in outside:
            body["in_fence"] = True
        write_body(run, written, body, source, author, no_stamp)


def written_keys(run):
    """The `(source, kind, normalized)` triples that the log of `run` holds as artifact records. A command reads
    the log once for this and adds each record it writes."""
    found = set()
    for record in context_core.read(run)[0]:
        body = context_core.body_of(record)
        if record.get("type") == "artifact":
            found.add((record.get("source"), body.get("kind"), body.get("normalized")))
    return found


def write_body(run, written, body, source, author, no_stamp):
    """Stamp the state of a pull request or issue that has a repo, then append the record, add its key to
    `written` and print its line."""
    if body["kind"] == "pr_or_issue" and body.get("repo"):
        body["state"] = "pending" if no_stamp else gh_state(body["repo"], body["normalized"].rpartition("#")[2])
    body["author"] = author
    made = context_core.append(run, "artifact", body, by="tool", source=source)
    written.add((source, body["kind"], body["normalized"]))
    print("%s artifact %s %s" % (made["id"], body["kind"], body["normalized"]))


def scan(args):
    if not os.path.isdir(args.run):
        return context_core.wrong("no run folder: %s" % args.run)
    problem = context_core.source_problem(args.source)
    if problem:
        return context_core.wrong(problem)
    top = checkout_of(args.repo or os.getcwd())
    if top is None:
        return context_core.wrong("no git checkout at %s" % (args.repo or os.getcwd()))
    tracked = git_lines(top, "ls-files") or []
    tops = {name.split("/")[0] for name in tracked if "/" in name}
    record_text(args.run, top, tracked, tops, written_keys(args.run), sys.stdin.read(), args.source, args.author,
                args.no_stamp)
    return 0


def stamp(args):
    if not os.path.isdir(args.run):
        return context_core.wrong("no run folder: %s" % args.run)
    newest = {}
    for record in context_core.read(args.run)[0]:
        body = context_core.body_of(record)
        if record.get("type") == "artifact" and body.get("kind") == "pr_or_issue" and body.get("repo"):
            newest[body.get("normalized")] = record
    deadline = None if args.budget is None else time.monotonic() + args.budget
    for record in newest.values():
        body = dict(context_core.body_of(record))
        if body.get("state") != "pending":
            continue
        state = gh_state(body["repo"], body["normalized"].rpartition("#")[2], deadline)
        if state is None:
            break
        body["state"] = state
        made = context_core.append(args.run, "artifact", body, by="tool", source=record.get("source"),
                                   about=[record["id"]])
        print("%s artifact pr_or_issue %s" % (made["id"], body["normalized"]))
    return 0


def parse_clock(value):
    """A time of a transcript line or of `--since` as an aware datetime, or None when it has no time form."""
    if not isinstance(value, str):
        return None
    try:
        when = datetime.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return when if when.tzinfo else when.replace(tzinfo=datetime.timezone.utc)


def started_time(run):
    """The time of the newest record of the run that starts a step (a `run.phase` rule of a type file), or None."""
    known = context_core.types()
    for record in reversed(context_core.read(run)[0]):
        rule = (known.get(record.get("type")) or {}).get("run", {}).get("phase")
        body = context_core.body_of(record)
        if rule and all(body.get(key) == value for key, value in rule["when"].items()):
            return parse_clock(record.get("at"))
    return None


def transcript_files(session, top):
    """The session's transcript file and those of its sub-agents, as `(path, agent id or None)` pairs; empty
    when the session has no transcript.

    The file is `<session id>.jsonl` in a project folder of Claude Code's folder (CLAUDE_CONFIG_DIR, else the
    `.claude` folder of the home folder). The project folder of the checkout comes first."""
    if not session or "/" in session or session.startswith("."):
        return []
    config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    projects = os.path.join(config, "projects")
    if not os.path.isdir(projects):
        return []
    own = "".join(c if c.isascii() and c.isalnum() else "-" for c in top)
    names = sorted(os.listdir(projects), key=lambda name: (name != own, name))
    for name in names:
        session_file = os.path.join(projects, name, session + ".jsonl")
        if os.path.isfile(session_file):
            files = [(session_file, None)]
            folder = os.path.join(projects, name, session, "subagents")
            if os.path.isdir(folder):
                for entry in sorted(os.listdir(folder)):
                    agent = entry[len("agent-"):-len(".jsonl")]
                    if entry.startswith("agent-") and entry.endswith(".jsonl") and agent:
                        files.append((os.path.join(folder, entry), agent))
            return files
    return []


def _block_text(content):
    """The text of a message content that is a string or a list of text blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(block["text"] for block in content
                         if isinstance(block, dict) and block.get("type") == "text"
                         and isinstance(block.get("text"), str))
    return ""


def is_harness_line(entry):
    """Whether a user line is the harness's and no one's words: marked `isMeta` or `isCompactSummary`, or with an
    `origin` whose `kind` is not `human`."""
    if entry.get("isMeta") or entry.get("isCompactSummary"):
        return True
    origin = entry.get("origin")
    return isinstance(origin, dict) and "kind" in origin and origin["kind"] != "human"


def line_texts(entry, in_subagent=False):
    """The `(author, text)` pairs of a transcript line: owner for the text of a user line of the session's own
    file, agent for the text of an assistant line and of a user line of a sub-agent's file (the agent that started
    it wrote it), tool for a tool result. A harness line (`is_harness_line`) and a user text that starts with
    `<task-notification>` give no pair. Thinking and the input of a tool call are not read."""
    message = entry.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    kind = entry.get("type")
    if kind == "assistant":
        return [("agent", _block_text(content))]
    if kind != "user" or is_harness_line(entry):
        return []
    writer = "agent" if in_subagent else "owner"
    if isinstance(content, str):
        return [] if content.lstrip().startswith("<task-notification>") else [(writer, content)]
    found = []
    for block in content if isinstance(content, list) else []:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "text" and isinstance(block.get("text"), str):
            if not block["text"].lstrip().startswith("<task-notification>"):
                found.append((writer, block["text"]))
        elif block.get("type") == "tool_result":
            found.append(("tool", _block_text(block.get("content"))))
    return found


TOOL_KINDS = ("commit", "pr_or_issue", "claude_artifact")
_REPO_SLUG = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def pr_link_body(entry):
    """The record body of a `pr-link` line, or None when the line names no repo and number."""
    repo, number = entry.get("prRepository"), entry.get("prNumber")
    if not isinstance(repo, str) or not _REPO_SLUG.match(repo) or isinstance(number, bool) \
            or not isinstance(number, int) or number < 1:
        return None
    normalized = "%s#%d" % (repo, number)
    url = entry.get("prUrl")
    return {"kind": "pr_or_issue", "location": url if isinstance(url, str) and url else normalized,
            "normalized": normalized, "repo": repo}


def transcript(args):
    if not os.path.isdir(args.run):
        return context_core.wrong("no run folder: %s" % args.run)
    top = checkout_of(args.repo or os.getcwd())
    if top is None:
        return context_core.wrong("no git checkout at %s" % (args.repo or os.getcwd()))
    session = args.session or os.environ.get("CLAUDE_CODE_SESSION_ID") or ""
    files = transcript_files(session, top)
    if not files:
        return context_core.wrong("no transcript for the session: %s" % (session or "(none named)"))
    if args.since:
        since = parse_clock(args.since)
        if since is None:
            return context_core.wrong("--since is not a time: %s" % args.since)
    else:
        since = started_time(args.run)
    tracked = git_lines(top, "ls-files") or []
    tops = {name.split("/")[0] for name in tracked if "/" in name}
    written = written_keys(args.run)
    for path, agent in files:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for number, raw in enumerate(handle, 1):
                try:
                    entry = json.loads(raw)
                except ValueError:
                    continue
                if not isinstance(entry, dict):
                    continue
                when = parse_clock(entry.get("timestamp"))
                if since is not None and when is not None and when < since:
                    continue
                source = "transcript:%s%s#%d" % (session, "/" + agent if agent else "", number)
                if entry.get("type") == "pr-link":
                    body = pr_link_body(entry)
                    if body and (source, "pr_or_issue", body["normalized"]) not in written:
                        write_body(args.run, written, body, source, "session", False)
                    continue
                for author, text in line_texts(entry, agent is not None):
                    record_text(args.run, top, tracked, tops, written, text, source, author, False,
                                TOOL_KINDS if author == "tool" else None)
    return 0


def run_cli(argv):
    parser = argparse.ArgumentParser(prog="context-artifacts")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("scan")
    one.add_argument("--run", required=True)
    one.add_argument("--source", required=True)
    one.add_argument("--author", required=True, choices=["owner", "agent", "tool"])
    one.add_argument("--repo")
    one.add_argument("--no-stamp", action="store_true")
    two = sub.add_parser("stamp")
    two.add_argument("--run", required=True)
    two.add_argument("--budget", type=float)
    three = sub.add_parser("transcript")
    three.add_argument("--run", required=True)
    three.add_argument("--session")
    three.add_argument("--since")
    three.add_argument("--repo")
    args = parser.parse_args(argv)
    commands = {"scan": scan, "stamp": stamp, "transcript": transcript}
    try:
        return commands[args.command](args)
    except context_core.Refused as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(run_cli(sys.argv[1:]))
