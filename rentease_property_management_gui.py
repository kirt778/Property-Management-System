import csv
import os
import tkinter as tk
from tkinter import messagebox

# File where properties are saved
DATA_FILE = "rentease_hackathon_data/properties.csv"
HEADERS = ["id", "location", "type", "rent", "status"]

# Main list to store all properties in memory
properties = []


# ==========================================
#  FILE FUNCTIONS (Load and Save CSV)
# ==========================================

def load_properties():
    properties.clear()
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row["rent"] = float(row["rent"])
                properties.append(row)


def save_properties():
    os.makedirs("rentease_hackathon_data", exist_ok=True)
    with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writeheader()
        for p in properties:
            writer.writerow(p)


def find_property(prop_id):
    for p in properties:
        if p["id"] == prop_id:
            return p
    return None


# ==========================================
#  DISPLAY HELPER
# ==========================================

def show_in_box(prop_list):
    output_box.delete("1.0", tk.END)  # clear the text box

    if len(prop_list) == 0:
        output_box.insert(tk.END, "No properties found.\n")
        return

    output_box.insert(tk.END, "ID      | Location         | Type    | Rent       | Status\n")
    output_box.insert(tk.END, "-" * 65 + "\n")

    for p in prop_list:
        line = (
            f"{p['id']:<7} | "
            f"{p['location']:<16} | "
            f"{p['type']:<7} | "
            f"{p['rent']:<10.2f} | "
            f"{p['status']}\n"
        )
        output_box.insert(tk.END, line)


def clear_inputs():
    entry_id.delete(0, tk.END)
    entry_location.delete(0, tk.END)
    entry_type.delete(0, tk.END)
    entry_rent.delete(0, tk.END)


# ==========================================
#  PART 1 FUNCTIONS (Linked to Buttons)
# ==========================================

def add_property():
    pid = entry_id.get().strip().upper()
    location = entry_location.get().strip().title()
    ptype = entry_type.get().strip().upper()
    rent_text = entry_rent.get().strip()

    if pid == "" or location == "" or ptype == "" or rent_text == "":
        messagebox.showerror("Error", "Please fill in all fields.")
        return

    if find_property(pid) is not None:
        messagebox.showerror("Error", "Property ID already exists.")
        return

    try:
        rent = float(rent_text)
        if rent <= 0:
            messagebox.showerror("Error", "Rent must be greater than 0.")
            return
    except ValueError:
        messagebox.showerror("Error", "Rent must be a valid number.")
        return

    new_prop = {
        "id": pid,
        "location": location,
        "type": ptype,
        "rent": round(rent, 2),
        "status": "Available"
    }

    properties.append(new_prop)
    save_properties()
    show_in_box(properties)
    clear_inputs()
    messagebox.showinfo("Success", "Property added!")


def display_all():
    show_in_box(properties)


def display_available():
    available_list = []
    for p in properties:
        if p["status"] == "Available":
            available_list.append(p)
    show_in_box(available_list)


def search_property():
    text = entry_search.get().strip().lower()
    if text == "":
        show_in_box(properties)
        return

    matches = []
    for p in properties:
        if text == p["id"].lower() or text in p["location"].lower():
            matches.append(p)
    show_in_box(matches)


def update_property():
    pid = entry_id.get().strip().upper()
    prop = find_property(pid)

    if prop is None:
        messagebox.showerror("Error", "Property ID not found.")
        return

    location = entry_location.get().strip()
    ptype = entry_type.get().strip()
    rent_text = entry_rent.get().strip()

    if rent_text != "":
        try:
            rent = float(rent_text)
            if rent <= 0:
                messagebox.showerror("Error", "Rent must be greater than 0.")
                return
            prop["rent"] = round(rent, 2)
        except ValueError:
            messagebox.showerror("Error", "Rent must be a valid number.")
            return

    if location != "":
        prop["location"] = location.title()

    if ptype != "":
        prop["type"] = ptype.upper()

    save_properties()
    show_in_box(properties)
    messagebox.showinfo("Success", "Property updated!")


