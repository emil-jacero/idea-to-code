"""A runnable check of how the Plannotator Inbox marks recommended choices on a multi-choice card.

It runs the real `plannotator` against a scratch Inbox only: a temp data folder and a temp HOME,
with every PLANNOTATOR and Claude session variable removed, as the scratch tests of
maintainer/test_ledger_inbox.py do. It writes result.json beside this file.
"""
import json, os, subprocess, sys, tempfile, urllib.request, urllib.error
from pathlib import Path

tmp = Path(tempfile.mkdtemp(prefix="i2c-scratch-inbox-"))
home, data, proj = tmp / "home", tmp / "data", tmp / "proj"
for p in (home, data, proj):
    p.mkdir()
env = {k: v for k, v in os.environ.items() if not k.startswith(("PLANNOTATOR", "CLAUDE", "LEDGER"))}
env.update(HOME=str(home), PLANNOTATOR_DATA_DIR=str(data), PLANNOTATOR_INBOX_CONNECT="0", PLANNOTATOR_INBOX_TAILSCALE="0")

def run(*args, timeout=60):
    return subprocess.run(["plannotator", *args], env=env, cwd=tmp, capture_output=True, text=True, timeout=timeout)

def call(action, payload):
    r = run("inbox", "call", action, json.dumps(payload))
    if r.returncode != 0:
        return {"_exit": r.returncode, "_stderr": r.stderr.strip()}
    return json.loads(r.stdout)

try:
    run("inbox", "--no-open", timeout=6)
except subprocess.TimeoutExpired:
    pass

CARDS = {
    "plain": """:::question-multi
Which terms go into the glossary?

Three terms came up.

- [ ] Alpha — the first term
- [ ] Beta — the second term
- [ ] Gamma — the third term

Recommended: Alpha and Gamma
Why: Both are used many times.
:::""",
    "comma_and": """:::question-multi
Which decisions become a record?

Two answers were given.

- [ ] Retries, with backoff — a label that holds a comma
- [ ] Fast and loose — a label that holds the word and
- [ ] Plain one — a plain label

Recommended: Retries, with backoff, Fast and loose and Plain one
:::""",
    "none_box": """:::question-multi
Which decisions become a record?

One answer was given.

- [ ] Ledger tool learns the card — a rule of behaviour
- [ ] None of these

Recommended: None of these
Why: The decision is a rule of behaviour.
:::""",
    "no_line": """:::question-multi
Which decisions become a record?

One answer was given.

- [ ] Ledger tool learns the card — a rule of behaviour
- [ ] None of these
:::""",
}
out = {"version": run("--version").stdout.strip(), "cards": {}}
sent = {}
for name, body in CARDS.items():
    reply = call("send_message", {"body": body, "thread": "scratch-" + name, "project_path": str(proj)})
    sent[name] = reply
    record = {"send_keys": sorted(reply.keys()), "recommended_unmatched": reply.get("recommended_unmatched"),
              "send_error": reply.get("_stderr")}
    if reply.get("message_id"):
        thread = call("read_thread", {"message_id": reply["message_id"], "format": "full"})
        q = next(m for m in thread["thread"]["messages"] if m["id"] == reply["message_id"])["questions"][0]
        record.update(kind=q["kind"], recommendation=q.get("recommendation"), why=q.get("why"),
                      choices=[{"label": c["label"], "recommended": c.get("recommended")} for c in q["choices"]])
        sent[name]["_q"] = q
    out["cards"][name] = record

# A pick with no box ticked, through the internal endpoint that the scratch tests use.
status = json.loads(run("inbox", "status", "--json").stdout)
assert os.path.realpath(status["data_dir"]) == os.path.realpath(str(data)), "not the scratch server"
q, mid = sent["plain"]["_q"], sent["plain"]["message_id"]
answer = {"v": 1, "key": q["key"], "kind": q["kind"], "prompt": q["prompt"], "selected": [], "sourceLine": 2}
body = {"questions": [{"key": q["key"], "revision": q["revision"], "answer": answer}]}
req = urllib.request.Request("http://127.0.0.1:%d/api/inbox/messages/%s/picks" % (int(status["port"]), mid),
                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        empty = {"status": resp.status}
except urllib.error.HTTPError as err:
    empty = {"status": err.code, "body": err.read().decode()[:400]}
thread = call("read_thread", {"message_id": mid, "format": "full"})
q2 = next(m for m in thread["thread"]["messages"] if m["id"] == mid)["questions"][0]
empty.update(state=q2.get("state"), answer=q2.get("answer"))
out["empty_pick"] = empty

run("inbox", "stop", timeout=30)
Path(__file__).with_name("result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(json.dumps(out, indent=2, ensure_ascii=False))
