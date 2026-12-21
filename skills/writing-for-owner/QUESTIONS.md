# Questions to the owner

Read this before you write a question. A question holds the answers of four tests, and each yes adds a part of the question. The commands that carry them are `context-send ask` (the fields of an item) and `context-record add question` (the options), as the `REFERENCE.md` of the `idea-to-code:context` skill gives them.

## The four tests

Answer each test honestly, as the owner would. Give four no's only for a question that truly needs no context.

| Test | The question it asks | The part of the question that a yes adds |
| --- | --- | --- |
| `new` | Does the question name something that the thread has not shown? | `topic`: what the question is about, at most three sentences. |
| `shape` | Does the question have a flow, a structure, or a before and an after? | `shows_file`: a file of one fenced block (a Mermaid diagram or a snippet), kept as `shows`. |
| `weight` | Is a wrong pick hard to undo? | `cost`: what a wrong pick costs, in one sentence. |
| `fork` | Do the choices lead to different work? | `leads` on each choice: what the choice leads to, in one sentence. `fork` fits only a question of one pick. |

- A question with at least one yes goes out as an explained question: a section above its block.
- A question with four no's is a quick question: a plain card, with no section.

## The background

The owner has not seen your plan, reports or records. The background of every question is one to three sentences in plain English for that reader.

- Describe a decision, a review, a task or a change in words. Never name it by an id.
- Name a file, a field or a command only when the owner will touch it.
- Say what exists today and why the choice matters.

## Which form fits

- **One pick**: two to four choices, each with what speaks for it and what speaks against it, and one recommendation. Use it for a choice among ways.
- **Several picks** (a card): only when the owner truly picks several things. Explain each box as to someone new, and give no box a name that the thread has not shown.
- **Text**: an answer in the owner's own words, when no list of choices holds the answer.
- One recommendation that covers every box of a list (keep all of these, drop all of those) is one question of one pick with that recommendation. Ask no card of several picks for it.
- A label says what happens to what. "A card answered in the chat closes in the thread" was read as closing the whole thread; "An answer typed in the chat closes only the card" cannot be.

## Cases

- **A card that named things the thread had not shown.** A card asked which of six proposed notes to keep. Its boxes named a capture hook, a stand-in program for Plannotator and three reports that the thread had never shown. The owner answered that the question made no sense and asked to have it explained as if the owner were new. The test `new` was a yes, and the question had gone out as a plain card. The second version said what the notebook of the run is, what the helper program does and why the agent may not decide, and still got a request for extremely simple terms. The third version was one yes-or-no question in very plain words, and the owner answered it at once. Lesson: answer `new` for the thing in each box, and when the second try still fails, ask less and say it simpler.
- **Three cards of several picks in a row.** The owner asked why only multiple choice was asked, and whether the agent could ask a normal question. A keep-or-drop list with one recommendation for every box reads easier as one plain question.
- **A label read as the wrong act.** The label above closed "the thread" in the owner's reading. Read each label as a stranger would, and name what it acts on.
- **Documents beside a guided review.** A guided review does not draw Mermaid diagrams in its read mode. The owner asked three times for the documents themselves, attached as files with a link each, beside the review.
