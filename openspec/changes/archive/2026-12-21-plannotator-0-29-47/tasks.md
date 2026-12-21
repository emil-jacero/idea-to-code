# Tasks

## 1. A list refused by the inbox call command goes again with no list

Seam: context-send through the made-up Inbox
Evidence: evidence/01-sandbox/findings.md (the refusal codes of 0.29.30 and 0.29.47, outside tool)

- [x] 1.1 Add tests in `maintainer/test_context_send.py` for the scenarios The inbox call command refuses a list for its size and A refusal of another kind
- [x] 1.2 In `skills/context/context-send.py`, count `invalid_arguments` whose message names `steps` as a refusal of the list, beside `validation_error`
- [x] 1.3 Load the `writing-for-agents` skill, then name both codes in the checklist rule of `skills/inbox/SKILL.md` and in the section of `context-send` in `skills/context/REFERENCE.md`

## 2. Refused supersedes refs go again with none

Seam: context-send through the made-up Inbox
Evidence: evidence/01-sandbox/findings.md (the refusal of a ticked card by 0.29.47 and its replacement by 0.29.30, outside tool)

- [x] 2.1 Add tests in `maintainer/test_context_send.py` for the scenarios The owner ticked the card that a message withdraws, The message is refused with and without the refs, and The list and the refs are both refused
- [x] 2.2 In `skills/context/context-send.py`, send a message refused with `invalid_supersedes` again with no `supersedes`, after the fallback of the list, with one line on standard error that names the refs not withdrawn
- [x] 2.3 Load the `writing-for-agents` skill, then say in the plan gate of `skills/inbox/SKILL.md` that a build-or-park question that Plannotator keeps stays as the owner left it and gets no second message, and add the refusal and its exit code to the section of `say` in `skills/context/REFERENCE.md`
