#!/usr/bin/env bash

set -euo pipefail

DEFAULT_JENKINS_PUBLIC_URL='https://admin.zaadcore.cloud/jenkins'
JENKINS_PUBLIC_URL="${JENKINS_PUBLIC_URL:-$DEFAULT_JENKINS_PUBLIC_URL}"
JENKINS_PUBLIC_URL="${JENKINS_PUBLIC_URL%/}"

if ! command -v gh >/dev/null 2>&1; then
  echo 'gh CLI is required to manage GitHub webhooks.' >&2
  exit 1
fi

if [[ "$JENKINS_PUBLIC_URL" == http://localhost* || "$JENKINS_PUBLIC_URL" == http://127.0.0.1* ]]; then
  echo "JENKINS_PUBLIC_URL must be reachable from GitHub. Current value: $JENKINS_PUBLIC_URL" >&2
  exit 1
fi

repos=("$@")
if [[ ${#repos[@]} -eq 0 ]]; then
  repos=(
    'zaadcore/zd_cloud'
    'zaadcore/zaadcore_website'
    'zaadcore/basil-retail-cms'
    'biasretail-cyber/BiasRetailWeb'
  )
fi

build_payload() {
  python3 - "$1" <<'PY'
import json
import sys

webhook_url = sys.argv[1]
print(json.dumps({
    'name': 'web',
    'active': True,
    'events': ['push'],
    'config': {
        'url': webhook_url,
        'content_type': 'json',
        'insecure_ssl': '0',
    },
}))
PY
}

find_hook_id() {
  local repo="$1"
  local webhook_url="$2"

  gh api "repos/${repo}/hooks" | python3 -c "import json,sys; target=sys.argv[1]; hooks=json.load(sys.stdin); [print(h['id']) for h in hooks if h.get('name') == 'web' and h.get('config', {}).get('url') == target]" "$webhook_url"
}

upsert_hook() {
  local repo="$1"
  local clone_url="https://github.com/${repo}.git"
  local webhook_url="${JENKINS_PUBLIC_URL}/git/notifyCommit?url=${clone_url}"
  local payload
  payload="$(build_payload "$webhook_url")"

  local hook_id
  hook_id="$(find_hook_id "$repo" "$webhook_url")"

  if [[ -n "$hook_id" ]]; then
    gh api --method PATCH "repos/${repo}/hooks/${hook_id}" --input - --silent <<<"$payload" >/dev/null
    printf 'Updated webhook for %s -> %s\n' "$repo" "$webhook_url"
    return
  fi

  gh api --method POST "repos/${repo}/hooks" --input - --silent <<<"$payload" >/dev/null
  printf 'Created webhook for %s -> %s\n' "$repo" "$webhook_url"
}

for repo in "${repos[@]}"; do
  upsert_hook "$repo"
done

printf '\nWebhook target mode expects Jenkins git notifyCommit access control to be set to disabled-for-polling.\n'