#!/usr/bin/env bash
# Zaadcore — credential rotation walk-through.
# Opens each URL one at a time so you can actually change the password
# before moving to the next. Nothing is automated — you type the new
# passwords into the browser yourself.
#
# Usage:
#   cd ~/Desktop/Personal/zaadcore && bash rotate.sh

set -e

BOLD=$(tput bold 2>/dev/null || true)
RESET=$(tput sgr0 2>/dev/null || true)

pause() {
  echo
  read -r -p "  Press Return when you've finished this step… " _
  echo
}

step() {
  local n="$1" title="$2" url="$3"
  echo "${BOLD}[$n] $title${RESET}"
  echo "    Opening: $url"
  open "$url" || true
}

cat <<'INTRO'

============================================================
 Zaadcore — credential rotation
============================================================
 Because credentials were pasted into a Claude chat, we treat them
 as compromised. Do these in order. Do NOT skip ahead — Google gates
 Hostinger (SSO), so Google has to be rotated first.

 Each step will open a browser tab. Change the password in that tab,
 then come back here and press Return to move on.

INTRO
read -r -p "Press Return to begin… " _

# ── 1. Google ────────────────────────────────────────────────────
step 1 "Google account (zaadcore@gmail.com)" "https://myaccount.google.com/security"
cat <<'EOF'
    In the tab that just opened:
      • Signing in to Google → Password → change to a strong, unique 20+ char password.
      • Turn on 2-Step Verification (use an authenticator app, NOT SMS).
      • Add a recovery email and phone.
      • Your devices → sign out anything you don't recognize.
      • Third-party access → revoke anything unused.
    Store the new password + 2FA backup codes in 1Password.
EOF
pause

# ── 2. Hostinger ─────────────────────────────────────────────────
step 2 "Hostinger (hPanel)" "https://hpanel.hostinger.com/"
cat <<'EOF'
    Log in via Google (now secured).
      • Go to your VPS → Access → change the root password.
      • Generate a new API token (hPanel → API) and save it in
        ~/.zaadcore/secrets.env as HOSTINGER_API_TOKEN=…
      • Enable 2FA on the Hostinger account.
      • Take a snapshot of the VPS after you harden it.
    After this, we will switch SSH to key-only (see SECURITY-NOTICE.md
    section 2 — do that once you've uploaded your new public key).
EOF
pause

# ── 3. Instagram ─────────────────────────────────────────────────
step 3 "Instagram (@zaadcore)" "https://www.instagram.com/accounts/password/change/"
cat <<'EOF'
    • Change password (20+ chars, random, stored in 1Password).
    • Settings → Security → Two-factor authentication → turn on (app-based).
    • Login activity → log out unrecognized sessions.
EOF
pause

# ── 4. GitHub audit ──────────────────────────────────────────────
step 4 "GitHub — audit tokens" "https://github.com/settings/tokens"
cat <<'EOF'
    • Revoke any PATs you don't actively use.
    • Generate a new fine-grained PAT scoped ONLY to the zaadcore org.
      Save it as GITHUB_TOKEN in ~/.zaadcore/secrets.env.
    • While you're there: https://github.com/settings/keys — make sure
      2FA is enabled and your SSH keys look right.
EOF
pause

cat <<'DONE'
============================================================
 All four done.
============================================================
 Finish the paperwork:
   • Log the rotations in ops/sops/key-rotations.md
   • Close the open item in ops/sops/incidents.md
   • Run bootstrap.sh if you haven't: bash bootstrap.sh
   • Add your new public key to GitHub and the VPS.

 Then: delete the original Claude chat that contained the pasted
 credentials (Chat → ⋯ → Delete). Going forward, secrets only ever
 go into 1Password and ~/.zaadcore/secrets.env — never chat.
DONE
