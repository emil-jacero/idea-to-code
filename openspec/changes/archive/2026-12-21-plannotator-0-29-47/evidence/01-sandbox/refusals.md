# The refusals, as the sandbox runs printed them

## A list of 13 steps, 0.29.30 and 0.29.47 alike

```text
invalid_arguments: Input validation error: Invalid arguments for tool send_message: steps: Too big: expected array to have <=12 items
```

## A supersedes ref on a ticked, unsent card, 0.29.47

```text
invalid_supersedes: supersedes msg_01MA9Z77N3481C8TQ1CJN077QF/q-26e74245: the person has picked "Red" on msg_01MA9Z77N3481C8TQ1CJN077QF/q-26e74245 and it may still be sent, so it was not replaced. Send what you meant to add as a reply in this thread instead: reply_to msg_01MA9Z77N3481C8TQ1CJN077QF, without supersedes. Only if your work changed the question so that pick no longer fits, replace it on purpose with supersedes ["msg_01MA9Z77N3481C8TQ1CJN077QF/q-26e74245@1"]. Nothing was sent. Open questions in this thread: msg_01MA9Z77N3481C8TQ1CJN077QF/q-26e74245 (Pick a colour?).
```

## The same send, 0.29.30

Exit 0. The answer listed the card under `superseded`:

```text
['msg_01MA9Z76E6711EJ82M08S275TG/q-26e74245']
```
