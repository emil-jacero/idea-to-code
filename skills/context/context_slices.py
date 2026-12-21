"""context_slices: read the slices of a change folder, for `context-send`."""
import os
import re


def read(change):
    """The slices of a change folder: `(numbers, boxes)`, the numbers of the headings `### S<n>:` under
    `## Slices` of `design.md`, and `{n: (ticked, all)}` for the section `## <n>.` of `tasks.md`. None when
    the folder or a file of it is missing, cannot be read, or holds no slice."""
    try:
        with open(os.path.join(change, "design.md"), encoding="utf-8") as handle:
            design = handle.read().splitlines()
        with open(os.path.join(change, "tasks.md"), encoding="utf-8") as handle:
            tasks = handle.read().splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    numbers, in_slices, fence = [], False, False
    for line in design:
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        heading = None if fence else re.match(r"(#{2,3}) (.*?)\s*$", line)
        if heading and len(heading.group(1)) == 2:
            in_slices = heading.group(2) == "Slices"
        elif heading and in_slices:
            found = re.match(r"S([1-9][0-9]*):", heading.group(2))
            if found and int(found.group(1)) not in numbers:
                numbers.append(int(found.group(1)))
    if not numbers:
        return None
    boxes, section, fence = {}, None, False
    for line in tasks:
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if fence:
            continue
        head = re.match(r"## ([0-9]+)\.", line)
        if head:
            section = int(head.group(1))
            boxes.setdefault(section, [0, 0])
            continue
        box = re.match(r"\s*- \[([ xX])\]", line)
        if box and section is not None:
            boxes[section][1] += 1
            boxes[section][0] += box.group(1) != " "
    return numbers, {n: tuple(v) for n, v in boxes.items()}


WORD_LIMIT, DIAGRAM_LIMIT, SNIPPET_LIMIT, SNIPPET_LINES = 250, 1, 1, 15


def check_summary(text):
    """The causes that make the summary of a slice break a limit, one line each, in this order: the words of
    prose, the diagrams, the snippets, the lines of the longest snippet, the missing line `Departures:`.
    Prose is every line outside a fenced block (a fence of three backticks or tildes); a word is a run of
    non-space characters that holds a letter or a digit; a diagram is a block fenced as `mermaid`, a snippet
    any other fenced block, and its lines are those between its fences. The line on departures is a prose line
    that starts with `Departures:`. An empty list means the summary is within the limits."""
    words, diagrams, snippets, longest, departures = 0, 0, 0, 0, False
    block = None  # None outside a block, else [is a diagram, lines so far]
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            if block is None:
                info = stripped.lstrip("`~").strip().lower()
                block = [info.split(None, 1)[0] == "mermaid" if info else False, 0]
                diagrams += block[0]
                snippets += not block[0]
            else:
                block = None
            continue
        if block is not None:
            if not block[0]:
                block[1] += 1
                longest = max(longest, block[1])
            continue
        words += sum(1 for run in line.split() if any(c.isalnum() for c in run))
        departures = departures or line.startswith("Departures:")
    causes = []
    if words > WORD_LIMIT:
        causes.append("the summary holds %d words of prose; the limit is %d" % (words, WORD_LIMIT))
    if diagrams > DIAGRAM_LIMIT:
        causes.append("the summary holds %d diagrams; the limit is %d" % (diagrams, DIAGRAM_LIMIT))
    if snippets > SNIPPET_LIMIT:
        causes.append("the summary holds %d snippets; the limit is %d" % (snippets, SNIPPET_LIMIT))
    if longest > SNIPPET_LINES:
        causes.append("a snippet of the summary holds %d lines; the limit is %d" % (longest, SNIPPET_LINES))
    if not departures:
        causes.append("the summary has no line that starts with `Departures:`; add one that names each "
                      "departure from a decision, or `Departures: none`")
    return causes
