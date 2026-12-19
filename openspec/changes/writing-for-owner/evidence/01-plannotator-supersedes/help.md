# How Plannotator withdraws and replaces a question card

Source: the guide of the installed Plannotator, `plannotator inbox --help`, read on 2026-12-19, and three sends of this run on the same day. An outside tool: the send command of the plugin calls it, and the tests stand in for it.

## What the guide says

On the argument `supersedes` of `send_message`:

> `supersedes`: earlier questions of the thread this message lands in that no longer apply, so the person can no longer answer them: `"<message id>/<key>"` for one question (read_thread gives each question's `key`) or `"<message id>"` for every open question of that message. With exactly one question in this message, it replaces them; otherwise they read "No longer applies". To name the replacement exactly, write a `Replaces:` line in the new block instead. A pick the person saved on a superseded question is never sent. An id that names no question of the thread refuses the whole send with `invalid_supersedes: …`, which lists the thread's open questions. One that names a question no longer open is left as it is: the message is sent and the result says so. The result's `superseded` lists what it superseded.

On the line `Replaces:` of a question block:

> `Replaces: <message id>/<key>`: this question replaces an earlier one of the same thread (send with `reply_to` into that thread). The old card then reads "Replaced", links to this one, and can no longer be answered; a pick the person saved on it is never sent. It is never read as the question, wherever it sits in the block. Get the key from read_thread; several ids may follow, separated by commas. An id that names no question of the thread refuses the whole send with `invalid_supersedes: …`. One that names a question no longer open is left as it is: the message is sent and the result says so.

On the argument `answered_in_reply`:

> `answered_in_reply`: your own open questions the person answered in their reply's words instead of on the card: `[{"question": "<message id>/<key>", "quote": "<the exact part of their reply that answers it>"}]`. The card shows their words, never yours; they can reopen it, and a note tells you.

So a card is shown as answered only from words of the person in the thread. An answer that the person typed in the chat of the session cannot be given that way, and the card of such a question is withdrawn with `supersedes`.

## What this run saw

- Three messages of the send command with `--supersedes <message id>/<key>` were taken, and each card left the list of open questions of the thread.
- The result of a `send_message` call is one JSON object on standard output. It holds the key `superseded`, a list, beside `message_id`, `thread_id`, `questions` and `replayed`. A message that withdrew nothing holds `"superseded": []`.
- A refusal is one line on standard error in the form `<code>: <message>`, with exit 1 and nothing on standard output. A message whose list `done` named an item that was no longer open was refused with `invalid_done: …` and was not sent.
- The key of a card that the send command sent stands in the `ref` of the `status` `sent` of its question, in the form `<message id>/<key>`.
