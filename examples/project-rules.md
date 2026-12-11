# Text rules

This file is the template of the `## Text rules` section of a project, for the `idea-to-code` skills: the heading, and under it every label with its default written out. The section goes into the repo guide (`AGENTS.md`, else `CLAUDE.md`), because the agent tool loads only the repo guide at every session start, and issue and comment text is written with no skill loaded.

The six other sections of a project's rules (commit, release, pull request, merge, decision records and written standards) stand under `repo.rules` in the `i2c.yaml` at the root of the repo. See `i2c.yaml` in this folder: it shows every key with its default.

How to fill it in:

- A repo with no text rules of its own needs no heading. Every default then holds.
- Under the heading, delete each line that equals the default, and edit the rest. An absent label keeps its default.
- A *point* is a line or a list item that starts with a label and a colon. It replaces only the default of that label. The value `none` switches the default off and nothing more. So `Scope: none` means that a scope is not required, and a scope is still allowed. A repo that forbids a scope also writes an added rule. The same holds for a key of `i2c.yaml`: `repo.rules.commit.scope` is the `Scope:` of that example.
- The value `none` is refused on `Tags:`, on `Publishing:` and on `Mentions:`, because the default of each is a ban. A skill that reads it stops, and asks the owner for the rule in words. Of the three, only `Mentions:` stands in this section. `Tags:` and `Publishing:` are the keys `repo.rules.release.tags` and `repo.rules.release.publishing` of `i2c.yaml`.
- Every other line of the section is an *added rule*. The skill follows it as written. It wins only over a default that has no label. To change a default that has a label, write the label.
- Every path stays inside the repo. A skill stops and asks the owner one question when a line of the section names a path that is not in the repo.
- A note between `<!--` and `-->` is for you and is not a rule. Delete it, and delete the lines above the heading.

## Text rules

<!--
Read by `idea-to-code:commit` and `idea-to-code:pr`.
`Attribution:` gives the exact line in a code span, with "optional" or "required".
`Mentions:` gives the words that look like a mention, their safe form, and whether a code span protects.
-->

- Attribution: no attribution line.
- Mentions: no `@` before a word, code spans and fenced code included. Glue the `@` to a word or drop it. Search the text for `@` before it is sent.
