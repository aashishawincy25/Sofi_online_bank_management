import tkinter as tk
from tkinter import messagebox
from mysql.connector import Error
from config import C, F
from gui.widgets import W
from analytics.chart_engine import ChartEngine

#There is a package named analytics.
#Inside it, there is a module (Python file) chart_engine.py.
#From that module, you want to import the class ChartEngine.

from services.file_handler import FileHandler


def build_admin_dashboard(app):
    app._clear_root()
    app.root.title("SoFi Bank — Admin Panel")

    sidebar = tk.Frame(app.root, bg=C["panel"], width=230)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="⚙ ADMIN", bg=C["panel"],
             fg=C["gold"], font=("Consolas", 18, "bold")).pack(pady=20)
    tk.Frame(sidebar, bg=C["border"], height=1).pack(fill="x", padx=14)

    app.content = tk.Frame(app.root, bg=C["bg"])
    app.content.pack(side="right", fill="both", expand=True)

    nav = [
        ("📊  Dashboard",        app._admin_home),
        ("👥  All Customers",    app._admin_customers),
        ("🏦  All Accounts",     app._admin_accounts),
        ("📜  All Transactions", app._admin_transactions),
        ("🏛  Loan Management",  app._admin_loans),
        ("📈  Charts",           app._admin_charts),
        ("⬛  Logout",           app._logout),
    ]
    for txt, cmd in nav:
        is_logout = "Logout" in txt
        b = tk.Button(sidebar, text=txt, command=cmd,
                      bg=C["red"] if is_logout else C["panel"],
                      fg=C["white"], font=F["body"], relief="flat",
                      cursor="hand2", anchor="w", padx=18,
                      activebackground=C["hover"], activeforeground=C["white"])
        b.pack(fill="x", pady=1)
        if not is_logout:
            b.bind("<Enter>", lambda e, btn=b: btn.config(bg=C["hover"]))
            b.bind("<Leave>", lambda e, btn=b: btn.config(bg=C["panel"]))

    app._admin_home()


def admin_home(app):
    app._clear_content()
    f = app.content

    hdr = tk.Frame(f, bg=C["gold"], height=64)
    hdr.pack(fill="x")
    tk.Label(hdr, text="  ⚙  Admin Control Centre",
             bg=C["gold"], fg=C["bg"],
             font=("Consolas", 17, "bold")).pack(side="left", padx=18, pady=16)

    body = tk.Frame(f, bg=C["bg"])
    body.pack(fill="both", expand=True, padx=20, pady=18)
    body.columnconfigure((0, 1, 2, 3), weight=1)

    stat_q = [
        ("Total Customers",    "SELECT COUNT(*) AS c FROM customers",                    C["teal"]),
        ("Total Accounts",     "SELECT COUNT(*) AS c FROM accounts",                     C["green"]),
        ("Total Transactions", "SELECT COUNT(*) AS c FROM transactions",                 C["gold"]),
        ("Pending Loans",      "SELECT COUNT(*) AS c FROM loans WHERE status='Pending'", C["red"]),
    ]
    stats_dict = {}
    for col, (title, q, color) in enumerate(stat_q):
        rows = app.db.execute(q, fetch=True)
        val  = rows[0]["c"] if rows else 0
        stats_dict[title] = val
        c = tk.Frame(body, bg=C["card"],
                     highlightthickness=1, highlightbackground=color)
        c.grid(row=0, column=col, padx=8, pady=8, sticky="ew", ipady=18, ipadx=12)
        tk.Label(c, text=title, bg=C["card"], fg=C["gray"], font=F["small"]).pack(anchor="w", padx=12)
        tk.Label(c, text=str(val), bg=C["card"], fg=color,
                 font=("Consolas", 24, "bold")).pack(anchor="w", padx=12)

    chart_f = tk.Frame(body, bg=C["bg"])
    chart_f.grid(row=1, column=0, columnspan=4, sticky="ew", pady=10)
    W.embed_chart(chart_f, ChartEngine.admin_stats_bar(stats_dict), row=0, col=0)


