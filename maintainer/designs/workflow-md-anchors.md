# The map of the old WORKFLOW.md anchors

`WORKFLOW.md` held the whole flow in one file, with 58 heading anchors. Its text now stands in the
nine documents of `docs/reference/`. This map has one row per heading of the old file: the old
anchor, the old heading, and the document and anchor that hold its text now. Where the text of
one old heading went to several places, the row names each place, the main one first.

Use the map to move a link or a pointer that names an old anchor:

- A page pointer (`data-src` of `workflow.html`) takes the form `<document>#<anchor>`, the
  document without `.md`: `per-slice` becomes `build#stage-3-tests-first`.
- A link from a project's profile takes the path of the document:
  `WORKFLOW.md#per-slice` becomes `docs/reference/build.md#stage-3-tests-first`.

The page keeps each old anchor as an id, so an old link into `workflow.html` still works.

| Old anchor | Old heading | Now in |
| --- | --- | --- |
| `#idea-to-code` | Idea to Code | `README.md#idea-to-code` |
| `#1-start-here` | 1. Start here | `README.md#what-the-flow-is`, `README.md#who-does-what`, `README.md#how-the-agent-asks-a-question`, `README.md#the-rules-of-every-phase` |
| `#2-the-path-five-steps-from-an-idea-to-main` | 2. The path: five steps from an idea to main | `README.md#the-phases-and-their-stages` |
| `#step-1-explore` | Step 1: Explore | `explore.md#phase-1-explore` |
| `#the-explore-command` | The explore command | `explore.md#the-explore-command` |
| `#the-grill` | The grill | `explore.md#the-grill` |
| `#the-ledger` | The ledger | `README.md#the-ledger` |
| `#the-run-folder` | The run folder | `README.md#the-run-folder` |
| `#the-track-question` | The track question | `explore.md#the-track-question` |
| `#step-2-propose` | Step 2: Propose | `propose.md#phase-2-propose` |
| `#the-change-folder` | The change folder | `propose.md#the-change-folder` |
| `#the-slices-section` | The Slices section | `propose.md#the-slices-section` |
| `#the-task-sections` | The task sections | `propose.md#the-task-sections` |
| `#step-3-build` | Step 3: Build | `build.md#phase-3-build` |
| `#before-the-first-slice` | Before the first slice | `build.md#stage-2-set-up` |
| `#per-slice` | Per slice | `build.md#stage-3-tests-first`, `build.md#stage-4-code` |
| `#when-a-part-fails` | When a part fails | `build.md#when-a-part-fails` |
| `#a-disputed-test` | A disputed test | `build.md#a-disputed-test` |
| `#a-bug-found-during-the-build` | A bug found during the build | `build.md#a-bug-found-during-the-build` |
| `#the-final-report` | The final report | `build.md#the-final-report` |
| `#step-4-verify` | Step 4: Verify | `verify.md#phase-4-verify` |
| `#the-verify-rules-file` | The verify rules file | `verify.md#the-verify-rules-file` |
| `#the-fix-round` | The fix round | `verify.md#the-fix-round` |
| `#step-5-pull-request-and-archive` | Step 5: Pull request and archive | `pull-request-and-archive.md#phase-5-pull-request-and-archive` |
| `#the-pull-request` | The pull request | `pull-request-and-archive.md#stage-2-pull-request` |
| `#the-archive` | The archive | `pull-request-and-archive.md#stage-1-archive` |
| `#the-merge` | The merge | `pull-request-and-archive.md#stage-3-merge` |
| `#after-main` | After main | `pull-request-and-archive.md#after-main` |
| `#3-other-roads` | 3. Other roads | `other-roads.md#other-roads` |
| `#a-small-change` | A small change | `other-roads.md#a-small-change` |
| `#the-fast-path` | The fast path | `other-roads.md#the-fast-path` |
| `#no-slices-section` | No Slices section | `other-roads.md#no-slices-section` |
| `#a-bug` | A bug | `other-roads.md#a-bug` |
| `#work-outside-a-change` | Work outside a change | `other-roads.md#work-outside-a-change` |
| `#4-optional-parts` | 4. Optional parts | `optional-parts.md#optional-parts` |
| `#an-enhancement-store` | An enhancement store | `optional-parts.md#an-enhancement-store` |
| `#an-entry` | An entry | `optional-parts.md#an-entry` |
| `#from-draft-to-delivered` | From draft to delivered | `optional-parts.md#from-draft-to-delivered` |
| `#corrections` | Corrections | `optional-parts.md#corrections` |
| `#a-tracker-issue-for-several-repos` | A tracker issue for several repos | `optional-parts.md#a-tracker-issue-for-several-repos` |
| `#opening-the-issue` | Opening the issue | `optional-parts.md#opening-the-issue` |
| `#while-the-changes-run` | While the changes run | `optional-parts.md#while-the-changes-run` |
| `#closing-the-issue` | Closing the issue | `optional-parts.md#closing-the-issue` |
| `#many-repos-in-one-workspace` | Many repos in one workspace | `optional-parts.md#many-repos-in-one-workspace` |
| `#the-kit-in-every-repo` | The kit in every repo | `optional-parts.md#the-kit-in-every-repo` |
| `#release-rules-tied-to-commit-types` | Release rules tied to commit types | `optional-parts.md#release-rules-tied-to-commit-types` |
| `#a-repo-without-specs` | A repo without specs | `optional-parts.md#a-repo-without-specs` |
| `#owner-gates` | Owner gates | `optional-parts.md#owner-gates` |
| `#5-setting-up-a-project` | 5. Setting up a project | `setup.md#setting-up-a-project` |
| `#what-a-repo-needs-before-its-first-change` | What a repo needs before its first change | `setup.md#what-a-repo-needs-before-its-first-change` |
| `#openspec` | OpenSpec | `setup.md#openspec` |
| `#steering-verify` | Steering verify | `setup.md#steering-verify` |
| `#steering-the-build` | Steering the build | `setup.md#steering-the-build` |
| `#the-repos-own-files` | The repo's own files | `setup.md#the-repos-own-files` |
| `#the-kit` | The kit | `setup.md#the-kit` |
| `#the-skills` | The skills | `setup.md#the-skills` |
| `#credit-and-licence-duties` | Credit and licence duties | `setup.md#credit-and-licence-duties` |
| `#the-projects-profile` | The project's profile | `setup.md#the-projects-profile` |
