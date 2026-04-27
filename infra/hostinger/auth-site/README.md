# auth-site — Authentik SSO

> **⚠ Parked — decision 2026-04-17**
>
> Zaadcore runs with 4 internal partners and ~4 services (Outline, Akaunting, admin portal, docs-sync). A central IdP is under the break-even point for this scale: per-service auth (Outline Google OAuth, Akaunting native login, Caddy basicauth on the admin portal) has less operational surface than Authentik + outpost + per-service SSO wiring.
>
> This stack will be brought online when **either** trigger fires:
>   1. Partner #5 joins, **or**
>   2. Service #5 goes live.
>
> Until then, do **not** deploy this stack. The files stay in-tree so the next-time setup is half-done, not to be run now.

Public URL (once live): `https://auth.zaadcore.cloud`
Backed by the shared Caddy reverse proxy (`../reverse-proxy/`).

## What this stack does

- Runs Authentik as Zaadcore's identity provider.
- Supports upstream Google sign-in as a social login source.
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
├── configure-google-sso.sh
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

## Google SSO

Use `configure-google-sso.sh` after Authentik is live to create or update the Google OAuth source and attach it to the default login screen. The Google callback URL is:

`https://auth.zaadcore.cloud/source/oauth/callback/google/`

## Next phase after admin SSO

- Switch Outline from Google OAuth to Authentik OIDC.
- Decide whether Akaunting should stay on native login or move behind a separate protected entrypoint.
- Add groups and policies once Zaadcore needs role-based access rather than a single shared admin surface.