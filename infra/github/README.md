# GitHub — Zaadcore

- **Org:** https://github.com/zaadcore
- **Identity on commits:** set by `Zaadcore/.config/gitconfig` via an `includeIf` block on `~/Desktop/Personal/zaadcore/`. See `SSH-SETUP.md`.
- **Dedicated SSH key:** `~/.ssh/id_ed25519_zaadcore`, referenced from the `github.com-zaadcore` host alias.
- **Clone template:** `git clone git@github.com-zaadcore:zaadcore/<repo>.git`

## Repo conventions

- Default branch: `main`.
- Branch naming: `feat/<short>`, `fix/<short>`, `chore/<short>`, `client/<client-slug>/<short>`.
- Commits: imperative mood (`add …`, not `added …`). Reference ClickUp ticket in the body when there is one.
- PRs: summary + test plan + rollback note. At least one reviewer before merge (once a team exists; until then, self-merge is fine but leave a PR for history).
- Never force-push `main`. Branch protection should enforce this.

## Recommended repo layout

```
<repo>/
├── CLAUDE.md           ← project-specific rules (extend the Zaadcore root CLAUDE.md)
├── README.md
├── .env.example        ← project-specific env (shape only)
├── .gitignore
└── …
```

## Secrets in CI

Use GitHub Actions secrets, scoped to the repo. Never echo them. For org-wide shared secrets (e.g., `NPM_TOKEN`), use org-level secrets with environment scoping.
