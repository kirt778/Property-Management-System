# RentEase — House Rental and Property Management System

A lightweight property management app written in Python 3.8+ using only the standard library. It has a full command-line app with four modules and a desktop window for property management. Data is saved to CSV/JSON files using atomic writes.

## Requirements

- Python 3.8 or higher
- Standard library only: `csv`, `json`, `os`, `datetime`, `tkinter`

## Running

**CLI (all four modules):**

```
python combined.py
```

**Desktop GUI (Part 1 – Property Management):**

```
python rentease_property_management_gui.py
```

Run both from the same folder. They share `rentease_hackathon_data/properties.csv`, so properties added in the GUI show up in the CLI.

## Features

- **Property Management (Part 1):** Add, list, search (by ID or location), update, view available units, and filter by monthly rent budget.
- **Tenant & Rental Management (Part 2):** Register tenants (10-digit contact validation), check availability, allocate properties with overlap checks, record partial or full monthly payments with receipts, view agreements, and end agreements early.
- **Rental Analytics (Part 3):** Top 3 properties by collected income, monthly expected vs. collected vs. pending revenue, pending payment ledger, average rent, location-wise availability, and occupancy percentage.
- **Reports & Data Management (Part 4):** Atomic writes (temp file + `os.replace`), automatic status refresh from active agreements, full payment history, and CSV exports for occupancy and monthly payments.

## Project Structure

| File | Purpose |
| --- | --- |
| `combined.py` | CLI app with all four parts and the main menu |
| `rentease_property_management_gui.py` | Tkinter GUI for Part 1 |
| `rentease_readme.md` | Original CLI notes |
| `rentease_property_management_gui_guide.md` | GUI walkthrough |

### Module ownership in `combined.py`

| Section | Focus | Key Functions |
| --- | --- | --- |
| **Shared Code** | IDs, input prompts, table formatting, menu loop | `next_id`, `ask_number`, `ask_month`, `show`, `run_menu` |
| **Part 1** | Property catalog & filtering | `add_property`, `update_property`, `filter_by_budget`, `property_menu` |
| **Part 2** | Tenants, agreements, payments | `register_tenant`, `allocate_property`, `record_payment`, `end_agreement` |
| **Part 3** | Metrics & revenue summaries | `top_properties`, `monthly_revenue`, `pending_payments`, `occupancy_percentage` |
| **Part 4** | Persistence & CSV exports | `save_all`, `load_all`, `occupancy_report`, `payment_report` |

## GUI Overview

The GUI offers:

- **Add Property** and **Update Property** with input validation
- **Search** by ID or location
- **Show All** and **Available Only** views
- **Filter Budget** by minimum and maximum rent
- **Clear Inputs**

Errors appear as pop-up message boxes.

## Data Storage

Files are created in `rentease_hackathon_data/` on first run:

- `properties.csv` — `id`, `location`, `type`, `rent`, `status`
- `tenants.json` — tenant profiles
- `agreements.json` — lease periods, rent snapshots, durations, `closed` flags
- `payments.csv` — `receipt`, `agreement_id`, `property_id`, `tenant_id`, `month`, `amount`, `paid_on`
- `occupancy_report.csv` — exported occupancy snapshot
- `payment_report_YYYY-MM.csv` — exported monthly collection report

## Demo Flow

1. **Part 1:** Add 2–3 properties (e.g. `P001`, `P002`) and filter by budget.
2. **Part 2:** Register a tenant (`T001`), allocate `P001` for 6 months, and record a payment for the current month.
3. **Part 3:** Check monthly revenue, pending payments, and occupancy percentage.
4. **Part 4:** Export the occupancy and monthly payment reports, then restart to confirm the data was saved.

## Known Limitations

- **Closed agreements vs. overlap check:** `allocate_property()` checks `a["end"] >= start` across all agreements, including closed ones. This can block re-letting a property after it was ended early.
- **Missing tenant lookup:** `view_agreements()`, `pending_rows()`, and `payment_report()` index `find(tenants, ...)["name"]` directly. This raises a `TypeError` if a tenant record is missing.
- **Non-numeric input:** `update_property()` (rent) and `allocate_property()` (duration) don't retry on bad input.
- **ID format:** `next_id()` assumes a one-letter prefix plus a number (e.g. `A001`, `R001`).
