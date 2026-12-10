# Idea to Code

A request in words to build, apply or implement an OpenSpec change, or to work through its tasks, loads `idea-to-code:build` and never `openspec-apply-change`.

A verify run on an OpenSpec change also applies `openspec/verify.md`, because the generated verify skill does not name that file.

A change that changes a key of `i2c.yaml` or a file that setup writes into a repo raises the version, with a new step of the migration program `skills/setup/migrate_config.py`, a new section of the migration guide `skills/setup/MIGRATE.md` and a new record under `maintainer/fixtures/setup-version/`.

## Text rules

- Attribution: `Co-Authored-By: Claude <noreply@anthropic.com>`, optional.
- Mentions: no `@` before a word, code spans and fenced code included. Glue the `@` to a word or drop it. Search the text for `@` before it is sent.
