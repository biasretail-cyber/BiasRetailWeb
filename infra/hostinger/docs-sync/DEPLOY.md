# docs-sync — VPS deploy

First-time setup on the Hostinger VPS (`82.29.162.140`). Assumes Docker + docker-compose v2 are already installed (they are — Outline and Akaunting already run there).

## 1. Clone the infra repo on the VPS

```sh
ssh root@82.29.162.140
mkdir -p /opt/zaadcore
cd /opt/zaadcore
git clone git@github.com:zaadcore/zd_cloud.git   # or however you pull
cd zd_cloud/infra/hostinger/docs-sync
```

## 2. Generate a GitHub deploy key

A dedicated key, scoped to this one repo, with write access (needed for the sync to push).

```sh
mkdir -p ssh
ssh-keygen -t ed25519 -C "docs-sync@zaadcore.cloud" -f ssh/id_ed25519 -N ""
chmod 600 ssh/id_ed25519
chmod 644 ssh/id_ed25519.pub
cat ssh/id_ed25519.pub
```

Copy the printed public key into GitHub:

1. Navigate to `https://github.com/zaadcore/zd_cloud/settings/keys`
2. Add deploy key → paste public key → **tick "Allow write access"** → Save.

## 3. Write the environment file

```sh
cp .env.example .env
$EDITOR .env
```

Fill in:

- `OUTLINE_URL` — e.g. `https://docs.zaadcore.cloud`
- `OUTLINE_API_TOKEN` — from Outline → Settings → API (use a dedicated service-account user)
- `GIT_REPO_URL` — the SSH URL, e.g. `git@github.com:zaadcore/zd_cloud.git`
- `GIT_BRANCH` — `main`
- Committer identity if you want something other than the default

## 4. Bring the stack up

```sh
docker compose up -d --build
docker compose logs -f docs-sync
```

You should see a clone log line, then a first sync iteration. Expected normal output per tick:

```
[2026-04-17T…Z] sync iteration begin
docs-sync: no changes.
[2026-04-17T…Z] sync iteration ok
```

When an Outline edit lands:

```
docs-sync: pushed 2 file(s).
```

## 5. Validation checklist

- [ ] `docker compose ps` shows `docs-sync` running (not restarting in a loop).
- [ ] `git log origin/main --author='docs-sync bot'` on your workstation shows commits after Outline edits.
- [ ] An intentional bad edit (e.g. empty client slug) shows a `GeneratorError` in `docker compose logs` and **no commit** — the atomic-fail property is the main insurance policy.

## 6. Rollback

The stack is self-contained: `docker compose down` stops it, `docker compose down -v` also wipes the repo checkout volume. Nothing else on the VPS is affected.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `Permission denied (publickey)` during clone | Deploy key not added to GitHub, or missing write access | Re-add the public key with "Allow write access" ticked |
| `OUTLINE_URL is required` | `.env` not picked up | Confirm `.env` sits next to `docker-compose.yml`; run `docker compose config` to verify |
| Container restarts constantly | Usually a `set -eu` triggering on a missing env var | `docker compose logs docs-sync` — first error line identifies the variable |
| Sync runs but nothing commits even though you edited Outline | Doc title didn't match any generator, and no prose file in the mirror changed | Check the doc title against the registry in `generators/__init__.py`; case/punctuation is normalized but the set of accepted aliases is explicit |
