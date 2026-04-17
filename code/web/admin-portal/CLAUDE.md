# admin-portal — project rules

This file extends the Zaadcore company rules at `~/Desktop/Personal/zaadcore/CLAUDE.md`.

## Project identity

- Bucket: `code/web`
- Purpose: internal control room for Zaadcore systems and operating links
- Status: active

## Stack

- Language / runtime: HTML, CSS, vanilla JavaScript
- Framework: none
- Key deps: none

## Commands

```bash
# install
# no install step

# dev
cd ~/Desktop/Personal/zaadcore/code/web/admin-portal && python3 -m http.server 4173

# test
node --check app.js

# build
# no build step
```

## Project-specific rules for Claude

- Keep the portal deployable as a static site.
- Do not turn this into a monolith that duplicates Outline or Akaunting.
- Treat it as the navigation shell and operating surface, not the system of record.

## Secrets used

No project-specific secrets currently.