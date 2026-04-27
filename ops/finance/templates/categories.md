# Income & expense categories

Standard chart of accounts used in Akaunting. If you need a new category,
add it here first so both Akaunting and this reference stay aligned.

## Income

| Category | Example |
|---|---|
| `Client services` | Project fees, retainers, consulting hours |
| `Productized services` | Fixed-price packages |
| `Reselling / markup` | Third-party software marked up to the client |
| `Interest / other` | Bank interest, refunds, miscellaneous |
| `Stream A (WorkforceOS)` | Revenue from WorkforceOS SaaS or licenses (20% Dev Reserve) |
| `Stream B (Services)` | Revenue from consulting, e-commerce, or bespoke apps (15% Sales Incentive) |

## Expenses — operating

| Category | Example |
|---|---|
| `Cloud hosting` | Hostinger VPS, domains |
| `SaaS — productivity` | Google Workspace, ClickUp, 1Password |
| `SaaS — AI / LLM` | OpenAI, Anthropic API credits |
| `SaaS — dev tools` | GitHub, Sentry, Linear |
| `Payment processing` | Stripe fees, bank wire fees |
| `Contractors` | Freelancers, designers, ad-hoc engineers |
| `Marketing` | Ads, content, promo materials |

## Expenses — overhead

| Category | Example |
|---|---|
| `Legal & professional` | Accountant, lawyer, incorporation fees |
| `Bank & finance charges` | Account fees, FX fees |
| `Office / equipment` | Laptops, peripherals, furniture |
| `Travel & subsistence` | Flights, hotels, client-meeting meals |
| `Training` | Courses, conferences, books |

## Expenses — pass-through (billed to client)

Tag with `billable: true` + the client's code in Akaunting.
Keeps the P&L clean and makes reimbursement easy.

## Tags — Sales Incentives (Stream B)

For Stream B revenue, tag the invoice with the partner who closed the deal to trigger the 15% incentive calculation:
- `#closer-jasim`
- `#closer-muhzin`
- `#closer-haami`
- `#closer-aslam`
