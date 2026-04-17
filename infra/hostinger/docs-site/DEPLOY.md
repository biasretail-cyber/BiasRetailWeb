# Deploy the Zaadcore docs site (Outline) on the Hostinger VPS

End state: partners go to `https://docs.zaadcore.cloud`, sign in with the Zaadcore Google account, see and edit docs.

Time budget: ~45 minutes the first time.

## Prereqs (do these first)

1. The security rotation in `SECURITY-NOTICE.md` is complete.
2. Your Zaadcore SSH key is on the VPS (bootstrap.sh has been run).
3. You own a domain for Zaadcore (e.g. `zaadcore.cloud`). If not, buy it in hPanel first.

## Step 1 — DNS

In hPanel (or your DNS provider), add:

```
Type  Name                 Value            TTL
A     docs.zaadcore.cloud    82.29.162.140    300
```

Verify from your laptop before moving on:

```bash
dig +short docs.zaadcore.cloud
# must return 82.29.162.140
```

## Step 2 — Prep the VPS

```bash
ssh zaadcore-vps
# update
apt update && apt upgrade -y
# firewall — allow SSH, HTTP, HTTPS only
apt install -y ufw
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable
# docker + compose plugin
apt install -y ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" > /etc/apt/sources.list.d/docker.list
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker
```

## Step 3 — Google OAuth credentials

1. Go to https://console.cloud.google.com/apis/credentials (sign in with the Zaadcore Google account).
2. Create a project called **Zaadcore** if there isn't one.
3. OAuth consent screen → **Internal** (single-org) if using Google Workspace, else **External**. App name: Zaadcore Docs. Support email: your Zaadcore email.
4. Credentials → **Create Credentials → OAuth client ID** → Web application.
   - Authorized JavaScript origins: `https://docs.zaadcore.cloud`
   - Authorized redirect URIs: `https://docs.zaadcore.cloud/auth/google.callback`
5. Copy the client ID and secret into `.env` (next step).

## Step 4 — Copy the stack to the VPS and configure

From your laptop:

```bash
# from ~/Desktop/Personal/zaadcore
rsync -av --exclude .env infra/hostinger/docs-site/ zaadcore-vps:/opt/docs-site/
```

On the VPS:

```bash
ssh zaadcore-vps
cd /opt/docs-site
cp .env.example .env
chmod 600 .env

# Generate secrets
echo "SECRET_KEY=$(openssl rand -hex 32)" >> /tmp/secrets
echo "UTILS_SECRET=$(openssl rand -hex 32)" >> /tmp/secrets
echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)" >> /tmp/secrets
echo "MINIO_ROOT_PASSWORD=$(openssl rand -hex 24)" >> /tmp/secrets
cat /tmp/secrets                    # copy into .env
rm /tmp/secrets
nano .env                           # paste secrets + Google + SMTP
```

Fill in: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, the 4 generated secrets, and SMTP credentials (Brevo, Mailgun, Resend, or Gmail app-password work).

## Step 5 — First boot

```bash
cd /opt/docs-site
docker compose pull
docker compose up -d
docker compose logs -f outline      # watch for "Listening on port 3000" — Ctrl+C to stop
```

Visit https://docs.zaadcore.cloud. Caddy will get a cert on first hit (takes ~10 seconds). Click "Continue with Google" and sign in with the Zaadcore account. The first user to sign in becomes the workspace owner.

## Step 6 — Invite partners

Inside Outline:
- **Settings → Members → Invite people** — invite by email.
- Or enable "Anyone with a `zaadcore.cloud` email can join" if you want auto-join.

Partner-facing docs live in **collections**; sensitive ops stays in the Git repo. See `CONTENT-IMPORT.md` for what moves where.

## Step 7 — Backups (do this week 1, not week 10)

```bash
# On the VPS, add a cron job
cat > /etc/cron.daily/zaadcore-docs-backup <<'CRON'
#!/bin/bash
set -e
TS=$(date -u +%Y%m%d-%H%M%S)
BDIR=/var/backups/docs-site
mkdir -p "$BDIR"
cd /opt/docs-site
docker compose exec -T postgres pg_dump -U outline outline | gzip > "$BDIR/outline-$TS.sql.gz"
docker run --rm -v docs-site_minio-data:/data -v "$BDIR:/backup" alpine tar czf "/backup/minio-$TS.tgz" -C /data .
find "$BDIR" -name "outline-*.sql.gz" -mtime +14 -delete
find "$BDIR" -name "minio-*.tgz" -mtime +14 -delete
CRON
chmod +x /etc/cron.daily/zaadcore-docs-backup
```

Test it once by hand:

```bash
/etc/cron.daily/zaadcore-docs-backup && ls -la /var/backups/docs-site
```

**Then**: set up off-site copying (Backblaze B2, S3, or another host) — the VPS itself failing is the main restore scenario, so backups that only live on the VPS don't help. A simple rclone cron job is enough.

## Step 8 — Updates

Every ~2 weeks:

```bash
ssh zaadcore-vps 'cd /opt/docs-site && docker compose pull && docker compose up -d'
```

Check release notes at https://github.com/outline/outline/releases before major-version bumps.

## Rollback

If an upgrade breaks things:

```bash
cd /opt/docs-site
docker compose down
# pin the previous version by editing docker-compose.yml (outlinewiki/outline:0.X.Y)
docker compose up -d
# or restore from last night's backup:
gunzip -c /var/backups/docs-site/outline-YYYYMMDD-HHMMSS.sql.gz | \
  docker compose exec -T postgres psql -U outline -d outline
```

## Troubleshooting quick-refs

- **Blank page / "502 Bad Gateway"**: Outline container not up yet. `docker compose logs outline`.
- **TLS fails**: DNS not propagated or port 80/443 blocked. Check `ufw status` and `dig docs.zaadcore.cloud`.
- **Can't sign in with Google**: redirect URI mismatch. Must be exactly `https://docs.zaadcore.cloud/auth/google.callback`.
- **Attachments not loading**: MinIO init didn't create the bucket. `docker compose run --rm minio-init`.
