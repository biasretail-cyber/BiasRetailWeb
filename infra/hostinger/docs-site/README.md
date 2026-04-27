# Zaadcore docs site

Self-hosted Outline wiki → `https://docs.zaadcore.cloud`, running on the Hostinger VPS.

- **Stack:** Outline + Postgres + Redis + MinIO + Caddy (all Docker).
- **Auth:** Google OAuth against the Zaadcore Google account.
- **Source of truth:** Outline. This repo is the operational workspace (code, infra, sensitive ops). Structured partner-editable data lives in Outline and mirrors here automatically via the generator pipeline.

## Files here

- `docker-compose.yml` — five-container stack.
- `.env.example` — shape of every secret. Real values live in `.env` on the VPS only.
- `Caddyfile` — reverse proxy + auto-HTTPS.
- `DEPLOY.md` — step-by-step first deploy and ongoing ops.
- `CONTENT-IMPORT.md` — what moves from Git into the wiki and what stays put.
- `sync-outline-to-repo.py` — one-way Outline → repo mirror + generator dispatcher.
- `generators/` — per-doc generators that turn Outline Markdown into structured artifacts (see below).
- `run-outline-repo-mirror.sh` — local wrapper that sources `~/.zaadcore/secrets.env` and runs the mirror.
- `install-outline-repo-mirror-launchd.sh` — legacy macOS launchd installer. VPS-side `../docs-sync/` is the actual runtime; the laptop installer is only useful for manual test runs.

## Deploy

Follow `DEPLOY.md`. First-time setup is ~45 minutes.

## The `Data` collection convention

Structured partner inputs live in a single Outline collection named **`Data`**. Each doc in that collection has a specific *title* that the generator registry recognises. When a partner edits the doc in Outline's WYSIWYG editor, the next sync iteration:

1. Pulls the doc as Markdown.
2. Matches its title against `generators/ALL_GENERATORS`.
3. Runs that generator, which validates the content and emits one or more artifacts (JSON/CSS/Markdown) elsewhere in the repo.
4. Commits + pushes to GitHub. Other services consume the artifacts — never Outline directly.

### Current generators

| Doc title (Outline) | Generator | Output artifacts |
|---|---|---|
| Brand Basics | `generators/brand_basics.py` | `marketing/brand/theme-tokens.json`, `code/web/admin-portal/brand-theme.css` |
| Clients Roster | `generators/clients_roster.py` | `ops/clients.json` |
| Pricing | `generators/pricing.py` | `marketing/pricing.json` |
| FAQ | `generators/faq.py` | `marketing/faq.json`, `ops/sops/faq-index.md` |
| Projects | `generators/projects.py` | `ops/projects.json` |
| Freelance Gigs | `generators/freelance_gigs.py` | `ops/freelance-gigs.json` |

Accepted title aliases (case-insensitive) live in each `Generator.titles` set inside `generators/__init__.py` — look there before renaming a doc in Outline.

### Atomic validation

If any generator raises `GeneratorError` (empty slug, malformed rate, unknown status, etc.) the sync aborts *before* the mirror is swapped into place. Partners see a validation error in the sync logs and the repo stays clean.

### Adding a new structured doc

1. Drop `generators/<name>.py` with a `generate(markdown, ctx) -> list[Artifact]` function that raises `GeneratorError` on bad input.
2. Import and append to `ALL_GENERATORS` in `generators/__init__.py`.
3. Create the matching doc in Outline's `Data` collection using the title(s) the generator responds to.
4. The next sync iteration picks it up automatically.

## Money is NOT in this pipeline

Expenses, income, invoices, reimbursements — all of that lives in Akaunting (`../books-site/`), not in Outline. The admin portal can read summaries from Akaunting's API/DB when that integration lands, but the partner-editable structured data here is deliberately kept to non-financial operational data.

## Runtime

The VPS-side `../docs-sync/` stack runs the sync every 5 minutes in a Docker container with a sleep loop. See that folder's `DEPLOY.md` for the first-time VPS setup.
