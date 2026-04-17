# ADR 0001 — Wiki tool for partner-facing docs

Date: 2026-04-17
Status: Accepted
Owner: Jasim

## Context

Zaadcore needs a Confluence-like place where partners (mixed skill levels, some WYSIWYG-only) can read and edit internal docs. The current docs are Markdown files inside `~/Desktop/Personal/zaadcore/`. We want:

- A web view partners can reach without a laptop setup.
- WYSIWYG editing for non-technical contributors, with Markdown for the technical ones.
- Single sign-on via the existing Google account (`zaadcore@gmail.com`).
- Self-hosted on the existing Hostinger VPS so there are no per-seat fees.
- The wiki is the source of truth; the Git repo under `zaadcore/` stays as the ops/infra/code workspace and optionally mirrors a subset of docs.

## Options considered

### Outline (chosen)
- Modern Notion/Confluence-like UX, block-based WYSIWYG that accepts Markdown paste and exports back to Markdown.
- Slack, Google, and OIDC SSO natively.
- Open-source server (BSL-1.1), free when self-hosted.
- Docker deploy with Postgres + Redis + S3-compatible storage.
- Active maintenance, good API for future automation.

### BookStack
- Very easy to self-host (PHP + MySQL only, no Redis/S3).
- WYSIWYG editor, "Books → Chapters → Pages" structure.
- Simpler feature set; UX feels more "2015-era wiki" than Notion.
- Open-source (MIT).

### Confluence (Atlassian)
- The reference product, but commercial; Data Center self-host is expensive and heavy (Java, multiple services, large RAM footprint).
- Rejected on cost and operational weight.

### GitBook / Notion (SaaS)
- Polished, fast to set up, but per-seat costs and not self-hosted — fails the "self-hosted on Hostinger" requirement.

### MkDocs / Docusaurus (static site)
- Great read-only experience generated from our Markdown, but editing requires Git/PR — fails the "mixed WYSIWYG" requirement.

## Decision

Use **Outline**, self-hosted on the Hostinger VPS at `docs.zaadcore.cloud`. Stack: Outline + Postgres + Redis + MinIO (S3-compatible local object storage) + Caddy as reverse proxy with automatic HTTPS. Auth via Google OAuth against the Zaadcore Google account.

## Consequences

**Positive**
- Partners get a modern editor comparable to Notion/Confluence.
- SSO via the already-secured Google account — one place to manage access.
- No per-seat cost; marginal VPS resource usage.
- Markdown import path keeps migration from the Git repo straightforward.

**Negative / to own**
- More moving parts to operate: 5 containers, Postgres backups, TLS renewal (Caddy handles automatically), periodic upgrades.
- BSL-1.1 license means we can't host Outline as a service to third parties — fine for our use.
- MinIO is fine for now; if attachments grow past ~10 GB, migrate to a managed S3 (Backblaze B2 or Hostinger object storage) — plain env change, no data model migration.
- VPS becomes a dependency for partners' ability to work on docs. Fail-over is a VPS snapshot + Postgres backup, restored within a few hours.

## Re-evaluation triggers

Revisit this decision if any of the following become true:

- Team grows past ~15 active editors (consider Outline Cloud or Confluence Cloud for reliability).
- The VPS outgrows its resources and we want to split services.
- We need deep Jira-style project management — Outline doesn't cover that; pair it with a tracker instead of switching wikis.
