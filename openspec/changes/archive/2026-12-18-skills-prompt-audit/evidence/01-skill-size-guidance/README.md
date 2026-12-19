# What Anthropic recommends on the size of a skill

Question: how large should a `SKILL.md` be, and what does Anthropic say about reference files?

Read on 2026-12-17 from two pages of Anthropic's documentation. Each claim below quotes the page that owns it.

- Best practices: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- Overview: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview

## Claims

1. **The body of a `SKILL.md` stays under 500 lines.**
   Best practices, section "Progressive disclosure patterns": "Keep the `SKILL.md` body under 500 lines for optimal performance." and "Split content into separate files when approaching this limit." The section "Token budgets" repeats it: "Keep the `SKILL.md` body under 500 lines for optimal performance. If your content exceeds this, split it into separate files using the progressive disclosure patterns described earlier."

2. **The instructions of a skill, the body of `SKILL.md`, cost under 5k tokens.**
   Overview, the table of the three levels: "**Level 2: Instructions** | When Skill is triggered | Under 5k tokens | `SKILL.md` body with instructions and guidance".

3. **The documentation gives no limit in words or in characters.**
   Neither page states one. The two figures above, lines and tokens, are the only size figures for the body.

4. **A reference file costs nothing until it is read, and has no size limit.**
   Overview, the same table: "**Level 3+: Resources** | As needed | None until accessed | Bundled files. Reference files load into context when read." Overview, "The Skills architecture": "No practical limit on bundled content: Files don't consume context until accessed".

5. **A reference file is linked directly from `SKILL.md`, one level deep.**
   Best practices, section "Avoid deeply nested references": "Claude might partially read files when they're referenced from other referenced files." and "**Keep references one level deep from `SKILL.md`**. All reference files should link directly from `SKILL.md` to ensure Claude reads complete files when needed."

6. **A reference file of more than 100 lines has a table of contents at its top.**
   Best practices, section "Structure longer reference files with a table of contents": "For reference files longer than 100 lines, include a table of contents at the top."

7. **Only the name and the description of a skill load at the start of a session.**
   Overview, the same table: "**Level 1: Metadata** | Always (at startup) | ~100 tokens per Skill | `name` and `description` from YAML frontmatter".

## Not settled

- How many characters of this repo's skill text make one token. The documentation gives no rate. The plan uses 4 characters for one token as a rough rule, which is the plan's own assumption and no claim of the documentation.
