import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
import shutil
import platform
import subprocess

# ----------------- Database Setup -----------------
if not os.path.exists("ntc.db"):
    conn = sqlite3.connect("ntc.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sip_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        serial_number TEXT,
        company_name TEXT,
        company_address TEXT,
        company_contact TEXT,
        company_email TEXT,
        pan_number TEXT,
        citizenship_number TEXT,
        account_number TEXT,
        subscription_number TEXT,
        customer_pan TEXT,
        account_type TEXT,
        subscription_type TEXT,
        registration_fee TEXT,
        sip_installation TEXT,
        rental_charge TEXT,
        customer_id TEXT,
        service_tel TEXT,
        registration_address TEXT,
        sip_pbx_type TEXT,
        purpose TEXT,
        doc1 TEXT,
        doc2 TEXT,
        doc3 TEXT,
        doc4 TEXT,
        doc5 TEXT,
        doc6 TEXT,
        doc7 TEXT,
        doc8 TEXT,
        remarks TEXT
    )
    """)
    conn.commit()
    conn.close()

doc_paths = {}  # Store document paths per row

# ----------------- Load Records -----------------
def load_records(search=""):
    for row in tree.get_children():
        tree.delete(row)
    doc_paths.clear()
    conn = sqlite3.connect("ntc.db")
    cursor = conn.cursor()
    if search:
        cursor.execute("""
        SELECT id, serial_number, company_name, company_email, service_tel,
               doc1, doc2, doc3, doc4
        FROM sip_records
        WHERE company_name LIKE ? OR serial_number LIKE ? OR id LIKE ?
        """, (f'%{search}%', f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("""
        SELECT id, serial_number, company_name, company_email, service_tel,
               doc1, doc2, doc3, doc4
        FROM sip_records
        """)
    for record in cursor.fetchall():
        record_display = [record[1]] + list(record[2:5])
        item_id = tree.insert('', 'end', values=[*record_display, *["Open"]*4, record[0]])
        doc_paths[item_id] = {
            "Company Reg Certificate": record[5],
            "License": record[6],
            "PAN/VAT": record[7],
            "Tax Clearance": record[8]
        }
    conn.close()

# ----------------- Open Document -----------------
def on_tree_click(event):
    region = tree.identify("region", event.x, event.y)
    if region != "cell":
        return
    row_id = tree.identify_row(event.y)
    col = tree.identify_column(event.x)
    col_num = int(col.replace("#", "")) - 1
    if row_id and col_num >= 4:
        doc_names = ["Company Reg Certificate", "License", "PAN/VAT", "Tax Clearance"]
        doc_name = doc_names[col_num - 4]
        path = doc_paths.get(row_id, {}).get(doc_name)
        if path and os.path.exists(path):
            if platform.system() == "Windows":
                os.startfile(path)
            elif platform.system() == "Darwin":
                subprocess.call(["open", path])
            else:
                subprocess.call(["xdg-open", path])
        else:
            messagebox.showerror("Error", f"{doc_name} file not found!")

# ----------------- Scan / Upload -----------------
def choose_scan_option(doc_type):
    option_window = tk.Toplevel(root)
    option_window.title(f"{doc_type} - Choose Option")
    option_window.geometry("300x170")
    option_window.grab_set()
    tk.Label(option_window, text=f"How do you want to add {doc_type}?",
             font=("Arial", 11)).pack(pady=15)
    result = {"choice": None}
    def set_choice(choice):
        result["choice"] = choice
        option_window.destroy()
    tk.Button(option_window, text="📠 Scan from Scanner",
              command=lambda: set_choice("scan"),
              width=22, bg="#4CAF50", fg="white").pack(pady=5)
    tk.Button(option_window, text="📂 Upload from File",
              command=lambda: set_choice("upload"),
              width=22, bg="#2196F3", fg="white").pack(pady=5)
    tk.Button(option_window, text="❌ Cancel",
              command=lambda: set_choice("cancel"),
              width=22, bg="#f44336", fg="white").pack(pady=5)
    option_window.wait_window()
    return result["choice"]

def scan_document(doc_type):
    if not os.path.exists("documents"):
        os.makedirs("documents")
    choice = choose_scan_option(doc_type)
    if choice == "scan":
        try:
            if platform.system() == "Windows":
                subprocess.run("wiaacmgr", shell=True)
                messagebox.showinfo("Scan", f"Please scan your {doc_type} and save in 'documents' folder.")
            else:
                messagebox.showinfo("Scan", "Direct scanning only supported on Windows.")
        except Exception as e:
            messagebox.showerror("Error", f"Scanning failed: {e}")
        return None
    elif choice == "upload":
        file_path = filedialog.askopenfilename(
            title=f"Select {doc_type}",
            filetypes=[("PDF files", "*.pdf"), ("Image files", "*.png;*.jpg;*.jpeg")]
        )
        if file_path:
            dest_path = os.path.join("documents", os.path.basename(file_path))
            shutil.copy(file_path, dest_path)
            messagebox.showinfo("Success", f"{doc_type} saved successfully!")
            return dest_path
        return None
    else:
        return None

# ----------------- Add / Update Form -----------------
def open_record_window(record=None, view_only=False):
    db_columns = [
        "serial_number","company_name","company_address","company_contact","company_email",
        "pan_number","citizenship_number","account_number","subscription_number","customer_pan",
        "account_type","subscription_type","registration_fee","sip_installation","rental_charge",
        "customer_id","service_tel","registration_address","sip_pbx_type","purpose",
        "doc1","doc2","doc3","doc4","doc5","doc6","doc7","doc8","remarks"
    ]
    labels_text = [
        "Serial Number", "Company Name", "Company Address", "Company Contact", "Company Email",
        "PAN Number", "Citizenship Number", "Account Number", "Subscription Number", "Customer PAN",
        "Account Type", "Subscription Type", "Registration Fee", "SIP Installation", "Rental Charge",
        "Customer ID", "Service Tel", "Registration Address", "SIP PBX Type", "Purpose",
        "Company Reg Certificate", "License", "PAN/VAT", "Tax Clearance",
        "MOA & AOA", "Citizenship/Passport & POA", "Application Letter", "Network Diagram", "Remarks"
    ]
    doc_fields = labels_text[20:28]  # 8 documents

    record_window = tk.Toplevel(root)
    record_window.title("View Record" if view_only else "Add/Update Record (Company Info)")
    record_window.geometry("1000x700")
    canvas = tk.Canvas(record_window)
    scrollbar = ttk.Scrollbar(record_window, orient="vertical", command=canvas.yview)
    scrollable_frame = ttk.Frame(canvas)
    scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    entries = []

    # Use record indices directly
    for i, label in enumerate(labels_text):
        col = i % 2
        row = i // 2
        tk.Label(scrollable_frame, text=label).grid(row=row, column=col*2, padx=10, pady=5, sticky='w')
        value = ""
        if record:
            try:
                # id is at index 0
                value = record[i+1]
            except IndexError:
                value = ""
        if label == "SIP PBX Type":
            combo = ttk.Combobox(scrollable_frame, values=[f"Type {i}" for i in range(1,8)],
                                 state='readonly' if view_only else 'normal', width=37)
            combo.grid(row=row, column=col*2+1, padx=10, pady=5)
            combo.set(value)
            entries.append(combo)
        elif label in doc_fields:
            frame = tk.Frame(scrollable_frame)
            frame.grid(row=row, column=col*2+1, padx=10, pady=5, sticky='w')
            entry = tk.Entry(frame, width=30, state='readonly' if view_only else 'normal')
            entry.pack(side='left', padx=(0,5))
            entry.insert(0, value)
            entries.append(entry)
            if not view_only:
                def make_scan(idx=i, name=label):
                    def func():
                        path = scan_document(name)
                        if path:
                            entries[idx].delete(0, tk.END)
                            entries[idx].insert(0, path)
                    return func
                tk.Button(frame, text="Scan", command=make_scan(), bg="#4CAF50", fg="white").pack(side='left')
        else:
            entry = tk.Entry(scrollable_frame, width=40, state='readonly' if view_only else 'normal')
            entry.grid(row=row, column=col*2+1, padx=10, pady=5)
            entry.insert(0, value)
            entries.append(entry)

    def save_record():
        values = [e.get() for e in entries]
        conn = sqlite3.connect("ntc.db")
        cursor = conn.cursor()
        if record:
            cursor.execute(f"UPDATE sip_records SET {', '.join([f'{c}=?' for c in db_columns])} WHERE id=?",
                           values + [record[0]])
        else:
            cursor.execute(f"INSERT INTO sip_records ({', '.join(db_columns)}) VALUES ({','.join(['?']*len(db_columns))})",
                           values)
        conn.commit()
        conn.close()
        record_window.destroy()
        load_records()

    if not view_only:
        tk.Button(scrollable_frame, text="Save", command=save_record, bg="#004aad", fg="white").grid(
            row=(len(labels_text)+1)//2+1, column=0, columnspan=4, pady=15
        )

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

# ----------------- Record Management -----------------
def add_record():
    open_record_window()

def update_record():
    """When clicking Update Record, open the Company Info page for the selected record."""
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error","Please select a record to update!")
        return
    values = tree.item(selected,"values")
    record_id = values[-1]
    conn = sqlite3.connect("ntc.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sip_records WHERE id=?",(record_id,))
    record = cursor.fetchone()
    conn.close()
    # ✅ Open Company Info page
    open_record_window(record)

def delete_record():
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error","Please select a record to delete!")
        return
    values = tree.item(selected,"values")
    record_id = values[-1]
    if messagebox.askyesno("Confirm","Are you sure you want to delete this record?"):
        conn = sqlite3.connect("ntc.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sip_records WHERE id=?",(record_id,))
        conn.commit()
        conn.close()
        load_records()

def view_record():
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error","Please select a record to view!")
        return
    values = tree.item(selected,"values")
    record_id = values[-1]
    conn = sqlite3.connect("ntc.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sip_records WHERE id=?",(record_id,))
    record = cursor.fetchone()
    conn.close()
    open_record_window(record, view_only=True)

def search_records():
    query = search_entry.get()
    load_records(search=query)

def show_all_records():
    search_entry.delete(0, tk.END)
    load_records()

# ----------------- Main GUI -----------------
root = tk.Tk()
root.title("NTC SIP Records")
root.state('zoomed')
root.configure(bg="#f0f0f0")

tk.Label(root, text="Nepal Telecom SIP Records", font=("Arial",16), bg="#f0f0f0").pack(pady=10)

search_frame = tk.Frame(root, bg="#f0f0f0")
search_frame.pack(pady=5)
search_entry = tk.Entry(search_frame, width=30)
search_entry.pack(side='left', padx=5)
tk.Button(search_frame, text="Search", command=search_records).pack(side='left', padx=5)
tk.Button(search_frame, text="Show All", command=show_all_records).pack(side='left', padx=5)

columns = ("Serial No","Company Name","Email","Service Tel",
           "Company Reg","License","PAN/VAT","Tax Clearance","ID")
tree = ttk.Treeview(root, columns=columns, show='headings')
for col in columns:
    tree.heading(col, text=col)
    tree.column(col,width=150 if col!="ID" else 0, stretch=False)
tree.pack(expand=True, fill='both', padx=20, pady=10)
tree.bind("<Button-1>", on_tree_click)

btn_frame = tk.Frame(root,bg="#f0f0f0")
btn_frame.pack(pady=10)
tk.Button(btn_frame,text="Add Record",command=add_record).pack(side='left', padx=10)
tk.Button(btn_frame,text="Update Record",command=update_record).pack(side='left', padx=10)
tk.Button(btn_frame,text="Delete Record",command=delete_record).pack(side='left', padx=10)
tk.Button(btn_frame,text="View Details",command=view_record).pack(side='left', padx=10)
tk.Button(btn_frame,text="Refresh",command=show_all_records).pack(side='left', padx=10)

load_records()
root.mainloop()
