## 1. A lead from record to issue text

- [x] 1.1 Add tests in `maintainer/test_context_leads.py` at the command lines of `context-record`, `context-print`, `context-search` and `context-output`, on a scratch run folder, for the scenarios "A lead is added" and "A lead from record to issue text"
- [x] 1.2 Add the type file `lead` under `skills/context/context_core/types/`, with its required fields, its searchable fields and its states `planned`, `fixed`, `sent`, `kept` and `dropped`
- [x] 1.3 Add the minimal `leads` print to `context-print`, the minimal `find` to `context-search`, and the minimal `issue` to `context-output`

## 2. The state of a lead and the order of the list

- [x] 2.1 Add tests in `maintainer/test_context_leads.py` for the scenarios "A lead with no file is refused", "A status with a state a lead does not have", "A lead with no status", "A status sets the state", "The newest status wins", "Open leads come first", "Each row shows its run, phase, file and status" and "A run with no lead", with expected files in `maintainer/fixtures/context/leads/`
- [x] 2.2 Make the `leads` print replay the statuses, put open leads first and print the columns Run, Phase, File, Status and Lead

## 3. The list over every run, and in a file

- [x] 3.1 Add tests in `maintainer/test_context_leads.py` for the scenarios "One run by default", "Every run of the project", "A status from a later run", "The list goes to a file", "A folder that does not exist" and "Leads print with no run folder", on a fixture project with two run folders
- [x] 3.2 Add `--all` and `--out` to the `leads` print

## 4. Lead cards and the home path check

- [x] 4.1 Add tests in `maintainer/test_context_leads.py` for the scenarios "One card per open lead", "A card names the lead and its file", "No open lead", "A home path in a lead" and "The resume print lists the open leads"
- [x] 4.2 Add `--cards` to the `leads` print, in the card form of the `idea-to-code:inbox` skill, and the home path check on its output
- [x] 4.3 Add the open leads of the run, with their files, to `context-print resume`

## 5. Keyword search

- [x] 5.1 Add tests in `maintainer/test_context_search.py` at the command line of `context-search`, on a fixture corpus in `maintainer/fixtures/context/search/` with known repeat groups, for the scenarios "A repeat in other words is found", "Words with a shared stem match", "The best hit is first", "The text comes from standard input", "No hit", "A word of the quote that the summary dropped", "A field that the type file marks", "A field that the type file does not mark", "This run only", "Every run", "The default limit", "A given limit", "A type filter", "Search with no run folder" and "An unknown option"
- [x] 5.2 Write the keyword index and ranking of `context-search find`, with light stemming over the quote, the summary, the tags and the fields that a type file marks
- [x] 5.3 Add `--all`, `--type`, `--limit` and the text from standard input

## 6. The rerank

- [x] 6.1 Add tests in `maintainer/test_context_search.py` with a stub model command named by `CONTEXT_MODEL`, for the scenarios "The model picks among the hits", "The model picks none", "The model gets the text on standard input", "The model is off", "The model command fails" and "The log is unchanged"
- [x] 6.2 Add `--rerank`: one model call over the top 20 hits through the model call of the core, the picks marked `may repeat`, and the fall back with one line

## 7. The search in the batch card and the net

- [x] 7.1 Add tests in `maintainer/test_context_print_batch.py` for the scenarios "A proposal that repeats an earlier record", "A proposal with no earlier record" and "A proposal does not repeat itself", and in `maintainer/test_context_propose.py` for the scenarios "A choice that is recorded in other words" and "A choice that is not recorded", with the stub model command
- [x] 7.2 Make `context-print batch` search the project at print time for each waiting proposal and print the `May repeat` line
- [x] 7.3 Make `context-propose transcript` ask the search with the rerank whether a candidate is recorded, and drop the candidate that the rerank picks

## 8. Drafts of confirmed outputs

- [x] 8.1 Add tests in `maintainer/test_context_output.py` at the command line of `context-output`, on a scratch run folder with confirms and proposals, for the scenarios "A rule draft", "A check draft", "A decision record draft", "A glossary term draft", "The first line", "The file name" and "The name exists"
- [x] 8.2 Write `context-output draft`: the map from a confirm to an output, the draft templates, the `Target:` line (the repo guide for a rule or a check, the glossary file for a term, `ADR folder` for a decision record) and the file name

## 9. A draft once, and no draft for the rest

- [x] 9.1 Add tests in `maintainer/test_context_output.py` for the scenarios "The confirm is marked", "A second run writes nothing", "Keep as it is", "Dropped", "No confirm" and "A home path in a quote"
- [x] 9.2 Make `context-output draft` append the `status` `drafted`, skip a confirm that has one or names no output, and refuse a draft that holds a home path

## 10. The issue text and its refusals

- [x] 10.1 Add tests in `maintainer/test_context_output.py`, with a stub `gh` command named by `CONTEXT_GH`, for the scenarios "The issue text", "A planned or kept lead is printed", "A lead the owner chose to send is printed", "Nothing is created", "A lead that was fixed", "A home path in the lead", "No such id" and "Issue with no run folder"
- [x] 10.2 Write the refusals and the full text of `context-output issue`: title, blank line and body from a lead that is open, `planned` or `kept`, or `sent` with no issue in `ref`; a `fixed` or `dropped` lead, and a `sent` lead with an issue, is refused
- [x] 10.3 Describe the leads print, the search, the outputs and the choice on each lead card in `docs/reference/verify.md`

## 11. The owner's choice on a lead card becomes a status

- [x] 11.1 Add tests in `maintainer/test_context_inbox.py` with fixture copies of Plannotator's JSONL that hold answered lead cards (field names only, made-up text), for the scenarios "Each choice of a lead card gives its state", "A send card lets the issue be printed" and "A lead card is no fault"
- [x] 11.2 Make `skills/context/context-inbox.py` match an answered card against the lead cards of the leads of the run, and write a `status` by `owner` on the lead, one to one: `planned`, `sent`, `kept` or `dropped`, with the note as `why`

## 12. Fix round 1

- [x] 12.1 Add tests for the scenarios "A second card of the same lead", "One shared word is no repeat", "A common word is not counted" and "Another proposal is never named", and for `context-print leads --out` with a folder as its path
- [x] 12.2 Make `context-inbox read` match a card against every lead of the run and write a second pick as a newer status, with no fault; build the first line of a lead card in one place for the print and the reader; set the common words aside before the stem in the `May repeat` line
- [x] 12.3 Read the run folders of a project with one core function, use one loader and public helpers of the search module, make `leads --out` to a folder a wrong call, and write the `drafted` status with the source of `context-output`
- [x] 12.4 Correct `skills/context/REFERENCE.md`, `docs/reference/verify.md` and `docs/design/context-system.md` where verify 1 found them false, and add a `lead` entry to `GLOSSARY.md`

## 13. Fix round 2

- [x] 13.1 Say in `skills/context/REFERENCE.md`, `docs/reference/verify.md` and `docs/design/context-system.md` that own words on a lead card leave the lead as it is, the two summaries linked to section 5.3 of the reference
- [x] 13.2 Load the artifact extractor and the prints with `context_core.load_command`, word a lead as the glossary does, correct the docstring typo, and name every user of `project_records`

## 14. Fix round 3

- [x] 14.1 Define a lead in one way across `GLOSSARY.md`, `skills/context/REFERENCE.md`, `docs/design/context-system.md` and the spec's Purpose: anything a verify pass saw and did not act on, a smell, a suggestion, or a finding or bug that the owner chose to leave; and name every user of `load_command`
