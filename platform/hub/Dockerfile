# The hub image of the hosted platform: the hub Inbox (Plannotator), Tailscale and the management
# UI. Build it with the folder platform as the context:
#   docker build -t idea-to-code-hub -f platform/hub/Dockerfile platform
FROM golang:1.27-bookworm AS ui
WORKDIR /src
COPY ui/ ./
RUN CGO_ENABLED=0 go build -trimpath -o /i2c-ui ./cmd/ui

FROM debian:bookworm-slim
ARG PLANNOTATOR_VERSION=0.29.49
ARG TAILSCALE_VERSION=1.106.6

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 ca-certificates curl procps \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o /usr/local/bin/plannotator \
        "https://github.com/backnotprop/plannotator/releases/download/v${PLANNOTATOR_VERSION}/plannotator-linux-x64" \
    && curl -fsSL "https://github.com/backnotprop/plannotator/releases/download/v${PLANNOTATOR_VERSION}/plannotator-linux-x64.sha256" \
        | awk '{print $1 "  /usr/local/bin/plannotator"}' | sha256sum -c - \
    && chmod 0755 /usr/local/bin/plannotator

RUN curl -fsSL "https://pkgs.tailscale.com/stable/tailscale_${TAILSCALE_VERSION}_amd64.tgz" | tar xz -C /tmp \
    && cp "/tmp/tailscale_${TAILSCALE_VERSION}_amd64/tailscale" "/tmp/tailscale_${TAILSCALE_VERSION}_amd64/tailscaled" /usr/local/bin/ \
    && rm -rf /tmp/tailscale_*

RUN useradd -m -d /srv/hub -s /bin/sh -u 1001 hub \
    && mkdir -p /data /var/run/tailscale \
    && chown hub:hub /data /var/run/tailscale

COPY --from=ui /i2c-ui /usr/local/bin/i2c-ui
COPY hub/entrypoint.py /opt/i2c/entrypoint.py

USER hub
ENV HOME=/srv/hub I2C_DATA_DIR=/data PLANNOTATOR_DATA_DIR=/data/plannotator PLANNOTATOR_INBOX_PORT=3939
ENTRYPOINT ["python3", "/opt/i2c/entrypoint.py"]
