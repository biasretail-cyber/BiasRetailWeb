# <project-name> — project rules

This file **extends** the Zaadcore company rules at `~/Desktop/Personal/zaadcore/CLAUDE.md`. Read that first. Only add things here that are specific to *this* project.

## Project identity

- Bucket: `code/web` | `code/api` | `code/mobile` | `code/experiments` (pick one)
- Purpose: <one sentence — what this project does and who uses it>
- Status: experimental | active | maintenance | archived

## Stack

- Language / runtime:
- Framework:
- Key deps:

## Commands

```bash
# install
<your install command>
# dev
<your dev command>
# test
<your test command>
# build
<your build command>
```

## Project-specific rules for Claude

- <e.g., "always run the typecheck before committing">
- <e.g., "do not touch files under `legacy/` without explicit permission">

## Secrets used

Listed in the root `.env.template`:

- `OPENAI_API_KEY`
- `STRIPE_SECRET_KEY`
- …

Project-specific secrets (if any) live in `./.env` (gitignored) with a `./.env.example` showing the shape.
