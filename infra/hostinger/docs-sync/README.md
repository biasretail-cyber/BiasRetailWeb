# docs-sync

One-container stack that keeps the repo in lock-step with Outline.

## What it does

Every `SYNC_INTERVAL_SECONDS` (default: 300 s) the container:

1. Fetches + hard-resets its checkout to `origin/$GIT_BRANCH`.
2. Runs `infra/hostinger/docs-site/sync-outline-to-repo.py`, which:
   - Exports every Outline doc to Markdown under `infra/hostinger/docs-site/mirror/`.
   - Dispatches each doc through the `generators/` registry. Matching titles produce structured artifacts (`ops/clients.json`, `marketing/pricing.json`, `marketing/brand/theme-tokens.json`, etc.).
   - Aborts the run atomically if a generator rejects input, so bad partner edits never half-ship.
3. If anything changed, commits with a message like `sync: 3 file(s) changed from Outline` and pushes to GitHub.

## Design notes

- **No pip deps.** The sync script uses only the Python standard library, so the image is `python:3.12-alpine + git + openssh-client` — tiny and fast to rebuild.
- **Sleep loop inside the container.** Avoids any host-side cron/systemd. Start it with `docker compose up -d` and it keeps going.
- **Hard-reset before each run.** No human ever edits the checkout in this container; Outline is the source of truth. Hard-reset keeps the state predictable.
- **SSH deploy key.** Mounted read-only from `./ssh/id_ed25519`. GitHub host key is accepted on first contact into `/tmp/known_hosts`.

## Layout

```
docs-sync/
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh           # outer sleep-loop
├── run.sh                  # one iteration
├── .env.example            # copy → .env, fill in
├── .gitignore              # hides .env and ssh/ from git
├── README.md               # this file
└── DEPLOY.md               # step-by-step VPS setup
```

## Quick start

See `DEPLOY.md` for the first-time setup (generate deploy key, add to GitHub, write `.env`, bring the stack up). Once running, the only ongoing operation is watching commits land in GitHub.

## When to restart

- Edit a generator or add a new one — redeploy the repo; the next sync picks it up automatically because the container re-clones the latest code each iteration.
- Change `.env` — `docker compose up -d` again (env is re-read at start).
- Rotate the SSH deploy key — replace `./ssh/id_ed25519`, then `docker compose restart docs-sync`.
