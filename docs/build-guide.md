# Build guide — turning a catalogue product into something real

This guide explains how to use Passive Incomes as a build list, what “done” means for a product, and how to register the repository you build so the catalogue can cite it.

See [system architecture](architecture.md) for responsibilities, identity, evidence and lifecycle gates. Use the [live build queue](../registry/BUILD_QUEUE.md) for the next work, and check the [existing-asset audit](../registry/asset-audit-queue.csv) before creating a replacement.

## 1. Pick a product

- Browse [`master/README.md`](../master/README.md) → category folder → subject folder → **product folder**.

- Start at [`master/README.md`](../master/README.md) or the [recommended first ten](../README.md#recommended-first-ten).
- Prefer items in **W1 (digital products)** and **W2 (paid services)** when you need early cash or customer evidence; prefer **W3 (standalone software)** when you have an existing asset to extract.
- Read the product record in `master/<category>/<subject>/<product-folder>/README.md` (for example `master/digital-products/construction-and-infrastructure/op-001-timesheet-and-pay-tracker/README.md`). Pay particular attention to:
  - `Origin / canonical owner`;
  - `Readiness / evidence`;
  - `Market validation action`;
  - `Next action`;
  - `Release gate / requirements`.

## 2. Validate before you build

Minimum evidence that an item is worth building:

- **Problem evidence:** 3–10 conversations with the target customers named on the record, or a documented workflow/pain from your own experience.
- **Willingness-to-pay evidence:** a paid pilot, pre-order, quote request, deposit or signed scope. Interest is not evidence; money or a committed next step is.
- **Rights check:** you own, or can license, all source material named in `Origin / canonical owner` and `Provenance`. Do not use employer, client or third-party material without permission.
- **Regulatory check:** confirm whether the item touches regulated activity (financial advice or trading, health, safety-critical engineering, child data, security). If so, stop at the permitted boundary or seek advice before building.

Record the result in the build register `Notes` field.

## 3. Build the smallest sufficient thing

- **One persistent ID, one canonical implementation.** Store public artifacts and evidence under `products/<OP-ID>/`, or build in/cite the appropriate existing repository with an exact path or release link. The generated `master/` record remains separate. Never duplicate or resurrect a retired repository merely to create a SKU.
- **Bundle components.** Many IDs are features of one product (for example the timesheet/payroll cluster around `OP-001`). Ship the bundle as one product and reference all contributing IDs in the README.
- **Put a README in the build repo** with: what it does, who it is for, how to run/use it, price (if sold), limitations, licence, and the citation block:

  ```markdown
  Built from **Passive Incomes** catalogue item OP-xxx — <item title>.
  Catalogue: https://github.com/jayprophit/passive-incomes
  Product record: https://github.com/jayprophit/passive-incomes/tree/main/master/<category>/<subject>/<product-folder>
  ```

- **Definition of done** (all that apply):
  - [ ] The `Market validation action` has been carried out and recorded.
  - [ ] Every requirement in `Release gate / requirements` is met or explicitly listed as not applicable with a reason.
  - [ ] Functional tests cover the core workflow; security and privacy basics are handled.
  - [ ] Any third-party licences are compatible and attributed.
  - [ ] Pricing and purchase/delivery route work end-to-end (even if it is a paid pilot invoice).
  - [ ] The README contains the citation block.
  - [ ] The register row is updated with repository URL and status.

## 4. Register the build

Edit [`registry/built-products.csv`](../registry/built-products.csv) and fill in:

| Column | Example |
|---|---|
| `Build status` | `built`, `beta`, `released`… |
| `Repository URL` | `https://github.com/jayprophit/op-001-timesheet-pay-tracker` |
| `Artifact or app URL` | `https://example.com/app` (optional) |
| `Built by` | `jayprophit` |
| `Built at` | `2027-01-15` |
| `Notes` | `Scope, price, limitations, test summary` |

Then either:

- run `python3 scripts/build_catalog.py` and `python3 scripts/verify_portfolio.py`; commit the registry, evidence and regenerated files; or
- open an issue with the **Register a built item** template and a maintainer will do it.

**Status vocabulary**

| Status | Meaning |
|---|---|
| `idea` | Catalogue entry only (default for new records) |
| `spec` | Scope, acceptance criteria and pricing defined |
| `building` | Implementation in progress |
| `prototype` | Working local artifact; preliminary tests passed, release gates outstanding |
| `beta` | Working build with test users / pilot |
| `built` | Implementation complete and passes its release gate |
| `released` | Commercially released; delivery and applicable release gates evidenced |
| `blocked` | Cannot proceed; reason in Notes |
| `archived` | Retired or superseded; kept for the record |

## 5. Cite it

- **Before a build exists**, cite the catalogue record:
  `Powell, J. Passive Incomes (catalogue item OP-xxx). https://github.com/jayprophit/passive-incomes`
- **After a build exists**, cite the build repository and mention the catalogue item ID as its origin.
- Never describe an item as launched, certified, safe or investment-grade unless it actually is and you can evidence it.

## 6. Compliance reminders by domain

| Domain | Must-do before selling |
|---|---|
| Financial tools, trading research | Keep to recordkeeping, education and simulation. No live trading/investment execution or return promises without regulatory cover. |
| Health / care | Non-diagnostic scheduling, records and administration only; handle personal data lawfully. |
| Construction, transport, rail | Do not describe unqualified tools as safety-critical or certified. Make limitations prominent. |
| AI / agents / chatbots | Disclose AI use, handle data lawfully, add human review where errors matter. |
| Cybersecurity / identity | No unauthorised scanning or access; security testing requires permission. |
| Children / education | Safeguarding, child privacy, curriculum accuracy and age-appropriate design. |
| Physical products | Design rights, product safety, testing and manufacturing compliance before sale. |
| Content, audio, publications | Ownership and third-party rights clearance; accurate attribution. |

## 7. If an item turns out not to be worth building

Set its status to `archived` or `blocked` and explain why in `Notes`. A negative result is useful data; the catalogue stays honest.

