# code — Zaadcore software projects

| Subfolder | For |
|---|---|
| `web/` | Websites, landing pages, frontends |
| `api/` | Backends, services |
| `mobile/` | iOS / Android apps |
| `experiments/` | Throwaway, R&D, hackday |

## Starting a new project

```bash
cp -R ~/Desktop/Personal/zaadcore/templates/new-project ~/Desktop/Personal/zaadcore/code/<bucket>/<project-name>
cd ~/Desktop/Personal/zaadcore/code/<bucket>/<project-name>
# fill in README.md, CLAUDE.md, .env.example, then:
git init && git add -A && git commit -m "chore: scaffold <project-name>"
# create repo on GitHub in the zaadcore org, then:
git remote add origin git@github.com-zaadcore:zaadcore/<project-name>.git
git push -u origin main
```

Once pushed, every Claude session in that folder inherits the root `CLAUDE.md` plus the project's own.
