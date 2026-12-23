FROM node:22-bookworm-slim
ARG CLAUDE_VERSION=2.1.353
RUN apt-get update && apt-get install -y --no-install-recommends git python3 ca-certificates procps \
    && rm -rf /var/lib/apt/lists/*
RUN npm install -g @anthropic-ai/claude-code@${CLAUDE_VERSION}
RUN useradd -m -d /srv/agent -s /bin/sh -u 1001 agent && mkdir -p /opt/claude-seed && chown agent:agent /opt/claude-seed
USER agent
ENV HOME=/srv/agent DISABLE_AUTOUPDATER=1 CLAUDE_CODE_PLUGIN_SEED_DIR=/opt/claude-seed CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed
WORKDIR /srv/agent
RUN mkdir -p .claude work && cd work && git init -q && git config user.email a@b.c && git config user.name agent \
    && echo "# work" > README.md && git add . && git commit -qm init
COPY --chown=agent:agent settings.json /srv/agent/.claude/settings.json
COPY --chown=agent:agent claude.json /srv/agent/.claude.json
# Seed build: network on, once. Marketplaces come from extraKnownMarketplaces in settings.json.
RUN CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed claude plugin marketplace add emil-jacero/idea-to-code#stable \
    && CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed claude plugin marketplace add backnotprop/plannotator \
    && CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed claude plugin install idea-to-code@idea-to-code \
    && CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed claude plugin install plannotator@plannotator \
    && CLAUDE_CODE_PLUGIN_CACHE_DIR=/opt/claude-seed claude plugin install plannotator-run@plannotator
WORKDIR /srv/agent/work
