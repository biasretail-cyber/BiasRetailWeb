# books-site — Akaunting (self-hosted bookkeeping)

Public URL: `https://books.zaadcore.cloud`
Backed by the shared Caddy reverse proxy (`../reverse-proxy/`).

## What's in the stack

| Container            | Image                      | Role |
|----------------------|----------------------------|------|
| `akaunting`          | `akaunting/akaunting:latest` | Web app (PHP-FPM + nginx inside) |
| `akaunting-mariadb`  | `mariadb:11`               | Database |
| `akaunting-redis`    | `redis:7-alpine`           | Reserved for future cache / queue use |

The current official Akaunting image does not include the PHP Redis extension,
so this deployment boots with filesystem-backed cache and sessions instead of
Redis-backed storage.

Only `akaunting` is attached to the shared `zaad-public` network. MariaDB and Redis stay on the internal bridge — nothing external can reach them.

## Layout

```
books-site/
├── docker-compose.yml
├── .env.example        ← shape only; never commit real .env
├── .env                ← real values, kept only on the VPS
├── .gitignore
├── README.md
└── DEPLOY.md           ← step-by-step VPS runbook
```

## Start / stop

```bash
# First time: see DEPLOY.md for DNS, reverse-proxy, .env, etc.
cd /opt/books-site
docker compose up -d

# Tail logs
docker compose logs -f akaunting

# Stop
docker compose down
```

## Why Akaunting

See `../../../ops/sops/adr/0002-bookkeeping-tool.md` for the decision record
(GPL-licensed, self-hosted, multi-currency, invoices + expenses + reports,
hosted next to the wiki on the same VPS).

## Backups

Single volume to snapshot: `mariadb-data`. Cron job pattern in `DEPLOY.md`.
Attachments (receipts, invoice PDFs) live in `akaunting-data`.
