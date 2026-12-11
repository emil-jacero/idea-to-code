# Check 03: store at the workspace root

## Hypothesis

openspec store register accepts a workspace repo whose root holds openspec/ as a store, and a child repo can use it.

## Setup

- openspec 2.1.1.
- The registry is `$XDG_DATA_HOME/openspec/stores/registry.yaml` (real one: `<home>/.local/share/openspec/stores/`). `run.sh` sets `XDG_DATA_HOME` and `XDG_CONFIG_HOME` to `iso/` in this folder, so the real registry is untouched. The real `openspec store list --json` before and after is identical (one store, `platform-enhancements`); see `run.log`.
- Temp repos in `check/`: `ws` (git, `openspec init --tools none`, one commit), `ws/child`, `ws/enh` (each its own git repo with its own openspec init), and `ws/child2` (only an `openspec/config.yaml`, no repo).

## Run

`bash run.sh > run.log 2>&1` (output in `run.log`). Key commands, run from `ws`:

- `openspec store register . --id ws-store`
- `openspec store register . --id ws-store --yes`
- `openspec store register enh --id enh-store --yes`
- `openspec store list --json`, `openspec store doctor --json`

In `ws/child` (own openspec root) and `ws/child2` (config only), with `store: ws-store` added to `openspec/config.yaml`:

- `openspec list --json --store ws-store`
- `openspec list --json`
- `openspec status`

## Outcome

- Register without `--yes` exits 1 (needs confirmation to write `.openspec-store/store.yaml`). With `--yes` both `ws` (workspace root, with child git repos inside) and `ws/enh` (child path) register, exit 0, doctor healthy. The child repos nested inside do not matter.
- `ws/child` has its own `openspec/`. The `store:` line is ignored: `Warning: ... declares store 'ws-store', but this directory is a real OpenSpec root; the declaration is ignored.` and `root.source` is `nearest`. Only the explicit flag `--store ws-store` resolves to the store (`"source": "store"`).
- `ws/child2` has a config declaring the store and no own specs/changes: `openspec list --json` gives `"source": "declared", "store_id": "ws-store"`, path `.../check/ws`. `openspec status` prints `Using OpenSpec root: ws-store (...)`.
- Caveat: a child that has a full `openspec/` of its own cannot declare the store; it must drop its own root (keep only a declaring config) or use `--store`.

Hypothesis held. `store register --yes` accepted the workspace root, and a child with only a declaring `openspec/config.yaml` resolved it (`"source": "declared", "store_id": "ws-store"`).
