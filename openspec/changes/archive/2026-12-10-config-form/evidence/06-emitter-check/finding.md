# A small writer gives YAML that reads back to the same values

A runnable check, run on 2026-12-10 in the checkout at commit `2d11299`.

## The question

The YAML parser of the kit drops comments and writes `on` as `true`, so the migration program cannot write a file with it. Can a writer of the program's own, of about forty lines, write every value of a config file so that the loader of the check script reads the same value back?

## What ran

`emit_check.py` in this folder. It writes a value as text: a text in double quotes by the rule of JSON, a switch as `on` or `off`, a list and a mapping in block style. It reads the text back with the loader of `skills/setup/check_config.py` and compares.

```text
python3 -I emit_check.py skills/setup/check_config.py i2c.yaml examples/i2c.yaml \
    <repo A>/i2c.yaml <repo B>/i2c.yaml
```

## The result

```text
same    a made-up mapping with hard values  (34 lines written)
same    /i2c.yaml  (32 lines written)
same    examples/i2c.yaml  (82 lines written)
same    repo-a/i2c.yaml  (68 lines written)
same    repo-b/i2c.yaml  (23 lines written)
```

The made-up mapping holds the hard cases: a text with a colon, a backtick, a double quote and a backslash; the texts `on`, `off`, `yes`, `null`, `123` and the empty text, which must stay texts; spaces at both ends; line breaks and a tab; the marks of a comment, a list, a map, an alias and a tag; letters outside ASCII; a key with a colon and spaces; a list of mappings; an empty list and an empty mapping; a list in a list.

## What follows

- The migration program can write the file itself, with no new library.
- The test of the build that reads each value back, at the command line of the program, is the lasting proof. This check only shows that the approach works before the change is planned.
- Not shown: a float, a date and a YAML anchor in a config file. No key of the file accepts one, apart from a section of the project's own under the rules.
