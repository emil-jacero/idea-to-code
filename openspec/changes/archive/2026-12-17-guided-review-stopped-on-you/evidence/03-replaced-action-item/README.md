# A to-do that replaces a to-do

Read on 2026-12-17 from Plannotator 0.29.30, the program at `<home>/.local/bin/plannotator`, and from its guide, `plannotator inbox --help`. Nothing was sent to the Inbox: this is a read of the program text and of the guide.

## The case it settles

Ship sends a review of the unseen commits in place of a review that still waits (`skills/ship/SKILL.md`, stage Final review, item 3, exit 1). No verdict ever arrives for the first review, so the rule "the session closes the action item when the verdict arrives" never closes the action item of that review. The question was how its action item leaves the list of the Inbox.

## The finding

- An action item takes a `Replaces:` line. The guide lists it among the lines of a `:::action` block that are not the why: "every other line that is not `Where:`, `Run:`, `Stopped:`, `Holds up:`, `Watching:` or `Replaces:` is the why" (section Action items only the person can do).
- The guide names the use: "An action item still needed goes back as a `:::action` block with its `Replaces: <id>` line" (the rule for Re-ask).
- The program reads the `Replaces:` line of each action item of a message as a request of the family `action` (`replaceRequests.txt`, copied word for word): `actions.flatMap((action) => action.replaces.map(...family: "action"...))`.
- A request of the family `action` takes only an action item as its target (`replaceTarget.txt`, copied word for word). A `Replaces:` line of an action item that names a question is refused: "a action item replaces only a action item; use supersedes to withdraw it".
- The id has the form `<message id>/<key>`; the key of an action item starts with `a-`, and `read_thread` gives it.
- A replaced card reads "Replaced", links to the new one and can no longer be answered (section Only in the Inbox, the `Replaces:` line). It is no longer open, so it no longer counts in the list.
- An id that names an action item that is no longer open is left as it is: "the message is sent and the result says so". An id that names nothing of the thread refuses the whole send with `invalid_supersedes`.
- The field `supersedes` withdraws an action item too: its request has no family (`family: null`), and with exactly one action item in the new message that action item replaces the old one. So the same result is reached with no line in the block.

## Not tried

- A `Replaces:` line in an action item that stands in the body of `submit_guide`. `evidence/02-marker-in-a-review/README.md` shows that the body of a guided review takes an action item and that the Inbox lists it as an action item of the message; the `Replaces:` line of such an action item was not sent.

## How to read the program again

`python3 -I ../01-inbox-section-rule/find_ctx.py <home>/.local/bin/plannotator 'family: "action"' 500 400 1` prints the requests; the needle `replaces only a` prints the check of the target.
