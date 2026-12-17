# A marker in the note of a guided review

A live check in the Inbox of the owner, on 2026-12-14, with Plannotator 0.29.30. It settles what `evidence/01-inbox-section-rule` left as not tried.

## What was sent

One call of `submit_guide` with `review: true`, as a reply in the thread of this run. Its message is `msg_01M9T4DGHYVJQ0K6D3NHMVM9EQ`.

- `patch`: `sample.patch` beside this file, one added line in `skills/inbox/SKILL.md`. The line is a draft and was never applied to the repo.
- `guide`: one chapter on that file.
- `body`: a note that calls the message a sample, then this block:

```text
:::action
Give your verdict on the sample review in this message
A real gate would say here which plan or result waits, and that the run goes on when the verdict arrives. You need not press Done: I close this item myself when your verdict arrives.

Stopped: a real gate stops its run here until your verdict
Watching: your verdict on the review; I close this item when it arrives
:::
```

## What came back

- The result of the send listed the block as an action item of the message: `"actions":[{"key":"a-36d006be","prompt":"Give your verdict on the sample review in this message"}]`. So the body of a guided review takes an action item.
- Right after the send, `plannotator inbox call read_thread '{"limit": 3}'` gave this row for the thread: `'section': 'stopped', 'questions': {'open': 1, 'actions': 1, 'picked': 0}`. Before the send the same thread read `quiet`. The thread held no other open question at that moment, so the action item alone moved it.
- `stopped` is the id of the section "Stopped on you" (`INBOX_SECTIONS`, `evidence/01-inbox-section-rule`).

## What it settles

A guided review whose note holds one action item with a `Stopped:` line puts its thread under "Stopped on you". The item stays open until the person marks it or the session closes it with `done`, whatever the person does with the review.

## The verdict and the close

- The owner approved the sample review. The reply reached the session as `msg_01M9T4HXNR62MMBXVYR0BPS88H` with the line "I approved your review", and it named the action item nowhere: the owner did not press Done.
- The session then sent one message with `done: ["msg_01M9T4DGHYVJQ0K6D3NHMVM9EQ/a-36d006be"]` and `reply_to` that reply. The result held `"done":["msg_01M9T4DGHYVJQ0K6D3NHMVM9EQ/a-36d006be"]` and the line "marking 1 action item done".
- After it, the row of the thread held one open question and no open action item: the one question of the grill, sent after the sample with a `Stopped:` line of its own. So the section of the thread after the close shows that question, and not the closed item.

## What stays open

- Between the verdict and the close, the item is still open, so the thread stays under "Stopped on you" until the session has handled the reply. A session that has ended never closes it; the owner then closes it with Done.
