#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
cd $S
export KUBECTL_CONTEXT=kind-proto-hosted-platform NO_DEV_ENV=1
go build -o $F/bin/ate-setup ./cmd/ate-setup
go build -o $F/bin/kubectl-ate ./cmd/kubectl-ate
$F/bin/ate-setup --kind --context kind-proto-hosted-platform deploy ate-system --sandbox-classes=gvisor \
  --credential-provider='{"name":"k8s.io"}' \
  --ingress-allowed-spiffe-ids=spiffe://cluster.local/ns/ate-system/sa/atenet-client \
  --image-repo ghcr.io/agent-substrate/substrate --image-tag v1.1.0
echo INSTALL DONE
