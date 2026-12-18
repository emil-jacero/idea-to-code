# The sections of a design

This file holds the form of the four sections of a design, and of a small change that has none of them.

A design that has a Slices section holds the four sections before it, in this order: Seam map, Interface sheet, Libraries and Docs. The write stage writes them in every repo. The first line of each section names the level that settled it:

| Section | Level | First line |
| --- | --- | --- |
| Seam map | Architecture design | `Settled at Architecture design.` |
| Interface sheet | Program design | `Settled at Program design.` |
| Libraries | Program design | `Settled at Program design.` |
| Docs | Slices and tests | `Settled at Slices and tests.` |

## Seam map

The seam map is the result of the level Architecture design. Write it as one table with a row for each part of the change.

The columns are Part, Its tests go through, Catches, Misses and Outside systems. The first cell of a row is the name of the part, and the `Seam:` line of a slice names it word for word.

A behaviour that no test proves is a row that says so: write `Not proven by a test` in the cell Its tests go through, and give in Misses the reason why no test proves it, as its record in the log gives it.

A row that says `Not proven by a test` also marks a slice of text only: the `Seam:` line of a slice that changes only text, and whose behaviour no test proves, names only such rows, and the slice has no other field and no kind line for it. The `Seam:` line of a slice that changes code, or that a test proves, names the row that its tests go through.

## Interface sheet

The interface sheet is the result of the topics interfaces and errors of Program design. Write one block for each row of the seam map that is an interface, under the name of the row.

A block holds three things:

- The exact names that a caller uses: routes, functions, commands, options and files.
- What a caller must know: inputs, results, errors and order.
- What the part hides.

The sheet holds nothing of the inside of a part: the files, types and functions that no caller names stay out of it.

When the seam of a part is a command line, the block names the command, each option, and each exit code with what it means. It names no function inside the script.

## Libraries

The Libraries section is the result of the topic libraries of Program design. It names each library that the change adds, and each library whose version it changes.

Write one line for each library, with its package system, its name, its version, the word `new` or `known` for whether the repo already has it, and its sheet, the path of `sheet.md` in the folder of the check.

A library that the plan could not check stands with the words that it was not checked, in place of a sheet: a library that the owner names as private, a library of a registry of its own, a library with side steps off, and a library that the owner names and that no sheet covers.

When the change adds no library and changes no version, the section holds the word `none`.

## Docs

The Docs section is the result of the level Slices and tests. It says what the docs of the repo must learn from the change, so that the docs writer and the verify run have a list to work through.

The section holds four lists under the headings `### New`, `### Changed`, `### Retired` and `### Removed`, in that order. A list with no item holds the word `none`, and a change that alters nothing that a doc says holds `none` in each of the four.

- An item of New says what a reader must learn and names the doc that will say it.
- An item of Changed names a behaviour that changes and the words to search the docs for.
- An item of Retired is a name that must be gone from the docs.
- An item of Removed is a doc, or a section of one, that has no subject left.

When a change renames a command, Retired holds the old name and Changed holds the behaviour with the words to search for. When a change removes a feature that one doc describes and nothing else, Removed holds the path of that doc.

## A small change

A small change (one repo, at most two task sections) with no design holds none of the four sections. Its seam stands on the `Seam:` line under the heading of each task section.

A small change that adds a library or changes a version is written with a design that holds the Libraries section.
