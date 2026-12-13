# The orders service

## Workspace

This folder is a workspace: it holds child repos, and the work of the flow happens in them. The workspace stores no code, no term and no decision of its own. Each child repo is set up on its own, and holds its own `i2c.yaml`.

| Repo | Folder | What it holds | Set up |
| --- | --- | --- | --- |
| orders-service | orders-service | The orders service | yes |
| billing-service | billing-service | The billing service | yes |

Work goes to one of three places:

- An enhancement, a major feature of several repos, goes to the OpenSpec store that `workspace.openspec_store` in `i2c.yaml` names.
- One change in one repo goes to that repo, which runs the flow with its own `i2c.yaml`.
- Work of several repos that is no enhancement becomes one run of the workspace, which ends with the repos in merge order and one idea line for each.

When the place of the work is unclear, ask the owner one question that names the candidate places.

## Shared terms and decisions

The workspace stores no term and no decision. A decision that binds several repos goes to the OpenSpec store of the workspace, to a tracking issue, or nowhere when it needs no record. A term that several repos use goes to the glossary of each repo that uses it.

## Local development

Run `make dev` to start the service and its database.
