# Finance — Zaadcore

**The system of record is Akaunting at `https://books.zaadcore.cloud`.**
Real invoices, expenses, bills, and reports live there — not in this folder.

`ops/finance/` in Git holds only:
- Templates + reference data (invoice skeleton, expense categories, tax info)
- Anything that isn't customer-facing money (rate cards, policy notes)
- Snapshots / exports for archival (quarterly PDFs exported from Akaunting)

## Folder map

```
ops/finance/
├── README.md            ← this file
├── templates/
│   ├── invoice.md       ← canonical invoice text / terms used in Akaunting
│   └── categories.md    ← expense + income categories we standardize on
├── invoices/            ← archival PDF exports only (never source of truth)
├── expenses/            ← receipt scans / archival exports only
└── tax-tracker.md       ← high-level year-by-year tax state
```

## Workflow

1. **Issue an invoice:** in Akaunting UI. Use the terms + wording from `templates/invoice.md`.
2. **Log an expense:** in Akaunting. Attach the receipt. Don't save a duplicate in Git.
3. **Close a quarter:** export PDF reports from Akaunting → drop into `invoices/YYYY-Qn.pdf` or `expenses/YYYY-Qn.pdf` for long-term Git archival.
4. **Year-end:** update `tax-tracker.md` with the final numbers.

## What never goes in this folder

- Real bank account numbers, IBANs, card numbers — those go only to Akaunting (behind auth) or the bank's own app.
- Client credit card data — never, anywhere, ever. Direct clients to pay via a payment link (Stripe) from Akaunting.
