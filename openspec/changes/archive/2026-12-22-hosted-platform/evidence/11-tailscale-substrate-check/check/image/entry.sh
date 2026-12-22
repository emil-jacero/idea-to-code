#!/bin/bash
# Entrypoint. tailscaled starts here only when a state file exists (a cold boot of an actor that joined
# before); the golden snapshot has none, so the two actors never share a node key. First start: via exec.
mkdir -p /data/tailscale /data/plannotator /var/run/tailscale
if [ -s /data/tailscale/tailscaled.state ]; then /usr/local/bin/ts-start.sh; fi
exec python3 /cmdserver.py 80
