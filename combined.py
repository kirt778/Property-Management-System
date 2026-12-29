"""RentEase - House Rental and Property Management System.

Run:  python rentease_hackathon.py      (Python 3.8+, standard library only)

SHARED CODE : storage and input helpers
PART 1      : Property Management
PART 2      : Tenant and Rental Management
PART 3      : Rental Analytics
PART 4      : Reports and Data Management
"""

import csv
import json
import os
from datetime import date, datetime


# ============================================================================
#  SHARED CODE  (used by all four parts)
# ============================================================================
DATA_DIR = "rentease_hackathon_data"
PROPERTY_FILE = os.path.join(DATA_DIR, "properties.csv")
TENANT_FILE = os.path.join(DATA_DIR, "tenants.json")
AGREEMENT_FILE = os.path.join(DATA_DIR, "agreements.json")
PAYMENT_FILE = os.path.join(DATA_DIR, "payments.csv")

PROPERTY_FIELDS = ["id", "location", "type", "rent", "status"]
PAYMENT_FIELDS = ["receipt", "agreement_id", "property_id", "tenant_id",
                  "month", "amount", "paid_on"]
PROPERTY_HEADERS = ["ID", "Location", "Type", "Rent", "Status"]

properties, tenants, agreements, payments = [], [], [], []


def this_month():
    return date.today().strftime("%Y-%m")


def add_months(month, count):
    year, mon = map(int, month.split("-"))
    total = year * 12 + mon - 1 + count
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def next_id(prefix, records, key="id"):
    highest = max((int(r[key][1:]) for r in records), default=0)
    return f"{prefix}{highest + 1:03d}"


def find(records, record_id):
    return next((r for r in records if r["id"] == record_id), None)


def ask(prompt):
    while True:
        value = input(f"{prompt}: ").strip()
        if value:
            return value
        print("  This field cannot be empty.")


def ask_number(prompt):
    while True:
        try:
            value = round(float(ask(prompt)), 2)
            if 0 < value < float("inf"):
                return value
        except ValueError:
            pass
        print("  Enter a positive number.")


def ask_month(prompt):
    while True:
        value = input(f"{prompt} (YYYY-MM) [{this_month()}]: ").strip() or this_month()
        try:
            return datetime.strptime(value, "%Y-%m").strftime("%Y-%m")
        except ValueError:
            print("  Invalid month. Example: 2026-12")


def show(headers, rows):
    if not rows:
        print("No records found.")
        return

    # 1. Start column widths with the header lengths
    widths = [len(str(h)) for h in headers]

    # 2. Update widths if any cell in a row is longer
    for row in rows:
        for i in range(len(headers)):
            if len(str(row[i])) > widths[i]:
                widths[i] = len(str(row[i]))

    # 3. Helper to print one row cleanly
    def print_row(row):
        parts = []
        for i in range(len(headers)):
            parts.append(str(row[i]).ljust(widths[i]))
        print(" | ".join(parts))

    # 4. Print header, divider line, and all data rows
    print_row(headers)
    print("-+-".join("-" * w for w in widths))
    for row in rows:
        print_row(row)


def run_menu(title, options):
    """Show a submenu until the user chooses 0."""
    while True:
        print(f"\n--- {title} ---")
        for number, (label, _) in enumerate(options, 1):
            print(f"{number}. {label}")
        print("0. Back")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            try:
                options[int(choice) - 1][1]()
            except ValueError as error:
                print("Error:", error)
        else:
            print("Invalid choice.")


# ============================================================================
#  PART 1 : PROPERTY MANAGEMENT                                   (Presenter 1)
# ============================================================================
def is_available(property_id):
    return not any(a["property_id"] == property_id and not a["closed"]
                   and a["end"] >= this_month() for a in agreements)


def property_rows(records):
    return [[p["id"], p["location"], p["type"], f"{p['rent']:.2f}", p["status"]]
            for p in records]


