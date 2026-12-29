# RentEase — Part 1: Property Management GUI Guide

## 1. Module Summary
`property_gui.py` is a **responsive desktop GUI** built with Python's standard `tkinter` and `ttk` libraries for **Part 1 (Property Management)** of the RentEase hackathon project.

It requires **zero external packages** and reads/writes the exact same data files used by your CLI program (`combined.py`):
* `rentease_hackathon_data/properties.csv` (stores property records)
* `rentease_hackathon_data/agreements.json` (read-only here, used to compute live availability status)

### Key Features Implemented
1. **Add Property** — validates non-empty fields, duplicate IDs, and positive numeric rent.
2. **Display All Properties** — shows all records inside a scrollable, resizable `ttk.Treeview` table.
3. **Search by ID or Location** — exact match on ID, case-insensitive substring match on location.
4. **Update Property** — clicking any row auto-fills the form; updates location, type, and rent while keeping existing agreements untouched.
5. **Display Available Properties** — filters the table to show only `"Available"` properties.
6. **Filter by Rental Budget** — filters by minimum and maximum rent, blocking negative values or `min > max`.

---

## 2. Functions Used & Their Purpose

### Storage & Data Helpers
| Function | Purpose |
| :--- | :--- |
| `this_month()` | Returns the current month as `"YYYY-MM"` for comparing against agreement end dates. |
| `is_available(property_id)` | Checks `agreements.json` to see if any unclosed agreement for that property ends in the current month or later. |
| `find_property(pid)` | Uses `next()` with a generator to return the first matching property dictionary, or `None`. |
| `refresh_status()` | Updates every property's `"status"` label (`"Available"` / `"Occupied"`) based on `is_available()`. |
| `load_data()` | Reads `properties.csv` and `agreements.json` into memory and converts `rent` from string to `float`. |
| `save_properties()` | Safely writes `properties.csv` using a `.tmp` file and `os.replace()` to prevent data corruption. |

### GUI Layout & Table Helpers (`PropertyApp`)
| Method | Purpose |
| :--- | :--- |
| `__init__(self, root)` | Sets up the main window, responsive grid weights, `tk.StringVar` bindings, and loads initial data. |
| `build_ui(self)` | Creates the header banner, two side-by-side `LabelFrame` cards (Form & Search/Filter), the `Treeview` table with scrollbar, and the bottom status bar. |
| `refresh_table(self, records)` | Clears existing rows from the `Treeview`, inserts the provided list of records, and updates the status bar count. |
| `clear_form(self)` | Resets all input boxes and deselects any highlighted table row. |
| `on_row_select(self, _event)` | Triggered when a user clicks a table row; copies that row's values into the form inputs for quick editing. |
| `parse_positive_rent(self, text)` | Converts text to a rounded `float` and ensures `0 < value < inf` (blocking `0`, negatives, `NaN`, and `inf`). |

### Core Part 1 Actions (`PropertyApp`)
| Method | Purpose |
| :--- | :--- |
| `add_property(self)` | Validates input, blocks duplicate IDs, appends the new property, saves to CSV, and refreshes the table. |
| `update_property(self)` | Validates input for an existing Property ID, updates its fields in memory, saves to CSV, and refreshes the table. |
| `show_all(self)` | Displays every property in `properties`. |
| `search_properties(self)` | Filters `properties` using exact ID match or partial location match. |
| `show_available(self)` | Filters `properties` where `status == "Available"`. |
| `filter_by_budget(self)` | Validates `min` and `max` rent, blocks `min > max`, and displays matching properties. |

---

## 3. Complete Guide to the Code

### A. How Responsiveness Works (`grid` + `weight=1`)
Unlike fixed-pixel `.place()`, this GUI uses Tkinter's `grid` geometry manager with **weights**:
* `self.root.columnconfigure(0, weight=1)` lets the entire layout stretch horizontally when you widen the window.
* `self.root.rowconfigure(2, weight=1)` gives **all extra vertical space** to row 2 (the `Treeview` table), so the header and form stay compact while the table grows smoothly.
* `sticky="ew"` stretches widgets left-to-right; `sticky="nsew"` stretches them in all four directions.
* `self.root.minsize(760, 480)` prevents the user from shrinking the window so small that buttons overlap.

### B. How Form Inputs Stay Simple (`tk.StringVar`)
Each `Entry` and `Combobox` is linked to a `tk.StringVar()` (such as `self.rent_var`):
* To **read** what the user typed: `self.rent_var.get()`
* To **write** or clear the box: `self.rent_var.set("25000.00")` or `self.rent_var.set("")`

This makes `on_row_select()` and `clear_form()` just 4 lines each without manually calling `.delete(0, tk.END)` and `.insert(0, ...)` on every widget.

### C. How Error Handling Works (`messagebox`)
In the CLI (`combined.py`), errors are raised as `ValueError` and printed by `run_menu()`. In a GUI, users expect pop-up feedback instead of silent terminal output:
* `messagebox.showwarning(...)` — used for empty fields or `min > max`.
* `messagebox.showerror(...)` — used for duplicate IDs, missing properties, or invalid rent numbers.
* The bottom `status_bar` gives quiet confirmation for successful actions (e.g., `"Added property P001."` or `"Showing 3 of 5 properties."`).

### D. How to Run
1. Save `property_gui.py` in the **same folder** as `combined.py`.
2. Run in your terminal:
   ```bash
   python property_gui.py
   ```
3. Any property you add or update in the GUI is immediately saved to `rentease_hackathon_data/properties.csv` and will show up in `combined.py` as well.