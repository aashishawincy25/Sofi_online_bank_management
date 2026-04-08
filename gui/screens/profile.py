import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
from config import C, F
from gui.widgets import W
from services.validator import Validator
from services.file_handler import FileHandler


def show_profile(app):
    app._clear_content()
    card = app._make_card("👤  My Profile", 540)

    u = app.current_user
    fields = [
        ("Customer ID",  u["cust_id"],                          False),
        ("Full Name",    u["full_name"],                         True),
        ("Email",        u["email"],                             False),
        ("Phone",        u["phone"],                             True),
        ("Address",      u.get("address", ""),                  True),
        ("Date of Birth",str(u.get("dob", "—")),                False),
        ("Member Since", str(u.get("created_at", "—"))[:10],    False),
    ]

    app._profile_e = {}
    for i, (lbl_txt, val, editable) in enumerate(fields):
        tk.Label(card, text=lbl_txt, bg=C["card"],
                 fg=C["gray"], font=F["small"]).grid(
            row=i*2+2, column=0, sticky="w", padx=12)
        if editable:
            e = tk.Entry(card, bg=C["panel"], fg=C["white"],
                         insertbackground=C["teal"], relief="flat",
                         font=F["mono"], highlightthickness=1,
                         highlightcolor=C["teal"], highlightbackground=C["border"])
            e.insert(0, val)
            e.grid(row=i*2+3, column=0, sticky="ew", padx=12, ipady=7, pady=(0, 4))
            app._profile_e[lbl_txt.lower().replace(" ", "_")] = e
        else:
            tk.Label(card, text=val, bg=C["card"],
                     fg=C["white"], font=F["mono"]).grid(
                row=i*2+3, column=0, sticky="w", padx=12, pady=(0, 4))

    def save():
        name  = app._profile_e["full_name"].get()
        phone = app._profile_e["phone"].get()
        addr  = app._profile_e["address"].get()
        if not Validator.not_empty(name, phone):
            messagebox.showerror("Validation", "Name/phone cannot be empty."); return
        if not Validator.phone(phone):
            messagebox.showerror("Validation", "Invalid phone."); return
        app.db.update("customers",
                      {"full_name": name, "phone": phone, "address": addr},
                      "cust_id=%s", (u["cust_id"],))
        app.current_user.update({"full_name": name, "phone": phone, "address": addr})
        FileHandler.log_transaction(f"PROFILE UPDATED: {u['cust_id']}")
        messagebox.showinfo("Saved", "Profile updated.")

    W.btn(card, "SAVE CHANGES →", save,
          row=len(fields)*2+2, column=0, padx=12, pady=(12, 4))


def show_change_pw(app):
    app._clear_content()
    card = app._make_card("🔑  Change Password", 480)

    fields  = [("Current Password", "cur"), ("New Password", "new"), ("Confirm New", "cnf")]
    entries = {}
    for i, (lbl_txt, key) in enumerate(fields):
        tk.Label(card, text=lbl_txt, bg=C["card"],
                 fg=C["gray"], font=F["small"]).grid(
            row=i*2+2, column=0, sticky="w", padx=12)
        e = tk.Entry(card, show="•", bg=C["panel"], fg=C["white"],
                     insertbackground=C["teal"], relief="flat", font=F["mono"],
                     highlightthickness=1, highlightcolor=C["teal"],
                     highlightbackground=C["border"])
        e.grid(row=i*2+3, column=0, sticky="ew", padx=12, ipady=8, pady=(0, 6))
        entries[key] = e

    def change():
        cur = entries["cur"].get()
        new = entries["new"].get()
        cnf = entries["cnf"].get()
        rows = app.db.read("customers", "cust_id=%s", (app.current_user["cust_id"],))
        if not rows or rows[0]["password_hash"] != hashlib.sha256(cur.encode()).hexdigest():
            messagebox.showerror("Error", "Current password incorrect."); return
        if not Validator.password(new):
            messagebox.showerror("Validation", "Min 6 characters."); return
        if new != cnf:
            messagebox.showerror("Validation", "New passwords don't match."); return
        new_hash = hashlib.sha256(new.encode()).hexdigest()
        app.db.update("customers", {"password_hash": new_hash},
                      "cust_id=%s", (app.current_user["cust_id"],))
        FileHandler.log_transaction(f"PASSWORD CHANGED: {app.current_user['cust_id']}")
        messagebox.showinfo("Success", "Password changed. Please login again.")
        app._logout()

    W.btn(card, "CHANGE PASSWORD →", change, row=8, column=0, padx=12, pady=(12, 4))


def show_log_viewer(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=24, pady=18)
    f.columnconfigure(0, weight=1)
    f.rowconfigure(1, weight=1)

    W.section_lbl(f, "📄  Transaction Log File", row=0, column=0)

    text_frame = tk.Frame(f, bg=C["card"],
                          highlightthickness=1, highlightbackground=C["border"])
    text_frame.grid(row=1, column=0, sticky="nsew")
    text_frame.columnconfigure(0, weight=1)
    text_frame.rowconfigure(0, weight=1)

    txt = tk.Text(text_frame, bg=C["panel"], fg=C["teal"],
                  font=("Consolas", 9), relief="flat",
                  insertbackground=C["teal"], wrap="none", highlightthickness=0)
    vsb = ttk.Scrollbar(text_frame, orient="vertical", command=txt.yview)
    txt.configure(yscrollcommand=vsb.set)
    txt.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
    vsb.grid(row=0, column=1, sticky="ns")

    lines = FileHandler.read_log(100)
    txt.insert("1.0", "".join(lines) if lines else
               "[ No log entries yet. Transactions and events will appear here. ]")
    txt.config(state="disabled")

    tk.Button(f, text="Refresh Log", command=lambda: show_log_viewer(app),
              bg=C["teal2"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2",
              pady=5, padx=12).grid(row=2, column=0, sticky="w", pady=6)
