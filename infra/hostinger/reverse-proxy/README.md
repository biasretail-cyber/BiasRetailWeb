# reverse-proxy — Caddy for the Zaadcore VPS

Single Caddy instance that fronts every VPS-hosted service:
- `docs.zaadcore.cloud` → Outline (see `../docs-site/`)
- `books.zaadcore.cloud` → Akaunting (see `../books-site/`)
- `admin.zaadcore.cloud` → static internal control room (see `../../../code/web/admin-portal/`)

Each backing service attaches to a shared external Docker network called `zaad-public`. Caddy reaches them by container name.

## Why a shared proxy

- Adding a new subdomain = add a 4-line block to `Caddyfile`, restart Caddy. No port juggling.
- One TLS cert store, one log pipeline.
- Services upgrade independently (their containers restart without touching Caddy).

## Start order

Always start the reverse proxy first, then the services:

```bash
cd /opt/reverse-proxy && docker compose up -d
cd /opt/docs-site && docker compose up -d
cd /opt/books-site && docker compose up -d
```

## Add a new service behind it

1. Add the service's compose file with `networks: [zaad-public]` on any container that should receive traffic (see `docs-site/docker-compose.yml`).
2. Append a block to `Caddyfile`:
   ```
   myapp.zaadcore.cloud {
       import secure_headers
       reverse_proxy myapp:PORT
   }
   ```
3. DNS: `A myapp.zaadcore.cloud 82.29.162.140`
4. `docker compose -f reverse-proxy/docker-compose.yml restart caddy`

## Static sites

For small internal static sites, mount a host directory into the Caddy container
and serve it directly:

```yaml
volumes:
    - /opt/admin-portal:/srv/admin-portal:ro
```

Then add a site block:

```text
admin.zaadcore.cloud {
        import secure_headers
        root * /srv/admin-portal
        file_server
}
```
