# Runnable check: the hooks at an automatic compaction

PROTOTYPE, throwaway. Evidence of the explore run `compaction-hooks`. No file here is product code.

## Hypothesis

The hooks that a plugin ships fire at an automatic compaction as they do at `/compact`: `PreCompact` steers the summary, and the output of `SessionStart` (matcher `compact`) reaches the context.

## Setup

- The tree of the plugin repo at commit `e45f6b5`, copied with `git archive` into a temporary folder at run time, with the hook config at `.claude-plugin/hooks.json` and the script of `../01-plugin-hooks/hooks/`.
- `CLAUDE_CODE_AUTO_COMPACT_WINDOW=100000`, the smallest window, so that the session compacts by itself after about 80,000 tokens.
- Each turn sends about 40,000 tokens of filler text. Claude Code 2.1.337, headless, on the small model.

## Run

```sh
./check.sh <repo checkout> e45f6b5
```

The run costs about 250,000 tokens of the small model.

## Outcome

`output.txt` holds the output, and three parts that were read by hand from the logs after the run.

- Turn 2 passed the threshold. `PreCompact:auto` ran from the plugin, and the headless process ended before the compaction was done.
- The next turn ran the whole automatic compaction: `PreCompact:auto`, the summary, `SessionStart:compact` and `PostCompact:auto`, each from the plugin with status 0. The session file holds a compact boundary with the trigger `auto`.
- The saved summary starts with the marker line of the `PreCompact` hook, and the session quoted the marker line of the `SessionStart` hook from its context.
- One side fact: `PreCompact` can run twice for one compaction, when a headless process ends at the threshold. A hook that only prints text is not harmed by that.

Not shown: an automatic compaction in the middle of a turn of an interactive session, and a subagent's compaction.

Hypothesis held. At an automatic compaction the three hooks ran from the plugin, the summary followed the `PreCompact` text, and the `SessionStart` text was in the context of the next turn.
