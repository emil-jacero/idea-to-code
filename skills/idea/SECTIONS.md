# The sections of a design

This file holds the form of the interface sheet and of the Libraries section of a design.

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
