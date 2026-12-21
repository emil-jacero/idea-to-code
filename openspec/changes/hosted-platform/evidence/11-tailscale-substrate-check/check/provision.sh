#!/usr/bin/env bash
# Atespace, template (waits for golden), two actors with egress policy, resume, local proxies 18001/18002.
set -uo pipefail
source "$(dirname "$0")/env.sh"; cd $F
kubectl apply -f check/pool.yaml
kubectl ate create atespace ts-proto 2>&1 | grep -v Warning
kubectl ate create actor-template -f check/template.yaml 2>&1 | grep -v Warning
until kubectl ate get actor-templates -a ts-proto 2>&1 | awk 'NR==2{exit !($3!="")}'; do sleep 5; done
for a in hub-test sandbox-test; do
  kubectl ate create actor $a --template ts-actor -a ts-proto 2>&1 | grep -v Warning
  kubectl ate create egress-policy $a -a ts-proto -f check/egress-policy.yaml 2>&1 | grep -v Warning
  kubectl ate resume actor $a -a ts-proto 2>&1 | grep -v Warning
done
(nohup kubectl ate proxy actor hub-test 18001:80 -a ts-proto > proxy-hub.log 2>&1 &)
(nohup kubectl ate proxy actor sandbox-test 18002:80 -a ts-proto > proxy-sandbox.log 2>&1 &)
