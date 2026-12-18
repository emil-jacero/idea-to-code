# Spec Delta

## ADDED Requirements

### Requirement: Each skill that reads the glossary reads repo.glossary first
Each skill that reads the glossary of a repo SHALL read the file that `repo.glossary` in `i2c.yaml` names. With no such key, it SHALL fall back to `GLOSSARY.md`, or to the glossary file that the repo guide names. The config reference SHALL list each such skill as a reader of the key.

#### Scenario: A glossary at another path
- **WHEN** a build starts a code writer in a repo whose `i2c.yaml` holds `repo.glossary: "docs/terms.md"` and whose repo guide names no glossary
- **THEN** the brief of the code writer names `docs/terms.md` as the glossary

#### Scenario: A repo with no key
- **WHEN** the code review lists its standards sources in a repo whose `i2c.yaml` holds no `repo.glossary` and whose root holds `GLOSSARY.md`
- **THEN** `GLOSSARY.md` is on the list, as before
