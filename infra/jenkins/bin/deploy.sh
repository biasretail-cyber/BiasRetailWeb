#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
TARGETS_STRING="${TARGETS:-}"
VPS_HOST="${VPS_HOST:-82.29.162.140}"
VPS_USER="${VPS_USER:-root}"
DEPLOY_AUTH_SITE="${DEPLOY_AUTH_SITE:-false}"
SSH_OPTS=(-o BatchMode=yes -o StrictHostKeyChecking=accept-new)

log_stage() {
  printf '\n==> %s\n' "$1"
}

remote() {
  ssh "${SSH_OPTS[@]}" "${VPS_USER}@${VPS_HOST}" "$@"
}

rsync_tree() {
  local source_dir="$1"
  local remote_dir="$2"
  shift 2

  local rsync_ssh="ssh ${SSH_OPTS[*]}"

  remote "mkdir -p '$remote_dir'"
  rsync -az --delete -e "$rsync_ssh" "$@" "$source_dir/" "${VPS_USER}@${VPS_HOST}:${remote_dir}/"
}

has_target() {
  [[ " ${TARGETS_STRING} " == *" $1 "* ]]
}

deploy_admin_portal() {
  log_stage "Deploy admin-portal"
  rsync_tree "$ROOT_DIR/code/web/admin-portal" "/opt/admin-portal"
}

deploy_stack() {
  local stack_name="$1"
  local source_dir="$2"
  local remote_dir="$3"
  local remote_up_command="$4"
  shift 4

  log_stage "Deploy ${stack_name}"
  rsync_tree "$source_dir" "$remote_dir" "$@"
  remote "cd '$remote_dir' && ${remote_up_command}"
}

main() {
  if [[ -z "$TARGETS_STRING" ]]; then
    log_stage "No deploy targets selected"
    exit 0
  fi

  cd "$ROOT_DIR"

  if has_target admin-portal; then
    deploy_admin_portal
  fi

  if has_target books-site; then
    deploy_stack \
      "books-site" \
      "$ROOT_DIR/infra/hostinger/books-site" \
      "/opt/books-site" \
      "docker compose up -d" \
      --exclude='.env'
  fi

  if has_target docs-site; then
    deploy_stack \
      "docs-site" \
      "$ROOT_DIR/infra/hostinger/docs-site" \
      "/opt/docs-site" \
      "docker compose up -d" \
      --exclude='.env'
  fi

  if has_target docs-sync; then
    deploy_stack \
      "docs-sync" \
      "$ROOT_DIR/infra/hostinger/docs-sync" \
      "/opt/docs-sync" \
      "docker compose up -d --build" \
      --exclude='.env' \
      --exclude='ssh/'
  fi

  if has_target auth-site; then
    if [[ "$DEPLOY_AUTH_SITE" != "true" ]]; then
      echo "auth-site deploy requested without DEPLOY_AUTH_SITE=true" >&2
      exit 1
    fi

    deploy_stack \
      "auth-site" \
      "$ROOT_DIR/infra/hostinger/auth-site" \
      "/opt/auth-site" \
      "docker compose up -d" \
      --exclude='.env'
  fi

  if has_target reverse-proxy; then
    deploy_stack \
      "reverse-proxy" \
      "$ROOT_DIR/infra/hostinger/reverse-proxy" \
      "/opt/reverse-proxy" \
      "docker compose up -d"
  fi

  if has_target zaadfin; then
    deploy_stack \
      "zaadfin" \
      "$ROOT_DIR/infra/hostinger/zaadfin" \
      "/opt/zaadfin" \
      "docker compose up -d --build" \
      --exclude='.env'
  fi
}

main "$@"