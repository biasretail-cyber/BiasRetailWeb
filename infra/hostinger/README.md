# Hostinger — Zaadcore infra

Hostinger hosts Zaadcore's VPS and domains. Login is via the Zaadcore Google account (SSO).

## Accounts & access

- **hPanel login:** Google SSO using the Zaadcore workspace account. Password lives in 1Password only.
- **VPS:** one VPS at IP `82.29.162.140`. Connect via the `zaadcore-vps` SSH alias (see `infra/github/SSH-SETUP.md`). Root password lives in 1Password; prefer key-based SSH.
- **API token:** stored as `HOSTINGER_API_TOKEN` in `~/.zaadcore/secrets.env`.

## Hardening checklist (do before any real workload)

- [ ] Disable root password SSH — key-only. In `/etc/ssh/sshd_config`: `PermitRootLogin prohibit-password`, `PasswordAuthentication no`.
- [ ] Create a non-root user with sudo; use that for day-to-day.
- [ ] Install `ufw` (or `iptables`) — default-deny inbound, allow 22/80/443 only.
- [ ] Install `fail2ban` for SSH brute-force protection.
- [ ] Enable automatic security updates: `unattended-upgrades` (Debian/Ubuntu) or `dnf-automatic` (RHEL).
- [ ] Enable 2FA on the Hostinger account in hPanel.
- [ ] Enroll the VPS in regular snapshots / backups.

## Day-to-day

```bash
ssh zaadcore-vps
# disk + memory at a glance
df -h && free -h
# services
systemctl list-units --type=service --state=running
```

## API helper

Use the local Hostinger DNS helper when you want to change records without
driving hPanel manually.

```bash
# show the current zone
bash infra/hostinger/hostinger-dns.sh show zaadcore.cloud

# point books.zaadcore.cloud to the VPS
bash infra/hostinger/hostinger-dns.sh upsert zaadcore.cloud books A 82.29.162.140 300

# point admin.zaadcore.cloud to the VPS
bash infra/hostinger/hostinger-dns.sh upsert zaadcore.cloud admin A 82.29.162.140 300

# point auth.zaadcore.cloud to the VPS
bash infra/hostinger/hostinger-dns.sh upsert zaadcore.cloud auth A 82.29.162.140 300
```

The script reads `HOSTINGER_API_TOKEN` from the shell first, then falls back to
`~/.zaadcore/secrets.env`.

## Domains

List domains here as they're added:

| Domain | Purpose | DNS managed in |
|---|---|---|
| `docs.zaadcore.cloud` | Outline wiki | Hostinger |
| `books.zaadcore.cloud` | Akaunting bookkeeping | Hostinger |
| `admin.zaadcore.cloud` | Internal admin portal | Hostinger |
| `auth.zaadcore.cloud` | Authentik SSO | Hostinger |
