#!/usr/bin/env bash
set -euo pipefail

API_BASE="${HOSTINGER_API_BASE:-https://developers.hostinger.com}"
SECRETS_FILE="${ZAADCORE_SECRETS_FILE:-$HOME/.zaadcore/secrets.env}"

usage() {
  cat <<'EOF'
Usage:
  bash infra/hostinger/hostinger-dns.sh show <domain>
  bash infra/hostinger/hostinger-dns.sh upsert <domain> <name> <type> <content[,content2,...]> [ttl]

Examples:
  bash infra/hostinger/hostinger-dns.sh show zaadcore.cloud
  bash infra/hostinger/hostinger-dns.sh upsert zaadcore.cloud books A 82.29.162.140 300
  bash infra/hostinger/hostinger-dns.sh upsert zaadcore.cloud admin A 82.29.162.140 300

Environment:
  HOSTINGER_API_TOKEN must be exported or stored in ~/.zaadcore/secrets.env
EOF
}

load_hostinger_token() {
  if [[ -z "${HOSTINGER_API_TOKEN:-}" && -f "$SECRETS_FILE" ]]; then
    set -a
    # shellcheck disable=SC1090
    . "$SECRETS_FILE"
    set +a
  fi

  if [[ -z "${HOSTINGER_API_TOKEN:-}" ]]; then
    echo "HOSTINGER_API_TOKEN is not set. Add it to $SECRETS_FILE or export it in the shell." >&2
    exit 1
  fi
}

api_request() {
  curl --silent --show-error --fail \
    -H "Authorization: Bearer $HOSTINGER_API_TOKEN" \
    -H "Content-Type: application/json" \
    "$@"
}

show_zone() {
  local domain="$1"

  api_request "$API_BASE/api/dns/v1/zones/$domain" | jq .
}

upsert_record() {
  local domain="$1"
  local name="$2"
  local record_type="$3"
  local content_csv="$4"
  local ttl="${5:-300}"

  local payload
  payload="$({
    jq -n \
      --arg name "$name" \
      --arg type "$record_type" \
      --arg contents "$content_csv" \
      --argjson ttl "$ttl" \
      '{
        overwrite: true,
        zone: [
          {
            name: $name,
            type: $type,
            ttl: $ttl,
            records: (
              $contents
              | split(",")
              | map(gsub("^\\s+|\\s+$"; ""))
              | map(select(length > 0))
              | map({content: .})
            )
          }
        ]
      }'
  })"

  api_request \
    -X PUT \
    -d "$payload" \
    "$API_BASE/api/dns/v1/zones/$domain" >/dev/null

  echo "Updated $record_type record '$name' in zone $domain"
  echo
  api_request "$API_BASE/api/dns/v1/zones/$domain" | jq \
    --arg name "$name" \
    --arg type "$record_type" \
    '.[] | select(.name == $name and .type == $type)'
}

main() {
  if [[ $# -lt 2 ]]; then
    usage
    exit 1
  fi

  local command="$1"
  shift

  load_hostinger_token

  case "$command" in
    show)
      if [[ $# -ne 1 ]]; then
        usage
        exit 1
      fi
      show_zone "$1"
      ;;
    upsert)
      if [[ $# -lt 4 || $# -gt 5 ]]; then
        usage
        exit 1
      fi
      upsert_record "$@"
      ;;
    *)
      usage
      exit 1
      ;;
  esac
}

main "$@"