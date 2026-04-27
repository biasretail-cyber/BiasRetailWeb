#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
DEPLOY_SCOPE="${DEPLOY_SCOPE:-changed}"
DEPLOY_AUTH_SITE="${DEPLOY_AUTH_SITE:-false}"

ALL_TARGETS=(
  admin-portal
  books-site
  docs-site
  docs-sync
  reverse-proxy
  zaadfin
)

if [[ "$DEPLOY_AUTH_SITE" == "true" ]]; then
  ALL_TARGETS+=(auth-site)
fi

print_targets() {
  printf '%s\n' "$*"
}

if [[ "$DEPLOY_SCOPE" == "all" ]]; then
  print_targets "${ALL_TARGETS[*]}"
  exit 0
fi

if [[ "$DEPLOY_SCOPE" == "none" ]]; then
  exit 0
fi

cd "$ROOT_DIR"

BASE_REF="${GIT_PREVIOUS_SUCCESSFUL_COMMIT:-}"
if [[ -z "$BASE_REF" ]] || ! git rev-parse --verify "$BASE_REF" >/dev/null 2>&1; then
  print_targets "${ALL_TARGETS[*]}"
  exit 0
fi

COMPARE_REF="$(git merge-base HEAD "$BASE_REF")"

declare -A CHANGED_TARGETS=()

while IFS= read -r changed_path; do
  case "$changed_path" in
    code/web/admin-portal/*)
      CHANGED_TARGETS[admin-portal]=1
      ;;
    infra/hostinger/books-site/*)
      CHANGED_TARGETS[books-site]=1
      ;;
    infra/hostinger/docs-site/*)
      CHANGED_TARGETS[docs-site]=1
      ;;
    infra/hostinger/docs-sync/*)
      CHANGED_TARGETS[docs-sync]=1
      ;;
    infra/hostinger/reverse-proxy/*)
      CHANGED_TARGETS[reverse-proxy]=1
      ;;
    infra/hostinger/auth-site/*)
      if [[ "$DEPLOY_AUTH_SITE" == "true" ]]; then
        CHANGED_TARGETS[auth-site]=1
      fi
      ;;
    code/api/zaadfin-engine/* | infra/hostinger/zaadfin/*)
      CHANGED_TARGETS[zaadfin]=1
      ;;
  esac
done < <(git diff --name-only "$COMPARE_REF...HEAD")

SELECTED_TARGETS=()
for target in "${ALL_TARGETS[@]}"; do
  if [[ -n "${CHANGED_TARGETS[$target]:-}" ]]; then
    SELECTED_TARGETS+=("$target")
  fi
done

print_targets "${SELECTED_TARGETS[*]}"