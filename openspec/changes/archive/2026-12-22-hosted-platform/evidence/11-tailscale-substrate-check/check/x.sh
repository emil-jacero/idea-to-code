#!/bin/bash
# usage: x.sh hub|sandbox [timeout] <<< 'command'   (runs the command inside the actor via the throwaway command server)
case $1 in hub) P=18001;; sandbox) P=18002;; esac
curl -sS -m ${2:-130} -D /tmp/ts-hdr.$$ -H "X-Timeout: ${2:-120}" --data-binary @- http://127.0.0.1:$P/exec; echo "[exit $(grep -i x-exit /tmp/ts-hdr.$$ | tr -d '\r' | cut -d' ' -f2)]"; rm -f /tmp/ts-hdr.$$
