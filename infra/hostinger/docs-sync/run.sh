#!/bin/sh
# docs-sync run.sh: a single iteration.
#   1. Clone the repo on first run; fetch + hard-reset to origin otherwise.
#      (Hard-reset is safe here: no human edits the checkout inside this container.
#      Outline is the source of truth for the generated artifacts.)
#   2. Run the Outline → repo sync script. On validation failure (rc=2) the mirror
#      is not updated, so we'll just have nothing to commit and will retry next tick.
#   3. If git status is clean, done. Otherwise commit + push.

set -eu

: "${GIT_REPO_URL:?GIT_REPO_URL env required}"
: "${OUTLINE_URL:?OUTLINE_URL env required}"
: "${OUTLINE_API_TOKEN:?OUTLINE_API_TOKEN env required}"

REPO_DIR="${REPO_DIR:-/workspace/repo}"
GIT_BRANCH="${GIT_BRANCH:-main}"
COMMITTER_NAME="${COMMITTER_NAME:-docs-sync bot}"
COMMITTER_EMAIL="${COMMITTER_EMAIL:-docs-sync@zaadcore.cloud}"
SYNC_SCRIPT="${SYNC_SCRIPT:-infra/hostinger/docs-site/sync-outline-to-repo.py}"

# Global git config is fine in this single-purpose container.
git config --global user.name "$COMMITTER_NAME"
git config --global user.email "$COMMITTER_EMAIL"
git config --global --add safe.directory "$REPO_DIR"
git config --global init.defaultBranch "$GIT_BRANCH"

# First-run clone, or refresh an existing checkout.
if [ ! -d "$REPO_DIR/.git" ]; then
  echo "docs-sync: cloning $GIT_REPO_URL → $REPO_DIR"
  rm -rf "$REPO_DIR"
  git clone --branch "$GIT_BRANCH" --depth 50 "$GIT_REPO_URL" "$REPO_DIR"
else
  cd "$REPO_DIR"
  git fetch --quiet origin "$GIT_BRANCH"
  git reset --hard --quiet "origin/$GIT_BRANCH"
fi

cd "$REPO_DIR"

# Run the sync. It reads OUTLINE_URL / OUTLINE_API_TOKEN from env; --repo-root is
# required because the script's default infers repo root from its own location,
# which breaks when run from a working dir != the script's parent repo.
python3 "$SYNC_SCRIPT" --repo-root "$REPO_DIR"

# Nothing changed → exit quietly.
if [ -z "$(git status --porcelain)" ]; then
  echo "docs-sync: no changes."
  exit 0
fi

# Build commit message from the changed paths.
CHANGED_PATHS=$(git status --porcelain | awk '{print $NF}' | sort -u)
CHANGED_COUNT=$(printf '%s\n' "$CHANGED_PATHS" | wc -l | tr -d ' ')
SUBJECT="sync: ${CHANGED_COUNT} file(s) changed from Outline"

git add -A
git commit --quiet -m "$SUBJECT" -m "$(printf '%s\n' "$CHANGED_PATHS")"

# Push with retry in case of a brief network blip.
if ! git push --quiet origin "$GIT_BRANCH"; then
  echo "docs-sync: push failed, retrying once after 5s…"
  sleep 5
  git push --quiet origin "$GIT_BRANCH"
fi

echo "docs-sync: pushed ${CHANGED_COUNT} file(s)."
