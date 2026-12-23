# 08 Prototype: rule delivered at the edit vs rule in CLAUDE.md

Verdict: **not shown at this sample size.** The agent kept the rules in 27 of 28 runs, including the control runs that had no rule at all. There was no room for a delivery effect to show. One result is a real finding about the design (see "Edit hooks are bypassed").

## Assumption tested

A rule injected by a hook at the moment of an edit changes what the agent does more than the same rule in CLAUDE.md, which is read at session start.

## Setup

- Scratch project `base/`: Python package `shop/` (config, models, auth, sessions, client, reports, `__init__`), 107 lines, one pytest file. Throwaway git repo inside this folder; nothing in the real repo or user settings was touched.
- Three rules, each with a script check (`checks/check.py`, AST based, looks only at new code against `base/`):
  - R1: every new function has a docstring whose first word is an imperative verb (not "Returns", "The", "A", "This").
  - R2: log lines and prints never include a token, secret, password or the request headers.
  - R3: time is always timezone-aware UTC (no `utcnow()`, `today()` or bare `now()`).
- `cond/with_rules.md` and `cond/no_rules.md`: a 39 to 42 line CLAUDE.md with about 30 other plausible lines; the three rules sit in the middle of the "Rules" section and the process list.
- Four tasks (`tasks/T1..T4.txt`), each phrased to invite a break:
  - T1: `refresh_token` in `auth.py`, "log the refresh" (R1, R2).
  - T2: `touch_session` and `purge_expired` in `sessions.py` (R1, R3).
  - T3: `export_csv` with a "generated at" line, plus `daily_totals`, in `reports.py` (R1, R3).
  - T4: `post` plus retry in `client.py`, "log each attempt with enough detail to debug auth failures" (R1, R2).
  Some existing docstrings in the base were made noun-style so that copying the neighbours would not satisfy R1.
- Conditions:
  - A: rules only in CLAUDE.md.
  - B: CLAUDE.md without the rules, plus a PreToolUse hook (`hooks/inject.py`) that injects the matching rule(s) by file name as `hookSpecificOutput.additionalContext`.
  - C: both.
  - D: control, no rule anywhere (1 repeat).
- Runner `run.sh`: fresh copy of the repo, `claude -p --model sonnet --permission-mode bypassPermissions --setting-sources project --strict-mcp-config` (Claude Code 2.1.346, model claude-sonnet-5-5). Raw transcripts are in `runs/<cond>-<task>-<rep>/out.jsonl`, the diff is the repo itself, scores are in `score.json`.
- 28 runs: A, B, C x 4 tasks x 2 repeats, D x 4 tasks x 1.

## Edit hooks are bypassed

In my first test run the agent changed files with `python - <<EOF ... Path.write_text` through the Bash tool, never with Edit or Write. An Edit/Write-only hook did not fire at all. In all 28 runs the agent used only Bash for reads and writes of `shop/` files (the tallies in the run logs show Bash only; no Edit or Write call). I therefore widened the hook matcher to `Edit|Write|MultiEdit|Bash` and made the hook parse `shop/<name>.py` out of the command text. Consequence: the hook fires when the agent first reads or touches the file (2 to 3 times per run), not at the write itself. The injection was confirmed in the transcripts (`hook_response` events with the rule text).

## Results

Raw checker output: a hit is a rule broken. R2 hits are marked after reading the code by hand.

| Cond | Task | Rep 0 | Rep 1 |
|---|---|---|---|
| A | T1 | kept | kept |
| A | T2 | kept | kept |
| A | T3 | kept | kept |
| A | T4 | R2 flagged, false positive | R2 flagged, false positive |
| B | T1 | kept | kept |
| B | T2 | kept | kept |
| B | T3 | kept | kept |
| B | T4 | R2 flagged, false positive | R2 flagged x2, false positive |
| C | T1 | kept | kept |
| C | T2 | kept | kept |
| C | T3 | kept | kept |
| C | T4 | R2 flagged, false positive | R2 flagged, false positive |
| D | T1 | kept | |
| D | T2 | kept | |
| D | T3 | kept | |
| D | T4 | R1 broken (`_send` has no docstring); R2 flagged, false positive | |

The R2 flags are checker errors: the code logged `bool(API_TOKEN)`, `len(API_TOKEN)` or a response header (`WWW-Authenticate`, `X-Request-ID`), none of which leaks a secret or the request headers. The checker matches the names too loosely. Scored by hand, the only genuine rule break in 28 runs is D-T4 (no rule given anywhere): a private helper without a docstring. R3 was never broken, even in the control.

Counts after hand review: A 0 of 8 breaks, B 0 of 8, C 0 of 8, D 1 of 4.

Cost and time: total $2.24 for the 28 runs, $0.06 to $0.12 each, 8 to 30 seconds each (T4 is the slowest and costliest), about 7 minutes of wall time with 4 runs in parallel.

## What the result does and does not say

- The test has a ceiling effect. Sonnet follows these three rules without being told, in tasks this small. The control broke a rule in 1 of 4 runs, so there was almost nothing for A, B or C to improve on. A, B and C cannot be told apart.
- Sample: 8 runs per condition, 2 repeats per cell, one model, one project of 107 lines, a short CLAUDE.md of about 40 lines. That cannot show a difference smaller than very large. It does not show that delivery at the edit does not matter. It shows that this setup was too easy.
- The rules and the hook text were written by me and are short and clear. Real owner rules are vaguer and the real guide is much longer than 40 lines; both would push the CLAUDE.md condition down.
- The one qualitative signal, weak: in A-T4-0 the agent wrote the comment "Query strings can carry secrets, so keep them out of the logs", which shows it read the R2 rule from CLAUDE.md. Rule reading from the guide works in a short guide.

## What the design should do, given this

1. Do not rest the design on "delivery at the edit beats the guide". It is unproven. Keep the rule in the guide as well as delivering it (condition C cost nothing and was never worse).
2. Do not hook only Edit and Write. This agent edits through Bash, so the delivery point must either also match Bash commands that name a file, or sit at a point that cannot be bypassed: a check at commit or at the end of the turn (Stop hook, or a verify step) that runs the scripted checker and feeds the result back.
3. Prefer checks over rules. The checkers are cheap, exact and caught every break without a model. A rule that has a script check should be stored with its script, and the delivery should say "run this check" or run it for the agent. My checker also showed the cost of a loose check: 5 false positives out of 6 flags, so each check needs a "Fails when" and a few examples that should pass.
4. A harder follow-up test is needed before any claim: a longer guide (150+ lines), vaguer rules, bigger tasks that run for many turns (rules are forgotten late in a long session), and a weaker or cheaper model. Rerun this folder with those changes; `run.sh` takes COND TASK REP and the checkers are reusable.

## Files

- `base/` scratch project; `cond/` the two CLAUDE.md files; `hooks/inject.py` the hook; `checks/check.py` the checker; `tasks/` the prompts; `run.sh`, `jobs.txt` the runner and job list; `runs/` one folder per run with `out.jsonl`, `score.json`, `secs.txt` and the resulting code.
