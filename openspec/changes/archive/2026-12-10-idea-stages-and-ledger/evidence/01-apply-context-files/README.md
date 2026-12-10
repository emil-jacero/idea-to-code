# Which files OpenSpec hands to the writers of a build

Question: does a file `decisions.md` in a change folder reach the writers of the build?

Check, run on 2026-12-09 with OpenSpec 2.1.1 in the repo, on the active change `runbook-road`:

    openspec instructions apply --change runbook-road --json

Result: `contextFiles` holds four keys: `proposal`, `specs`, `design` and `tasks`. Each lists the files of that artifact (`context-files.json`, with the paths cut to the part after `openspec/`). No key lists another file of the change folder.

Finding: a new file in the change folder is not handed to the writers by OpenSpec. A brief that should hold `decisions.md` must name the file itself.
