# Deploying Authentik on the Zaadcore VPS

Public URL: `https://auth.zaadcore.cloud`

This rollout is intentionally split into two steps:

1. Bring Authentik up at `auth.zaadcore.cloud`.
2. Bootstrap the admin proxy provider and embedded outpost.

Only after both are complete should `admin.zaadcore.cloud` be switched to `forward_auth`.

## 1. DNS

Point `auth.zaadcore.cloud` at the VPS.

```bash
bash infra/hostinger/hostinger-dns.sh upsert zaadcore.cloud auth A 82.29.162.140 300
```

## 2. Copy the stack to the VPS

```bash
rsync -av infra/hostinger/auth-site/ zaadcore-vps:/opt/auth-site/
```

## 3. Create the real env file on the VPS

```bash
ssh zaadcore-vps
cd /opt/auth-site
cp .env.example .env
$EDITOR .env
chmod 600 .env
```

Generate strong values for:

- `AUTHENTIK_POSTGRESQL__PASSWORD`
- `AUTHENTIK_SECRET_KEY`
- `AUTHENTIK_BOOTSTRAP_PASSWORD`
- `AUTHENTIK_BOOTSTRAP_TOKEN`

The bootstrap token is a real bearer token for the Authentik API. Keep it private.

## 4. Start Authentik

```bash
cd /opt/auth-site
docker compose pull
docker compose up -d
docker compose logs -f authentik-server authentik-worker
```

Wait until `https://auth.zaadcore.cloud` serves the Authentik login page.

## 5. Configure Google SSO source

Create a Google OAuth client for Authentik.

1. Go to Google Cloud Console → APIs & Services → Credentials.
2. Create or reuse a project for Zaadcore auth.
3. Create an OAuth client of type **Web application**.
4. Add this redirect URI exactly:

```text
https://auth.zaadcore.cloud/source/oauth/callback/google/
```

5. Copy the client id and secret into `/opt/auth-site/.env` as:

```text
AUTHENTIK_GOOGLE_CLIENT_ID=...
AUTHENTIK_GOOGLE_CLIENT_SECRET=...
```

6. Run the Google SSO bootstrap:

```bash
cd /opt/auth-site
set -a
. ./.env
set +a

AUTHENTIK_URL=https://auth.zaadcore.cloud ./configure-google-sso.sh
```

That script will:

- create or update the `google` OAuth source in Authentik
- wire it to `default-source-authentication` and `default-source-enrollment`
- attach it to the `default-authentication-identification` stage

## 6. Bootstrap admin SSO

Run the bootstrap script from the VPS after Authentik is reachable.

```bash
cd /opt/auth-site
set -a
. ./.env
set +a

AUTHENTIK_URL=https://auth.zaadcore.cloud ./configure-admin-sso.sh
```

That script will:

- resolve the default flow UUIDs by slug
- create or update the `forward_single` proxy provider for `https://admin.zaadcore.cloud`
- create or update the `zaadcore-admin` application
- attach that provider to the embedded outpost

## 7. Turn on admin protection

After the bootstrap script succeeds, update the admin block in `../reverse-proxy/Caddyfile` to the authenticated route that is already staged in comments, then reload Caddy.

```bash
cd /opt/reverse-proxy
docker compose up -d
docker compose logs --tail=50 caddy
```

Test the flow in this order:

1. Open `https://admin.zaadcore.cloud` in a private window.
2. Confirm you are redirected to `https://auth.zaadcore.cloud`.
3. Sign in.
4. Confirm you land back on the admin portal.

## 8. Roll back if needed

If admin SSO breaks access, restore the public admin block in `../reverse-proxy/Caddyfile` and reload the reverse proxy. The Authentik stack itself can stay up while you debug the provider or outpost wiring.
