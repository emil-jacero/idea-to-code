#!/usr/bin/env python3
"""The entrypoint of the hub pod: join the tailnet, open the hub Inbox, publish the management UI
with `tailscale serve`, then run the UI. Every listener binds loopback.

Usage: python3 entrypoint.py

TS_AUTHKEY (from the install's Kubernetes Secret) is read from the environment and goes to
`tailscale up` on its standard input: it is in no argument and in no file.
"""

import os
import subprocess
import sys
import time

HOSTNAME = os.environ.get("HUB_HOSTNAME", "i2c-hub")
DATA = os.environ.get("I2C_DATA_DIR", "/data")
UI_PORT = os.environ.get("UI_PORT", "8080")
UI_HTTPS_PORT = "8443"


def run(argv, **kwargs):
    subprocess.run(argv, check=True, timeout=180, **kwargs)


def main():
    key = os.environ.pop("TS_AUTHKEY", "")
    if not key:
        sys.exit("TS_AUTHKEY is not set")
    state = os.path.join(DATA, "tailscale")
    os.makedirs(state, exist_ok=True)
    os.makedirs(os.path.join(DATA, "plannotator"), exist_ok=True)
    with open(os.path.join(state, "tailscaled.log"), "ab") as out:
        subprocess.Popen(["tailscaled", "--tun=userspace-networking",
                          "--state=" + os.path.join(state, "tailscaled.state")],
                         stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if subprocess.run(["tailscale", "status", "--json"], capture_output=True).stdout.strip():
            break
        time.sleep(0.5)
    run(["tailscale", "up", "--hostname=" + HOSTNAME, "--accept-dns=false", "--reset",
         "--auth-key=file:/dev/stdin"], input=key.encode())
    run(["plannotator", "inbox", "--open", "--tailscale"])
    run(["tailscale", "serve", "--bg", "--https=" + UI_HTTPS_PORT, "http://127.0.0.1:" + UI_PORT])
    os.execv("/usr/local/bin/i2c-ui", ["/usr/local/bin/i2c-ui"])


if __name__ == "__main__":
    main()
