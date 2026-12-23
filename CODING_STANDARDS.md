# Coding standards

The written standards of this repo. The code review holds each change to them.

## Interfaces

- A record that names a file and a line also names the commit at which it was written, so the same lines can be found again. Why: a file and a line alone drift as the code changes (the owner, 2026-12-13).

## Layout and names

- A script of the repo is written in Python, so its tests run in `maintainer/run_tests.py` with the rest. Why: one language and one test runner (the owner, 2026-12-21).
- A runnable check kept as evidence in a change folder (`openspec/changes/<change>/evidence/`) is exempt: it stays in the language it ran in, because evidence is what ran. Why: a rewritten check is no longer the check whose outcome the change relies on (the owner, 2026-12-22).
