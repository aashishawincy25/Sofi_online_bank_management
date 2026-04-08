import tkinter as tk
import datetime
from config import C, F
from gui.widgets import W
from analytics.chart_engine import ChartEngine
#There is a package named analytics.
#Inside it, there is a module (Python file) chart_engine.py.
#From that module, you want to import the class ChartEngine.

def build_dashboard(app):
    """Build the customer dashboard with sidebar nav."""
    app._clear_root()
    app.root.title(f"SoFi — {app.current_user['full_name']}")

    sidebar = tk.Frame(app.root, bg=C["panel"], width=230)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="SoFi ✦", bg=C["panel"], fg=C["teal"],
             font=("Consolas", 22, "bold")).pack(pady=(22, 2))
    tk.Label(sidebar, text=app.current_user["full_name"],
             bg=C["panel"], fg=C["white"], font=F["h2"], wraplength=190).pack()
    tk.Label(sidebar, text=app.current_user["cust_id"],
             bg=C["panel"], fg=C["gray"], font=F["small"]).pack(pady=(0, 14))
    tk.Frame(sidebar, bg=C["border"], height=1).pack(fill="x", padx=14)

    app.content = tk.Frame(app.root, bg=C["bg"])
    app.content.pack(side="right", fill="both", expand=True)

    nav = [
        ("🏠  Dashboard",        app._show_home),
        ("🏦  My Accounts",      app._show_accounts),
        ("➕  Open Account",     app._show_open_account),
        ("💰  Deposit",          app._show_deposit),
        ("💸  Withdraw",         app._show_withdraw),
        ("🔄  Transfer",         app._show_transfer),
        ("📜  Transactions",     app._show_transactions),
        ("📊  Analytics",        app._show_analytics),
        ("🏛  Apply for Loan",   app._show_loan_apply),
        ("📋  My Loans",         app._show_my_loans),
        ("👤  My Profile",       app._show_profile),
        ("🔑  Change Password",  app._show_change_pw),
        ("⬛  Logout",           app._logout),
    ]
    for txt, cmd in nav:
        is_logout = "Logout" in txt
        b = tk.Button(sidebar, text=txt, command=cmd,
                      bg=C["red"] if is_logout else C["panel"],
                      fg=C["white"], font=F["body"],
                      relief="flat", cursor="hand2",
                      anchor="w", padx=18,
                      activebackground=C["hover"],
                      activeforeground=C["white"])
        b.pack(fill="x", pady=1)
        if not is_logout:
            b.bind("<Enter>", lambda e, btn=b: btn.config(bg=C["hover"]))
            b.bind("<Leave>", lambda e, btn=b: btn.config(bg=C["panel"]))

    app._show_home()


def show_home(app):
    """Customer home / summary screen."""
    app._clear_content()
    f = app.content

    hdr = tk.Frame(f, bg=C["teal"], height=64)
    hdr.pack(fill="x")
    tk.Label(hdr, text=f"  Welcome back, {app.current_user['full_name'].split()[0]}! ✦",
             bg=C["teal"], fg=C["bg"], font=("Consolas", 17, "bold")).pack(
        side="left", padx=18, pady=16)
    tk.Label(hdr, text=datetime.datetime.now().strftime("  %a, %d %b %Y  %H:%M"),
             bg=C["teal"], fg=C["bg"], font=F["body"]).pack(side="right", padx=18)

    body = tk.Frame(f, bg=C["bg"])
    body.pack(fill="both", expand=True, padx=20, pady=18)
    body.columnconfigure((0, 1, 2), weight=1)
    body.rowconfigure(2, weight=1)

    accts = app.db.read("accounts", "cust_id=%s AND status='Active'",
                        (app.current_user["cust_id"],))
    total = sum(float(a["balance"]) for a in accts)

    txns = app.db.execute(
        """SELECT t.* FROM transactions t
           JOIN accounts a ON t.account_number=a.account_number
           WHERE a.cust_id=%s ORDER BY t.txn_date DESC LIMIT 6""",
        (app.current_user["cust_id"],), fetch=True)

    loans = app.db.read("loans", "cust_id=%s AND status='Approved'",
                        (app.current_user["cust_id"],))

    def stat_card(col, title, value, sub, color):
        c = tk.Frame(body, bg=C["card"],
                     highlightthickness=1, highlightbackground=color)
        c.grid(row=0, column=col, padx=8, pady=8, sticky="ew", ipady=14, ipadx=12)
        tk.Label(c, text=title, bg=C["card"], fg=C["gray"], font=F["small"]).pack(anchor="w", padx=12)
        tk.Label(c, text=value, bg=C["card"], fg=color,
                 font=("Consolas", 20, "bold")).pack(anchor="w", padx=12)
        tk.Label(c, text=sub,   bg=C["card"], fg=C["dim"],  font=F["small"]).pack(anchor="w", padx=12)

    stat_card(0, "Total Balance",       f"₹{total:,.2f}",
              f"{len(accts)} active account(s)", C["teal"])
    stat_card(1, "Active Loans",        str(len(loans)), "approved",         C["gold"])
    stat_card(2, "Recent Transactions", str(len(txns)),  "last transactions", C["green"])

    charts_frame = tk.Frame(body, bg=C["bg"])
    charts_frame.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(8, 0))
    charts_frame.columnconfigure((0, 1), weight=1)

    all_txns = app.db.execute(
        """SELECT t.* FROM transactions t
           JOIN accounts a ON t.account_number=a.account_number
           WHERE a.cust_id=%s ORDER BY t.txn_date""",
        (app.current_user["cust_id"],), fetch=True)

    W.embed_chart(charts_frame, ChartEngine.transaction_line(all_txns), row=0, col=0)
    W.embed_chart(charts_frame, ChartEngine.txn_type_bar(all_txns),    row=0, col=1)

    tk.Label(body, text="Recent Transactions",
             bg=C["bg"], fg=C["teal"], font=F["h1"]).grid(
        row=2, column=0, columnspan=3, sticky="w", pady=(14, 5))

    cols = ("Date", "Account", "Type", "Amount", "Balance After")
    tree = W.make_tree(body, cols, row=3, height=6)
    tree.grid(row=3, column=0, columnspan=3, sticky="ew")
    for t in txns:
        tree.insert("", "end", values=(
            str(t["txn_date"])[:16], t["account_number"],
            t["txn_type"], f"₹{float(t['amount']):,.2f}",
            f"₹{float(t['balance_after']):,.2f}"))
    if not txns:
        tree.insert("", "end", values=("—", "No transactions yet", "—", "—", "—"))
