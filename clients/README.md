# clients — Zaadcore client work

One folder per client. Slug it lowercase-hyphenated (e.g. `acme-corp`).

## Starting a new client

```bash
cp -R ~/Desktop/Personal/zaadcore/clients/_template ~/Desktop/Personal/zaadcore/clients/<client-slug>
cd ~/Desktop/Personal/zaadcore/clients/<client-slug>
# fill in CLAUDE.md, README.md
```

## Finished engagements

Move completed client folders to `archive/`:

```bash
mv ~/Desktop/Personal/zaadcore/clients/<client-slug> ~/Desktop/Personal/zaadcore/clients/archive/
```
