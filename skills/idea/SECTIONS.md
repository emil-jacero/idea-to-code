# The sections of a design

This file holds the form of the interface sheet of a design.

## Interface sheet

The interface sheet is the result of the topics interfaces and errors of Program design. Write one block for each row of the seam map that is an interface, under the name of the row.

A block holds three things:

- The exact names that a caller uses: routes, functions, commands, options and files.
- What a caller must know: inputs, results, errors and order.
- What the part hides.

The sheet holds nothing of the inside of a part: the files, types and functions that no caller names stay out of it.

When the seam of a part is a command line, the block names the command, each option, and each exit code with what it means. It names no function inside the script.
