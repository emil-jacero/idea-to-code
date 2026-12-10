# Does OpenSpec accept a change folder that holds decisions.md?

Question: does `openspec validate --strict` pass on a change folder with a file that OpenSpec does not know?

Check, run on 2026-12-09 with OpenSpec 2.1.1: a scratch project with this repo's `openspec/config.yaml` and the example change of the phases review, `share-file-by-link`, which holds `decisions.md` beside `proposal.md`, `design.md`, `tasks.md`, the specs and the ledger.

    openspec validate share-file-by-link --strict

Result: `validate-output.txt`. The command exits 0 and reports the change as valid. `context-files-keys.txt` holds the keys of `contextFiles` for that change: the file `decisions.md` is in none of them.

Finding: OpenSpec validates a change folder with the extra file, and ignores the file.
