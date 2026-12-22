# The sandbox image of the hosted platform: one run's Claude Code session, its own Plannotator
# Inbox, the web terminal (ttyd) and the start server. Build it with the folder platform/sandbox
# as the context:
#   docker build -t idea-to-code-sandbox -f platform/sandbox/Dockerfile platform/sandbox
#
# Each tool is pinned by version. The presets of settings.json and claude.json are those of
# evidence 14 of the change hosted-platform: with them and one token a `claude --bg` session starts
# with no trust, onboarding or terms dialog.
FROM node:22-bookworm-slim

ARG CLAUDE_VERSION=2.1.353
ARG PLANNOTATOR_VERSION=0.29.49
ARG OPENSPEC_VERSION=2.4.2
ARG TAILSCALE_VERSION=1.106.6
ARG GH_VERSION=2.108.0
ARG TTYD_VERSION=1.7.7
ARG PLUGIN_VERSION=0.17.0

# python3-yaml: the plugin's Stop hook imports yaml (evidence 14). git, python3 and python3-yaml
# are pinned to the versions of the base image's Debian release (bookworm), found with
# `apt-cache policy` in the base image.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git=1:2.39.5-0+deb12u3 python3=3.11.2-1+b1 \
        python3-yaml=6.0-3+b2 ca-certificates curl procps sudo \
    && rm -rf /var/lib/apt/lists/*

RUN npm install -g @anthropic-ai/claude-code@${CLAUDE_VERSION} @fission-ai/openspec@${OPENSPEC_VERSION}

RUN curl -fsSL -o /usr/local/bin/plannotator \
        "https://github.com/backnotprop/plannotator/releases/download/v${PLANNOTATOR_VERSION}/plannotator-linux-x64" \
    && curl -fsSL "https://github.com/backnotprop/plannotator/releases/download/v${PLANNOTATOR_VERSION}/plannotator-linux-x64.sha256" \
        | awk '{print $1 "  /usr/local/bin/plannotator"}' | sha256sum -c - \
    && chmod 0755 /usr/local/bin/plannotator

RUN curl -fsSL "https://pkgs.tailscale.com/stable/tailscale_${TAILSCALE_VERSION}_amd64.tgz" | tar xz -C /tmp \
    && cp "/tmp/tailscale_${TAILSCALE_VERSION}_amd64/tailscale" "/tmp/tailscale_${TAILSCALE_VERSION}_amd64/tailscaled" /usr/local/bin/ \
    && rm -rf /tmp/tailscale_*

RUN curl -fsSL "https://github.com/cli/cli/releases/download/v${GH_VERSION}/gh_${GH_VERSION}_linux_amd64.tar.gz" | tar xz -C /tmp \
    && cp "/tmp/gh_${GH_VERSION}_linux_amd64/bin/gh" /usr/local/bin/gh \
    && rm -rf /tmp/gh_*

# ttyd, the web terminal of the run: a static binary, checked against the release's SHA256SUMS.
RUN curl -fsSL -o /usr/local/bin/ttyd "https://github.com/tsl0922/ttyd/releases/download/${TTYD_VERSION}/ttyd.x86_64" \
    && curl -fsSL "https://github.com/tsl0922/ttyd/releases/download/${TTYD_VERSION}/SHA256SUMS" \
        | grep ' ttyd.x86_64$' | awk '{print $1 "  /usr/local/bin/ttyd"}' | sha256sum -c - \
    && chmod 0755 /usr/local/bin/ttyd

# The sandbox runs as a non-root user. Setting the hostname needs a privilege that the user lacks,
# so `hostname` goes through sudo, which the sudoers rule limits to setting an `i2c-` name.
RUN useradd -m -d /srv/agent -s /bin/sh -u 1001 agent \
    && mkdir -p /opt/claude-seed /srv/agent/data /var/run/tailscale \
    && chown agent:agent /opt/claude-seed /srv/agent/data /var/run/tailscale \
    && printf '#!/bin/sh\nexec sudo -n /bin/hostname "$@"\n' > /usr/local/bin/hostname \
    && chmod 0755 /usr/local/bin/hostname \
    && printf 'agent ALL=(root) NOPASSWD: /bin/hostname i2c-*\n' > /etc/sudoers.d/i2c-hostname \
    && chmod 0440 /etc/sudoers.d/i2c-hostname

COPY start.py /opt/i2c/start.py

USER agent
ENV HOME=/srv/agent DISABLE_AUTOUPDATER=1 I2C_DATA_DIR=/srv/agent/data \
    CLAUDE_CODE_PLUGIN_SEED_DIR=/opt/claude-seed CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed
WORKDIR /srv/agent
RUN mkdir -p .claude work && cd work && git init -q && git config user.email a@b.c && git config user.name agent \
    && echo "# work" > README.md && git add . && git commit -qm init
COPY --chown=agent:agent claude.json /srv/agent/.claude.json
COPY --chown=agent:agent settings.json /srv/agent/.claude/settings.json
RUN sed -i -e "s|__PLUGIN_REF__|v${PLUGIN_VERSION}|" -e "s|__PLANNOTATOR_REF__|v${PLANNOTATOR_VERSION}|" \
        /srv/agent/.claude/settings.json

# Seed build: the network is on once. The plugin is pinned to the tag of its release, and the
# Plannotator marketplace to the tag of the pinned Plannotator.
RUN claude plugin marketplace add "emil-jacero/idea-to-code#v${PLUGIN_VERSION}" \
    && claude plugin marketplace add "backnotprop/plannotator#v${PLANNOTATOR_VERSION}" \
    && claude plugin install idea-to-code@idea-to-code \
    && claude plugin install plannotator@plannotator \
    && claude plugin install plannotator-run@plannotator

WORKDIR /srv/agent/work
EXPOSE 80
ENTRYPOINT ["python3", "/opt/i2c/start.py"]
