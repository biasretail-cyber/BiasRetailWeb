# SECURITY NOTICE — credentials exposed in chat on 2026-04-17

During initial Zaadcore setup, the following credentials were pasted into a Claude chat message. Any credential that's been in chat logs should be treated as **compromised**: chat transcripts are stored, may be reviewed, and are not a secure channel.

**This file does NOT contain the actual values** — it's a checklist.

## Rotate everything below, in this order

### 1. Google account (`zaadcore@gmail.com`) — do this first

This account gates Hostinger (Google SSO) and probably more. Rotating it contains the blast radius.

- [ ] Sign in at https://myaccount.google.com — change password to a strong, unique one (20+ chars, random, stored in 1Password).
- [ ] Turn on 2-Step Verification with an authenticator app (Google Authenticator / 1Password / Authy). **Avoid SMS** as the second factor.
- [ ] Add a recovery email and recovery phone.
- [ ] Review **Security → Your devices** and sign out sessions you don't recognize.
- [ ] Review **Security → Third-party access** and revoke anything you don't use.

### 2. Hostinger VPS — the root server

- [ ] Log into hPanel (Google SSO, now secured).
- [ ] Change the **VPS root password** to a new random 20+ char value. Store in 1Password.
- [ ] SSH to the VPS and switch to key-only auth:
      - Add your public key: `~/.ssh/id_ed25519_zaadcore.pub` → server's `/root/.ssh/authorized_keys`.
      - In `/etc/ssh/sshd_config`: set `PasswordAuthentication no` and `PermitRootLogin prohibit-password`.
      - `systemctl restart sshd`. Test from a second terminal before closing the first.
- [ ] Enable hPanel 2FA.
- [ ] Rotate the Hostinger API token (hPanel → API tokens). Update `~/.zaadcore/secrets.env`.
- [ ] Take a fresh VPS snapshot after hardening.

### 3. Instagram (`zaadcore`)

- [ ] Change password (20+ chars, random).
- [ ] Turn on 2FA (app-based).
- [ ] Review **Settings → Security → Login activity** and log out unrecognized sessions.

### 4. GitHub (`zaadcore` org / `zaadcore` personal)

Nothing that was pasted included a GitHub password or PAT, but since the Google email ties in:

- [ ] Confirm GitHub account is on Google SSO or a unique password + 2FA.
- [ ] Audit active PATs: https://github.com/settings/tokens — revoke any you don't actively use.
- [ ] Generate a new fine-grained PAT, scoped to the `zaadcore` org only, store as `GITHUB_TOKEN` in `~/.zaadcore/secrets.env`.
- [ ] Add your new Zaadcore SSH public key (see `infra/github/SSH-SETUP.md`).

### 5. Clean up the chat + transcripts

- [ ] In Claude, delete the chat that contains the pasted credentials (or at least be aware that even deletion doesn't guarantee removal from logs).
- [ ] Going forward: never paste secrets into chat, screenshots, or commit messages. Use 1Password shared items for human-to-human handoff.

## Going forward — store secrets like this

```bash
mkdir -p ~/.zaadcore
cp ~/Desktop/Personal/zaadcore/.env.template ~/.zaadcore/secrets.env
chmod 600 ~/.zaadcore/secrets.env
$EDITOR ~/.zaadcore/secrets.env   # fill in the new, rotated values
```

Then your shell profile sources it (see `SECRETS.md`).

## Password-manager entries to create in 1Password (Zaadcore vault)

Set one item per account. Each item carries: username, password, 2FA seed (where possible), recovery codes, account URL.

- [ ] Google — `zaadcore@gmail.com`
- [ ] Instagram — `zaadcore`
- [ ] Hostinger hPanel (via Google SSO, but still note in vault)
- [ ] Hostinger VPS root (IP + new root password + SSH key path)
- [ ] GitHub — `zaadcore` org owner account
- [ ] OpenAI — account + current API key
- [ ] Anthropic — account + current API key
- [ ] Stripe — account + current restricted keys
- [ ] ClickUp — account + current API token

Once all the above boxes are checked, log the work in `ops/sops/key-rotations.md` and close the entry in `ops/sops/incidents.md`.
