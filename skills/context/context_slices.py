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
