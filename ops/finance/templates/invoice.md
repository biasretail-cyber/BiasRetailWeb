# Zaadcore — invoice template (canonical copy)

This is the text Zaadcore uses on every invoice. It lives in Akaunting under
**Settings → Invoice templates**. Keep this file in sync when the wording changes.

## Header

```
Zaadcore
ops@zaadcore.cloud
https://zaadcore.cloud
```

(Add legal entity name + address + tax number once incorporated — see `tax-tracker.md`.)

## Line items — conventions

- One line per deliverable, not per sub-task.
- Rate × quantity, with `quantity` measured in **hours** for time-based work and **units** for fixed-scope work.
- Currency: **USD** by default; invoice in client's local currency only if the contract says so.

## Standard terms block

> **Payment terms:** Net 14 from the invoice date unless otherwise agreed in writing.
> **Late payment:** A 1.5% per-month finance charge applies to balances unpaid after 30 days.
> **Payment methods:** Bank transfer (ACH / SEPA / wire) preferred. Card via the payment link above.
> **Questions:** ops@zaadcore.cloud

## Footer

```
Thank you for working with Zaadcore.
Invoice issued via https://books.zaadcore.cloud
```

## Invoice number scheme

`ZC-YYYY-NNNN` — year-prefixed, zero-padded, reset every January.
First invoice of 2026 is `ZC-2026-0001`.

## Rollover checklist (every Jan 1)

- [ ] In Akaunting, reset the invoice number counter to `0001` and confirm the prefix is `ZC-<new year>-`.
- [ ] Bump the year on any quarterly report templates.
- [ ] Archive the previous year's invoice exports into `invoices/YYYY/`.
