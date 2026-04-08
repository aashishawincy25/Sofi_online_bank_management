import tkinter as tk
from config import C, F
from gui.widgets import W
from analytics.chart_engine import ChartEngine


def show_analytics(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=20, pady=16)
    f.columnconfigure((0, 1), weight=1)
    f.rowconfigure((1, 3), weight=1)

    W.section_lbl(f, "📊  Analytics & Insights", row=0, column=0, columnspan=2)

    txns = app.db.execute(
        """SELECT t.* FROM transactions t
           JOIN accounts a ON t.account_number=a.account_number
           WHERE a.cust_id=%s ORDER BY t.txn_date""",
        (app.current_user["cust_id"],), fetch=True)
    accts = app.db.read("accounts", "cust_id=%s AND status='Active'",
                        (app.current_user["cust_id"],))

    chart_panel = tk.Frame(f, bg=C["bg"])
    chart_panel.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=4)
    chart_panel.columnconfigure((0, 1), weight=1)
    W.embed_chart(chart_panel, ChartEngine.transaction_line(txns), row=0, col=0)
    W.embed_chart(chart_panel, ChartEngine.txn_type_bar(txns),    row=0, col=1)

    chart_panel2 = tk.Frame(f, bg=C["bg"])
    chart_panel2.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=4)
    chart_panel2.columnconfigure((0, 1), weight=1)
    W.embed_chart(chart_panel2, ChartEngine.monthly_flow(txns),  row=0, col=0)
    W.embed_chart(chart_panel2, ChartEngine.balance_pie(accts),  row=0, col=1)

    # Summary stats bar
    stats_frame = tk.Frame(f, bg=C["card"],
                           highlightthickness=1, highlightbackground=C["border"])
    stats_frame.grid(row=3, column=0, columnspan=2,
                     sticky="ew", padx=0, pady=8, ipady=10)
    stats_frame.columnconfigure((0, 1, 2, 3), weight=1)

    deposits    = sum(float(t["amount"]) for t in txns if t["txn_type"] == "Deposit")
    withdrawals = sum(float(t["amount"]) for t in txns if t["txn_type"] == "Withdrawal")
    transfers   = sum(float(t["amount"]) for t in txns if t["txn_type"] == "Transfer")

    for col, (title, val, color) in enumerate([
        ("Total Deposited",     f"₹{deposits:,.2f}",    C["green"]),
        ("Total Withdrawn",     f"₹{withdrawals:,.2f}", C["red"]),
        ("Total Transferred",   f"₹{transfers:,.2f}",   C["teal"]),
        ("No. of Transactions", str(len(txns)),          C["gold"]),
    ]):
        tk.Label(stats_frame, text=title, bg=C["card"],
                 fg=C["gray"], font=F["small"]).grid(
            row=0, column=col, padx=16, pady=(8, 2), sticky="w")
        tk.Label(stats_frame, text=val, bg=C["card"],
                 fg=color, font=("Consolas", 16, "bold")).grid(
            row=1, column=col, padx=16, pady=(0, 8), sticky="w")
