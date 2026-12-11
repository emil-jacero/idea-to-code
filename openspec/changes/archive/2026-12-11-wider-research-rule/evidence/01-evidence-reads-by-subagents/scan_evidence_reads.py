"""Do the sub-agents of build and verify open the evidence of a change?

Scans the sub-agent transcripts under <home>/.claude/projects and prints
counts. It names no repo but idea-to-code, quotes no transcript text, and
writes <home> for the home folder.

Run:    python3 -I scan_evidence_reads.py --out raw-output.txt
Debug:  python3 -I scan_evidence_reads.py --debug     (local detail on stdout: names of other
        repos and their changes, paths, and with --cmds, --briefs or --report-lines also
        transcript text; never keep it. --agent <id> prints the evidence calls of one sub-agent.)

The only git commands it runs are read-only: rev-parse, worktree list, log.
"""
import collections
import datetime
import glob
import json
import os
import re
import subprocess
import sys

HOME = os.path.expanduser("~")
ROOT = os.path.join(HOME, ".claude", "projects")
DEBUG = "--debug" in sys.argv
OWN_REPO = "idea-to-code"
HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_FIRST_DAY = "2026-11-24"      # the day of commit 361b04a, the first of idea-to-code

TEST_MARK = "You write the tests for"
CODE_MARK = "You write the production code for"
REVIEW_MARKS = ("baseline smell", "documented standard")
SMELLS = ("Mysterious Name", "Feature Envy", "Data Clumps", "Shotgun Surgery", "Middle Man")
ROLES = ["test writer", "code writer", "code review"]

NAME = r"[A-Za-z0-9][A-Za-z0-9._-]*"
CHANGE_IN_BRIEF = re.compile(r"OpenSpec change\s+`?(" + NAME + r")`?")
ROOT_IN_BRIEF = re.compile(r"root at\s+`([^`]+)`")
CHANGE_PATH = re.compile(r"openspec/changes/(?!archive/)(" + NAME + r")/")
ARCHIVE_PATH = re.compile(r"openspec/changes/archive/\d{4}-\d{2}-\d{2}-(" + NAME + r")/")
EV_OF_CHANGE = re.compile(
    r"openspec/changes/(?:archive/\d{4}-\d{2}-\d{2}-)?(" + NAME + r")/evidence(?:/|$)")
EV_COMPONENT = re.compile(r"(^|/)evidence(/|$)")
EV_ITEM = re.compile(r"(?<![\w-])evidence/(\d{2}-[\w.-]*\w|[\w-]+\.\w+)")

LIST_VERBS = {"ls", "find", "tree", "stat", "test", "[", "[[", "du", "fd", "file", "dir", "wc"}
READ_VERBS = {"cat", "head", "tail", "sed", "awk", "less", "more", "diff", "bat", "cut",
              "jq", "yq", "nl", "xxd", "strings", "sort", "cmp"}
SEARCH_VERBS = {"grep", "egrep", "fgrep", "rg"}
RUN_VERBS = {"python", "python3", "bash", "sh", "node", "go", "cue", "pytest", "make",
             "deno", "bun", "npx", "uv", "ruby", "cargo"}
COPY_VERBS = {"cp", "rsync", "install"}
WRITE_VERBS = {"mv", "rm", "mkdir", "touch", "tee", "chmod"}
QUIET_VERBS = {"cd", "echo", "printf", "true", "pwd", "uniq", "tr", "done", "fi", "set", "export"}
SKIP_WORDS = {"do", "then", "else", "sudo", "time", "command", "!", "{", "}", "if", "while", "elif"}
OPENED = ("read", "run", "copy")

NOTE_EXT = {".md", ".markdown", ".rst"}
CODE_EXT = {".py", ".sh", ".js", ".mjs", ".ts", ".tsx", ".go", ".rs", ".cue", ".rb",
            ".java", ".c", ".sql", ".bats", ".html", ".css"}
DATA_EXT = {".txt", ".json", ".jsonl", ".log", ".yaml", ".yml", ".csv", ".out", ".toml"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}


# ---------------------------------------------------------------- helpers

def to_utc(ts):
    try:
        d = datetime.datetime.fromisoformat((ts or "").replace("Z", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=datetime.timezone.utc)
        return d.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    except Exception:
        return ts or ""


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        out = []
        for b in content:
            if isinstance(b, dict):
                if b.get("type") == "text":
                    out.append(b.get("text") or "")
                elif b.get("type") == "tool_result":
                    out.append(text_of(b.get("content")))
            elif isinstance(b, str):
                out.append(b)
        return "\n".join(out)
    return ""


def git(args, cwd):
    try:
        return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                              timeout=60).stdout
    except Exception:
        return ""


def file_kind(path):
    base = os.path.basename(path.rstrip("/"))
    ext = os.path.splitext(base)[1].lower()
    if base.lower() in ("readme.md", "findings.md"):
        return "note (README or findings)"
    if ext in NOTE_EXT:
        return "note (other .md)"
    if ext in CODE_EXT:
        return "check or prototype code"
    if ext in DATA_EXT:
        return "data or output"
    if ext in IMAGE_EXT:
        return "image"
    return "folder, glob or other"


# ---------------------------------------------------------------- transcripts

def load(path):
    """One transcript: brief, cwd, times, tool calls in order, results by id, texts."""
    brief = None
    cwd = None
    first_ts = None
    calls = []       # (index, id, name, input)
    results = {}     # id -> (is_error, text)
    texts = []       # assistant text blocks
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if not isinstance(r, dict) or r.get("type") not in ("user", "assistant"):
                continue
            first_ts = first_ts or r.get("timestamp")
            cwd = cwd or r.get("cwd")
            content = (r.get("message") or {}).get("content")
            if r["type"] == "user":
                if brief is None and not r.get("isMeta"):
                    if isinstance(content, str) or (
                        isinstance(content, list)
                        and any(isinstance(b, dict) and b.get("type") == "text" for b in content)
                    ):
                        brief = text_of(content)
                if isinstance(content, list):
                    for b in content:
                        if isinstance(b, dict) and b.get("type") == "tool_result":
                            results[b.get("tool_use_id")] = (
                                bool(b.get("is_error")), text_of(b.get("content")))
            elif isinstance(content, list):
                for b in content:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "tool_use":
                        calls.append((len(calls), b.get("id"), b.get("name"), b.get("input") or {}))
                        if b.get("name") == "SubagentHandback":
                            texts.append(str((b.get("input") or {}).get("message") or ""))
                    elif b.get("type") == "text":
                        texts.append(b.get("text") or "")
    return {"brief": brief or "", "cwd": cwd, "first_ts": first_ts,
            "calls": calls, "results": results, "texts": texts}


