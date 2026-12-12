#!/usr/bin/env bash
# Rerunnable check. Registry isolated via XDG_DATA_HOME / XDG_CONFIG_HOME.
set -u
E="$(cd "$(dirname "$0")" && pwd)"
C=$E/check
rm -rf "$C" "$E/iso"; mkdir -p "$C" "$E/iso/data" "$E/iso/config"
export XDG_DATA_HOME=$E/iso/data XDG_CONFIG_HOME=$E/iso/config OPENSPEC_TELEMETRY=0
step(){ echo; echo "### $*"; "$@"; echo "[exit $?]"; }
mkrepo(){ (cd "$1" && git init -q && git config user.name t && git config user.email t && openspec init --tools none --no-animation . && git add -A && git commit -qm init); }
echo "## real registry BEFORE (no XDG override)"; (unset XDG_DATA_HOME XDG_CONFIG_HOME; openspec store list --json)
mkdir -p $C/ws/child $C/ws/enh
mkrepo $C/ws; mkrepo $C/ws/child; mkrepo $C/ws/enh
cd $C/ws
step openspec store register . --id ws-store
step openspec store register . --id ws-store --yes
step openspec store register enh --id enh-store --yes
step openspec store list --json
step openspec store doctor --json
cd $C/ws/child
cat openspec/config.yaml
printf 'store: ws-store\n' >> openspec/config.yaml
step openspec list --json --store ws-store
step openspec list --json
step openspec status
echo "## real registry AFTER"; (unset XDG_DATA_HOME XDG_CONFIG_HOME; openspec store list --json)
echo; echo "## extra: child2 with only a declaring config (no specs/changes dirs)"
mkdir -p $C/ws/child2/openspec; printf 'store: ws-store\n' > $C/ws/child2/openspec/config.yaml
cd $C/ws/child2
step openspec list --json
step openspec status
