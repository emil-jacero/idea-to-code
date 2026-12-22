export F="$(cd "$(dirname "$0")/.." && pwd)"
export KUBECONFIG=$F/kubeconfig
export PATH=$F/bin:$PATH
export ATE_INSTALL_KIND=true
export S=$F/vendor/substrate
