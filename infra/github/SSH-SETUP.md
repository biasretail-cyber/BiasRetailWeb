# Dedicated SSH key + Git identity for Zaadcore

Goal: every commit from inside `~/Desktop/Personal/zaadcore` authenticates with a dedicated SSH key and uses the Zaadcore Git identity — without touching your global `~/.gitconfig` or other personal repos.

## 1. Generate the key

```bash
ssh-keygen -t ed25519 -C "zaadcore@<your-domain>" -f ~/.ssh/id_ed25519_zaadcore
# Protect it with a passphrase. Add to keychain.
ssh-add --apple-use-keychain ~/.ssh/id_ed25519_zaadcore
```

## 2. Tell SSH which host to use it for

Add to `~/.ssh/config`:

```sshconfig
# Zaadcore (GitHub org)
Host github.com-zaadcore
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_ed25519_zaadcore
  IdentitiesOnly yes

# Zaadcore (Hostinger VPS)
Host zaadcore-vps
  HostName 82.29.162.140   # Hostinger VPS IP — update if it changes
  User root
  IdentityFile ~/.ssh/id_ed25519_zaadcore
  IdentitiesOnly yes
```

Now `git clone git@github.com-zaadcore:zaadcore/<repo>.git` uses the Zaadcore key, and `ssh zaadcore-vps` reaches the server.

## 3. Add the public key to GitHub and the VPS

```bash
pbcopy < ~/.ssh/id_ed25519_zaadcore.pub
```

- **GitHub:** Profile → Settings → SSH and GPG keys → New → paste.
- **Hostinger VPS:** from an existing session, `echo "<public key>" >> ~/.ssh/authorized_keys` on the server, then disable password SSH in `/etc/ssh/sshd_config` (`PasswordAuthentication no`) and `systemctl restart sshd`.

## 4. Scope the Git identity to Zaadcore

Add to `~/.gitconfig`:

```gitconfig
[includeIf "gitdir:~/Desktop/Personal/zaadcore/"]
  path = ~/Desktop/Personal/zaadcore/.config/gitconfig
```

Then `Zaadcore/.config/gitconfig` contains:

```gitconfig
[user]
  name = Zaadcore
  email = zaadcore@<your-domain>
[commit]
  gpgsign = false  # set to true once signing key is configured
[core]
  sshCommand = ssh -i ~/.ssh/id_ed25519_zaadcore
```

Any repo cloned under `~/Desktop/Personal/zaadcore/` now automatically uses the Zaadcore author and SSH key.

## 5. Verify

```bash
cd ~/Desktop/Personal/zaadcore/code
git config user.email    # should print the Zaadcore email
ssh -T github.com-zaadcore   # "Hi zaadcore!…"
ssh zaadcore-vps 'hostname' # should return the VPS hostname
```

## 6. Rotate if the private key leaks

1. Remove it from GitHub and from `~/.ssh/authorized_keys` on the VPS.
2. Regenerate (step 1), re-upload the public key, update `~/.ssh/config` if filename changed.
3. Log the rotation in `ops/sops/key-rotations.md`.
