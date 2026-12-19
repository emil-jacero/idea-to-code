# The script command of Plannotator

Taken from `plannotator inbox --help` of plannotator 0.29.30 on 2026-12-18: the sections Scripting the Inbox, send_message (its arguments) and steps. A home folder is written as `<home>`. Nothing here was tried from Antigravity.

````text
## Scripting the Inbox

When you have many Inbox calls to make, a tidy above all, put them in one script instead of making them one tool call at a time. Each call's whole result stays in your context; a script keeps only what it prints.

```text
<home>/.local/bin/plannotator inbox call [--session <id>] <action> [<json> | -]
```

- Actions: `send_message`, `read_thread`, `search`, `resolve_message`, `snooze_thread`, `rename_thread`, `add_rule`, `thread_pulls`, `submit_guide`, `get_guide_brief`, `card`, `steps`, with the arguments above as one JSON object. `-` reads the JSON from stdin, for PowerShell and for loops, where quoting JSON is painful. A stopped Inbox starts in the background.
- stdout is the result as one JSON value (the tool's structured result), so `jq` and scripts can read it. On failure stdout is empty, stderr says `<code>: <message>`, and the exit code is 1 (refused, or no Inbox) or 2 (bad usage: an unknown action, bad JSON). Test the exit code before you use the output.
- Pass an `idempotency_key` on each `send_message` and `card` create, so a rerun cannot post twice. Only those two take one; moving a card again changes nothing.
- Who you are: a Tidy gives you the exact `--session` value; pass it on every call. Otherwise the call is the session this shell names, and the same as your tool: your threads and cards, your name, the person's reply reaches you. Claude Code, Pi, Codex, Qwen Code and DeepSeek Harness each name theirs. A DeepSeek Harness subagent's shell names the session the subagent works for only while Plannotator's plugin runs its Inbox connection in that DSH (the inbox tool on, and the Inbox run once; the shell then has `DSH_PLANNOTATOR_SESSION_ID`); otherwise it names the subagent's own session. With neither, it is nobody in particular: `read_thread` and `card list` show every thread and card in the project, and a reply cannot find you. In a Claude Code or Pi session, a call with no `project_path` files under your session's project, as your tool does, whatever folder the shell is in; name `project_path` only for another project. The JSON cannot name a session. `session_ambiguous` means this shell was started inside another agent and carries both: pass `--session` with your own. `session_mismatch` means your `--session` is not the session this shell names, and nothing was sent. Never drop `--session` to get past it, that writes as the session the shell names: if the value is from your own Tidy, this shell is older than your session, so use a new shell or unset the variable the error names.


### send_message

Arguments: `body`, `subject`, `thread`, `reply_to`, `supersedes`, `done`, `answered_in_reply`, `attachments`, `approval`, `pulls`, `priority`, `idempotency_key`, `steps`.

Post a markdown message to the person. `body` is required; question blocks in it render as answerable cards (see "Asking the reviewer questions").
- `subject`: used when the message starts a thread; one line of plain text (a line break or leaked tool-call text such as `</subject>` is refused with `validation_error`). Default: the first question's prompt, else the first line.

- `attachments`: files to show the person beside your message, e.g. `["docs/plan.md", "proto/admin.html", "/tmp/demo.mp4"]`: absolute (anywhere you can read) or relative to `project_path`. Screenshots and pictures go in the body instead (`![alt](path)`); attach what the person should open or click through. Any regular file, of any size. Markdown, plain text, config and data files, Mermaid and Graphviz sources and HTML open in Plannotator's viewers; images (PNG, JPEG, GIF, WebP, SVG, AVIF, BMP, ICO) show below the message; videos (MP4, MOV, WebM) play beside it, and the person comments at moments (each comment comes back with its time, `At 1:42 (102.4 s of 7:41)`, and the path of the paused frame, which you can read); source code, scripts (`run.sh`, `build.mjs`, `app.ts`, `main.py`, `View.swift`, `Makefile` and the like) and any other text open as code with line comments (text over 16 MB is offered as a download); PDFs and every other file are offered as a download. The kind is read from the bytes, so an image, video or PDF needs no particular name. Folders and `.env` files are refused, and one refused file refuses the whole send. The Inbox keeps the version you sent and shows the file as it is now; the person's annotations, including comments on images and code lines, come back in their reply. Each attachment in the result has a `kind` (`markdown`, `text`, `html`, `mermaid`, `graphviz`, `code`, `image`, `video`, `pdf`, `file`); treat a kind you do not know as `file`.
- `approval`: Only when the person asked to approve a file before you go on: name that one file of `attachments` here. They get Approve and Send Feedback on it, and their verdict comes back as a reply. Never add it on your own. To ask again after a change, send the new version the same way. A path not in `attachments` is added to it; a refused path refuses the send.
- `pulls`: Pull/merge requests this thread is responsible for: added to the thread, so the person sees their live state on its row. You own your thread's list. Full refs, any repo: `owner/repo#123` (GitHub), `group/sub/project!45` (GitLab), or the URL (Bitbucket: the URL only). Pass it when you open or take on one for this work, not on later messages. Merged ones stay. To remove one that is no longer part of the work, or add without a message: action thread_pulls.
- `priority`: `true` puts this thread in the person's Priority, the top of their list; `false` takes it out. Follow the person: use it when they told you this matters most to them, or when what they asked for plainly makes it so, and take it out when that is over. It is theirs to change at any time.
- `idempotency_key`: any unique string. Sending again with the same key returns the first message instead of posting twice; the same key with another body, thread, `reply_to`, `supersedes`, `done` or `answered_in_reply` is refused.
- When you show the person their own idea, use their words for it; if it changed, say how and why. When work starts from their request, say what they asked first. Name a part of the screen as the person sees it, and show it. To show what happens after a click, use numbered pictures in order, or a video.
- Pictures: Pictures go in the body where you write about them, `![alt](/abs/path.png)`, never only in `attachments`; do not also attach one the body shows. Sound and video files written the same way play in place. When the person picks between looks (designs, variants, today's screen against a redesign), write about the options inside the question, not above it: each option is a picture choice, `- [ ] A · Label — ![alt](path) what it means`, its own picture inside it and what you would say about it as its description; a choice with nothing to show (both, none yet) stays plain text. Above the question, one or two sentences at most; the label comes back. A mock that ends on a screen the product already has shows a real screenshot of that screen.

### steps

Arguments: `thread_id`, `steps`.

steps: The person's checklist for this thread, only for multi-step work you're both aligned on. Start one when the person gives the go-ahead on work with several steps. High-level steps, a few plain words each; never your own to-do list. The whole list each call. status: todo, doing, done, waiting (on the person), dropped (say why in note). Update each step as it starts and ends; notifies no one.
- `thread_id`: the thread (or a message id in it), from send_message's result. `steps`: the whole list, `[{ "step": "Replay the failures in staging", "status": "doing", "note": "38 of 40 recovered" }, ...]`; `[]` clears it. At most 12 steps, 80 characters per step and per note, one line each; past that nothing is written (`validation_error` naming the step).
- The list is your session's own in that thread; another session's list there is its own. send_message takes the same `steps`, so a message and its list go together.
- A reply in that thread wakes you with one line, "Your checklist here: 3 of 6 done; doing: X. If you're still working on this, keep it current." Read_thread shows the lists. From a shell: `plannotator inbox steps <thread> --json '<list>'`.
- No list of yours in a thread yet: a reply that answers your questions there wakes you with one line, "If these answers start work with several steps, start a checklist here (the steps action). If not, skip it."

````

## The result of a send

The form of the result of `send_message`, as the Inbox tool of the same version returned it to a session on 2026-12-18. The values are placeholders. The script command prints the same structured result on standard output.

```json
{
  "message_id": "msg_AAAA",
  "thread_id": "msg_TTTT",
  "new_thread": false,
  "thread_name": "Name of the thread",
  "project": {"id": "prj_PPPP", "name": "project", "root": "<root of the project>"},
  "questions": [{"key": "q-7a709f04", "kind": "multi", "prompt": "The first line of the question block"}],
  "actions": [{"key": "a-cf1d5eef", "prompt": "The first line of the action block"}],
  "attachments": [],
  "superseded": [],
  "replayed": false,
  "cursor": 18010,
  "url": "<link of the thread>"
}
```

- `questions` holds one entry for each question block of the body, in the order of the body. The `key` of an entry and the `message_id` give the card id `<message id>/<key>` that the Inbox reader writes into the `ref` of a `status` `sent`.
- `actions` stands only in the result of a message that holds an action block.
- `replayed` is true when the same `idempotency_key` was sent before: the result is then that of the first send.
- A thread is addressed with `reply_to`: the id of the thread, or of a message in it.
