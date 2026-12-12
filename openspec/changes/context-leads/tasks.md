## 1. A lead from record to issue text

- [ ] 1.1 Add tests in `maintainer/test_context_leads.py` at the command lines of `context-record`, `context-print`, `context-search` and `context-output`, on a scratch run folder, for the scenarios "A lead is added" and "A lead from record to issue text"
- [ ] 1.2 Add the type file `lead` under `skills/context/context_core/types/`, with its required fields, its searchable fields and its states `planned`, `fixed`, `sent`, `kept` and `dropped`
- [ ] 1.3 Add the minimal `leads` print to `context-print`, the minimal `find` to `context-search`, and the minimal `issue` to `context-output`

## 2. The state of a lead and the order of the list

- [ ] 2.1 Add tests in `maintainer/test_context_leads.py` for the scenarios "A lead with no file is refused", "A status with a state a lead does not have", "A lead with no status", "A status sets the state", "The newest status wins", "Open leads come first", "Each row shows its run, phase, file and status" and "A run with no lead", with expected files in `maintainer/fixtures/context/leads/`
- [ ] 2.2 Make the `leads` print replay the statuses, put open leads first and print the columns Run, Phase, File, Status and Lead

## 3. The list over every run, and in a file

- [ ] 3.1 Add tests in `maintainer/test_context_leads.py` for the scenarios "One run by default", "Every run of the project", "A status from a later run", "The list goes to a file", "A folder that does not exist" and "Leads print with no run folder", on a fixture project with two run folders
- [ ] 3.2 Add `--all` and `--out` to the `leads` print

## 4. Lead cards and the home path check

- [ ] 4.1 Add tests in `maintainer/test_context_leads.py` for the scenarios "One card per open lead", "A card names the lead and its file", "No open lead", "A home path in a lead" and "The resume print lists the open leads"
- [ ] 4.2 Add `--cards` to the `leads` print, in the card form of the `idea-to-code:inbox` skill, and the home path check on its output
- [ ] 4.3 Add the open leads of the run, with their files, to `context-print resume`

## 5. Keyword search

- [ ] 5.1 Add tests in `maintainer/test_context_search.py` at the command line of `context-search`, on a fixture corpus in `maintainer/fixtures/context/search/` with known repeat groups, for the scenarios "A repeat in other words is found", "Words with a shared stem match", "The best hit is first", "The text comes from standard input", "No hit", "A word of the quote that the summary dropped", "A field that the type file marks", "A field that the type file does not mark", "This run only", "Every run", "The default limit", "A given limit", "A type filter", "Search with no run folder" and "An unknown option"
- [ ] 5.2 Write the keyword index and ranking of `context-search find`, with light stemming over the quote, the summary, the tags and the fields that a type file marks
- [ ] 5.3 Add `--all`, `--type`, `--limit` and the text from standard input

## 6. The rerank

- [ ] 6.1 Add tests in `maintainer/test_context_search.py` with a stub model command named by `CONTEXT_MODEL`, for the scenarios "The model picks among the hits", "The model picks none", "The model gets the text on standard input", "The model is off", "The model command fails" and "The log is unchanged"
- [ ] 6.2 Add `--rerank`: one model call over the top 20 hits through the model call of the core, the picks marked `may repeat`, and the fall back with one line

## 7. The search in the batch card and the net

- [ ] 7.1 Add tests in `maintainer/test_context_print_batch.py` for the scenarios "A proposal that repeats an earlier record", "A proposal with no earlier record" and "A proposal does not repeat itself", and in `maintainer/test_context_propose.py` for the scenarios "A choice that is recorded in other words" and "A choice that is not recorded", with the stub model command
- [ ] 7.2 Make `context-print batch` search the project at print time for each waiting proposal and print the `May repeat` line
- [ ] 7.3 Make `context-propose transcript` ask the search with the rerank whether a candidate is recorded, and drop the candidate that the rerank picks

## 8. Drafts of confirmed outputs

- [ ] 8.1 Add tests in `maintainer/test_context_output.py` at the command line of `context-output`, on a scratch run folder with confirms and proposals, for the scenarios "A rule draft", "A check draft", "A decision record draft", "A glossary term draft", "The first line", "The file name" and "The name exists"
- [ ] 8.2 Write `context-output draft`: the map from a confirm to an output, the draft templates, the `Target:` line (the repo guide for a rule or a check, the glossary file for a term, `ADR folder` for a decision record) and the file name

## 9. A draft once, and no draft for the rest

- [ ] 9.1 Add tests in `maintainer/test_context_output.py` for the scenarios "The confirm is marked", "A second run writes nothing", "Keep as it is", "Dropped", "No confirm" and "A home path in a quote"
- [ ] 9.2 Make `context-output draft` append the `status` `drafted`, skip a confirm that has one or names no output, and refuse a draft that holds a home path

## 10. The issue text and its refusals

- [ ] 10.1 Add tests in `maintainer/test_context_output.py`, with a stub `gh` command named by `CONTEXT_GH`, for the scenarios "The issue text", "A planned or kept lead is printed", "A lead the owner chose to send is printed", "Nothing is created", "A lead that was fixed", "A home path in the lead", "No such id" and "Issue with no run folder"
- [ ] 10.2 Write the refusals and the full text of `context-output issue`: title, blank line and body from a lead that is open, `planned` or `kept`, or `sent` with no issue in `ref`; a `fixed` or `dropped` lead, and a `sent` lead with an issue, is refused
- [ ] 10.3 Describe the leads print, the search, the outputs and the choice on each lead card in `docs/reference/verify.md`

## 11. The owner's choice on a lead card becomes a status

- [ ] 11.1 Add tests in `maintainer/test_context_inbox.py` with fixture copies of Plannotator's JSONL that hold answered lead cards (field names only, made-up text), for the scenarios "Each choice of a lead card gives its state", "A send card lets the issue be printed" and "A lead card is no fault"
- [ ] 11.2 Make `skills/context/context-inbox.py` match an answered card against the lead cards of the leads of the run, and write a `status` by `owner` on the lead, one to one: `planned`, `sent`, `kept` or `dropped`, with the note as `why`
