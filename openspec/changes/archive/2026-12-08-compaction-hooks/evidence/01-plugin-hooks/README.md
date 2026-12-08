# Runnable check: hooks that a plugin ships

PROTOTYPE, throwaway. Evidence of the explore run `compaction-hooks`. No file here is product code.

## Hypothesis

A plugin that holds `hooks/hooks.json` with a `PreCompact` hook and a `SessionStart` hook (matcher `compact`), each a `python3` command under `${CLAUDE_PLUGIN_ROOT}`, passes `claude plugin validate --strict` and `agy plugin validate --strict`, and both hooks fire at a real compaction: the `PreCompact` output steers the summary and the `SessionStart` output reaches the context.

## Setup

- The tree of the plugin repo at commit `e45f6b5`, copied with `git archive` into a temporary folder at run time. Nothing is written into the checkout.
- `hooks/hooks.json` and `hooks/compaction.py` of this folder, added to that copy. The script prints one marker line per mode. Its `post` mode saves the summary into the temporary folder, only so that the check can read it.
- Claude Code 2.1.337, `agy` 1.5.25, `jq`, `python3`. The session of the check is headless, on the small model, with the copy loaded by `--plugin-dir`.

## Run

```sh
./check.sh <repo checkout> e45f6b5      # hooks/hooks.json
./variants.sh <repo checkout> e45f6b5   # two other places for the config
```

Each run starts a real session and costs a few thousand tokens. Each leaves one small session file in the Claude Code project folder of its temporary work folder.

## Outcome

`output.txt` and `output-variants.txt` hold the output of the two runs. `<tmp>` stands for the temporary folder.

| Place of the hook config | `claude plugin validate --strict` | `agy plugin validate --strict` | Hooks fire |
|---|---|---|---|
| `hooks/hooks.json` | passes | new warning: `hooks/hooks.json: never loaded: plugin hooks are read only from hooks.json at the plugin root` | yes |
| `hooks.json` at the plugin root | passes | error: `invalid hook "hooks": SessionStart[0]: command hook must specify 'command'. The loader skips this whole file` | not run |
| `.claude-plugin/hooks.json`, named by `"hooks"` in `.claude-plugin/plugin.json` | passes, and lists the three hooks | no new finding (only the warning on `AGENTS.md`, which the tree check allows today) | yes |

With the config at `.claude-plugin/hooks.json` and the script at `hooks/compaction.py`:

- `PreCompact`, `SessionStart:compact` and `PostCompact` ran with status 0, and the debug log names the plugin (`plugin idea-to-code, inline`).
- `CLAUDE_PLUGIN_ROOT` held the root of the plugin copy.
- The summary started with the marker line that the `PreCompact` hook asked for (`CHECK-PRE-OK`).
- After the compaction the session quoted the marker line of the `SessionStart` hook from its context. It stands there after the prefix `SessionStart:compact hook success:`.

What the check does not show: the automatic trigger (only `/compact` was run), a subagent's compaction, and whether `agy` has an event at a compaction. `agy` reads plugin hooks from a `hooks.json` at the plugin root, in a format of its own.

Hypothesis refuted. `agy plugin validate --strict` warns on `hooks/hooks.json`, so that place fails the tree check; the same hooks pass both validators and fire when the config stands at `.claude-plugin/hooks.json` and the Claude Code manifest names it.
