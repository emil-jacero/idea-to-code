#!/usr/bin/env bash
# Own variant of vendor/substrate/hack/create-kind-cluster.sh: 1 control plane + 2 workers, gVisor only (no kvm).
set -euo pipefail
source "$(dirname "$0")/env.sh"
NAME=proto-hosted-platform
reg_name=kind-registry; reg_port=5001
docker inspect -f '{{.State.Running}}' $reg_name 2>/dev/null | grep -q true || docker run -d --restart=always --label created-by=agent-substrate -p 127.0.0.1:${reg_port}:5000 --network bridge --name $reg_name registry:3
cat > $F/check/kind-config.yaml <<EOC
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: worker
- role: worker
featureGates:
  ClusterTrustBundle: true
  ClusterTrustBundleProjection: true
  PodCertificateRequest: true
runtimeConfig:
  "certificates.k8s.io/v1beta1": "true"
networking:
  ipFamily: ipv4
kubeadmConfigPatches:
- |
  kind: KubeletConfiguration
  serializeImagePulls: false
  maxParallelImagePulls: 4
EOC
kind create cluster --name $NAME --config $F/check/kind-config.yaml
for node in $(kind get nodes --name $NAME); do
  docker exec $node sysctl net.ipv4.conf.all.proxy_arp=1
  docker exec $node sysctl -e net.ipv6.conf.all.proxy_ndp=1
  docker exec $node mkdir -p /etc/containerd/certs.d/localhost:${reg_port}
  printf '[host."http://%s:5000"]\n' $reg_name | docker exec -i $node cp /dev/stdin /etc/containerd/certs.d/localhost:${reg_port}/hosts.toml
done
[ "$(docker inspect -f='{{json .NetworkSettings.Networks.kind}}' $reg_name)" = null ] && docker network connect kind $reg_name
cat <<EOC | kubectl --context=kind-$NAME apply -f -
apiVersion: v1
kind: ConfigMap
metadata:
  name: local-registry-hosting
  namespace: kube-public
data:
  localRegistryHosting.v1: |
    host: "localhost:${reg_port}"
EOC
echo CLUSTER DONE
