# Zaadcore

Umbrella workspace for everything at Zaadcore — code, client work, internal ops, marketing, infra.

This folder lives at `~/Desktop/Personal/zaadcore` on zaadcore's machine.

## Quick index

| Folder | What goes here |
|---|---|
| `code/` | All software projects (web, api, mobile, experiments) |
| `clients/` | One folder per client. Copy `clients/_template/` to start a new one |
| `ops/` | SOPs, legal, finance, HR — the business plumbing |
| `marketing/` | Brand, content, assets |
| `infra/` | Hostinger, GitHub, DNS — the cloud side of things |
| `templates/` | Skeletons you copy to start something new |
| `.config/` | Shared tooling (editorconfig, lint, prettier) |
| `.keys-template/` | Placeholder files showing which keys exist (no real values) |

## How to use it

1. **Pick the right bucket.** Code → `code/`, a client deliverable → `clients/<client>/`, an internal doc → `ops/`.
2. **Start from a template when one exists.** For new projects: copy `templates/new-project/`. For a new client: copy `clients/_template/`.
3. **Claude reads `CLAUDE.md` automatically.** The root `CLAUDE.md` is inherited by every sub-project. Sub-projects can add their own for local overrides.

## Self-hosted services

Everything runs on the Hostinger VPS (`82.29.162.140`) behind a shared Caddy reverse proxy.

| URL | What | Stack |
|---|---|---|
| `https://docs.zaadcore.cloud`  | Outline wiki — partner-facing docs | `infra/hostinger/docs-site/` |
| `https://books.zaadcore.cloud` | Akaunting — bookkeeping / invoices  | `infra/hostinger/books-site/` |

Partners sign in with their Zaadcore Google account. Git is the operational workspace (secrets, infra, code); the wiki is the read/edit surface; Akaunting is the money surface.

Shared proxy: `infra/hostinger/reverse-proxy/` — add a new subdomain by appending a 4-line block to its `Caddyfile` and reloading.

## Key docs to read once

- [`CLAUDE.md`](./CLAUDE.md) — global rules Claude follows everywhere in this tree
- [`SECRETS.md`](./SECRETS.md) — how secrets are stored and referenced (nothing real lives in this repo)
- [`CONNECTORS.md`](./CONNECTORS.md) — which Cowork MCPs/integrations Zaadcore uses
- [`infra/github/SSH-SETUP.md`](./infra/github/SSH-SETUP.md) — dedicated SSH key + Git identity setup
- [`infra/jenkins/README.md`](./infra/jenkins/README.md) — Jenkins bootstrap, webhook wiring, and daily CI/CD workflow
- [`infra/hostinger/reverse-proxy/README.md`](./infra/hostinger/reverse-proxy/README.md) — the shared proxy pattern
- [`infra/hostinger/docs-site/DEPLOY.md`](./infra/hostinger/docs-site/DEPLOY.md) — stand up the partner wiki
- [`infra/hostinger/books-site/DEPLOY.md`](./infra/hostinger/books-site/DEPLOY.md) — stand up bookkeeping
- [`ops/sops/adr/0001-wiki-tool.md`](./ops/sops/adr/0001-wiki-tool.md) — why we chose Outline
- [`ops/sops/adr/0002-bookkeeping-tool.md`](./ops/sops/adr/0002-bookkeeping-tool.md) — why we chose Akaunting

## Conventions at a glance

- Client slugs: lowercase-hyphenated (`acme-corp`, not `AcmeCorp`)
- Branch names: `feat/…`, `fix/…`, `chore/…`, `client/<client>/<short>`
- Never commit secrets. See `SECRETS.md`.
- Never create a new top-level sibling folder — fit it into an existing bucket, or open `CLAUDE.md` and propose a new one.
