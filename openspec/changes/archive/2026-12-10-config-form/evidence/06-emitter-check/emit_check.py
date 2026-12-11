"""A runnable check: can a small writer of its own emit YAML that the loader of the check
script reads back to the same values?

Call: python3 -I emit_check.py <path of check_config.py> <an old i2c.yaml> [<more files>]

It writes each value with a writer of about forty lines (text in double quotes by the JSON
rule, a switch as on or off, block style for a list and a mapping), reads the text back with
the loader of the check script, and compares. It writes no file.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

PLAIN_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")


def key_text(key):
    return key if isinstance(key, str) and PLAIN_KEY.match(key) else json.dumps(str(key), ensure_ascii=False)


def scalar(value):
    if value is True:
        return "on"
    if value is False:
        return "off"
    if value is None:
        return "null"
    if isinstance(value, (int, float)):
        return repr(value)
    return json.dumps(value, ensure_ascii=False)


def emit(value, indent=0):
    """The lines of one value, as the body below its key."""
    pad = "  " * indent
    lines = []
    if isinstance(value, dict):
        for key, item in value.items():
            if isinstance(item, dict) and item:
                lines.append("%s%s:" % (pad, key_text(key)))
                lines.extend(emit(item, indent + 1))
            elif isinstance(item, list) and item:
                lines.append("%s%s:" % (pad, key_text(key)))
                lines.extend(emit(item, indent + 1))
            else:
                lines.append("%s%s: %s" % (pad, key_text(key), flat(item)))
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, (dict, list)) and item:
                body = emit(item, indent + 1)
                lines.append("%s- %s" % (pad, body[0].lstrip()))
                lines.extend(body[1:])
            else:
                lines.append("%s- %s" % (pad, flat(item)))
    return lines


def flat(item):
    if isinstance(item, dict):
        return "{}"
    if isinstance(item, list):
        return "[]"
    return scalar(item)


NASTY = {
    "merge": "The owner merges: `git merge`, never \"squash\" \\ by hand.",
    "words that look like other kinds": ["on", "off", "yes", "no", "null", "123", "1.5", "~", ""],
    "spaces": "  two in front and two behind  ",
    "lines": "one\ntwo\n\tthree",
    "marks": "# no comment, - no item, {no: map}, [no, list], *no alias, &no anchor, !no tag",
    "unicode": "å ä ö, 中文, a wide one: \U0001F600",
    "a key: with a colon": {"word_cap": 250, "switch": True, "other": False, "none": None},
    "read": [{"file": "docs/a.md", "before": "a commit"}, {"file": "b.md", "before": "a: b"}],
    "empty": {"list": [], "map": {}},
    "nested": [["a", "b"], [], [{"k": ["x"]}]],
}


def main(argv):
    spec = importlib.util.spec_from_file_location("check_config", argv[1])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yaml = module.load_yaml_module()
    loader = module.make_loader(yaml)

    cases = [("a made-up mapping with hard values", NASTY)]
    for name in argv[2:]:
        data = yaml.load(Path(name).read_text(encoding="utf-8"), Loader=loader)
        cases.append((Path(name).parent.name + "/" + Path(name).name, data))

    failed = 0
    for label, data in cases:
        text = "\n".join(emit(data)) + "\n"
        back = yaml.load(text, Loader=loader)
        same = back == data
        failed += 0 if same else 1
        print("%s  %s  (%d lines written)" % ("same  " if same else "DIFFER", label, text.count("\n")))
        if not same:
            for key in data:
                if back.get(key) != data[key]:
                    print("   key %r: wrote %r, read %r" % (key, data[key], back.get(key)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
