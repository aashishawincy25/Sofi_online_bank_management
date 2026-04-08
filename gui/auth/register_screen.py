import tkinter as tk
from tkinter import ttk, messagebox
import hashlib, random, string
from config import C, F
from services.validator import Validator
from services.file_handler import FileHandler
from core.customer import Customer
from mysql.connector import Error


def build_register(app):
    """Render the registration screen on app.root."""
    app._clear_root()
    app.root.title("SoFi Bank — Register")

    canvas = tk.Canvas(app.root, bg=C["bg"], bd=0, highlightthickness=0)
    sb = ttk.Scrollbar(app.root, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    frame = tk.Frame(canvas, bg=C["bg"])
    canvas.create_window((680, 0), window=frame, anchor="n")
    frame.bind("<Configure>",
               lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    card = tk.Frame(frame, bg=C["card"],
                    highlightthickness=1, highlightbackground=C["teal"])
    card.pack(padx=20, pady=30, ipadx=32, ipady=22)
    card.columnconfigure(0, weight=1)

    tk.Label(card, text="SoFi ✦  CREATE ACCOUNT",
             bg=C["card"], fg=C["teal"], font=F["title"]).grid(
        row=0, column=0, pady=(0, 4))
    tk.Frame(card, bg=C["teal"], height=2).grid(
        row=1, column=0, sticky="ew", pady=6)

    labels   = ["Full Name *", "Email Address *", "Phone Number *",
                "Date of Birth (YYYY-MM-DD)", "Address",
                "Password *", "Confirm Password *"]
    pholders = ["e.g. John Doe", "john@email.com", "+91 98765 43210",
                "YYYY-MM-DD", "Street, City, State",
                "Min 6 characters", "Re-enter password"]
    shows    = ["", "", "", "", "", "•", "•"]
    keys     = ["name", "email", "phone", "dob", "address", "pw", "pw2"]

    app.reg_entries = {}
    for i, (lbl_txt, ph, sh, key) in enumerate(zip(labels, pholders, shows, keys)):
        r = i * 2 + 2
        tk.Label(card, text=lbl_txt, bg=C["card"],
                 fg=C["gray"], font=F["small"]).grid(
            row=r, column=0, sticky="w", padx=10)
        e = tk.Entry(card, bg=C["panel"], fg=C["gray"],
                     insertbackground=C["teal"], relief="flat",
                     font=F["mono"], show=sh,
                     highlightthickness=1, highlightcolor=C["teal"],
                     highlightbackground=C["border"])
        e.insert(0, ph)
        e.grid(row=r+1, column=0, sticky="ew", padx=10, ipady=8, pady=(0, 2))
        app.reg_entries[key] = e

        def _fi(ev, en=e, p=ph):
            if en.get() == p: en.delete(0, "end"); en.config(fg=C["white"])
        def _fo(ev, en=e, p=ph):
            if not en.get(): en.insert(0, p); en.config(fg=C["gray"])
        e.bind("<FocusIn>",  _fi)
        e.bind("<FocusOut>", _fo)

    def do_register():
        vals = {}
        for k, p in zip(keys, pholders):
            v = app.reg_entries[k].get()
            vals[k] = "" if v == p else v

        if not Validator.not_empty(vals["name"], vals["email"],
                                   vals["phone"], vals["pw"]):
            messagebox.showerror("Validation", "Fill all required (*) fields."); return
        if not Validator.email(vals["email"]):
            messagebox.showerror("Validation", "Invalid email format."); return
        if not Validator.phone(vals["phone"]):
            messagebox.showerror("Validation", "Invalid phone number."); return
        if vals["dob"] and not Validator.date_format(vals["dob"]):
            messagebox.showerror("Validation", "DOB format must be YYYY-MM-DD."); return
        if not Validator.password(vals["pw"]):
            messagebox.showerror("Validation", "Password must be ≥ 6 characters."); return
        if vals["pw"] != vals["pw2"]:
            messagebox.showerror("Validation", "Passwords do not match."); return

        cust_id  = "SOFI" + ''.join(random.choices(string.digits, k=8))
        customer = Customer(cust_id, vals["name"], vals["email"],
                            vals["phone"], vals["address"], vals["dob"] or None)
        if not customer.validate():
            messagebox.showerror("Validation", "Customer data invalid."); return

        ph_hash = hashlib.sha256(vals["pw"].encode()).hexdigest()
        try:
            app.db.create("customers", {
                "cust_id":       cust_id,
                "full_name":     vals["name"],
                "email":         vals["email"],
                "phone":         vals["phone"],
                "address":       vals["address"],
                "dob":           vals["dob"] or None,
                "password_hash": ph_hash,
            })
            FileHandler.log_transaction(
                f"NEW CUSTOMER registered: {cust_id} ({vals['name']})")
            messagebox.showinfo("Success",
                f"Account created!\nCustomer ID: {cust_id}\n\nSave this for login.")
            app._build_login()
        except Error as e:
            messagebox.showerror("DB Error", str(e))

    tk.Button(card, text="CREATE MY ACCOUNT →", command=do_register,
              bg=C["teal"], fg=C["bg"], font=F["h1"], relief="flat",
              cursor="hand2", pady=11).grid(
        row=len(labels)*2+3, column=0, sticky="ew", padx=10, pady=(14, 4))
    tk.Button(card, text="← Back to Login", command=app._build_login,
              bg=C["card"], fg=C["teal"], font=F["body"],
              relief="flat", cursor="hand2").grid(
        row=len(labels)*2+4, column=0, pady=4)
