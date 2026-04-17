# Zaadcore docs site

Self-hosted Outline wiki → `https://docs.zaadcore.cloud`, running on the Hostinger VPS.

- **Stack:** Outline + Postgres + Redis + MinIO + Caddy (all Docker).
- **Auth:** Google OAuth against the Zaadcore Google account.
- **Source of truth:** Outline. The Git repo under `zaadcore/` is the operational workspace (code, infra, sensitive ops) and optionally mirrors a subset of public-to-the-team docs.

## Files here

- `docker-compose.yml` — five-container stack.
- `.env.example` — shape of every secret. Real values live in `.env` on the VPS only.
- `Caddyfile` — reverse proxy + auto-HTTPS.
- `DEPLOY.md` — step-by-step first deploy and ongoing ops.
- `CONTENT-IMPORT.md` — what moves from Git into the wiki and what stays put.
- `sync-outline-to-repo.py` — one-way Outline -> repo mirror generator.
- `run-outline-repo-mirror.sh` — local wrapper that sources `~/.zaadcore/secrets.env` and runs the mirror.
- `install-outline-repo-mirror-launchd.sh` — optional macOS launchd installer for automatic local mirroring.

## Deploy

Follow `DEPLOY.md`. First-time setup is ~45 minutes.

## Repo mirror

Outline stays the source of truth. If you want edits in Outline to show up as Markdown in this repo, use the one-way mirror tooling here. It writes generated Markdown into `infra/hostinger/docs-site/mirror/` and should not be edited by hand.
