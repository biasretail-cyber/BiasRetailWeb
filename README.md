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

## Core Projects

### 1. Bias Retail App
Next.js 16 marketing site with a lightweight admin console for managing brand data and editable site content.
- **Stack:** Next.js 16, React 19, Prisma, PostgreSQL, Tailwind 4.
- **Location:** Managed as the root application project in this repository.

### 2. ZaadFin (Finance Engine)
Custom financial operating system that calculates partner profits directly from the bookkeeping database.
- **Stack:** Node.js, MariaDB.
- **Location:** `code/api/zaadfin-engine/`

## Self-hosted services

Everything runs on the Hostinger VPS (`82.29.162.140`) behind a shared Caddy reverse proxy.

| URL | What | Stack |
|---|---|---|
| `https://docs.zaadcore.cloud`  | Outline wiki — partner-facing docs | `infra/hostinger/docs-site/` |
| `https://books.zaadcore.cloud` | Akaunting — bookkeeping / invoices  | `infra/hostinger/books-site/` |
| `https://admin.zaadcore.cloud` | Control Room — internal ops portal  | `code/web/admin-portal/` |
| `https://fin.zaadcore.cloud`   | ZaadFin API — profit distribution  | `code/api/zaadfin-engine/` |

## Key docs to read once

- [`CLAUDE.md`](./CLAUDE.md) — global rules Claude follows everywhere in this tree
- [`SECRETS.md`](./SECRETS.md) — how secrets are stored and referenced (nothing real lives in this repo)
- [`CONNECTORS.md`](./CONNECTORS.md) — which Cowork MCPs/integrations Zaadcore uses
- [`infra/jenkins/README.md`](./infra/jenkins/README.md) — CI/CD workflow

---

## Bias Retail App Technical Setup

### Requirements
- Node.js 20, 22, or 24
- npm 10+
- PostgreSQL database reachable through `DATABASE_URL`

### Local Development
```bash
npm ci
npm run dev
```
The app runs at `http://localhost:3000`.

### Database Setup
```bash
npm run prisma:generate
npm run prisma:push
npm run db:seed
```