def admin_customers(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=24, pady=18)
    f.columnconfigure(0, weight=1)

    W.section_lbl(f, "👥  All Customers", row=0, column=0)

    sf = tk.Frame(f, bg=C["bg"]); sf.grid(row=1, column=0, sticky="ew", pady=(0, 8))
    sf.columnconfigure(1, weight=1)
    tk.Label(sf, text="Search:", bg=C["bg"], fg=C["gray"],
             font=F["small"]).grid(row=0, column=0, padx=(0, 8))
    sv = tk.StringVar()
    tk.Entry(sf, textvariable=sv, bg=C["panel"], fg=C["white"],
             insertbackground=C["teal"], relief="flat", font=F["mono"],
             highlightthickness=1, highlightcolor=C["teal"],
             highlightbackground=C["border"]).grid(row=0, column=1, sticky="ew", ipady=6)

    cols = ("ID", "Cust ID", "Name", "Email", "Phone", "DOB", "Joined")
    tree = W.make_tree(f, cols, row=2, height=14)

    def load(term=""):
        for r in tree.get_children(): tree.delete(r)
        rows = app.db.execute(
            "SELECT * FROM customers WHERE full_name LIKE %s OR email LIKE %s OR cust_id LIKE %s ORDER BY id",
            (f"%{term}%", f"%{term}%", f"%{term}%"), fetch=True)
        for r in rows:
            tree.insert("", "end", values=(
                r["id"], r["cust_id"], r["full_name"],
                r["email"], r["phone"],
                str(r.get("dob", "—")), str(r["created_at"])[:10]))

    sv.trace("w", lambda *a: load(sv.get()))
    load()

    btn_f = tk.Frame(f, bg=C["bg"]); btn_f.grid(row=3, column=0, sticky="w", pady=8)

    def delete_customer():
        sel = tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a customer."); return
        cid = tree.item(sel[0])["values"][1]
        if not messagebox.askyesno("Confirm", f"Delete customer {cid}? Cannot undo."): return
        try:
            app.db.delete("customers", "cust_id=%s", (cid,))
            FileHandler.log_transaction(f"ADMIN DELETE CUSTOMER: {cid}")
            messagebox.showinfo("Deleted", "Customer deleted.")
            load()
        except Error as e:
            messagebox.showerror("Error", f"Cannot delete:\n{e}")

    tk.Button(btn_f, text="Delete Selected", command=delete_customer,
              bg=C["red"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left", padx=(0, 8))
    tk.Button(btn_f, text="📥 Export CSV",
              command=lambda: app._export_tree_to_csv(tree, cols, "Customers"),
              bg=C["purple"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left")


def admin_accounts(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=24, pady=18)
    f.columnconfigure(0, weight=1)

    W.section_lbl(f, "🏦  All Accounts", row=0, column=0)

    cols = ("Account No", "Customer ID", "Name", "Type", "Balance", "Status", "Opened")
    tree = W.make_tree(f, cols, row=1, height=14)

    rows = app.db.execute(
        """SELECT a.account_number, a.cust_id, c.full_name,
                  a.account_type, a.balance, a.status, a.created_at
           FROM accounts a JOIN customers c ON a.cust_id=c.cust_id
           ORDER BY a.created_at DESC""", fetch=True)
    for r in rows:
        tree.insert("", "end", values=(
            r["account_number"], r["cust_id"], r["full_name"],
            r["account_type"], f"₹{float(r['balance']):,.2f}",
            r["status"], str(r["created_at"])[:10]))

    btn_f = tk.Frame(f, bg=C["bg"]); btn_f.grid(row=2, column=0, sticky="w", pady=8)

    def toggle():
        sel = tree.selection()
        if not sel: messagebox.showwarning("Select", "Select an account."); return
        row = tree.item(sel[0])["values"]
        acc_no, cur = row[0], row[5]
        new = "Active" if cur != "Active" else "Frozen"
        app.db.update("accounts", {"status": new}, "account_number=%s", (acc_no,))
        FileHandler.log_transaction(f"ADMIN TOGGLE ACCOUNT: {acc_no} → {new}")
        messagebox.showinfo("Done", f"Account {acc_no} → {new}")
        admin_accounts(app)

    tk.Button(btn_f, text="Toggle Freeze/Activate", command=toggle,
              bg=C["gold"], fg=C["bg"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left", padx=(0, 8))
    tk.Button(btn_f, text="📥 Export CSV",
              command=lambda: app._export_tree_to_csv(tree, cols, "Accounts"),
              bg=C["purple"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left")


def admin_transactions(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=24, pady=18)
    f.columnconfigure(0, weight=1)

    W.section_lbl(f, "📜  All Transactions", row=0, column=0)

    cols = ("TXN ID", "Account", "Type", "Amount", "Balance After", "Description", "Date")
    tree = W.make_tree(f, cols, row=1, height=16)
    rows = app.db.execute(
        "SELECT * FROM transactions ORDER BY txn_date DESC LIMIT 500", fetch=True)
    for r in rows:
        tree.insert("", "end", values=(
            r["txn_id"], r["account_number"], r["txn_type"],
            f"₹{float(r['amount']):,.2f}", f"₹{float(r['balance_after']):,.2f}",
            r["description"] or "—", str(r["txn_date"])[:16]))
    if not rows:
        tree.insert("", "end", values=("—", "No transactions", "—", "—", "—", "—", "—"))

    btn_f = tk.Frame(f, bg=C["bg"]); btn_f.grid(row=2, column=0, sticky="w", pady=8)
    tk.Button(btn_f, text="📥 Export All CSV",
              command=lambda: app._export_tree_to_csv(tree, cols, "Transactions"),
              bg=C["purple"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left")


def admin_loans(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=24, pady=18)
    f.columnconfigure(0, weight=1)

    W.section_lbl(f, "🏛  Loan Management", row=0, column=0)

    cols = ("Loan ID", "Cust ID", "Type", "Principal", "Rate", "Tenure", "EMI", "Status", "Applied")
    tree = W.make_tree(f, cols, row=1, height=14)

    def load():
        for r in tree.get_children(): tree.delete(r)
        rows = app.db.execute("SELECT * FROM loans ORDER BY applied_at DESC", fetch=True)
        for r in rows:
            tree.insert("", "end", values=(
                r["loan_id"], r["cust_id"], r["loan_type"],
                f"₹{float(r['principal']):,.2f}",
                f"{r['interest_rate']}%", r["tenure_months"],
                f"₹{float(r['emi'] or 0):,.2f}",
                r["status"], str(r["applied_at"])[:10]))

    load()

    btn_f = tk.Frame(f, bg=C["bg"]); btn_f.grid(row=2, column=0, sticky="w", pady=8)

    def update_loan(status):
        sel = tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a loan."); return
        lid = tree.item(sel[0])["values"][0]
        app.db.update("loans", {"status": status}, "loan_id=%s", (lid,))
        FileHandler.log_transaction(f"ADMIN LOAN UPDATE: {lid} → {status}")
        messagebox.showinfo("Updated", f"Loan {lid} → {status}")
        load()

    for txt, st, color in [
        ("✓ Approve", "Approved", C["green"]),
        ("✗ Reject",  "Rejected", C["red"]),
        ("○ Close",   "Closed",   C["gray"]),
    ]:
        tk.Button(btn_f, text=txt, command=lambda s=st: update_loan(s),
                  bg=color, fg=C["white"], font=F["body"],
                  relief="flat", cursor="hand2",
                  pady=6, padx=14).pack(side="left", padx=(0, 8))
    tk.Button(btn_f, text="📥 Export CSV",
              command=lambda: app._export_tree_to_csv(tree, cols, "Loans"),
              bg=C["purple"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left")


def admin_charts(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=20, pady=16)
    f.columnconfigure((0, 1), weight=1)

    W.section_lbl(f, "📈  System Analytics", row=0, column=0, columnspan=2)

    all_txns  = app.db.execute("SELECT * FROM transactions ORDER BY txn_date", fetch=True)
    all_loans = app.db.execute("SELECT * FROM loans", fetch=True)
    all_accts = app.db.execute("SELECT * FROM accounts", fetch=True)

    chart_f1 = tk.Frame(f, bg=C["bg"])
    chart_f1.grid(row=1, column=0, columnspan=2, sticky="ew", pady=4)
    chart_f1.columnconfigure((0, 1), weight=1)
    W.embed_chart(chart_f1, ChartEngine.monthly_flow(all_txns),      row=0, col=0)
    W.embed_chart(chart_f1, ChartEngine.txn_type_bar(all_txns),      row=0, col=1)

    chart_f2 = tk.Frame(f, bg=C["bg"])
    chart_f2.grid(row=2, column=0, columnspan=2, sticky="ew", pady=4)
    chart_f2.columnconfigure((0, 1), weight=1)
    W.embed_chart(chart_f2, ChartEngine.loan_status_donut(all_loans), row=0, col=0)
    W.embed_chart(chart_f2, ChartEngine.balance_pie(all_accts),       row=0, col=1)
