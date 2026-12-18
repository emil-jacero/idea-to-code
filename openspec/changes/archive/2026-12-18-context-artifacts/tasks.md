## 1. A path in a message

- [x] 1.1 Add tests at the command line of `context-artifacts scan` on a scratch git repo for the scenarios "A tracked path in a message", "A text with no mention", "No run folder" and "No repo", in `maintainer/test_context_artifacts.py`, with the helper that builds the scratch repo
- [x] 1.2 Write `skills/context/context-artifacts.py` with `scan`: read the text, find paths, stamp `exists`, `mtime` and `is_dir`, append one `artifact` record through the core, print its line, and exit 0 or 2

## 2. Commits

- [x] 2.1 Add tests at the command line for the scenarios "A short hash of a known commit", "A hex word that is no commit", "A commit link of GitHub" and "A commit with no GitHub remote"
- [x] 2.2 Add the commit matcher: accept a hash only when `git cat-file` finds it, resolve it to the full hash, read the slug from the `origin` remote, take a GitHub commit link as it stands, and with no GitHub remote record the full hash with `repo` null

## 3. URLs and claude.ai links

- [x] 3.1 Add tests at the command line for the scenarios "A plain URL", "A path inside a URL is not a path", "A claude.ai artifact link" and "An example URL"
- [x] 3.2 Add the URL matcher: mask each URL before the other matchers run, drop the trailing slash, drop the query of a claude.ai link, and mark `localhost`, `127.0.0.1` and `example.` as `maybe_example`

## 4. Pull requests and issues

- [x] 4.1 Add tests at the command line for the scenarios "A reference with a repo", "A PR word with no repo", "A bare number is skipped", "A GitHub pull request link", "An example reference" and "A PR word with no GitHub remote"
- [x] 4.2 Add the matcher for `owner/repo#N`, for the words `PR`, `pull request`, `pull` and `issue` before `#N`, and for GitHub pull request and issue links, all as kind `pr_or_issue`, with `repo_assumed` and `maybe_example`, and `#N` with `repo` null when the checkout has no GitHub remote

## 5. The state of a pull request or issue

- [x] 5.1 Add the stub `gh` fixture under `maintainer/fixtures/context/artifacts/` and tests at the command line, with `CONTEXT_GH` naming it, for the scenarios "The stub reports a state", "The stub fails", "No gh command", "A gh call past its time limit", "A scan with no stamp", "The stamp of a pending mention" and "A second stamp writes nothing"
- [x] 5.2 Add the state stamp: run the command named by `CONTEXT_GH` (default `gh`) with no shell and a time limit of 5 seconds, read `state` from its JSON, and write `unknown` on any failure or past the limit
- [x] 5.3 Add `scan --no-stamp`, which records `pending` and runs no `gh`, and the subcommand `stamp`, which appends one later record for each pending place, naming it in `about`

## 6. Path rules and normalization

- [x] 6.1 Add tests at the command line for the scenarios "A placeholder, a glob and a date", "A glob stem", "A slice prefix", "An absolute fragment", "An absolute path inside the repo", "A path under the home folder", "A path that is gone" and "A folder"
- [x] 6.2 Add the false-hit rules for paths, the strip of the `S<n>/` prefix, and the normalization to a repo path or a `<home>/` path

## 7. Bare file names

- [x] 7.1 Add tests at the command line for the scenarios "One tracked file", "Several tracked files" and "No tracked file"
- [x] 7.2 Add the bare-name matcher over `git ls-files`, with `ambiguous` and `candidates`

## 8. Fences, repeats and ids

- [x] 8.1 Add tests at the command line for the scenarios "A mention in a fence", "A location named twice", "A second scan of the same text", "An Inbox message id" and "A session id"
- [x] 8.2 Add the `in_fence` mark, the one record for each location and source (also against the records already in the log), and the matchers for `msg_` ids and UUIDs

## 9. The transcript

- [x] 9.1 Add the fixture transcript, a fixture sub-agent transcript and tests at the command line of `context-artifacts transcript` for the scenarios "User, assistant and tool lines", "Paths in tool output", "A pr-link line", "Lines before the start time", "A sub-agent's transcript" and "No transcript for the session"
- [x] 9.2 Add `transcript`: find the file of the session and those of its sub-agents, read each line, take the author from the line kind, keep only four kinds from a tool result, record a `pr-link` line, honour `--since`, and exit 2 with no transcript

## 10. The Inbox reader hands over each message

- [x] 10.1 Add the fixture Inbox lines and tests at the command line of `context-inbox read` for the scenarios "A message of the owner", "A message of an agent" and "A message read again"
- [x] 10.2 Let the Inbox reader call `scan --no-stamp` for the subject and the body of each new message of a linked thread, with its source and its author

## 11. No private content

- [x] 11.1 Add tests at the command line for the scenarios "No text around the mention", "A home path in a mention" and "Shell characters in a text"
- [x] 11.2 Check that no record field holds message text, that every field goes through the home-path rewrite of the core, and that message text reaches only the matchers

## 12. Fix round 1

- [x] 12.1 Add tests at the command line for the scenarios "A wrong source", "A path with an anchor", "A PR word with no GitHub remote" (no `repo_assumed`), "JSON escapes at the end of a word", "The root of the repo", "Harness lines", "A sub-agent's prompt", "The folder of Claude Code from the environment", "A start time that is no time", "A scan that fails" and "A budget spent before a scan"
- [x] 12.2 Check `--source` before the text is read; skip a repo part whose owner is a top folder; drop the `repo_assumed` mark with no remote; strip trailing JSON escapes and skip the path `.`; credit the owner only with the owner's own lines; read the log once per `transcript` run; write a fault for a failed scan and keep the hand-over to the budget; correct the docstrings of the extractor and the reader

## 13. The reference

- [x] 13.1 Write `skills/context/REFERENCE.md`: every record type and its fields, every command with its flags, output and exits, and the functions of the core library

## 14. Fix round 2

- [x] 14.1 Add tests at the command line for the scenarios "A path with an anchor" (the path record), "A file path with an anchor", "A JSON escape inside a word", "A scan that fails after it wrote a record" and "A kept message whose line is gone", and make the test of "A budget spent before a scan" independent of the speed of the machine
- [x] 14.2 Drop the anchor of a path; end a word at a JSON escape of a line break or a tab; print the lines of a failed scan; write a fault for a kept message whose line is gone; read the raw copy only when a message is kept
- [x] 14.3 Correct `skills/context/REFERENCE.md`, `docs/design/context-system.md` and the docstrings where verify 2 found them false or incomplete

## 15. Fix round 3

- [x] 15.1 Add tests at the command line for the scenarios "A path after a JSON escape" and "A kept message whose line is gone, read again"
- [x] 15.2 Read the text after a JSON escape as a word of its own; write the fault of a kept message that is gone once for each message
- [x] 15.3 Correct the `--budget` exit, the `type_v` sentence and the `tool` source row in `skills/context/REFERENCE.md`, `docs/design/context-system.md` and the reader's docstring; name the new faults and lines in the design's reader interface; make three imprecise lines of the reference exact

## 16. Fix round 4

- [x] 16.1 Correct the `--budget` exit in `skills/context/REFERENCE.md` and `docs/design/context-system.md` so it points to the exit list, and the escape sentence of the reference and of the extractor's docstring
