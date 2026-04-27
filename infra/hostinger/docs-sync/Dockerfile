# docs-sync: pulls Outline → runs generators → commits+pushes to GitHub.
#
# Minimalist: python stdlib only (the sync script has no pip deps), plus git
# and an ssh client for the GitHub deploy key. Alpine base keeps the image small.

FROM python:3.12-alpine

RUN apk add --no-cache \
      git \
      openssh-client \
      ca-certificates \
    && rm -rf /var/cache/apk/*

WORKDIR /app

# Copy loop + iteration scripts.
COPY entrypoint.sh run.sh /app/
RUN chmod +x /app/entrypoint.sh /app/run.sh

# SSH deploy key is mounted read-only at runtime.
RUN mkdir -p /root/.ssh-deploy

# The repo checkout lives in a named volume, so state survives restarts.
RUN mkdir -p /workspace

ENTRYPOINT ["/app/entrypoint.sh"]
