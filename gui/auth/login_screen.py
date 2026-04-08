import tkinter as tk
from tkinter import messagebox
import hashlib
from config import C, F
from services.file_handler import FileHandler
from services.validator import Validator


def build_login(app):
    """Render the login screen on app.root."""
    app._clear_root()
    app.root.title("SoFi Bank — Login")

    bg = tk.Frame(app.root, bg=C["bg"])
    bg.place(relx=.5, rely=.5, anchor="center")

    card = tk.Frame(bg, bg=C["card"],
                    highlightthickness=1, highlightbackground=C["teal"])
    card.pack(padx=20, pady=20, ipadx=50, ipady=34)

    tk.Label(card, text="SoFi ✦", bg=C["card"], fg=C["teal"],
             font=("Consolas", 30, "bold")).pack(pady=(0, 2))
    tk.Label(card, text="BANKING MANAGEMENT SYSTEM",
             bg=C["card"], fg=C["gray"], font=F["small"]).pack()
    tk.Frame(card, bg=C["teal"], height=2, width=320).pack(pady=10)

    form = tk.Frame(card, bg=C["card"]); form.pack(fill="x", padx=10)
    form.columnconfigure(0, weight=1)

    tk.Label(form, text="Customer ID", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=0, column=0, sticky="w")
    app.login_id = tk.Entry(form, bg=C["panel"], fg=C["white"],
                              insertbackground=C["teal"], relief="flat",
                              font=F["mono"],
                              highlightthickness=1, highlightcolor=C["teal"],
                              highlightbackground=C["border"])
    app.login_id.grid(row=1, column=0, sticky="ew", ipady=9, pady=(0, 10))

    tk.Label(form, text="Password", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=2, column=0, sticky="w")
    app.login_pw = tk.Entry(form, bg=C["panel"], fg=C["white"],
                              insertbackground=C["teal"], relief="flat",
                              font=F["mono"], show="•",
                              highlightthickness=1, highlightcolor=C["teal"],
                              highlightbackground=C["border"])
    app.login_pw.grid(row=3, column=0, sticky="ew", ipady=9, pady=(0, 16))

    app.login_id.bind("<Return>", lambda e: app.login_pw.focus())
    app.login_pw.bind("<Return>", lambda e: do_login(app))

    tk.Button(form, text="LOG IN →", command=lambda: do_login(app),
              bg=C["teal"], fg=C["bg"], font=F["h1"],
              relief="flat", cursor="hand2", pady=11).grid(
        row=4, column=0, sticky="ew")

    tk.Frame(card, bg=C["border"], height=1, width=320).pack(pady=10)
    tk.Button(card, text="New Customer? Register Here",
              command=app._build_register,
              bg=C["card"], fg=C["teal"],
              font=F["body"], relief="flat", cursor="hand2").pack()

    tk.Button(app.root, text="⚙ Admin",
              command=app._admin_login,
              bg=C["bg"], fg=C["gray"],
              font=F["small"], relief="flat", cursor="hand2").place(
        relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)


def do_login(app):
    cid = app.login_id.get().strip()
    pw  = app.login_pw.get()
    if not cid or not pw:
        messagebox.showerror("Login", "Enter Customer ID and password."); return
    ph   = hashlib.sha256(pw.encode()).hexdigest()
    rows = app.db.read("customers", "cust_id=%s AND password_hash=%s", (cid, ph))
    if rows:
        app.current_user = rows[0]
        FileHandler.log_transaction(f"LOGIN: {cid}")
        app._build_dashboard()
    else:
        messagebox.showerror("Login", "Invalid Customer ID or password.")


def admin_login(app):
    win = tk.Toplevel(app.root)
    win.title("Admin Access")
    win.geometry("380x300")
    win.configure(bg=C["card"])
    win.grab_set()

    tk.Label(win, text="⚙  ADMIN ACCESS", bg=C["card"],
             fg=C["gold"], font=F["title"]).pack(pady=18)
    fr = tk.Frame(win, bg=C["card"]); fr.pack(padx=32, fill="x")
    fr.columnconfigure(0, weight=1)

    tk.Label(fr, text="Admin Password", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=0, column=0, sticky="w")
    pw = tk.Entry(fr, show="•", bg=C["panel"], fg=C["white"],
                  insertbackground=C["teal"], relief="flat", font=F["mono"],
                  highlightthickness=1, highlightcolor=C["gold"],
                  highlightbackground=C["border"])
    pw.grid(row=1, column=0, sticky="ew", ipady=9, pady=(0, 14))

    def check():
        if pw.get() == "admin123":
            win.destroy()
            app.current_user = {"cust_id": "ADMIN", "full_name": "System Admin",
                                 "role": "admin"}
            app._build_admin_dashboard()
        else:
            messagebox.showerror("Access Denied",
                "Wrong password.\n(Default: admin123)", parent=win)

    pw.bind("<Return>", lambda e: check())
    tk.Button(fr, text="ENTER →", command=check,
              bg=C["gold"], fg=C["bg"],
              font=F["h1"], relief="flat", cursor="hand2", pady=9).grid(
        row=2, column=0, sticky="ew")
