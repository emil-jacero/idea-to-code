## 1. Ledger additions

- [ ] 1.1 Add tests at the command line of `ledger.py` for the scenarios "A runbook step", "An unknown step", "A finding is added", "A finding of an unknown kind", "A finding is fixed", "A decision cannot be fixed" and "Another type"
- [ ] 1.2 Let `event` take the steps `runbook-capture`, `runbook-run` and `runbook-learn`
- [ ] 1.3 Add `finding add` and `finding fix`, and let `check` accept the type `finding` with its fields
- [ ] 1.4 Describe the three steps and the two finding commands in `skills/ledger/SKILL.md` and in `skills/grilling/LEDGER.md` and `RUN.md`

## 2. Runbook check script

- [ ] 2.1 Add tests at the command line of the check script, on runbook files and settings files in a scratch operations repo, for the scenarios "A runbook in the form", "A runbook without its destructive list", "A section out of order", "A missing file", "Rules are added", "A second run changes nothing" and "A rule that the runbook no longer names stays", and for a run plan in and out of its form
- [ ] 2.2 Write `skills/runbook/check_runbook.py` with the commands `runbook`, `plan` and `ask-rules`

## 3. Runbook skill and the three commands

- [ ] 3.1 Add tests at `maintainer/check_tree.py` on a copy of the repo tree for the scenarios "The commands in the plugin", "A runbook command folder with a second file" and "The folder ships empty"
- [ ] 3.2 Write `skills/runbook/SKILL.md` with the form of a runbook and of a run plan, and how to run the check script
- [ ] 3.3 Write `skills/runbook-capture/SKILL.md`, `skills/runbook-run/SKILL.md` and `skills/runbook-learn/SKILL.md`, in harness-neutral words, with the Inbox and the review gate where the review tool is Plannotator
- [ ] 3.4 Add `runbooks/README.md` to the plugin
- [ ] 3.5 Teach `maintainer/check_tree.py` the runbook skill, the three runbook commands and the `runbooks/` folder, and name the runbook commands in `README.md`, `skills/CREDITS.md` and the two plugin manifests

## 4. Reference document and word cap

- [ ] 4.1 Add tests at `maintainer/check_tree.py` on a copy of the repo tree for the scenarios "The repo holds the nine documents and no WORKFLOW.md", "A missing reference document fails check_tree.py", "The reference documents link to the owning skill files", "Reference documents at the baseline size fail check_tree.py" and "The reference lists the runbook road"
- [ ] 4.2 Write `docs/reference/operations.md`, and list it in `docs/reference/README.md`
- [ ] 4.3 Set the cap of the reference documents in `maintainer/check_tree.py` to 21,500 words, and list `operations.md` among the reference documents

## 5. Site page of the tenth document

- [ ] 5.1 Change the tests of the site build at the command line of `build_site.py` for the scenarios "The real tree builds into the site" and "A link between reference documents", with 14 pages
- [ ] 5.2 Add `docs/reference/operations.md` to the pages of `maintainer/build_site.py`
