# Secrets & keys at Zaadcore

## Principles

1. **Two locations, never in the tree.** Real secret values live in exactly two places:
   - `~/.zaadcore/secrets.env` on the machine, with `chmod 600` permissions.
   - A 1Password (or Bitwarden) vault called **Zaadcore**.
2. **Shape in `.env.template`.** The `Zaadcore/.env.template` file lists every env var the company uses — variable name and a one-line comment, no value. Committing this is safe.
3. **Per-project overrides.** If a project under `code/` or `clients/<client>/` needs extra secrets, it gets its own `.env` (gitignored) that references the shape from the root `.env.template` plus whatever is project-specific.
4. **Never paste a real secret into chat, logs, git, Slack, or a screenshot.**

## One-time setup

```bash
# Create the real secrets file on the machine
mkdir -p ~/.zaadcore
cp ~/Desktop/Personal/zaadcore/.env.template ~/.zaadcore/secrets.env
chmod 600 ~/.zaadcore/secrets.env
# Open it and fill in values
$EDITOR ~/.zaadcore/secrets.env
```

Then add this to your shell profile (`~/.zshrc` or `~/.bashrc`) so every terminal has the values:

```bash
# Zaadcore secrets
if [ -f "$HOME/.zaadcore/secrets.env" ]; then
  set -a; . "$HOME/.zaadcore/secrets.env"; set +a
fi
```

## Current key inventory

| Service | Env var(s) | Where to rotate | Notes |
|---|---|---|---|
| OpenAI | `OPENAI_API_KEY` | platform.openai.com/api-keys | one key per environment (dev / prod) |
| Anthropic | `ANTHROPIC_API_KEY` | console.anthropic.com | |
| Stripe | `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY`, `STRIPE_WEBHOOK_SECRET` | dashboard.stripe.com/apikeys | separate test/live |
| GitHub | `GITHUB_TOKEN` | github.com/settings/tokens?type=beta | fine-grained, repo-scoped |
| Jenkins | `JENKINS_ADMIN_PASSWORD`, `JENKINS_GITHUB_TOKEN` | Jenkins UI / GitHub token settings / 1Password | bootstrap admin password plus the HTTPS PAT used to seed Jenkins checkout credentials for the private repos; the VPS deploy private key stays outside the repo at `~/.ssh/id_ed25519_zaadcore` |
| Hostinger | `HOSTINGER_API_TOKEN` | hPanel → API | treat as root — full account control |
| Slack | `SLACK_BOT_TOKEN` | api.slack.com/apps | prefer Cowork Slack connector for day-to-day |
| Gmail | `GMAIL_SEND_FROM` | n/a (address only) | outbound mail uses Cowork Gmail connector |
| ClickUp | `CLICKUP_API_TOKEN`, `CLICKUP_WORKSPACE_ID` | app.clickup.com/settings/apps | prefer Cowork ClickUp connector |
| Google Drive | `GDRIVE_SERVICE_ACCOUNT_JSON` | Google Cloud → IAM & Admin | path to JSON file outside the repo |
| Authentik (SSO) | `AUTHENTIK_BOOTSTRAP_TOKEN`, `AUTHENTIK_BOOTSTRAP_PASSWORD`, `AUTHENTIK_SECRET_KEY`, `AUTHENTIK_GOOGLE_CLIENT_ID`, `AUTHENTIK_GOOGLE_CLIENT_SECRET` | auth.zaadcore.cloud / Google Cloud Console / 1Password | bootstrap token is also a bearer token for the Authentik API; Google client values are for the upstream Google login source; container secrets live only on the VPS at `/opt/auth-site/.env` |
| Outline (wiki) | `OUTLINE_API_TOKEN` | docs.zaadcore.cloud → Settings → API | used by the one-way repo mirror as well; container secrets live only on the VPS at `/opt/docs-site/.env` |
| Akaunting (books) | `AKAUNTING_API_TOKEN` | books.zaadcore.cloud → Settings → API Tokens | container secrets live only on the VPS at `/opt/books-site/.env` |

## Rotation schedule

- **Every 90 days:** GitHub PAT, Hostinger token, Stripe keys (if any leak suspected).
- **On team change:** rotate everything the departing person had access to.
- **Log rotations** in `ops/sops/key-rotations.md` (date, what was rotated, by whom).

## If a secret leaks

1. Rotate it in the provider dashboard **first**.
2. Update `~/.zaadcore/secrets.env`.
3. If committed: rewrite history (`git filter-repo`) or — safer — delete the repo and re-create, then force-push. Assume the old value is compromised permanently.
4. File a note in `ops/sops/incidents.md`.