def filter_by_budget():
    min_text = entry_min.get().strip()
    max_text = entry_max.get().strip()

    if min_text == "":
        min_text = "0"

    if max_text == "":
        messagebox.showerror("Error", "Please enter a maximum rent.")
        return

    try:
        low = float(min_text)
        high = float(max_text)
    except ValueError:
        messagebox.showerror("Error", "Min and Max rent must be numbers.")
        return

    if low > high:
        messagebox.showerror("Error", "Min rent cannot be greater than Max rent.")
        return

    filtered = []
    for p in properties:
        if low <= p["rent"] <= high:
            filtered.append(p)

    show_in_box(filtered)


# ==========================================
#  BUILD THE TKINTER WINDOW
# ==========================================

root = tk.Tk()
root.title("RentEase - Property Management")
root.geometry("900x560")

# Title
tk.Label(root, text="RentEase - Property Management", font=("Arial", 16, "bold")).pack(pady=10)

# --- Input Form ---
form_frame = tk.Frame(root)
form_frame.pack(pady=5)

tk.Label(form_frame, text="Property ID:").grid(row=0, column=0, padx=5, pady=4, sticky="e")
entry_id = tk.Entry(form_frame, width=20)
entry_id.grid(row=0, column=1, padx=5, pady=4)

tk.Label(form_frame, text="Location:").grid(row=0, column=2, padx=5, pady=4, sticky="e")
entry_location = tk.Entry(form_frame, width=20)
entry_location.grid(row=0, column=3, padx=5, pady=4)

tk.Label(form_frame, text="Type (1BHK/2BHK):").grid(row=1, column=0, padx=5, pady=4, sticky="e")
entry_type = tk.Entry(form_frame, width=20)
entry_type.grid(row=1, column=1, padx=5, pady=4)

tk.Label(form_frame, text="Monthly Rent:").grid(row=1, column=2, padx=5, pady=4, sticky="e")
entry_rent = tk.Entry(form_frame, width=20)
entry_rent.grid(row=1, column=3, padx=5, pady=4)

# --- Action Buttons ---
btn_frame = tk.Frame(root)
btn_frame.pack(pady=8)

tk.Button(btn_frame, text="Add Property", width=15, command=add_property).grid(row=0, column=0, padx=4)
tk.Button(btn_frame, text="Update Property", width=15, command=update_property).grid(row=0, column=1, padx=4)
tk.Button(btn_frame, text="Clear Inputs", width=15, command=clear_inputs).grid(row=0, column=2, padx=4)

# --- Output Text Box ---
output_box = tk.Text(root, width=82, height=13, font=("Courier", 10))
output_box.pack(pady=8)

# --- Search and Filter Area ---
search_frame = tk.Frame(root)
search_frame.pack(pady=5)

tk.Label(search_frame, text="Search ID/Location:").grid(row=0, column=0, padx=5, pady=4)
entry_search = tk.Entry(search_frame, width=20)
entry_search.grid(row=0, column=1, padx=5, pady=4)
tk.Button(search_frame, text="Search", width=12, command=search_property).grid(row=0, column=2, padx=4)
tk.Button(search_frame, text="Show All", width=12, command=display_all).grid(row=0, column=3, padx=4)
tk.Button(search_frame, text="Available Only", width=14, command=display_available).grid(row=0, column=4, padx=4)

tk.Label(search_frame, text="Min Rent:").grid(row=1, column=0, padx=5, pady=4, sticky="e")
entry_min = tk.Entry(search_frame, width=20)
entry_min.insert(0, "0")
entry_min.grid(row=1, column=1, padx=5, pady=4)

tk.Label(search_frame, text="Max Rent:").grid(row=1, column=2, padx=5, pady=4, sticky="e")
entry_max = tk.Entry(search_frame, width=15)
entry_max.grid(row=1, column=3, padx=5, pady=4)

tk.Button(search_frame, text="Filter Budget", width=14, command=filter_by_budget).grid(row=1, column=4, padx=4)

# Load saved properties and show them right away
load_properties()
show_in_box(properties)

# Keep the window open
root.mainloop()