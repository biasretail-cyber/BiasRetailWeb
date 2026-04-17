# .keys-template/

Placeholder files that document which keys exist, without holding real values. Real secrets live in `~/.zaadcore/secrets.env` (outside this tree).

Files here are safe to commit.

| File | Maps to | Notes |
|---|---|---|
| `openai.key.example` | `$OPENAI_API_KEY` | |
| `anthropic.key.example` | `$ANTHROPIC_API_KEY` | |
| `stripe.key.example` | `$STRIPE_SECRET_KEY` | |
| `github.pat.example` | `$GITHUB_TOKEN` | fine-grained PAT |
| `hostinger.api.example` | `$HOSTINGER_API_TOKEN` | |
| `ssh.id_ed25519_zaadcore.example` | `~/.ssh/id_ed25519_zaadcore` | dedicated Zaadcore key |
