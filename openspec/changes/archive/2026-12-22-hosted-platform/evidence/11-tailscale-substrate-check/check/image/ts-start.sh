#!/bin/bash
mkdir -p /data/tailscale /var/run/tailscale
setsid nohup env -u HTTP_PROXY -u HTTPS_PROXY -u NO_PROXY TS_ASSUME_NETWORK_UP_FOR_TEST=1 tailscaled --tun=userspace-networking \
  --state=/data/tailscale/tailscaled.state \
  --socket=/var/run/tailscale/tailscaled.sock \
  --outbound-http-proxy-listen=localhost:1055 \
  >> /data/tailscale/tailscaled.log 2>&1 < /dev/null &
