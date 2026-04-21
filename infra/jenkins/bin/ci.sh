#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"

log_stage() {
  printf '\n==> %s\n' "$1"
}

validate_admin_portal() {
  log_stage "Validate admin-portal"
  (
    cd "$ROOT_DIR/code/web/admin-portal"
    node --check app.js
  )
}

validate_compose_file() {
  (
    local compose_file="$1"
    local compose_dir
    compose_dir="$(dirname "$compose_file")"
    local compose_env_file="$compose_dir/.env"
    local example_env_file="$compose_dir/.env.example"
    local cleanup_env_file=''

    cleanup_temp_env() {
      if [[ -n "$cleanup_env_file" ]]; then
        rm -f "$cleanup_env_file"
      fi
    }

    trap cleanup_temp_env EXIT

    local compose_label="${compose_file#"$ROOT_DIR/"}"
    log_stage "Validate ${compose_label}"

    if [[ ! -f "$compose_env_file" && -f "$example_env_file" ]]; then
      cp "$example_env_file" "$compose_env_file"
      cleanup_env_file="$compose_env_file"
    fi

    docker compose -f "$compose_file" config >/dev/null
  )
}

validate_compose_files() {
  if ! command -v docker >/dev/null 2>&1; then
    log_stage "Skip docker compose validation (docker CLI unavailable)"
    return
  fi

  local compose_files=(
    "$ROOT_DIR/infra/hostinger/reverse-proxy/docker-compose.yml"
    "$ROOT_DIR/infra/hostinger/books-site/docker-compose.yml"
    "$ROOT_DIR/infra/hostinger/docs-site/docker-compose.yml"
    "$ROOT_DIR/infra/hostinger/docs-sync/docker-compose.yml"
    "$ROOT_DIR/infra/hostinger/auth-site/docker-compose.yml"
    "$ROOT_DIR/infra/jenkins/docker-compose.yml"
    "$ROOT_DIR/infra/jenkins/docker-compose.hostinger.yml"
  )

  local compose_file
  for compose_file in "${compose_files[@]}"; do
    validate_compose_file "$compose_file"
  done
}

validate_shell_scripts() {
  log_stage "Validate shell scripts"

  while IFS= read -r script_path; do
    bash -n "$script_path"
  done < <(
    find "$ROOT_DIR" \
      -path '*/node_modules/*' -prune -o \
      -name '*.sh' -print | sort
  )
}

validate_python_helpers() {
  log_stage "Validate Python helpers"

  while IFS= read -r python_file; do
    python3 -m py_compile "$python_file"
  done < <(
    find "$ROOT_DIR/infra/hostinger/docs-site" -name '*.py' -print | sort
  )
}

main() {
  validate_admin_portal
  validate_compose_files
  validate_shell_scripts
  validate_python_helpers
}

main "$@"