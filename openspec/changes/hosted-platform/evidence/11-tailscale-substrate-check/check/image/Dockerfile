FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl python3 iproute2 procps iputils-ping dnsutils jq less && rm -rf /var/lib/apt/lists/*
ARG TS=1.106.6
RUN curl -fsSL https://pkgs.tailscale.com/stable/tailscale_${TS}_amd64.tgz | tar xz -C /tmp \
 && cp /tmp/tailscale_${TS}_amd64/tailscale /tmp/tailscale_${TS}_amd64/tailscaled /usr/local/bin/ && rm -rf /tmp/tailscale_*
COPY plannotator /usr/local/bin/plannotator
COPY cmdserver.py /cmdserver.py
COPY entry.sh /entry.sh
COPY ts-start.sh /usr/local/bin/ts-start.sh
RUN chmod +x /usr/local/bin/plannotator /entry.sh /usr/local/bin/ts-start.sh
ENV PLANNOTATOR_DATA_DIR=/data/plannotator HOME=/root
CMD ["/entry.sh"]
