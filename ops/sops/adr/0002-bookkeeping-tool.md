# ADR 0002 — Bookkeeping tool

Date: 2026-04-17
Status: Accepted
Owner: Jasim

## Context

Zaadcore needs to track income, expenses, invoices, and tax-relevant transactions from day one. The wiki (ADR 0001) is for documentation — it is not a bookkeeping system. We want:

- Double-entry ledger with a proper chart of accounts (so the output is audit-friendly, not a spreadsheet guess).
- Invoicing for client work, with per-invoice tax handling.
- Multi-currency (client work may be billed in USD/EUR/INR).
- Self-hosted on the existing Hostinger VPS — same operational model as the docs wiki, no per-seat fees.
- Basic reports: P&L, balance sheet, tax report.

## Options considered

### Akaunting (chosen)
- Open-source (BSL), PHP + MySQL, Docker-friendly. Runs well alongside Outline on the VPS.
- Invoicing, expenses, bank reconciliation, multi-currency, tax module, vendor/customer records.
- "App store" of modules (tax-jurisdiction-specific rules, integrations) — the free core covers our needs.
- Multi-company support: useful if a second entity ever gets set up.

### Zoho Books (SaaS)
- Best-in-class for India; strong GST handling, low price ($10–15/mo small plan). Generous free tier in India.
- Closed-source, data locked in Zoho's cloud.
- Rejected only because the user explicitly chose self-hosted. Reconsider if Akaunting operational burden feels heavy.

### Xero / QuickBooks (SaaS)
- Mature, broad accountant support, expensive ($25–45/mo/user).
- Rejected on self-hosting constraint.

### Wave (SaaS)
- Free, clean UX. US/Canada only — no India/EU support.
- Rejected.

### Plain-text accounting (hledger / beancount)
- Extremely robust and auditable; no GUI for non-technical partners.
- Rejected on "mixed technical" partner requirement.

### Manager.io (local app)
- Free desktop version, optional cloud.
- Rejected: desktop-only single-user for the free tier doesn't match "partners collaborate".

## Decision

Use **Akaunting, self-hosted** at `https://books.zaadcore.cloud`, alongside Outline on the same VPS. Fronted by the shared Caddy reverse proxy (see `infra/hostinger/reverse-proxy/`). Stack: Akaunting + MariaDB + Redis (queue).

## Consequences

**Positive**
- Same self-hosted pattern as Outline — consistent ops.
- Zero per-seat cost as the partner list grows.
- Data stays on infrastructure we control.
- Multi-company support available if Zaadcore ever spawns subsidiaries.
- CSV import/export keeps an exit path to any other tool.

**Negative / to own**
- Bookkeeping is audit-critical. **Backups must work**, be off-site, and be tested by restore — more rigorous than for the wiki.
- Tax rules change. We are responsible for keeping the tax module current for our jurisdiction.
- Upgrades on a production accounting DB need more care than upgrades on a wiki — always snapshot the VPS and dump MariaDB before a version bump.
- Not something a non-accountant should configure blind — at minimum, have an accountant review the chart of accounts before real transactions start.

## Re-evaluation triggers

Move off Akaunting if any of these happen:

- An accountant we engage strongly prefers a specific tool (Zoho/Xero/QB) — pay the SaaS fee, it's cheaper than the audit risk.
- We cross ~500 transactions/month and the UI becomes painful.
- A funding event or acquisition requires formal audited statements — migrate to a SaaS tool with accountant support.
- A tax authority in our jurisdiction requires e-filing that Akaunting doesn't support out-of-the-box.
