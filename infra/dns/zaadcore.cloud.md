# DNS — zaadcore.cloud

Managed in Hostinger hPanel (or wherever you register the domain).

Keep this file current — think of it as DNS-as-text. When you change a record, edit it here and commit.

## Records

| Type  | Name                     | Value                      | TTL  | Purpose |
|-------|--------------------------|----------------------------|------|---------|
| A     | `@` (zaadcore.cloud)     | _(web host IP — TBD)_      | 300  | root domain |
| A     | `docs`                   | `82.29.162.140`            | 300  | Outline wiki (VPS) |
| A     | `books`                  | `82.29.162.140`            | 300  | Akaunting bookkeeping (VPS) |
| A     | `admin`                  | `82.29.162.140`            | 300  | Internal admin portal (VPS) |
| A     | `auth`                   | `82.29.162.140`            | 300  | Authentik SSO (VPS) |
| A     | `bias-cms`               | `82.29.162.140`            | 300  | Bias Retail Directus admin/API (VPS) |
| A     | `basil-cms`              | `82.29.162.140`            | 300  | Legacy alias for Bias Retail CMS (VPS) |
| A     | `biasretail`             | `82.29.162.140`            | 300  | Bias Retail website (VPS) |
| CNAME | `www`                    | `zaadcore.cloud.`          | 300  | www → apex |
| MX    | `@`                      | _(Google Workspace MX set)_| 3600 | Gmail for the domain |
| TXT   | `@`                      | `"v=spf1 include:_spf.google.com ~all"` | 3600 | SPF |
| TXT   | `_dmarc`                 | `"v=DMARC1; p=none; rua=mailto:postmaster@zaadcore.cloud"` | 3600 | DMARC (start p=none) |

## Verification checklist per new record

```bash
dig +short <subdomain>.zaadcore.cloud
# expect the value from the table above
```

## Subdomain plan

| Subdomain              | Points to         | What lives there |
|------------------------|-------------------|------------------|
| `zaadcore.cloud`       | (web host)        | Marketing site |
| `docs.zaadcore.cloud`  | VPS 82.29.162.140 | Outline wiki (partner docs) |
| `books.zaadcore.cloud` | VPS 82.29.162.140 | Akaunting bookkeeping |
| `admin.zaadcore.cloud` | VPS 82.29.162.140 | Internal admin portal / control room |
| `auth.zaadcore.cloud`  | VPS 82.29.162.140 | Authentik SSO / IdP |
| `bias-cms.zaadcore.cloud` | VPS 82.29.162.140 | Bias Retail Directus admin/API |
| `basil-cms.zaadcore.cloud` | VPS 82.29.162.140 | Legacy alias for Bias Retail CMS |
| `biasretail.zaadcore.cloud` | VPS 82.29.162.140 | Bias Retail website |
| `app.zaadcore.cloud`   | TBD               | Reserved for a future product |
| `api.zaadcore.cloud`   | TBD               | Reserved for a future backend |
