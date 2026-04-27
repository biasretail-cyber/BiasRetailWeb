# Cowork connectors — Zaadcore

Cowork (the Claude desktop app) can plug into external services via MCP connectors. This file records which ones Zaadcore uses and what each is for. Keep it current — if you add a connector, add a row here.

## Currently wired up

| Connector | What Claude does with it | Default channel / scope |
|---|---|---|
| **Gmail** | Read, search, and draft email from `zaadcore@gmail.com`. Never sends without confirming. | Inbox + drafts |
| **Slack** | Read channels/threads, search messages, schedule and draft messages. | Personal workspace — team channels TBD |
| **ClickUp** | Create/update tasks, move them, comment, track time. Primary task tracker for Zaadcore. | Zaadcore workspace |
| **Google Drive** | Search and fetch docs (read-only at the connector level). | Zaadcore shared drive once created |
| **Google Calendar** | Create, update, and check events. | `zaadcore@gmail.com` calendar |
| **Claude-in-Chrome** | Browser automation for web apps that don't have an MCP. | Any site |
| **Akaunting** | Manage invoices/expenses. Automates partner distribution via script. | `https://books.zaadcore.cloud` |

## How to add a new connector

1. In Cowork, go to **Settings → Connectors** (or use `search_mcp_registry` in chat).
2. Install and authenticate.
3. Add a row to the table above with: name, what Claude uses it for, and the default scope.
4. If the connector uses API keys (not OAuth), add them to `.env.template` and `SECRETS.md`.

## Preferred tool order

When a task can be done by multiple tools, Claude should prefer in this order:

1. **Dedicated MCP connector** (Gmail, Slack, ClickUp, Drive, Calendar).
2. **Claude-in-Chrome** for web apps with no connector.
3. **Computer use** (desktop automation) for native apps only.

## Connectors to evaluate next

- **GitHub MCP** — would replace ad-hoc `gh` CLI use.
- **Hostinger** — no official MCP today; use Chrome MCP against hPanel or the Hostinger API with `HOSTINGER_API_TOKEN`.
- **Stripe** — there is an MCP; evaluate for invoicing automation.
- **Outline (docs wiki)** — Outline has a REST API. Once the wiki is live, evaluate a thin MCP or Cowork skill that lets Claude read/write wiki docs directly. Until then, link to wiki docs by URL.
- **Outline (docs wiki)** — Outline has a REST API. Once the wiki is live, evaluate a thin MCP or Cowork skill that lets Claude read/write wiki docs directly. Until then, link to wiki docs by URL.
