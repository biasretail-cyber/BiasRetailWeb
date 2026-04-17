# auth-site — Authentik SSO

Public URL: `https://auth.zaadcore.cloud`
Backed by the shared Caddy reverse proxy (`../reverse-proxy/`).

## What this stack does

- Runs Authentik as Zaadcore's identity provider.
- Uses the embedded proxy outpost for Caddy `forward_auth`.
- Keeps Outline and Akaunting as separate systems while unifying access at the auth layer.

## What's in the stack

| Container | Image | Role |
|---|---|---|
| `authentik-server` | `ghcr.io/goauthentik/server` | Web UI, API, embedded outpost |
| `authentik-worker` | `ghcr.io/goauthentik/server` | Background jobs and outpost refresh |
| `authentik-postgres` | `postgres:16-alpine` | Database |

Redis is intentionally omitted here. This rollout uses Authentik's current Postgres-backed deployment model plus the embedded outpost.

## Layout

```text
auth-site/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
├── DEPLOY.md
└── configure-admin-sso.sh
```

## Start / stop

```bash
cd /opt/auth-site
docker compose up -d

docker compose logs -f authentik-server authentik-worker

docker compose down
```

## Admin portal rollout rule

Do not enable `forward_auth` on `admin.zaadcore.cloud` until `configure-admin-sso.sh` has run successfully against a live Authentik instance. The reverse proxy file is staged so the admin portal stays reachable until that bootstrap is complete.

## Next phase after admin SSO

- Switch Outline from Google OAuth to Authentik OIDC.
- Decide whether Akaunting should stay on native login or move behind a separate protected entrypoint.
- Add groups and policies once Zaadcore needs role-based access rather than a single shared admin surface.