# Does a guided review take a diff of Markdown files only? (2026-12-07)

Question: the plan gate is a guided review of the diff that adds the change folder (q38, q41). The Inbox help says `submit_guide` takes "code diffs only". Is a patch that holds only Markdown files accepted?

## What was run

- `plan.patch`: `git diff 5601ea8 92b9617` of the `proposal.md` and `design.md` of the archived chief-of-staff change: two new Markdown files, 259 lines.
- `guide.json`: a guide with two chapters, one per file, in the shape `get_guide_brief` gives.
- `plannotator guide export --guide guide.json --patch plan.patch --out guide.html`, Plannotator 0.29.21. The help of `guide export` says its validation is strict and names any file of the guide that the patch lacks, and the Inbox help says that `submit_guide` applies the same checks to a guide and its patch.

## Result

Exit 0: "Exported Chief of staff plan (26 KB)". `export.log` holds the output, `guide.html` was the export; it is not kept, because the viewer page it holds is generated. The validator takes a Markdown-only patch.

## Not settled here

Nothing was sent to the Inbox, so the owner's line comments and verdict on such a guide are not tried. The one live trial at verify (q22) covers them.
