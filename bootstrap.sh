#!/usr/bin/env bash
# Zaadcore — one-command local setup. Safe to re-run.
#
# What this does (idempotent):
#   1. Creates ~/.zaadcore/secrets.env from .env.template (chmod 600)
#   2. Generates ~/.ssh/id_ed25519_zaadcore (prompts for passphrase) if missing
#   3. Appends Host blocks to ~/.ssh/config for GitHub + Hostinger VPS
#   4. Appends an includeIf block to ~/.gitconfig pointing at this repo's gitconfig
#
# Usage:
#   cd ~/Desktop/Personal/zaadcore && bash bootstrap.sh

set -euo pipefail

ZAAD_ROOT="$(cd "$(dirname "$0")" && pwd)"
SECRETS_DIR="$HOME/.zaadcore"
SECRETS_FILE="$SECRETS_DIR/secrets.env"
SSH_KEY="$HOME/.ssh/id_ed25519_zaadcore"
SSH_CONFIG="$HOME/.ssh/config"
GITCONFIG="$HOME/.gitconfig"
VPS_IP="82.29.162.140"

say()  { printf "\033[1;34m▸\033[0m %s\n" "$*"; }
ok()   { printf "\033[1;32m✓\033[0m %s\n" "$*"; }
warn() { printf "\033[1;33m!\033[0m %s\n" "$*"; }

echo "Zaadcore bootstrap — running from $ZAAD_ROOT"
echo

# ── 1. Secrets file ───────────────────────────────────────────────
say "Step 1: secrets file"
mkdir -p "$SECRETS_DIR"
chmod 700 "$SECRETS_DIR"
if [ -f "$SECRETS_FILE" ]; then
  ok "$SECRETS_FILE already exists — not overwriting."
else
  cp "$ZAAD_ROOT/.env.template" "$SECRETS_FILE"
  chmod 600 "$SECRETS_FILE"
  ok "Created $SECRETS_FILE (mode 600). Edit it to fill in values."
fi

# Add source-line to shell profile if missing
PROFILE=""
case "${SHELL##*/}" in
  zsh)  PROFILE="$HOME/.zshrc" ;;
  bash) PROFILE="$HOME/.bash_profile" ;;
esac
if [ -n "$PROFILE" ]; then
  if ! grep -q "# zaadcore-secrets" "$PROFILE" 2>/dev/null; then
    {
      echo ""
      echo "# zaadcore-secrets — added by bootstrap.sh"
      echo 'if [ -f "$HOME/.zaadcore/secrets.env" ]; then set -a; . "$HOME/.zaadcore/secrets.env"; set +a; fi'
    } >> "$PROFILE"
    ok "Added auto-source of secrets.env to $PROFILE"
  else
    ok "Auto-source already in $PROFILE"
  fi
fi
echo

# ── 2. SSH key ────────────────────────────────────────────────────
say "Step 2: dedicated Zaadcore SSH key"
mkdir -p "$HOME/.ssh" && chmod 700 "$HOME/.ssh"
if [ -f "$SSH_KEY" ]; then
  ok "$SSH_KEY already exists — not regenerating."
else
  warn "About to generate a new SSH key. You will be prompted for a passphrase — USE ONE."
  ssh-keygen -t ed25519 -C "zaadcore" -f "$SSH_KEY"
  ssh-add --apple-use-keychain "$SSH_KEY" 2>/dev/null || ssh-add "$SSH_KEY" || true
  ok "Generated $SSH_KEY"
fi
echo

# ── 3. ~/.ssh/config host blocks ──────────────────────────────────
say "Step 3: SSH host aliases (github.com-zaadcore, zaadcore-vps)"
touch "$SSH_CONFIG" && chmod 600 "$SSH_CONFIG"

if ! grep -q "^Host github.com-zaadcore" "$SSH_CONFIG"; then
  cat >> "$SSH_CONFIG" <<EOF

# Zaadcore — added by bootstrap.sh
Host github.com-zaadcore
  HostName github.com
  User git
  IdentityFile $SSH_KEY
  IdentitiesOnly yes
EOF
  ok "Added github.com-zaadcore host block"
else
  ok "github.com-zaadcore already in $SSH_CONFIG"
fi

if ! grep -q "^Host zaadcore-vps" "$SSH_CONFIG"; then
  cat >> "$SSH_CONFIG" <<EOF

Host zaadcore-vps
  HostName $VPS_IP
  User root
  IdentityFile $SSH_KEY
  IdentitiesOnly yes
EOF
  ok "Added zaadcore-vps host block"
else
  ok "zaadcore-vps already in $SSH_CONFIG"
fi
echo

# ── 4. ~/.gitconfig includeIf ─────────────────────────────────────
say "Step 4: scoped Git identity via includeIf"
touch "$GITCONFIG"
INCLUDE_MARKER="gitdir:$ZAAD_ROOT/"
if ! grep -qF "$INCLUDE_MARKER" "$GITCONFIG"; then
  cat >> "$GITCONFIG" <<EOF

# zaadcore — added by bootstrap.sh
[includeIf "gitdir:$ZAAD_ROOT/"]
  path = $ZAAD_ROOT/.config/gitconfig
EOF
  ok "Added includeIf block pointing at $ZAAD_ROOT/.config/gitconfig"
else
  ok "includeIf for Zaadcore already present in $GITCONFIG"
fi
echo

# ── 5. Summary ────────────────────────────────────────────────────
say "Done. Your public key (copy this):"
echo
cat "${SSH_KEY}.pub"
echo
say "Next:"
cat <<EOF
  1. Paste that public key into:
     • GitHub → Settings → SSH and GPG keys → New
     • Hostinger VPS ($VPS_IP): append to /root/.ssh/authorized_keys
       (from an existing session, while you still have password access)
  2. Edit $SECRETS_FILE and fill in the ROTATED values
     (rotate first — see SECURITY-NOTICE.md).
  3. Open a new terminal tab so the secrets auto-source.
  4. Test:
       ssh -T github.com-zaadcore          # should say "Hi …!"
       ssh zaadcore-vps 'hostname'         # should return VPS hostname
       cd $ZAAD_ROOT && git config user.email
EOF
