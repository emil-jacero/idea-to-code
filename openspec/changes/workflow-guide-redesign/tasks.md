# Tasks

## 1. The checker and the walkthrough page

- [x] 1.1 In `maintainer/test_check_page.py`, add sample pages in the form of the walkthrough and one test per scenario of S1; remove the tests of pointers, figure parity, captions and the old ids, and the real-page test of the old page; verify the new tests fail on the current `check_page.py` for the right reason
- [x] 1.2 In `maintainer/check_page.py`, remove checks 2, 4, 10 and 10b and the reading of `docs/reference/`, set the word limit to 2,500, and add the checks of the screens, the closing links, the panel and its steps, the owner note, the What if, the loop diagram and the relative links, as `design.md` says; verify `python3 -m unittest maintainer.test_check_page` passes
- [x] 1.3 In `maintainer/test_check_page.py`, add the real-page test of the walkthrough; in `maintainer/test_workflow_html.py` and `maintainer/test_diagrams.py`, remove the tests of the old page and keep a guard that `check_page.py` passes; verify the real-page test fails on the current page
- [x] 1.4 Rewrite `workflow.html` as the walkthrough of `design.md`: the first screen, the five phase screens with their panels, owner notes, What if and loop diagrams, the closing screen, the style and the script; verify `python3 -I maintainer/check_page.py` passes
- [x] 1.5 Open `workflow.html#build` in a browser, step the panel, and open the page with JavaScript off; write what each check showed to `evidence/02-page-by-hand/` of this change, and keep a screenshot of each in the run folder of this change, because the leak check of `check_tree.py` reads PNG bytes; verify the note names both scenarios

## 2. The docs follow the page

- [ ] 2.1 In `maintainer/test_check_page.py`, change the test of `maintainer/README.md` to require the limit of 2,500 and no `data-src` pointer rule; verify it fails on the current README
- [ ] 2.2 Update `maintainer/README.md`, the reading table and the part on editing the page in `README.md`, and the sentence on the kept ids in `maintainer/designs/workflow-md-anchors.md`, as `design.md` says; verify `python3 -m unittest` shows no failure of its own and `python3 -I -B maintainer/check_tree.py` shows no failure of this change
