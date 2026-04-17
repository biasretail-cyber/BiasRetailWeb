# admin-portal

Zaadcore's single front door for internal systems.

This project is intentionally a lightweight control room, not a merged backend.
It links into Docs, Books, GitHub, and the company operating buckets while
keeping each system separate.

## Getting started

```bash
# run locally
cd ~/Desktop/Personal/zaadcore/code/web/admin-portal
python3 -m http.server 4173
```

Then open `http://localhost:4173`.

## Deploy path

Serve this project statically behind Caddy at `admin.zaadcore.cloud`.

Recommended pattern:

1. Sync this folder to `/opt/admin-portal/` on the VPS.
2. Add an `admin.zaadcore.cloud` site block in the shared reverse proxy.
3. Use `root * /opt/admin-portal` and `file_server` in Caddy.
4. Put SSO in front later rather than trying to merge Outline and Akaunting.

## Structure

```text
admin-portal/
├── CLAUDE.md
├── README.md
├── .env.example
├── index.html
├── styles.css
└── app.js
```