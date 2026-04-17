#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
SECRETS_FILE="${ZAADCORE_SECRETS_FILE:-$HOME/.zaadcore/secrets.env}"

if [[ -f "$SECRETS_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  . "$SECRETS_FILE"
  set +a
fi

exec python3 "$SCRIPT_DIR/sync-outline-to-repo.py" --repo-root "$REPO_ROOT" "$@"