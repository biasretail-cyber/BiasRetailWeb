# Tax tracker — Zaadcore

High-level year-by-year state. Real transactions live in Akaunting.
Update after the final Q4 reports are in.

## Entity status

| Field | Value |
|---|---|
| Legal entity | _(TBD — sole prop, LLC, FZ-LLC, etc.)_ |
| Jurisdiction | _(TBD)_ |
| Tax ID / TRN | _(TBD)_ |
| Fiscal year | Jan 1 – Dec 31 |
| VAT / GST registered? | _(TBD)_ |
| Accountant | _(TBD — name, email, firm)_ |

> Until this table is filled in, Zaadcore is operating in "pre-incorporation" mode. Keep clean books in Akaunting anyway — the accountant will need them on Day 1 of incorporation.

## By year

### 2026

| Metric | Value | Source |
|---|---|---|
| Gross revenue | _TBD_ | Akaunting → Reports → Income |
| Total expenses | _TBD_ | Akaunting → Reports → Expense |
| Net profit | _TBD_ | Akaunting → Reports → Profit & Loss |
| Tax owed | _TBD_ | per accountant |
| Filing deadline | _TBD_ | per jurisdiction |
| Filed on | _TBD_ | |
| PDF archive | _(drop into `invoices/2026-annual.pdf`)_ | |

## Quarterly checklist (add to calendar — last Friday of Jan, Apr, Jul, Oct)

- [ ] Export P&L for the quarter from Akaunting → `invoices/YYYY-Qn-pl.pdf`
- [ ] Export VAT/GST summary if registered
- [ ] Reconcile Akaunting against the bank statement
- [ ] Log any issues in `ops/sops/incidents.md`
- [ ] Forward the P&L to the accountant (once there is one)

## Receipt discipline

- Every expense needs a receipt attached in Akaunting at the point of entry — not later.
- For card transactions that don't have a paper receipt (SaaS subscriptions), attach the email invoice.
- Cash expenses: photograph the receipt immediately and attach, then recycle the paper copy.