def add_property():
    pid = ask("Property ID (e.g. P001)").upper()
    if find(properties, pid):
        raise ValueError("Property ID already exists.")
    properties.append({"id": pid, "location": ask("Location").title(),
                       "type": ask("Property type (1BHK/2BHK/Villa)"),
                       "rent": ask_number("Monthly rent (Rs)"), "status": "Available"})
    save_all()
    print("Property added.")


def display_all():
    show(PROPERTY_HEADERS, property_rows(properties))


def search_property():
    text = ask("Enter property ID or location").lower()
    matches = [p for p in properties
               if text == p["id"].lower() or text in p["location"].lower()]
    show(PROPERTY_HEADERS, property_rows(matches))


def update_property():
    prop = find(properties, ask("Property ID").upper())
    if not prop:
        raise ValueError("Property not found.")
    print("Press Enter to keep the current value.")
    location = input(f"Location [{prop['location']}]: ").strip()
    ptype = input(f"Type [{prop['type']}]: ").strip()
    rent = input(f"Rent [{prop['rent']}]: ").strip()
    if rent:  # validate before changing anything
        value = float(rent)
        if not 0 < value < float("inf"):
            raise ValueError("Rent must be a positive number.")
        prop["rent"] = round(value, 2)
    prop["location"] = location.title() or prop["location"]
    prop["type"] = ptype or prop["type"]
    save_all()
    print("Property updated. Existing agreements keep their old rent.")


def display_available():
    show(PROPERTY_HEADERS, property_rows(
        [p for p in properties if p["status"] == "Available"]))


def filter_by_budget():
    low = float(input("Minimum rent [0]: ").strip() or 0)
    high = ask_number("Maximum rent")
    if low <= high:
        show(PROPERTY_HEADERS, property_rows(
            [p for p in properties if low <= p["rent"] <= high]))
    else:
        print("Minimum rent must be less than maximum rent.")


def property_menu():
    run_menu("PROPERTY MANAGEMENT", [
        ("Add property", add_property),
        ("Display all properties", display_all),
        ("Search by ID or location", search_property),
        ("Update property", update_property),
        ("Display available properties", display_available),
        ("Filter by rental budget", filter_by_budget),
    ])


# ============================================================================
#  PART 2 : TENANT AND RENTAL MANAGEMENT                          (Presenter 2)
# ============================================================================
def register_tenant():
    tid = ask("Tenant ID (e.g. T001)").upper()
    if find(tenants, tid):
        raise ValueError("Tenant ID already exists.")
    name = ask("Name")
    contact = ask("Contact number (10 digits)")
    if len(contact) != 10 or not contact.isdigit():
        raise ValueError("Contact number must be 10 digits.")
    tenants.append({"id": tid, "name": name, "contact": contact,
                    "address": ask("Address")})
    save_all()
    print("Tenant registered.")


def check_availability():
    pid = ask("Property ID").upper()
    if not find(properties, pid):
        raise ValueError("Property not found.")
    print("Available" if is_available(pid) else "Already occupied")


def allocate_property():
    display_available()
    pid = ask("Property ID").upper()
    prop = find(properties, pid)
    if not prop:
        raise ValueError("Property not found.")
    if not is_available(pid):
        raise ValueError("Property is already occupied. Allocation blocked.")
    tid = ask("Tenant ID").upper()
    if not find(tenants, tid):
        raise ValueError("Tenant not registered.")
    start = ask_month("Agreement start month")
    if any(a["property_id"] == pid and a["end"] >= start for a in agreements):
        raise ValueError("Start month overlaps an earlier agreement.")
    duration = int(ask("Duration in months"))
    if not 1 <= duration <= 120:
        raise ValueError("Duration must be between 1 and 120 months.")
    end = add_months(start, duration - 1)
    if end < this_month():
        print("Note: this agreement has already ended.")
    agreements.append({"id": next_id("A", agreements), "property_id": pid,
                       "tenant_id": tid, "rent": prop["rent"], "start": start,
                       "duration": duration, "end": end, "closed": False})
    save_all()
    print(f"Agreement {agreements[-1]['id']} recorded: {start} to {end}.")


