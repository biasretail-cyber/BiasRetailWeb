# What goes in the wiki vs. what stays in Git

The wiki is for **partner-readable** documentation. The Git repo stays as the source of truth for anything that (a) contains secrets or secret shapes, (b) is code-adjacent, or (c) is machine-readable config.

## Outline collections (create these on first login)

### 📘 Company
- About Zaadcore (the plain-English version — extracted from `README.md`)
- How we work (tone, cadence, meeting rhythms)
- People & roles

### 📗 Clients
- One page per client (mirrors `clients/<slug>/README.md`)
- "How we onboard a new client" (extracted from `clients/README.md`)

### 📙 Marketing
- Brand guidelines (extracted from `marketing/README.md`)
- Social calendar, campaign plans, post drafts
- Asset library (with links into the Git repo for source files)

### 📕 Ops
- SOPs (non-sensitive subset of `ops/sops/` — nothing with secret shapes)
- Meeting notes, retro docs
- Public-to-team policies

### 🔒 Internal (restricted permissions)
- Incident summaries (sanitized — no secrets, no IPs)
- Postmortems
- Strategy drafts

## Stays ONLY in Git (do NOT import into Outline)

- `CLAUDE.md` — instructions to Claude, not for humans.
- `.env.template` — secret shape. Risk of accidental value leak if edited in a web UI.
- `SECRETS.md` — references secret locations.
- `SECURITY-NOTICE.md` — historical incident log with pointers to real key locations.
- `infra/hostinger/` — infra-as-text, stays next to the code.
- `infra/github/SSH-SETUP.md` — refers to local filesystem paths.
- `ops/sops/key-rotations.md` and `ops/sops/incidents.md` — sensitive operational detail.
- `bootstrap.sh`, `rotate.sh`, any future scripts.

## Import workflow

Outline accepts Markdown paste directly in the editor, and also has a bulk Markdown import (Settings → Import/Export). Recommended path:

1. Create the five collections above.
2. For each file you're migrating: open in Outline, paste the Markdown, tidy any broken links (replace `./infra/…` paths with Outline doc links).
3. Rename sections to human-readable titles (Outline's sidebar uses page titles).
4. For cross-references to Git-only files, link to the raw file on GitHub once the repo is pushed to the `zaadcore` org.

## Keeping them in sync

The wiki is source of truth for what partners read. If a doc migrates to the wiki, either:

- **Delete the Git copy** (preferred, avoids drift), or
- **Replace the Git file with a short pointer**: "Canonical version at https://docs.zaadcore.cloud/doc/…".

Do not do two-way sync between Git and Outline.

If you need repo-side Markdown for local search, review, or archival, use the one-way Outline -> repo mirror in `infra/hostinger/docs-site/`. That mirror is generated output only. Outline remains the canonical editing surface.
