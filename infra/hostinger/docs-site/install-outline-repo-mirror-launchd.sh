#!/usr/bin/env bash

set -euo pipefail

require_command() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
WRAPPER="$SCRIPT_DIR/run-outline-repo-mirror.sh"
SECRETS_FILE="${ZAADCORE_SECRETS_FILE:-$HOME/.zaadcore/secrets.env}"
LABEL="${OUTLINE_REPO_MIRROR_LABEL:-cloud.zaadcore.outline-repo-mirror}"
PLIST_PATH="$HOME/Library/LaunchAgents/${LABEL}.plist"
LOG_DIR="$HOME/Library/Logs/Zaadcore"
STDOUT_LOG="$LOG_DIR/outline-repo-mirror.out.log"
STDERR_LOG="$LOG_DIR/outline-repo-mirror.err.log"
INTERVAL="${OUTLINE_REPO_MIRROR_INTERVAL_SECONDS:-300}"

require_command launchctl
require_command python3

if [[ ! -x "$WRAPPER" ]]; then
  echo "Wrapper script is not executable: $WRAPPER" >&2
  exit 1
fi

if [[ -f "$SECRETS_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  . "$SECRETS_FILE"
  set +a
fi

if [[ -z "${OUTLINE_API_TOKEN:-}" ]]; then
  echo "OUTLINE_API_TOKEN is missing. Add it to $SECRETS_FILE before installing the mirror job." >&2
  exit 1
fi

mkdir -p "$HOME/Library/LaunchAgents" "$LOG_DIR"

cat > "$PLIST_PATH" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "https://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>${LABEL}</string>
  <key>ProgramArguments</key>
  <array>
    <string>${WRAPPER}</string>
  </array>
  <key>RunAtLoad</key>
  <true/>
  <key>StartInterval</key>
  <integer>${INTERVAL}</integer>
  <key>WorkingDirectory</key>
  <string>${REPO_ROOT}</string>
  <key>StandardOutPath</key>
  <string>${STDOUT_LOG}</string>
  <key>StandardErrorPath</key>
  <string>${STDERR_LOG}</string>
</dict>
</plist>
EOF

launchctl bootout "gui/$(id -u)" "$PLIST_PATH" >/dev/null 2>&1 || true
launchctl bootstrap "gui/$(id -u)" "$PLIST_PATH"
launchctl kickstart -k "gui/$(id -u)/${LABEL}"

cat <<EOF
Installed Outline repo mirror launchd job.

- Label: ${LABEL}
- Plist: ${PLIST_PATH}
- Interval: ${INTERVAL}s
- Stdout log: ${STDOUT_LOG}
- Stderr log: ${STDERR_LOG}

Outline remains the source of truth. This job only mirrors docs into ${REPO_ROOT}/infra/hostinger/docs-site/mirror.
EOF