def end_agreement():
    agreement = find(agreements, ask("Agreement ID").upper())
    if not agreement or agreement["closed"]:
        raise ValueError("Open agreement not found.")
    last = ask_month("Last month to charge rent")
    if not agreement["start"] <= last <= min(agreement["end"], this_month()):
        raise ValueError("Month must be within the agreement and not in the future.")
    if any(p["agreement_id"] == agreement["id"] and p["month"] > last for p in payments):
        raise ValueError("Payments exist after that month.")
    agreement["end"], agreement["closed"] = last, True
    save_all()
    print("Agreement ended. Property is available again.")


def paid_amount(agreement_id, month):
    return sum(p["amount"] for p in payments
               if p["agreement_id"] == agreement_id and p["month"] == month)


def record_payment():
    agreement = find(agreements, ask("Agreement ID").upper())
    if not agreement:
        raise ValueError("Agreement not found.")
    month = ask_month("Rent month")
    if not agreement["start"] <= month <= agreement["end"]:
        raise ValueError("Month is outside the agreement period.")
    balance = round(agreement["rent"] - paid_amount(agreement["id"], month), 2)
    if balance <= 0:
        raise ValueError("This month is already fully paid.")
    print(f"Balance due: Rs {balance:.2f}")
    amount = ask_number("Amount paid")
    if amount > balance:
        raise ValueError("Amount is more than the balance.")
    payments.append({"receipt": next_id("R", payments, "receipt"),
                     "agreement_id": agreement["id"],
                     "property_id": agreement["property_id"],
                     "tenant_id": agreement["tenant_id"], "month": month,
                     "amount": amount, "paid_on": date.today().isoformat()})
    save_all()
    print(f"Payment saved. Receipt {payments[-1]['receipt']}.")


def view_agreements():
    show(["Agreement", "Property", "Tenant", "Rent", "Start", "End", "Months"],
         [[a["id"], a["property_id"], find(tenants, a["tenant_id"])["name"],
           f"{a['rent']:.2f}", a["start"], a["end"], a["duration"]]
          for a in agreements])


def tenant_menu():
    run_menu("TENANT AND RENTAL MANAGEMENT", [
        ("Register tenant", register_tenant),
        ("Check property availability", check_availability),
        ("Allocate property (record agreement)", allocate_property),
        ("Record monthly payment", record_payment),
        ("View agreements", view_agreements),
        ("End agreement early", end_agreement),
    ])


# ============================================================================
#  PART 3 : RENTAL ANALYTICS                                      (Presenter 3)
# ============================================================================
def top_properties():
    income = {p["id"]: 0 for p in properties}
    for pay in payments:
        income[pay["property_id"]] += pay["amount"]
    top = sorted(income.items(), key=lambda item: item[1], reverse=True)[:3]
    show(["Property", "Location", "Total income"],
         [[pid, find(properties, pid)["location"], f"{total:.2f}"]
          for pid, total in top if total > 0])


def monthly_revenue():
    month = ask_month("Month")
    expected = sum(a["rent"] for a in agreements if a["start"] <= month <= a["end"])
    collected = sum(p["amount"] for p in payments if p["month"] == month)
    print(f"Expected : Rs {expected:.2f}")
    print(f"Collected: Rs {collected:.2f}")
    print(f"Pending  : Rs {expected - collected:.2f}")


def pending_rows():
    """Every unpaid or part-paid month up to the current month."""
    rows = []
    for a in agreements:
        month = a["start"]
        while month <= min(a["end"], this_month()):
            due = round(a["rent"] - paid_amount(a["id"], month), 2)
            if due > 0:
                rows.append([a["property_id"], a["id"],
                             find(tenants, a["tenant_id"])["name"], month, f"{due:.2f}"])
            month = add_months(month, 1)
    return rows


def pending_payments():
    show(["Property", "Agreement", "Tenant", "Month", "Due"], pending_rows())


