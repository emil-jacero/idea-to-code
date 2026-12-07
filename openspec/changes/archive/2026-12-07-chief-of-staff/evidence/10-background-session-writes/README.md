# Where a background session of Claude Code can write

Date: 2026-12-06. Claude Code 2.1.337. These are observations of the session that ran the explore of this run, a background session started by the Plannotator Inbox. They were written down here at propose, so that two claims of the ledger have a source.

## The main checkout: no

- Before the session entered a worktree, the Write and Edit tools refused every path in the shared checkout, the `.i2c/` folder included.
- After `EnterWorktree`, the same tools refused the main checkout again, with the advice to edit the copy in the worktree. Writes inside the worktree worked.
- The setting behind this is `worktree.bgIsolation` (`../03-claude-code-session-to-session/README.md`).

So a background session cannot write a run folder under the main checkout.

## Outside the repo: yes

After `EnterWorktree`, the Write tool wrote these files with no refusal:

- a file in the temporary folder of the session's job, under `$HOME/.claude/jobs/`;
- a file under `$HOME/.cache/`, removed after the check;
- the copy of this run folder under `$HOME/.i2c/runs/`, made with `cp` from the shell.

So a background session can write a run folder in the home folder.

## Limits

One session on one machine, with the default of the setting. A project that sets `worktree.bgIsolation` to `none` was not tried.
