# Basil Retail — client rules

Extends `~/Desktop/Personal/zaadcore/CLAUDE.md`. Only Basil-specific rules live here.

## Engagement

- Client: Basil Retail
- Slug: basil-retail
- Primary contact: TBD
- Engagement type: TBD
- Start / end: 2026-04-18 → ongoing
- Status: active

## Deliverables

- Target the existing Bias Retail website repo at `code/web/biasretail/` when planning CMS work.
- The current website bundle already includes a Prisma-backed admin/content console; extend that surface by default unless we explicitly decide to keep a separate headless CMS.
- Model the first-pass retail content types: pages, products, categories, promotions, navigation, and global settings.
- Keep the integration API-first so the existing site can consume content without a full rebuild.

## Communications

- Preferred channel: TBD
- Slack channel (if any):
- Email thread(s): kept in `communications/`

## What Claude should and shouldn't do

- Never send or draft client-facing messages without my review.
- Confidentiality: assume everything in this folder is under NDA unless marked otherwise.
- Prefer the existing `code/web/biasretail/` admin/content implementation over introducing a second CMS surface unless I explicitly ask for that split.
- Do not change hosting assumptions unless the CMS integration explicitly requires it and I approve it.
- Timezone: TBD

## Files of note

- `README.md` — scope summary
- `docs/` — specs, briefs, notes
- `deliverables/` — what we ship
- `communications/` — email / message archives
- `.env` — client-specific secrets (gitignored)