def average_rent():
    if not properties:
        raise ValueError("No properties added yet.")
    print(f"Average monthly rent: Rs {sum(p['rent'] for p in properties) / len(properties):.2f}")


def location_availability():
    summary = {}
    for p in properties:
        counts = summary.setdefault(p["location"], [0, 0])
        counts[0] += 1
        counts[1] += p["status"] == "Available"
    show(["Location", "Total", "Available", "Occupied"],
         [[loc, total, free, total - free] for loc, (total, free) in sorted(summary.items())])


def occupancy_percentage():
    if not properties:
        raise ValueError("No properties added yet.")
    occupied = sum(p["status"] == "Occupied" for p in properties)
    print(f"Occupancy: {occupied / len(properties) * 100:.1f}% "
          f"({occupied} of {len(properties)})")


def analytics_menu():
    run_menu("RENTAL ANALYTICS", [
        ("Top 3 properties by income", top_properties),
        ("Total monthly rental revenue", monthly_revenue),
        ("Properties with pending payments", pending_payments),
        ("Average monthly rent", average_rent),
        ("Location-wise availability", location_availability),
        ("Occupancy percentage", occupancy_percentage),
    ])


# ============================================================================
#  PART 4 : REPORTS AND DATA MANAGEMENT                           (Presenter 4)
# ============================================================================
def write_csv(path, fields, rows):
    with open(path + ".tmp", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(path + ".tmp", path)  # old file stays safe if writing fails


def write_json(path, data):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(path + ".tmp", path)


def refresh_status():
    for p in properties:
        p["status"] = "Available" if is_available(p["id"]) else "Occupied"


def save_all():
    os.makedirs(DATA_DIR, exist_ok=True)
    refresh_status()
    write_csv(PROPERTY_FILE, PROPERTY_FIELDS, properties)
    write_json(TENANT_FILE, tenants)
    write_json(AGREEMENT_FILE, agreements)
    write_csv(PAYMENT_FILE, PAYMENT_FIELDS, payments)


def load_all():
    for path, records, key in [(PROPERTY_FILE, properties, "rent"),
                               (PAYMENT_FILE, payments, "amount")]:
        if os.path.exists(path):
            with open(path, newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    row[key] = float(row[key])
                    records.append(row)
    for path, records in [(TENANT_FILE, tenants), (AGREEMENT_FILE, agreements)]:
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                records.extend(json.load(f))
    refresh_status()


def export_report(filename, headers, rows):
    show(headers, rows)
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, filename)
    write_csv(path, headers, [dict(zip(headers, r)) for r in rows])
    print("Report saved to", path)


def occupancy_report():
    export_report("occupancy_report.csv", PROPERTY_HEADERS, property_rows(properties))


def payment_report():
    month = ask_month("Report month")
    rows = []
    for a in agreements:
        if a["start"] <= month <= a["end"]:
            paid = paid_amount(a["id"], month)
            due = round(a["rent"] - paid, 2)
            status = "Paid" if due <= 0 else ("Partial" if paid else "Unpaid")
            rows.append([a["property_id"], find(tenants, a["tenant_id"])["name"],
                         f"{a['rent']:.2f}", f"{paid:.2f}", f"{due:.2f}", status])
    export_report(f"payment_report_{month}.csv",
                  ["Property", "Tenant", "Rent", "Paid", "Due", "Status"], rows)


def payment_history():
    show(PAYMENT_FIELDS, [[p[k] for k in PAYMENT_FIELDS] for p in payments])


def report_menu():
    run_menu("REPORTS AND DATA", [
        ("Occupancy report", occupancy_report),
        ("Monthly payment report", payment_report),
        ("Payment history", payment_history),
    ])


# ============================================================================
#  MAIN MENU
# ============================================================================
def main():
    load_all()
    run_menu("RentEase MAIN MENU (0 to exit)", [
        ("Property Management", property_menu),
        ("Tenant and Rental Management", tenant_menu),
        ("Rental Analytics", analytics_menu),
        ("Reports and Data Management", report_menu),
    ])
    print("Goodbye!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")