def role_of(brief):
    head = brief.lstrip()
    if head.startswith("[Workflow harness"):
        # a workflow script puts a fixed note before the task text
        at = [i for i in (head.find(TEST_MARK), head.find(CODE_MARK)) if 0 <= i < 700]
        if at:
            head = head[min(at):]
    if head.startswith(TEST_MARK):
        return "test writer"
    if head.startswith(CODE_MARK):
        return "code writer"
    if any(m in brief for m in REVIEW_MARKS):
        # Research briefs quote the two markers too (the brief of this scan does), and so
        # do reviewers of another axis. The prompt of the code-review skill always carries
        # the smell baseline pasted in full.
        if sum(1 for s in SMELLS if s in brief) >= 3:
            return "code review"
        return "marker only"
    if TEST_MARK in brief or CODE_MARK in brief:
        return "loose marker"
    return None


# ---------------------------------------------------------------- repos on disk

_repo_cache = {}
REGISTRY = {}     # main root -> set of work trees


def repo_of(path):
    """(main root, [work trees]) of an existing folder inside a git repo, else None."""
    if not path or not os.path.isdir(path):
        return None
    if path in _repo_cache:
        return _repo_cache[path]
    common = git(["rev-parse", "--path-format=absolute", "--git-common-dir"], path).strip()
    info = None
    if common:
        main = os.path.dirname(common) if os.path.basename(common) == ".git" else common
        trees = [l[len("worktree "):] for l in git(["worktree", "list", "--porcelain"], path).splitlines()
                 if l.startswith("worktree ")]
        info = (os.path.realpath(main), sorted({os.path.realpath(t) for t in trees if os.path.isdir(t)}))
        REGISTRY.setdefault(info[0], set()).update(info[1])
    _repo_cache[path] = info
    return info


def is_scratch(cwd):
    return bool(cwd) and ("/.cache/" in cwd or cwd.startswith("/tmp/"))


def is_own(cwd):
    return bool(cwd) and any(p in (OWN_REPO, OWN_REPO + ".wt") for p in cwd.split("/"))


def change_dirs(trees, change, extra=()):
    """Folders of a change on disk today: live or archived, in each work tree."""
    out = []
    for t in list(trees) + list(extra):
        for pre in ("", "*/"):
            out += glob.glob(os.path.join(t, pre + "openspec/changes", change))
            out += glob.glob(os.path.join(t, pre + "openspec/changes/archive", "*-" + change))
    return sorted({os.path.realpath(d) for d in out if os.path.isdir(d)})


_commit_cache = {}


def evidence_first_commit(mains, change):
    """Author time of the first commit, on any ref, with a file in the change's evidence."""
    best = None
    for m in mains:
        key = (m, change)
        if key not in _commit_cache:
            run_in = HERE if os.path.basename(m) == OWN_REPO else m   # same object store
            out = git(["log", "--all", "--format=%aI", "--",
                       ":(top,glob)**/openspec/changes/%s/evidence/**" % change,
                       ":(top,glob)**/openspec/changes/archive/*-%s/evidence/**" % change], run_in).split()
            _commit_cache[key] = min((to_utc(x) for x in out), default=None)
        d = _commit_cache[key]
        if d and (best is None or d < best):
            best = d
    return best


