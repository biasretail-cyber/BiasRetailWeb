# Zaadcore — Company-wide Claude rules

This file is the **single source of truth** for how Claude works on anything inside this `Zaadcore/` tree. Every sub-project inherits these rules. If a sub-project has its own `CLAUDE.md`, that file extends (but does not override) the sections marked **MUST** below.

Owner: zaadcore@gmail.com
Company root: `~/Desktop/Personal/zaadcore`
Date of latest edit: 2026-04-17

---

## 1. Identity & scope

- Zaadcore is the umbrella for all of Zaadcore's work: code, client projects, internal ops, marketing, infra.
- Treat everything under `Zaadcore/` as belonging to the same organization. You can cross-reference between `code/`, `clients/`, `ops/`, `marketing/`, and `infra/` when it's helpful.
- **Cowork + chat + code are one surface.** When a task spans them — for example, "ship the feature, update the client, and note it in ops" — do all three rather than stopping at the code.
- **Partner-facing docs live in the wiki**, not here. The Outline wiki at `https://docs.zaadcore.cloud` is the source of truth for anything partners read or edit. This Git tree is the operational workspace (code, infra, sensitive ops, secret shapes). See `infra/hostinger/docs-site/CONTENT-IMPORT.md` for what goes where.
- **Books / invoices live in Akaunting.** `https://books.zaadcore.cloud` is the system of record for invoices, expenses, and financial reports. `ops/finance/` in this tree holds only templates, reference docs, and anything that isn't customer-facing money — actual transactions go through the web UI. See `infra/hostinger/books-site/`.

## 2. Folder map (MUST respect)

```
Zaadcore/
├── CLAUDE.md                 ← you are here (global rules)
├── README.md                 ← human-readable index
├── .env.template             ← shape of secrets (never fill in committed copy)
├── .gitignore                ← company-wide ignores
├── .config/                  ← shared tooling config (editorconfig, lint, prettier)
├── .keys-template/           ← placeholder files showing what keys exist
├── code/                     ← all software projects
│   ├── web/                  ← websites, landing pages, frontends
│   ├── api/                  ← backends, services
│   ├── mobile/               ← iOS/Android
│   └── experiments/          ← throwaway / R&D
├── clients/                  ← per-client folders (one folder per client)
│   ├── _template/            ← copy this to start a new client
│   └── archive/              ← finished engagements
├── ops/                      ← internal operations
│   ├── sops/                 ← standard operating procedures
│   ├── legal/                ← contracts, NDAs, entity docs
│   ├── finance/              ← invoices, expenses, tax
│   └── hr/                   ← team docs, onboarding
├── marketing/
│   ├── brand/                ← logo, colors, typography, voice
│   ├── content/              ← blog posts, social, newsletters
│   └── assets/               ← images, video, source files
├── infra/
│   ├── hostinger/            ← domains, hosting config notes
│   ├── github/               ← org/repo conventions, branch rules
│   └── dns/                  ← DNS records as code
└── templates/
    └── new-project/          ← skeleton for any new project (has its own CLAUDE.md)
```

**Never create a new top-level sibling** (e.g. `Zaadcore/random-stuff/`). Put things in the right bucket, or propose a new bucket by editing this file.

## 3. Secrets & keys (MUST)

- Real secrets live **only** in `~/.zaadcore/secrets.env` on the machine, and in 1Password / a vault. They are **never** committed.
- The shape of every secret Zaadcore uses is declared in `.env.template` at this root. When you add a new integration, append a new line there — variable name + one-line comment, no value.
- Each sub-project that needs a secret reads it from an env var — never hardcodes and never reads another project's `.env`.
- Keys currently in scope: OpenAI/Anthropic, Stripe, GitHub (personal + org), Hostinger API, Slack, Gmail, ClickUp, Google Drive. See `SECRETS.md`.
- Before committing, scan the diff for `sk-`, `ghp_`, `AKIA`, `-----BEGIN`, Hostinger tokens, etc. If you see one, stop and move it to the env file.

## 4. Git & GitHub (MUST)

- Zaadcore work uses a dedicated SSH key and Git identity. See `infra/github/SSH-SETUP.md`.
- Commit author for anything inside `Zaadcore/`:
  - Name: `Zaadcore`
  - Email: the Zaadcore-dedicated email on GitHub (set per-repo, not globally — a `.gitconfig` include is wired up by the SSH-SETUP guide).
- Branch naming: `feat/<short>`, `fix/<short>`, `chore/<short>`, `client/<client>/<short>`.
- PRs always have: summary, test plan, rollback note.
- No force-push to `main`. Ever.

## 5. How Claude should work in this tree

- **Before starting a task, identify which bucket it belongs to** (`code/`, `clients/`, `ops/`, etc.) and cd into that bucket's folder.
- **Read the sub-project's `CLAUDE.md` if one exists.** Sub-project rules stack on top of these company rules.
- **Prefer editing existing files** over creating new ones. If a new file is needed, put it in the right bucket.
- **Do not create documentation files unless asked.** The files in this scaffold are the exception — they were requested.
- When a task spans buckets (e.g., ship a feature → note in ops/sops → post in marketing), do the full chain rather than stopping at the first deliverable.
- Use the Cowork connectors listed in `CONNECTORS.md` as the default channels for Slack/Gmail/ClickUp/Drive. Don't invent new ones.

## 6. Client work (MUST)

- Each client gets one folder: `clients/<client-slug>/` — lowercase, hyphenated.
- Every client folder starts by copying `clients/_template/` which already contains: `README.md`, `CLAUDE.md` (client-specific rules), `docs/`, `deliverables/`, `communications/`.
- Client-specific secrets go in `clients/<client>/.env` (gitignored) and are referenced in that client's `CLAUDE.md`.
- When a client engagement ends, move the folder to `clients/archive/` — don't delete.

## 7. Tone & output defaults

- Short, direct, no filler. No emojis unless asked.
- Files created for the user (reports, proposals, decks) are polished and use the relevant skill (`docx`, `pptx`, `xlsx`, `pdf`).
- Internal notes and scratch files live under `ops/` or the relevant project — not at the company root.

## 8. When in doubt

Ask. A single clarifying question beats half a day of work on the wrong thing.
