# Check of the note against its sources

Checked on 2026-12-17. Both pages were opened with WebFetch and read in full.

## Claim 1

"Anthropic's documentation gives two size figures for the body of a SKILL.md, under 500 lines and under 5k tokens, and no limit for a reference file."

Sources:

- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices, section "Progressive disclosure patterns": "Keep the `SKILL.md` body under 500 lines for optimal performance." Section "Token budgets" repeats it: "Keep the `SKILL.md` body under 500 lines for optimal performance. If your content exceeds this, split it into separate files using the progressive disclosure patterns described earlier."
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview, section "How Skills work", table row: "**Level 2: Instructions** | When Skill is triggered | Under 5k tokens | `SKILL.md` body with instructions and guidance".
- Same page, section "The Skills architecture": "**No practical limit on bundled content:** Files don't consume context until accessed, so Skills can include comprehensive API documentation, large datasets, or extensive examples." The table row for Level 3+ reads "None until accessed" as the token cost.
- Best practices, section "Runtime environment": "**No context penalty for large files:** Reference files, data, or documentation don't consume context tokens until actually read."

No other size figure for the body appears on either page; the 64 and 1,024 character limits apply to the frontmatter fields `name` and `description`, not the body. The 100-line figure in "Structure longer reference files with a table of contents" is the point at which a table of contents is advised, not a size limit.

Mark: `confirmed`

## Claim 2

"Anthropic's documentation says to link each reference file directly from SKILL.md, because a file that another reference file points to may be read only in part."

Source: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices, section "Avoid deeply nested references": "Claude might partially read files when they're referenced from other referenced files. When encountering nested references, Claude might use commands such as `head -100` to preview content rather than reading entire files, resulting in incomplete information." and "**Keep references one level deep from `SKILL.md`**. All reference files should link directly from `SKILL.md` to ensure Claude reads complete files when needed."

Mark: `confirmed`