def parent_scan(parent_path, change, before_ts):
    """Before the sub-agent starts: does the parent session name a file in the change's
    evidence folder, and which change does it name most in its last 400 records?"""
    if not os.path.exists(parent_path):
        return None, None
    needle = re.compile(r"openspec/changes/%s/evidence/\w" % re.escape(change)) if change else None
    seen = False
    window = collections.deque(maxlen=400)
    cut = to_utc(before_ts) if before_ts else None
    with open(parent_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = re.search(r'"timestamp":"([^"]+)"', line)
            if m and cut and to_utc(m.group(1)) > cut:
                break
            if '"type":"assistant"' not in line and '"type":"user"' not in line:
                continue
            if needle and needle.search(line):
                seen = True
            window.append(CHANGE_PATH.findall(line))
    cnt = collections.Counter(n for names in window for n in names)
    return seen, (cnt.most_common(1)[0][0] if cnt else None)


# ---------------------------------------------------------------- shell commands

HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1")


def cut_heredocs(cmd):
    """The command with each heredoc body replaced by a marker word, and the bodies."""
    bodies = []
    out = []
    lines = cmd.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        m = HEREDOC.search(line)
        if not m:
            out.append(line)
            i += 1
            continue
        delim = m.group(2)
        j = i + 1
        body = []
        while j < len(lines) and lines[j].strip() != delim:
            body.append(lines[j])
            j += 1
        bodies.append("\n".join(body))
        out.append(line[:m.start()] + " __HEREDOC%d__ " % (len(bodies) - 1) + line[m.end():])
        i = j + 1
    return "\n".join(out), bodies


def lex(cmd):
    """Simple commands of a shell text: (words, piped from the one before).

    Quotes are honoured, so a `|` or `;` inside a pattern splits nothing.
    The text of each $(...) and `...` is lexed as commands of its own.
    """
    cmds = []
    words, cur = [], []
    has = False
    piped = False
    next_piped = False
    subs = []
    i, n = 0, len(cmd)

    def end_word():
        nonlocal cur, has
        if has:
            words.append("".join(cur))
        cur, has = [], False

    def end_cmd(pipe=False):
        nonlocal words, piped, next_piped
        end_word()
        if words:
            cmds.append((words, piped))
        words = []
        piped = pipe

    def substitution(start):
        depth, j = 0, start
        while j < n:
            if cmd[j] == "(":
                depth += 1
            elif cmd[j] == ")":
                depth -= 1
                if depth == 0:
                    return j
            j += 1
        return n - 1

    q = None
    while i < n:
        c = cmd[i]
        nxt = cmd[i + 1] if i + 1 < n else ""
        if q == "'":
            if c == "'":
                q = None
            else:
                cur.append(c)
        elif q == '"':
            if c == '"':
                q = None
            elif c == "\\" and nxt:
                cur.append(c + nxt)
                i += 1
            elif c == "$" and nxt == "(":
                j = substitution(i + 1)
                subs.append(cmd[i + 2:j])
                cur.append("$()")
                i = j
            else:
                cur.append(c)
        elif c in "'\"":
            q = c
            has = True
        elif c == "\\" and nxt:
            cur.append(nxt)
            has = True
            i += 1
        elif c == "$" and nxt == "(":
            j = substitution(i + 1)
            subs.append(cmd[i + 2:j])
            cur.append("$()")
            has = True
            i = j
        elif c == "`":
            j = cmd.find("`", i + 1)
            j = j if j > 0 else n - 1
            subs.append(cmd[i + 1:j])
            cur.append("$()")
            has = True
            i = j
        elif c in " \t":
            end_word()
        elif c in "\n;":
            end_cmd()
        elif c == "&" and nxt == "&":
            end_cmd()
            i += 1
        elif c == "|" and nxt == "|":
            end_cmd()
            i += 1
        elif c == "|":
            end_cmd(pipe=True)
        elif c == "&" and (cur[-1:] == [">"] or (words and words[-1] in (">", ">>") and not has)):
            cur.append(c)
        elif c == "&":
            end_cmd()
        elif c in "()":
            end_cmd()
        elif c in "<>":
            if cur and all(ch.isdigit() for ch in cur):
                cur, has = [], False          # the 2 of 2>
            end_word()
            if c == ">" and nxt == "&":       # 2>&1
                i += 2
                while i < n and cmd[i].isdigit():
                    i += 1
                continue
            if c == ">" and nxt == ">":
                i += 1
            words.append(">" if c == ">" else "<")
        else:
            cur.append(c)
            has = True
        i += 1
    end_cmd()
    for s in subs:
        cmds += lex(s)
    return cmds


def is_path_word(w):
    return bool(EV_COMPONENT.search(w)) and not re.search(r"[\s|^\\()\[\]+?<>=,;:!#%&]", w.replace("{", "").replace("}", "").replace(",", ""))


def classify_bash(cmd, change):
    """Accesses to an evidence folder in one shell command.

    Returns (accesses, cited, pure): accesses is a list of (kind, where, path);
    cited is the list of evidence paths that stand in text the command writes
    (a heredoc body, inline code); pure says the command prints nothing but
    evidence files.
    """
    text, bodies = cut_heredocs(cmd)
    acc, cited = [], []
    pure = True
    variables = {}
    cdir = ""
    prev = []       # evidence paths of the command before, for xargs

    def expand(w):
        def rep(m):
            return variables.get(m.group(1) or m.group(2), m.group(0))
        return re.sub(r"\$\{(\w+)\}|\$(\w+)", rep, w)

    def full(w):
        w = expand(w)
        if w.startswith("/") or w.startswith("~") or "openspec/changes/" in w or not cdir:
            return w
        return os.path.normpath(os.path.join(cdir, w)) + ("/" if w.endswith("/") else "")

    def where_of(p):
        m = EV_OF_CHANGE.search(p)
        if m:
            return "own change" if (not change or m.group(1) == change) else "other change"
        if ".i2c/runs/" in p:
            return "run folder"
        return "unresolved"

    cmds = lex(text)
    for idx, (words, piped) in enumerate(cmds):
        nxt = cmds[idx + 1] if idx + 1 < len(cmds) else ([], False)
        into_grep = (nxt[1] and nxt[0] and os.path.basename(nxt[0][0]) in SEARCH_VERBS
                     and "-v" not in nxt[0])
        while words and (words[0] in SKIP_WORDS or re.match(r"^\w+=", words[0])):
            m = re.match(r"^(\w+)=(.*)$", words[0])
            if m:
                variables[m.group(1)] = expand(m.group(2))
            words = words[1:]
        if words and words[0] == "timeout":
            words = words[2:]
        if not words:
            continue
        verb = os.path.basename(words[0])
        args = words[1:]
        if verb == "cd":
            if args:
                cdir = full(args[0])
            continue
        if verb == "for" and len(args) >= 3 and args[1] == "in":
            variables[args[0]] = expand(args[2])
            continue
        # redirect targets are written, not read
        written, plain = [], []
        k = 0
        while k < len(args):
            if args[k] == ">" and k + 1 < len(args):
                written.append(args[k + 1])
                k += 2
                continue
            if args[k] == "<":
                k += 1
                continue
            plain.append(args[k])
            k += 1
        heredocs = [bodies[int(m.group(1))] for a in plain for m in [re.match(r"__HEREDOC(\d+)__$", a)] if m]
        plain = [a for a in plain if not a.startswith("__HEREDOC")]
        pos = [a for a in plain if not a.startswith("-")]
        code = ""
        if verb in RUN_VERBS and "-c" in plain:
            code = plain[plain.index("-c") + 1] if plain.index("-c") + 1 < len(plain) else ""
            pos = [a for a in pos if a != code]
        if verb in SEARCH_VERBS or (verb == "git" and "grep" in pos[:1]):
            # the first operand is the pattern, unless -e or -f gave it
            if verb == "git":
                pos = pos[1:]
            if not any(a in ("-e", "-f") or a.startswith("--regexp") for a in plain) and pos:
                pos = pos[1:]
        elif verb in ("sed", "awk") and pos:
            if not any(a in ("-e", "-f") for a in plain):
                pos = pos[1:]
        elif verb in ("find", "fd"):
            first_opt = next((k for k, a in enumerate(plain) if a.startswith("-")), len(plain))
            pos = plain[:first_opt]
        in_ev = bool(EV_COMPONENT.search(cdir))
        paths = []
        for a in pos:
            p = full(a)
            if EV_COMPONENT.search(p) and is_path_word(p):
                paths.append(p)
            elif in_ev and not re.match(r"^\d+$", a):
                paths.append(p)
        wpaths = [full(a) for a in written if EV_COMPONENT.search(full(a))]
        for p in wpaths:
            acc.append(("write", where_of(p), p))
        # text that the command writes or runs inline
        for body in heredocs + ([code] if code else []):
            names = re.findall(r"[\w./${}~-]*(?<![\w-])evidence/[\w./*-]+", body)
            reads = bool(re.search(r"open\(|read_text|json\.load|\.read\(", body))
            for nm in names:
                p = full(nm)
                if verb in RUN_VERBS and reads and where_of(p) == "own change" and re.search(
                        r"(open\(|Path\()\s*['\"]%s" % re.escape(nm), body):
                    acc.append(("read", "own change", p))
                else:
                    cited.append(p)
        if verb == "xargs" and piped and prev and any(a in READ_VERBS | SEARCH_VERBS for a in plain):
            for p in prev:
                acc.append(("read", where_of(p), p))
            prev = []
            continue
        if not paths:
            prev = []
            if verb in READ_VERBS | SEARCH_VERBS and pos and not piped:
                pure = False                      # prints a file that is no evidence
            elif verb not in QUIET_VERBS | READ_VERBS | SEARCH_VERBS | LIST_VERBS:
                pure = False
            continue
        if verb in READ_VERBS | SEARCH_VERBS and len(paths) < len(pos):
            pure = False
        if verb in ("find", "fd") and re.search(r"-exec\s+(cat|head|grep|sed)", " ".join(plain)):
            kind = "read"
        elif verb in LIST_VERBS:
            kind = "list"
        elif verb == "sed" and any(a.startswith("-i") for a in plain):
            kind = "write"
        elif verb in READ_VERBS:
            kind = "read"
        elif verb in SEARCH_VERBS:
            kind = "search"
        elif EV_COMPONENT.search(full(words[0])) or (
                verb in RUN_VERBS and pos and pos[0] != "-" and EV_COMPONENT.search(full(pos[0]))):
            kind = "run"                          # the script itself is in the evidence
        elif verb in RUN_VERBS:
            kind = "other"                        # an argument of a program: read or written, not known
        elif verb in COPY_VERBS:
            kind = "copy" if EV_COMPONENT.search(paths[0]) and len(pos) > 1 and not EV_COMPONENT.search(full(pos[-1])) else "write"
        elif verb in WRITE_VERBS:
            kind = "write"
        elif verb == "git":
            sub = next((a for a in plain if not a.startswith("-")), "")
            kind = {"diff": "read", "show": "read", "blame": "read", "log": "list", "grep": "search",
                    "status": "list", "ls-files": "list", "ls-tree": "list"}.get(sub, "write")
            if kind == "read" and any(a in ("--stat", "--quiet", "--name-only", "--name-status",
                                            "--shortstat", "--numstat") for a in plain):
                kind = "list"
        else:
            kind = "other"
        if EV_COMPONENT.search(full(words[0])) and kind == "run":
            paths = [full(words[0])] + paths
        if kind == "read" and into_grep:
            kind = "search"
        for p in paths:
            acc.append((kind, where_of(p), p))
        prev = paths if kind == "list" else []
    return acc, cited, pure


def strip_numbers(text):
    """Line numbers of a Read result off."""
    return [re.sub(r"^\s*\d+[\t→]", "", l) for l in text.splitlines()]


def long_lines(lines):
    out = set()
    for l in lines:
        s = l.strip()
        if len(s) >= 30 and re.search(r"[A-Za-z]{3}", s):
            out.add(s)
    return out


# ---------------------------------------------------------------- one sub-agent

def scan_agent(path, d, role):
    brief = d["brief"]
    cwd = d["cwd"]
    row = {"role": role, "path": path, "first_ts": d["first_ts"],
           "agent": os.path.basename(path)[len("agent-"):-len(".jsonl")][:8],
           "in_workflow": "/workflows/" in path, "cwd": cwd}
    change, basis = None, None
    m = CHANGE_IN_BRIEF.search(brief)
    if m and role != "code review":
        change, basis = m.group(1).rstrip("."), "the brief names the change"
    if not change:
        names = CHANGE_PATH.findall(brief) + ARCHIVE_PATH.findall(brief)
        if names:
            change, basis = collections.Counter(names).most_common(1)[0][0], "a change path in the prompt"
    parent = path.split("/subagents/")[0] + ".jsonl"
    if not change:
        blob = []
        for _, cid, _, inp in d["calls"]:
            blob.append(json.dumps(inp))
            blob.append(d["results"].get(cid, (False, ""))[1])
        names = CHANGE_PATH.findall("\n".join(blob))
        if names:
            change, basis = (collections.Counter(names).most_common(1)[0][0],
                             "the change path named most in its own tool calls and results")
    if not change:
        _, top = parent_scan(parent, None, d["first_ts"])
        if top:
            change, basis = top, "the change the parent session named most before the start"
    row["change"], row["change_basis"] = change, basis

    m = ROOT_IN_BRIEF.search(brief)
    brief_root = m.group(1) if m else None
    row["scratch"] = is_scratch(cwd)
    row["own"] = (not row["scratch"]) and (is_own(cwd) or is_own(brief_root))
    if row["own"]:
        info = repo_of(HERE)             # the plugin moved once; its repo is where this script is
    else:
        info = repo_of(cwd) or repo_of(brief_root)
        if info and os.path.basename(info[0]) == OWN_REPO:
            row["own"] = True
    row["main"] = info[0] if info else None
    row["_trees"] = info[1] if info else []
    row["_brief_root"] = brief_root
    row["_parent"] = parent
    row["_d"] = d
    return row


def resolve_on_disk(row):
    """Change folder today, evidence in it, first commit of the evidence."""
    change = row["change"]
    d = row["_d"]
    row["change_dirs"] = []
    row["ev_dirs"] = []
    first_commit = None
    if change:
        trees = list(row["_trees"])
        mains = [row["main"]] if row["main"] else []
        if not trees and not row["scratch"]:
            # the folder of the run is gone: look the change up by name in every repo
            # that a transcript worked in
            for main, ts in REGISTRY.items():
                if change_dirs(ts, change):
                    trees += list(ts)
                    mains.append(main)
            if len(mains) == 1:
                row["main"] = mains[0]
        extra = [p for p in (row["cwd"], row["_brief_root"]) if p and os.path.isdir(p)]
        row["change_dirs"] = change_dirs(trees, change, extra)
        row["ev_dirs"] = [os.path.join(c, "evidence") for c in row["change_dirs"]
                          if os.path.isdir(os.path.join(c, "evidence"))]
        if mains:
            first_commit = evidence_first_commit(mains, change)
    row["ev_items"] = sorted({i for e in row["ev_dirs"] for i in os.listdir(e)})
    row["ev_file_kinds"] = sorted({file_kind(f) for e in row["ev_dirs"] for _, _, fs in os.walk(e) for f in fs})
    row["ev_commit_before_start"] = bool(
        first_commit and d["first_ts"] and first_commit <= to_utc(d["first_ts"]))
    row["ev_commit_known"] = bool(first_commit)
    row["parent_named_ev"] = parent_scan(row["_parent"], change, d["first_ts"])[0] if change else None


def analyse_calls(row):
    d = row["_d"]
    change = row["change"]
    brief = d["brief"]
    items = set(row["ev_items"])
    own_path = re.compile(r"changes/(?:archive/[\d-]+)?%s/evidence" % re.escape(change)) if change else None

    def item_named(text):
        """Text holds a path to a thing inside this change's evidence folder."""
        if own_path and re.search(own_path.pattern + r"/[\w*{]", text):
            return True
        for i in EV_ITEM.findall(text):
            if (i in items) if items else bool(re.match(r"\d{2}-", i)):
                return True
        return False

    def folder_named(text):
        """A line names the change folder and, in the same line, its evidence/ folder."""
        if not change:
            return False
        for line in text.splitlines():
            if "changes/%s/" % change in line and re.search(r"(?<![\w-])evidence/", line):
                return True
        return False

    row["brief_ev"] = "item" if item_named(brief) else ("folder" if folder_named(brief) else "none")
    row["brief_ev_in_inputs_line"] = any(
        re.search(r"(?<![\w-])evidence/", l) for l in brief.splitlines()
        if l.lstrip().startswith("- The change folder"))
    row["brief_skip_word"] = any(
        re.search(r"(?<![\w-])evidence/", l) and re.search(r"\bskip|\bskim|throwaway|throw-away|not review", l, re.I)
        for l in brief.splitlines())

    acc = []            # (call index, kind, where, path, ok)
    design = []         # (call index, text names an evidence item)
    ev_texts = []       # (call index, file kind, long lines) of evidence text the agent got

    def disk_lines(p):
        """Long lines of the evidence files on disk today that the path of a call names."""
        m = re.search(r"evidence/(.+)$", p)
        out = set()
        for e in row["ev_dirs"] if m else []:
            for f in glob.glob(os.path.join(e, m.group(1))):
                if os.path.isfile(f) and os.path.getsize(f) < 2000000:
                    try:
                        out |= long_lines(open(f, encoding="utf-8").read().splitlines())
                    except Exception:
                        pass
        return out

    row["design_links_now"] = False
    for c in row["change_dirs"]:
        try:
            if item_named(open(os.path.join(c, "design.md"), encoding="utf-8").read()):
                row["design_links_now"] = True
        except Exception:
            pass
    mine = set()        # items of the evidence folder that this sub-agent wrote itself
    row["excludes_ev"] = False

    def item_key(p):
        m = re.search(r"evidence/([^/]+)", p)
        return m.group(1) if m else ""

    def add(i, kind, w, p, ok):
        """A read of an item after the sub-agent's own write to it is a read of its own output."""
        if w == "own change":
            if kind == "write":
                mine.add(item_key(p))
            elif item_key(p) in mine:
                w = "own output"
        acc.append((i, kind, w, p, ok))
        return w

    for i, cid, name, inp in d["calls"]:
        err, res = d["results"].get(cid, (False, ""))
        ok = (not err) and cid in d["results"]
        if name in ("Read", "Write", "Edit", "MultiEdit"):
            fp = str(inp.get("file_path") or "")
            if EV_COMPONENT.search(fp) and "/evidence/" in fp:
                m = EV_OF_CHANGE.search(fp)
                w = ("own change" if (not change or m.group(1) == change) else "other change") if m else (
                    "run folder" if ".i2c/runs/" in fp else "unresolved")
                w = add(i, "read" if name == "Read" else "write", w, fp, ok)
                if name == "Read" and ok and w == "own change":
                    ev_texts.append((i, file_kind(fp), long_lines(strip_numbers(res))))
            if name == "Read" and os.path.basename(fp) == "design.md" and "openspec/changes/" in fp:
                design.append((i, item_named(res)))
        elif name == "Grep":
            p = str(inp.get("path") or "")
            g = str(inp.get("glob") or "")
            if EV_COMPONENT.search(p) or "evidence/" in g:
                m = EV_OF_CHANGE.search(p)
                w = ("own change" if (not change or m.group(1) == change) else "other change") if m else "unresolved"
                add(i, "search" if inp.get("output_mode") == "content" else "list", w, p or g, ok)
        elif name == "Glob":
            p = "%s/%s" % (inp.get("path") or "", inp.get("pattern") or "")
            if EV_COMPONENT.search(p):
                m = EV_OF_CHANGE.search(p)
                w = ("own change" if (not change or m.group(1) == change) else "other change") if m else "unresolved"
                add(i, "list", w, p, ok)
        elif name == "Bash":
            cmd = str(inp.get("command") or "")
            a, cited, pure = classify_bash(cmd, change)
            a = [(kind, add(i, kind, where, p, ok), p) for kind, where, p in a]
            if re.search(r":\(exclude\)[^\s'\"]*evidence|:![^\s'\"]*evidence|grep\s+-v[^|;\n]*evidence/", cmd):
                row["excludes_ev"] = True
            own_reads = [x for x in a if x[1] == "own change" and x[0] in ("read", "search")]
            if ok and own_reads:
                got = long_lines(res.splitlines())
                for x in own_reads:
                    # a call that prints other files too: keep the lines that the evidence file holds
                    ev_texts.append((i, file_kind(x[2]), got if pure else got & disk_lines(x[2])))
            if re.search(r"(^|[\s;&|])(cat|head|sed|less|tail|awk)\b[^|;&\n]*design\.md", cmd) and (
                    "openspec/changes/" in cmd):
                design.append((i, item_named(res)))
    row["acc_all"] = acc
    own = [a for a in acc if a[2] == "own change"]
    row["acc"] = own
    kinds = {a[1] for a in own}
    row["state"] = ("read" if kinds & set(OPENED) else "searched only" if "search" in kinds
                    else "listed only" if "list" in kinds else "wrote or other only" if kinds else "no call")
    row["read_ok"] = any(a[1] in OPENED and a[4] for a in own)
    row["ran_check"] = any(a[1] == "run" for a in own)
    row["copied_file"] = any(a[1] == "copy" for a in own)
    row["wrote_into"] = any(a[1] == "write" for a in own)
    row["own_ok"] = any(a[4] for a in own if a[1] != "write")
    row["other_change_ev"] = any(a[2] == "other change" and a[1] in OPENED + ("search",) for a in acc)
    row["unresolved"] = sum(1 for a in acc if a[2] in ("unresolved", "run folder"))
    row["own_output_reads"] = any(a[2] == "own output" for a in acc)
    row["file_kinds"] = sorted({file_kind(a[3]) for a in own if a[1] in OPENED + ("search",)})
    first_ev = min((a[0] for a in own if a[1] != "write"), default=None)
    row["design_read"] = bool(design)
    row["design_names_ev"] = any(x[1] for x in design)
    row["design_first"] = first_ev is not None and any(x[0] < first_ev for x in design)
    row["design_named_first"] = first_ev is not None and any(x[0] < first_ev and x[1] for x in design)

    # the folder or its files named in tool output, with no call on it
    row["ev_in_diff"] = False
    row["ev_seen_in_output"] = False
    row["ev_file_in_output"] = False
    for _, cid, name, inp in d["calls"]:
        res = d["results"].get(cid, (False, ""))[1]
        if not res:
            continue
        if re.search(r"^(diff --git a/|\+\+\+ b/)\S*/evidence/\S", res, re.M):
            row["ev_in_diff"] = True
        if own_path and re.search(own_path.pattern + r"/[\w.-]", res):
            row["ev_file_in_output"] = True       # a path of a file inside: a grep hit, a find, a diff stat
        if (own_path and own_path.search(res)) or (
                name == "Bash" and change and change in str(inp.get("command"))
                and re.search(r"^(d[rwx-]{9}.*\s)?evidence/?$", res, re.M)):
            row["ev_seen_in_output"] = True

    # point 5: what came back in the agent's own writing
    written, written_named = [], []
    first = min((i for i, _, _ in ev_texts), default=None)
    for i, cid, name, inp in d["calls"]:
        new = []
        if name == "Write":
            new = str(inp.get("content") or "").splitlines()
        elif name in ("Edit", "MultiEdit"):
            new = str(inp.get("new_string") or "").splitlines()
            for e in inp.get("edits") or []:
                new += str((e or {}).get("new_string") or "").splitlines()
        elif name == "Bash":
            _, bodies = cut_heredocs(str(inp.get("command") or ""))
            new = [l for b in bodies for l in b.splitlines()]
        if name != "Bash" and "/evidence/" in str(inp.get("file_path") or ""):
            continue                          # text written into the evidence itself
        written_named += new
        if first is not None and i > first:
            written += new
    row["shared_lines"] = 0
    row["shared_kinds"] = []
    if ev_texts:
        seen = collections.defaultdict(set)
        for i, fk, lines in ev_texts:
            seen[fk] |= lines
        w = long_lines(written)
        for fk, ls in sorted(seen.items()):
            n = len(ls & w)
            if n:
                row["shared_lines"] += n
                row["shared_kinds"].append("%s: %d" % (fk, n))
    row["wrote_ev_path"] = item_named("\n".join(written_named))
    row["report_names_ev"] = bool(d["texts"]) and item_named(d["texts"][-1])
    row["any_text_names_ev"] = any(item_named(t) for t in d["texts"])


def had_evidence(row):
    if row["ev_commit_before_start"] or row["parent_named_ev"] or row["own_ok"]:
        return "then"
    if row["ev_dirs"]:
        return "later" if row["ev_commit_known"] else "now"
    if row["change_dirs"]:
        return "no"
    return "not known"


def red_path(a):
    kind, path = a[1], a[3]
    m = re.search(r"evidence(?:/([^/]*))?(?:/(.*))?$", path)
    if not m or not m.group(1):
        tail = "evidence/"
    elif m.group(2):
        tail = "evidence/<item>/<%s>" % file_kind(m.group(2))
    else:
        fk = file_kind(m.group(1))
        tail = "evidence/<item>/" if fk.startswith("folder") else "evidence/<%s>" % fk
    return "%s %s" % (kind, tail)


# ---------------------------------------------------------------- report

STATES = ["read", "searched only", "listed only", "wrote or other only", "no call"]


def tally(xs):
    c = collections.Counter(x["state"] for x in xs)
    return "read a file %3d | searched only %3d | listed only %3d | wrote or other only %3d | no call %3d" % tuple(
        c[s] for s in STATES)


def debug_agent(prefix):
    """Local only: each shell command of one sub-agent that holds the word evidence."""
    for dirpath, _, filenames in os.walk(ROOT):
        for f in filenames:
            if f.startswith("agent-" + prefix) and f.endswith(".jsonl"):
                d = load(os.path.join(dirpath, f))
                m = CHANGE_IN_BRIEF.search(d["brief"])
                names = CHANGE_PATH.findall(json.dumps([c[3] for c in d["calls"]]))
                change = m.group(1) if m else (collections.Counter(names).most_common(1)[0][0] if names else None)
                print("AGENT", f, "change", change, "calls", len(d["calls"]))
                for i, cid, name, inp in d["calls"]:
                    blob = json.dumps(inp)
                    if "evidence" not in blob:
                        continue
                    print("  CALL", i, name, blob[:1500] if name != "Bash" else "")
                    if name == "Bash":
                        print("     CMD:", str(inp.get("command"))[:1500])
                        print("     ->", classify_bash(str(inp.get("command")), change))
                if "--texts" in sys.argv:
                    for t in d["texts"]:
                        print("  TEXT:", t[:3000])


def main():
    if "--agent" in sys.argv:
        debug_agent(sys.argv[sys.argv.index("--agent") + 1])
        return
    if "--out" in sys.argv:
        if DEBUG:
            sys.exit("--out and --debug do not go together: debug detail is not kept")
        sys.stdout = open(sys.argv[sys.argv.index("--out") + 1], "w", encoding="utf-8")
    files = []
    for dirpath, _, filenames in os.walk(ROOT):
        if "/subagents" not in dirpath:
            continue
        files += [os.path.join(dirpath, f) for f in filenames
                  if f.startswith("agent-") and f.endswith(".jsonl")]
    files.sort()
    rows = []
    other = collections.Counter()
    ts_all = []
    for p in files:
        d = load(p)
        if d["first_ts"]:
            ts_all.append(to_utc(d["first_ts"]))
        role = role_of(d["brief"])
        if role in ROLES:
            rows.append(scan_agent(p, d, role))
        else:
            other[role or "no marker"] += 1
    repo_of(HERE)
    for row in rows:
        resolve_on_disk(row)
        analyse_calls(row)
        row["ev"] = had_evidence(row)

    labels = {}
    for row in rows:
        if row["scratch"]:
            row["repo"] = "scratch trial repo"
        elif row["own"] or (row["main"] and os.path.basename(row["main"]) == OWN_REPO):
            row["repo"] = OWN_REPO
        elif row["main"]:
            labels.setdefault(row["main"], "another repo %d" % (len(labels) + 1))
            row["repo"] = labels[row["main"]]
        else:
            row["repo"] = "another repo, folder gone"

    P = print
    by = {r: [x for x in rows if x["role"] == r] for r in ROLES}
    P("# Scan of sub-agent transcripts for evidence reads")
    P("source: <home>/.claude/projects/<project>/<session>/subagents/agent-*.jsonl")
    P("        <home>/.claude/projects/<project>/<session>/subagents/workflows/<wf id>/agent-*.jsonl")
    P("sub-agent transcripts scanned: %d (in a workflows/ folder: %d)" % (
        len(files), sum(1 for f in files if "/workflows/" in f)))
    P("first record times, UTC: %s to %s" % (min(ts_all)[:10], max(ts_all)[:10]))
    P("")
    P("## 1. Roles")
    for r in ROLES:
        P("%-12s %4d   (started by a workflow script: %d; before the day of the plugin's first commit: %d)" % (
            r, len(by[r]), sum(1 for x in by[r] if x["in_workflow"]),
            sum(1 for x in by[r] if to_utc(x["first_ts"])[:10] < PLUGIN_FIRST_DAY)))
    P("total        %4d" % len(rows))
    P("not counted: review marker in the prompt but no pasted smell list (research briefs, reviewers of another axis, trial runners): %d" % other["marker only"])
    P("not counted: writer marker elsewhere in the prompt: %d" % other["loose marker"])
    P("no marker: %d" % other["no marker"])
    P("first record times of the identified ones, UTC: %s to %s" % (
        min(to_utc(x["first_ts"]) for x in rows)[:10], max(to_utc(x["first_ts"]) for x in rows)[:10]))
    P("")
    P("by repo:")
    for repo in sorted({x["repo"] for x in rows}):
        xs = [x for x in rows if x["repo"] == repo]
        P("  %-26s %s   changes: %d" % (
            repo, "  ".join("%s %3d" % (r, sum(1 for x in xs if x["role"] == r)) for r in ROLES),
            len({x["change"] for x in xs if x["change"]})))
    P("  a scratch trial repo is a throw-away repo under <home>/.cache, made to try the flow out: %d distinct folders" % (
        len({re.sub(r"/openspec/.*$", "", x["cwd"] or "") for x in rows if x["scratch"]})))
    P("how the change was found:")
    for k, v in collections.Counter((x["role"], x["change_basis"]) for x in rows).most_common():
        P("  %4d  %s: %s" % (v, k[0], k[1] or "not found"))
    P("")
    P("## 2. The change folder held an evidence/ folder")
    P("then      = a commit before the start, the parent session before the start, or the sub-agent's own successful call shows it")
    P("now       = the change folder on disk today holds one; no time known")
    P("later     = on disk today, but its first commit is after the start and nothing shows it at the start")
    P("no        = the change folder is on disk today (live or archived) and holds none")
    P("not known = the change folder is not on disk today and no transcript shows evidence")
    states = ["then", "now", "later", "no", "not known"]
    for r in ROLES:
        c = collections.Counter(x["ev"] for x in by[r])
        P("%-12s %s   -> counted (then + now): %d" % (
            r, "  ".join("%s %3d" % (s, c[s]) for s in states), c["then"] + c["now"]))
    P("basis of 'then' (one row can have several):")
    for r in ROLES:
        xs = [x for x in by[r] if x["ev"] == "then"]
        P("  %-12s commit before the start %3d | parent named a file in it before the start %3d | own successful call %3d" % (
            r, sum(1 for x in xs if x["ev_commit_before_start"]), sum(1 for x in xs if x["parent_named_ev"]),
            sum(1 for x in xs if x["own_ok"])))
    P("by repo: then / now / later / no / not known")
    for repo in sorted({x["repo"] for x in rows}):
        c = collections.Counter(x["ev"] for x in rows if x["repo"] == repo)
        P("  %-26s %s" % (repo, " / ".join("%3d" % c[s] for s in states)))
    cnt = {r: [x for x in by[r] if x["ev"] in ("then", "now")] for r in ROLES}
    allc = [x for r in ROLES for x in cnt[r]]
    P("counted, by repo:")
    for repo in sorted({x["repo"] for x in allc}):
        xs = [x for x in allc if x["repo"] == repo]
        P("  %-26s %s   changes: %d" % (
            repo, "  ".join("%s %3d" % (r, sum(1 for x in xs if x["role"] == r)) for r in ROLES),
            len({x["change"] for x in xs})))
    P("changes behind the counted ones: %d" % len({(x["repo"], x["change"]) for x in allc}))
    P("kinds of file in those evidence folders today (number of counted sub-agents whose change has the kind):")
    for r in ROLES:
        c = collections.Counter(k for x in cnt[r] for k in x["ev_file_kinds"])
        P("  %-12s %s" % (r, ", ".join("%s %d" % kv for kv in sorted(c.items())) or "none on disk"))
    P("")
    P("## 3. Tool calls on a path inside the change's evidence folder (counted ones only)")
    P("read a file          = the Read tool, or a shell command that prints, runs or copies a file of it")
    P("searched only        = grep or the Grep tool over its text, and no read")
    P("listed only          = ls, find, Glob, a file-name search, and nothing above")
    P("wrote or other only  = only wrote, moved or edited files in it")
    for r in ROLES:
        P("%-12s counted %3d | %s" % (r, len(cnt[r]), tally(cnt[r])))
    P("%-12s counted %3d | %s" % ("total", len(allc), tally(allc)))
    P("read a file, with a successful call: %s" % ", ".join(
        "%s %d" % (r, sum(1 for x in cnt[r] if x["state"] == "read" and x["read_ok"])) for r in ROLES))
    P("by repo:")
    for repo in sorted({x["repo"] for x in allc}):
        for r in ROLES:
            xs = [x for x in cnt[r] if x["repo"] == repo]
            if xs:
                P("  %-26s %-12s %3d | %s" % (repo, r, len(xs), tally(xs)))
    P("the ones not counted (later, no, not known):")
    for r in ROLES:
        xs = [x for x in by[r] if x not in cnt[r]]
        P("  %-12s %3d | a call on the own change's evidence %d" % (r, len(xs), sum(1 for x in xs if x["acc"])))
    P("sub-agents that read or searched the evidence of another change: %d" % sum(1 for x in rows if x["other_change_ev"]))
    P("calls on an evidence-like path that is not in a change folder (test fixtures, the run folder; not counted): %d calls in %d sub-agents" % (
        sum(x["unresolved"] for x in rows), sum(1 for x in rows if x["unresolved"])))
    P("counted ones with no call on it, whose tool output still named the folder or a file in it (a listing, a diff, a grep):")
    for r in ROLES:
        xs = [x for x in cnt[r] if x["state"] == "no call"]
        P("  %-12s %3d of %3d; of those the output held the path of a file inside it %3d" % (
            r, sum(1 for x in xs if x["ev_seen_in_output"]), len(xs), sum(1 for x in xs if x["ev_file_in_output"])))
    P("counted code-review sub-agents whose diff output held the text of evidence files: %d of %d" % (
        sum(1 for x in cnt["code review"] if x["ev_in_diff"]), len(cnt["code review"])))
    P("counted sub-agents with a shell command that leaves the evidence out (an exclude pathspec, or grep -v on evidence/): %s" % ", ".join(
        "%s %d" % (r, sum(1 for x in cnt[r] if x["excludes_ev"])) for r in ROLES))
    P("counted sub-agents that read back an evidence item they wrote themselves (not counted as a read): %s" % ", ".join(
        "%s %d" % (r, sum(1 for x in cnt[r] if x["own_output_reads"])) for r in ROLES))
    P("counted sub-agents that wrote into the evidence folder: %s" % ", ".join(
        "%s %d" % (r, sum(1 for x in cnt[r] if x["wrote_into"])) for r in ROLES))
    P("")
    P("## 4. What led to the evidence (counted ones only)")
    P("brief names a file or item = the first message holds a path to a thing inside this change's evidence folder")
    P("brief names the folder     = it names the change folder and evidence/ in one line, and no thing inside")
    P("design.md names it         = the sub-agent read the change's design.md, and the text it got holds a path to a thing inside")
    groups = [
        ("brief names a file or item", lambda x: x["brief_ev"] == "item"),
        ("brief names the folder only", lambda x: x["brief_ev"] == "folder"),
        ("brief names nothing; design.md read, names it", lambda x: x["brief_ev"] == "none" and x["design_names_ev"]),
        ("brief names nothing; design.md read, names none", lambda x: x["brief_ev"] == "none" and x["design_read"] and not x["design_names_ev"]),
        ("brief names nothing; design.md not read", lambda x: x["brief_ev"] == "none" and not x["design_read"]),
    ]
    for r in ROLES + ["total"]:
        xs = allc if r == "total" else cnt[r]
        P("%s:" % r)
        for label, f in groups:
            g = [x for x in xs if f(x)]
            P("  %-48s %3d | %s" % (label, len(g), tally(g)))
    P("brief names the evidence (file, item or folder): in the line of the change folder input %d, elsewhere in the brief only %d" % (
        sum(1 for x in allc if x["brief_ev"] != "none" and x["brief_ev_in_inputs_line"]),
        sum(1 for x in allc if x["brief_ev"] != "none" and not x["brief_ev_in_inputs_line"])))
    P("brief line with evidence/ and a word such as skip, skim or throwaway: %s" % ", ".join(
        "%s %d" % (r, sum(1 for x in cnt[r] if x["brief_skip_word"])) for r in ROLES))
    P("changes of the counted ones whose design.md on disk today names a thing in the evidence: %d of %d" % (
        len({(x["repo"], x["change"]) for x in allc if x["design_links_now"]}),
        len({(x["repo"], x["change"]) for x in allc})))
    P("counted sub-agents of those changes: %s" % ", ".join(
        "%s %d of %d" % (r, sum(1 for x in cnt[r] if x["design_links_now"]), len(cnt[r])) for r in ROLES))
    g = [x for x in allc if x["brief_ev"] == "none" and x["design_links_now"]]
    P("brief names nothing, and the design.md on disk today names a thing in the evidence: %3d | %s" % (len(g), tally(g)))
    P("counted ones that read design.md at all: %s" % ", ".join(
        "%s %d of %d" % (r, sum(1 for x in cnt[r] if x["design_read"]), len(cnt[r])) for r in ROLES))
    P("counted ones whose design.md text names a thing in the evidence: %s" % ", ".join(
        "%s %d" % (r, sum(1 for x in cnt[r] if x["design_names_ev"])) for r in ROLES))
    op = [x for x in allc if x["state"] == "read"]
    P("of the %d that read a file:" % len(op))
    P("  the brief names a file or item %d, the folder only %d, nothing %d" % (
        sum(1 for x in op if x["brief_ev"] == "item"), sum(1 for x in op if x["brief_ev"] == "folder"),
        sum(1 for x in op if x["brief_ev"] == "none")))
    P("  read design.md before the first evidence call %d; of those the design.md text names a thing in the evidence %d" % (
        sum(1 for x in op if x["design_first"]), sum(1 for x in op if x["design_named_first"])))
    P("  design.md was the only pointer (the brief names nothing; design.md, read before, names it): %d" % sum(
        1 for x in op if x["brief_ev"] == "none" and x["design_named_first"]))
    P("  no pointer found (the brief names nothing, no design.md that names it read before): %d" % sum(
        1 for x in op if x["brief_ev"] == "none" and not x["design_named_first"]))
    P("kind of file read, run, copied or searched (sub-agents; one can have several kinds):")
    for r in ROLES:
        xs = [x for x in cnt[r] if x["state"] in ("read", "searched only")]
        c = collections.Counter(k for x in xs for k in x["file_kinds"])
        P("  %-12s %s" % (r, ", ".join("%s %d" % kv for kv in sorted(c.items())) or "none"))
    for r in ROLES:
        xs = [x for x in cnt[r] if x["state"] == "read"]
        note = [x for x in xs if any(k.startswith("note") for k in x["file_kinds"])]
        code = [x for x in xs if "check or prototype code" in x["file_kinds"]]
        P("  %-12s read %d: a note %d | check or prototype code %d | both %d | a note and no code %d | code and no note %d | ran a check %d | copied a file out %d" % (
            r, len(xs), len(note), len(code), len([x for x in note if x in code]),
            len([x for x in note if x not in code]), len([x for x in code if x not in note]),
            sum(1 for x in xs if x["ran_check"]), sum(1 for x in xs if x["copied_file"])))
    P("")
    P("## 5. What the transcripts show of the use (counted ones that read a file)")
    P("shared lines  = lines of 30 characters or more that stand both in evidence text the sub-agent got")
    P("                (a Read result, the output of a shell call that prints only evidence files, or the lines")
    P("                of a mixed output that the evidence file on disk today also holds)")
    P("                and in text it wrote afterwards outside the evidence folder (Write, Edit, a heredoc)")
    P("names a path  = the text holds a path to a thing inside this change's evidence folder")
    for r in ROLES:
        xs = [x for x in cnt[r] if x["state"] == "read"]
        P("%-12s read %3d | 1+ shared lines %3d | 5+ shared lines %3d | text it wrote names a path %3d | its last message names a path %3d | any of its messages names a path %3d" % (
            r, len(xs), sum(1 for x in xs if x["shared_lines"] >= 1), sum(1 for x in xs if x["shared_lines"] >= 5),
            sum(1 for x in xs if x["wrote_ev_path"]), sum(1 for x in xs if x["report_names_ev"]),
            sum(1 for x in xs if x["any_text_names_ev"])))
    P("")
    P("## Each sub-agent with a call on its change's evidence folder")
    P("role | repo | change (named for idea-to-code only) | agent | day | evidence | state | brief names | design.md before, names it | shared lines | calls")
    chg = {}
    for r in ROLES:
        for x in sorted(by[r], key=lambda x: (x["repo"], to_utc(x["first_ts"]))):
            if not x["acc"]:
                continue
            if x["repo"] == OWN_REPO:
                ch = x["change"]
            else:
                chg.setdefault((x["repo"], x["change"]), "change %d" % (len(chg) + 1))
                ch = chg[(x["repo"], x["change"])]
            P("%s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s" % (
                x["role"], x["repo"], ch, x["agent"], to_utc(x["first_ts"])[:10], x["ev"], x["state"],
                x["brief_ev"], "yes" if x["design_named_first"] else "no",
                "; ".join(x["shared_kinds"]) or "0",
                ", ".join("%s x%d" % kv for kv in sorted(collections.Counter(red_path(a) for a in x["acc"]).items()))))
    if DEBUG:
        P("\n## DEBUG (local only, do not keep)")
        for k, v in labels.items():
            P("label %s = %s" % (v, k))
        c = collections.Counter((x["repo"], x["change"], x["role"], x["ev"]) for x in rows)
        for k, v in sorted(c.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
            P("  %3d %s" % (v, k))
        for x in rows:
            if not x["acc_all"] and x["brief_ev"] == "none":
                continue
            P("%s | %s | %s | ev=%s | state=%s | brief=%s | shared=%s wrote_path=%s report=%s | %s" % (
                x["role"], x["repo"], x["change"], x["ev"], x["state"], x["brief_ev"], x["shared_kinds"],
                x["wrote_ev_path"], x["report_names_ev"], x["path"]))
            if "--report-lines" in sys.argv and x["state"] in ("read", "searched only"):
                for t in x["_d"]["texts"]:
                    for l in t.splitlines():
                        if re.search(r"evidence|prototype|pilot", l, re.I):
                            P("    SAID: %s" % l[:400])
            if "--briefs" in sys.argv:
                for l in x["_d"]["brief"].splitlines():
                    if re.search(r"evidence/", l):
                        i = l.find("evidence/")
                        P("    BRIEF: %s" % l[max(0, i - 300):i + 160])
            for i, cid, name, inp in x["_d"]["calls"]:
                hits = [a for a in x["acc_all"] if a[0] == i]
                if not hits:
                    continue
                P("    CALL %d %s %s" % (i, name, [(a[1], a[2], a[3][-60:]) for a in hits]))
                if name == "Bash" and "--cmds" in sys.argv:
                    P("        CMD: %s" % str(inp.get("command"))[:500].replace("\n", " \\n "))


if __name__ == "__main__":
    main()
