# RentEase — House Rental and Property Management System

A lightweight, zero-dependency CLI property management application written in Python (3.8+ standard library only). It organizes the codebase across four presenter-friendly modules with atomic CSV/JSON persistence.

## Features

- **Property Management (Part 1):** Add, list, search (by ID or location), update, view available units, and filter properties by monthly rent budget.
- **Tenant & Rental Management (Part 2):** Register tenants (10-digit contact validation), check availability, allocate properties with overlap checks, record partial/full monthly payments with receipts, view agreements, and end agreements early.
- **Rental Analytics (Part 3):** Top 3 properties by collected income, monthly expected vs. collected vs. pending revenue, pending payment ledger, average rent, location-wise availability, and occupancy percentage.
- **Reports & Data Management (Part 4):** Atomic writes via temp-file replacement (`os.replace`), automatic status refresh from active agreements, full payment history, and CSV exports for occupancy and monthly payments.

## Requirements & Running

- **Python:** 3.8 or higher (standard library only: `csv`, `json`, `os`, `datetime`)

```bash
python rentease_hackathon.py
```

## Project Structure & Module Ownership

| Section | Focus | Key Functions |
| :--- | :--- | :--- |
| **Shared Code** | IDs, input prompts, table formatting, menu loop | `next_id`, `ask_number`, `ask_month`, `show`, `run_menu` |
| **Part 1** | Property catalog & filtering | `add_property`, `update_property`, `filter_by_budget`, `property_menu` |
| **Part 2** | Tenants, agreements, payments | `register_tenant`, `allocate_property`, `record_payment`, `end_agreement` |
| **Part 3** | Metrics & revenue summaries | `top_properties`, `monthly_revenue`, `pending_payments`, `occupancy_percentage` |
| **Part 4** | Persistence & CSV exports | `save_all`, `load_all`, `occupancy_report`, `payment_report` |

## Data Storage

On first run (and after mutations/exports), files are created inside `rentease_hackathon_data/`:

- `properties.csv` — Property records (`id`, `location`, `type`, `rent`, `status`)
- `tenants.json` — Registered tenant profiles
- `agreements.json` — Lease periods, rent snapshots, durations, and `closed` flags
- `payments.csv` — Payment receipts (`receipt`, `agreement_id`, `property_id`, `tenant_id`, `month`, `amount`, `paid_on`)
- `occupancy_report.csv` — Exported occupancy snapshot
- `payment_report_YYYY-MM.csv` — Exported monthly collection report

## Demo Flow (Suggested)

1. **Part 1:** Add 2–3 properties (e.g., `P001`, `P002`) and filter by budget.
2. **Part 2:** Register a tenant (`T001`), allocate `P001` for `6` months, and record a partial or full payment for the current month.
3. **Part 3:** Check **Total monthly rental revenue**, **Properties with pending payments**, and **Occupancy percentage**.
4. **Part 4:** Export **Occupancy report** and **Monthly payment report**, then restart the script to verify persistence.

## Known Limitations & Edge Cases

- **Closed agreements vs. overlap check:** `allocate_property()` checks `a["end"] >= start` across all agreements (including `closed: True`), so reallocating a property into a previously ended window can be blocked even after early termination.
- **Missing tenant lookup:** `view_agreements()`, `pending_rows()`, and `payment_report()` index `find(tenants, a["tenant_id"])["name"]` directly, which raises a `TypeError` if a referenced tenant record is missing.
- **Non-numeric input in a few prompts:** `update_property()` (rent) and `allocate_property()` (duration) parse raw input directly rather than routing through a retry loop.
- **Non-standard IDs:** `next_id()` assumes IDs follow a single-letter prefix plus numeric suffix (e.g., `A001`, `R001`).