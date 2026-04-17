# Deploy Akaunting on the Zaadcore VPS

VPS: `82.29.162.140` — login via `ssh zaadcore-vps` once `~/.ssh/config` is set.
Assumes the reverse-proxy stack (`../reverse-proxy/`) is already running and the `zaad-public` Docker network exists.

## 1. DNS

Add an A record in Hostinger hPanel:

```
A   books   82.29.162.140   TTL 300
```

Verify:

```bash
dig +short books.zaadcore.cloud
# expect 82.29.162.140
```

## 2. Confirm Caddy already has the block

`../reverse-proxy/Caddyfile` should contain:

```
books.zaadcore.cloud {
    import secure_headers
    encode zstd gzip
    reverse_proxy akaunting:80 { ... }
}
```

If it doesn't, add it and reload Caddy:

```bash
cd /opt/reverse-proxy
docker compose restart caddy
```

## 3. Ship the stack to the VPS

From your laptop:

```bash
rsync -avz --exclude '.env' \
  infra/hostinger/books-site/ \
  zaadcore-vps:/opt/books-site/
```

On the VPS:

```bash
ssh zaadcore-vps
cd /opt/books-site
cp .env.example .env

# Generate strong DB passwords:
sed -i "s|replace-with-strong-root-password|$(openssl rand -base64 24)|" .env
sed -i "s|replace-with-strong-password|$(openssl rand -base64 24)|" .env
# (rerun the second command — it only replaces the first occurrence per sed pass)
sed -i "0,/replace-with-strong-password/s||$(openssl rand -base64 24)|" .env

# Paste real SMTP app password + admin password by editing .env directly:
nano .env
```

## 4. First boot

```bash
docker compose up -d
docker compose logs -f akaunting
```

Akaunting runs its installer on first request. Open `https://books.zaadcore.cloud` — you should be routed through Caddy (HTTPS via Let's Encrypt), land on the installer, and complete setup using the values you put in `.env`.

If the installer asks for DB details again, use:

| Field     | Value        |
|-----------|--------------|
| Hostname  | `mariadb`    |
| Port      | `3306`       |
| Database  | (DB_NAME)    |
| Username  | (DB_USERNAME)|
| Password  | (DB_PASSWORD)|

## 5. Post-install hardening

1. Log in, change the admin password again via the UI (the `.env` value is only a bootstrap).
2. Company Settings → set fiscal year start, base currency, logo.
3. Users → invite the accountant / partner with scoped role (not Owner).
4. Modules → install only what's needed; disable the in-app store if you won't use paid modules.

## 6. Backups

On the VPS, create `/opt/books-site/backup.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
STAMP=$(date +%F-%H%M)
OUT=/var/backups/akaunting
mkdir -p "$OUT"

docker exec akaunting-mariadb \
  mariadb-dump --single-transaction --all-databases \
  -u root -p"$(grep '^DB_ROOT_PASSWORD=' /opt/books-site/.env | cut -d= -f2-)" \
  | gzip > "$OUT/db-$STAMP.sql.gz"

# Storage volume (receipts, invoice PDFs)
docker run --rm -v books-site_akaunting-data:/data -v "$OUT":/backup alpine \
  tar czf "/backup/storage-$STAMP.tgz" -C /data .

# Keep last 14 days
find "$OUT" -mtime +14 -delete
```

Add to crontab: `0 3 * * * /opt/books-site/backup.sh >> /var/log/akaunting-backup.log 2>&1`

## 7. Updates

```bash
cd /opt/books-site
docker compose pull
docker compose up -d
docker compose logs -f akaunting
```

Akaunting runs its own migrations on boot. Before any update, run a manual backup (step 6).

## 8. Rollback

```bash
cd /opt/books-site
docker compose down
# Restore DB:
gunzip < /var/backups/akaunting/db-<STAMP>.sql.gz | \
  docker exec -i akaunting-mariadb mariadb -u root -p"$DB_ROOT_PASSWORD"
docker compose up -d
```

## Troubleshooting

| Symptom | Check |
|---|---|
| 502 from Caddy | `docker compose logs akaunting` — often a DB race on first boot; `docker compose restart akaunting` |
| "Too many open files" during upload | MariaDB volume full? `docker system df` |
| Install wizard won't submit | Check `APP_URL` matches the URL you're visiting exactly (protocol + host) |
| Can't send invoice emails | `MAIL_*` vars — SMTP app password needs to be generated in Google account security |
