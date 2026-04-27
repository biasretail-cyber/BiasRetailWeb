#!/bin/sh
# docs-sync entrypoint: a sleep-loop that re-runs run.sh every SYNC_INTERVAL_SECONDS.
#
# A per-iteration failure is logged but does not kill the loop — transient errors
# (Outline hiccup, GitHub rate limit) should self-heal by the next tick.

set -u

INTERVAL="${SYNC_INTERVAL_SECONDS:-300}"

echo "docs-sync: starting loop (interval=${INTERVAL}s)"

while true; do
  START=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  echo "[$START] sync iteration begin"

  if /app/run.sh; then
    echo "[$START] sync iteration ok"
  else
    RC=$?
    echo "[$START] sync iteration failed (rc=$RC) — continuing"
  fi

  sleep "$INTERVAL"
done
