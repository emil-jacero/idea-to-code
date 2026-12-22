"""context_slices: read the slices of a change folder, for `context-send`."""
import os
import re


def _text(change, name):
    """The lines of a file of a change folder, None when it is missing or cannot be read."""
    try:
        with open(os.path.join(change, name), encoding="utf-8") as handle:
            return handle.read().splitlines()
    except (OSError, UnicodeDecodeError):
        return None


def _titles(design):
    """`{n: title}` of the headings `### S<n>: <title>` under `## Slices` of the lines of `design.md`, in the
    order of the file; the first heading of a number counts."""
    titles, in_slices, fence = {}, False, False
    for line in design:
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        heading = None if fence else re.match(r"(#{2,3}) (.*?)\s*$", line)
        if heading and len(heading.group(1)) == 2:
            in_slices = heading.group(2) == "Slices"
        elif heading and in_slices:
            found = re.match(r"S([1-9][0-9]*):\s*(.*)", heading.group(2))
            if found:
                titles.setdefault(int(found.group(1)), found.group(2).strip())
    return titles


def _boxes(tasks):
    """`{n: (ticked, all)}` for the section `## <n>.` of the lines of `tasks.md`."""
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
    return {n: tuple(v) for n, v in boxes.items()}


def count_all(change):
    """`(ticked, all)` for every box line of the whole of `tasks.md`, as `openspec instructions apply` counts
    them: the boxes of a section that is no slice and the boxes under no section too. `(0, 0)` when the file
    cannot be read."""
    tasks = _text(change, "tasks.md") or []
    boxes = [re.match(r"\s*- \[([ xX])\]", line) for line in tasks]
    boxes = [box for box in boxes if box]
    return sum(box.group(1) != " " for box in boxes), len(boxes)


def read(change):
    """The slices of a change folder: `(numbers, boxes)`, the numbers of the headings `### S<n>:` under
    `## Slices` of `design.md`, and `{n: (ticked, all)}` for the section `## <n>.` of `tasks.md`. None when
    the folder or a file of it is missing, cannot be read, or holds no slice."""
    design, tasks = _text(change, "design.md"), _text(change, "tasks.md")
    if design is None or tasks is None:
        return None
    numbers = list(_titles(design))
    if not numbers:
        return None
    return numbers, _boxes(tasks)


def read_or_sections(change):
    """`read(change)`, and for a change whose design holds no `## Slices` section (or no design) each section
    `## <n>.` of `tasks.md` as a slice, as the small-change rule of the build does. None when `tasks.md` is
    missing or holds no section."""
    found = read(change)
    if found is not None:
        return found
    tasks = _text(change, "tasks.md")
    boxes = _boxes(tasks) if tasks is not None else {}
    return (sorted(boxes), boxes) if boxes else None


def diagram(change, done, current=None):
    """The Mermaid diagram of the slices of a change: one flowchart from left to right with one box for each
    slice of the `## Slices` section of `design.md` in order, the label `S<n>: <title>`, in the form and the
    colours of the diagram of the stages. The slices of `done` (numbers) are marked `done` and the number
    `current` is marked `now`; the others carry no mark. None where the change has no such section."""
    design = _text(change, "design.md")
    titles = _titles(design) if design is not None else {}
    if not titles:
        return None
    ids = ["S%d" % n for n in titles]
    lines = ["```mermaid", "flowchart LR"]
    for n, title in titles.items():
        label = ("S%d: %s" % (n, title)).replace('"', "'").replace("[", "(").replace("]", ")")
        lines.append('    S%d["%s"]' % (n, label))
    lines.append("    " + " --> ".join(ids))
    marked = ["S%d" % n for n in titles if n in done and n != current]
    if marked:
        lines.append("    class %s done" % ",".join(marked))
    if current in titles:
        lines.append("    class S%d now" % current)
    lines.append("    classDef done fill:#d4edda,stroke:#28a745,color:#000")
    lines.append("    classDef now fill:#fff3cd,stroke:#d39e00,stroke-width:3px,color:#000")
    lines.append("```")
    return "\n".join(lines)


def finished(change):
    """The numbers of the slices of the change whose section of `tasks.md` has a box and every box ticked."""
    found = read(change)
    if found is None:
        return []
    numbers, boxes = found
    return [n for n in numbers if boxes.get(n, (0, 0))[1] and boxes[n][0] == boxes[n][1]]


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
