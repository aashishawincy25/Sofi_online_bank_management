import tkinter as tk
from tkinter import filedialog, messagebox
from config import C, F
from gui.widgets import W
from analytics.chart_engine import ChartEngine
from services.file_handler import FileHandler
from services.validator import Validator
from core.bank_account import BankAccount, SavingsAccount, CheckingAccount
from mysql.connector import Error


def show_accounts(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=24, pady=18)
    f.columnconfigure(0, weight=1)

    W.section_lbl(f, "🏦  My Accounts", row=0, column=0)

    accts = app.db.read("accounts", "cust_id=%s",
                        (app.current_user["cust_id"],))

    if accts:
        chart_frame = tk.Frame(f, bg=C["bg"])
        chart_frame.grid(row=1, column=0, sticky="w", pady=(0, 8))
        W.embed_chart(chart_frame, ChartEngine.balance_pie(accts), row=0, col=0)

    if not accts:
        tk.Label(f, text="No accounts found. Open one from the sidebar.",
                 bg=C["bg"], fg=C["gray"], font=F["body"]).grid(row=1, column=0)
        return

    cols = ("Account Number", "Type", "Balance", "Status", "Opened")
    tree = W.make_tree(f, cols, row=2, height=max(6, len(accts)))
    for a in accts:
        tree.insert("", "end", values=(
            a["account_number"], a["account_type"],
            f"₹{float(a['balance']):,.2f}",
            a["status"], str(a["created_at"])[:10]))

    btn_frame = tk.Frame(f, bg=C["bg"])
    btn_frame.grid(row=3, column=0, sticky="w", pady=8)

    def _get_selected():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an account first.")
            return None, None
        row_vals = tree.item(sel[0])["values"]
        acc_no   = str(row_vals[0])
        bal_str  = str(row_vals[2]).replace("₹", "").replace(",", "").strip()
        try:
            bal = float(bal_str)
        except ValueError:
            bal = 0.0
        return acc_no, bal

    def close_account():
        acc_no, bal = _get_selected()
        if acc_no is None: return
        row_vals = tree.item(tree.selection()[0])["values"]
        status   = str(row_vals[3])
        if status == "Inactive":
            messagebox.showinfo("Already Closed", f"Account {acc_no} is already closed.")
            return
        if bal > 0:
            messagebox.showerror("Cannot Close",
                f"Balance ₹{bal:,.2f} remaining.\nPlease withdraw all funds first.")
            return
        if messagebox.askyesno("Confirm Close",
                f"Close account {acc_no}?\nThis marks it Inactive."):
            app.db.update("accounts", {"status": "Inactive"},
                          "account_number=%s", (acc_no,))
            FileHandler.log_transaction(
                f"ACCOUNT CLOSED: {acc_no} by {app.current_user['cust_id']}")
            messagebox.showinfo("Done", f"Account {acc_no} has been closed.")
            show_accounts(app)

    def delete_account():
        acc_no, bal = _get_selected()
        if acc_no is None: return
        if bal > 0:
            messagebox.showerror("Cannot Delete",
                f"Balance ₹{bal:,.2f} remaining.\nWithdraw all funds before deleting.")
            return
        if not messagebox.askyesno("⚠ Confirm DELETE",
                f"Permanently DELETE account {acc_no}?\n\n"
                f"This will also delete all its transactions.\nThis CANNOT be undone!"):
            return
        try:
            app.db.delete("transactions", "account_number=%s", (acc_no,))
            app.db.delete("accounts",     "account_number=%s", (acc_no,))
            FileHandler.log_transaction(
                f"ACCOUNT DELETED: {acc_no} by {app.current_user['cust_id']}")
            messagebox.showinfo("Deleted", f"Account {acc_no} permanently deleted.")
            show_accounts(app)
        except Exception as ex:
            messagebox.showerror("DB Error", f"Could not delete:\n{ex}")

    def export_accounts():
        rows = [tree.item(r)["values"] for r in tree.get_children()]
        data = [dict(zip(cols, r)) for r in rows]
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Export Accounts as CSV")
        if path:
            FileHandler.export_to_csv(data, list(cols), path)
            messagebox.showinfo("Exported", f"Accounts exported:\n{path}")

    for txt, cmd, color in [
        ("🔒 Close Account",  close_account,   C["orange"]),
        ("🗑 Delete Account", delete_account,  C["red"]),
        ("📥 Export CSV",     export_accounts, C["purple"]),
    ]:
        tk.Button(btn_frame, text=txt, command=cmd,
                  bg=color, fg=C["white"], font=F["body"],
                  relief="flat", cursor="hand2",
                  pady=6, padx=14).pack(side="left", padx=(0, 8))


def show_open_account(app):
    app._clear_content()
    card = app._make_card("➕  Open New Account", 500)

    tk.Label(card, text="Account Type", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=2, column=0, sticky="w", padx=12)
    acc_type = W.combo(card, ["Savings", "Checking", "Fixed Deposit"],
                       row=3, column=0, padx=12)

    tk.Label(card, text="Initial Deposit (₹)", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=4, column=0, sticky="w", padx=12)
    init_dep = W.entry(card, "e.g. 1000.00", row=5, column=0, padx=12)

    def open_acct():
        t   = acc_type.get()
        dep = init_dep.get().strip()
        if dep == "e.g. 1000.00": dep = ""
        if not Validator.amount(dep):
            messagebox.showerror("Validation", "Enter a valid deposit > 0."); return
        acc_no = app._acc_no()
        amount = float(dep)

        if t == "Savings":
            acct_obj = SavingsAccount(acc_no, app.current_user["full_name"], t, amount)
        elif t == "Checking":
            acct_obj = CheckingAccount(acc_no, app.current_user["full_name"], t, amount)
        else:
            acct_obj = BankAccount(acc_no, app.current_user["full_name"], t, amount)

        if not acct_obj.validate():
            messagebox.showerror("Validation", "Account data invalid."); return

        try:
            app.db.create("accounts", {
                "account_number": acc_no,
                "cust_id":        app.current_user["cust_id"],
                "account_type":   t,
                "balance":        amount,
            })
            app.db.create("transactions", {
                "txn_id":         app._txn_id(),
                "account_number": acc_no,
                "txn_type":       "Deposit",
                "amount":         amount,
                "balance_after":  amount,
                "description":    "Initial deposit",
            })
            FileHandler.log_transaction(
                f"ACCOUNT OPENED: {acc_no} ({t}) balance=₹{amount:.2f} "
                f"by {app.current_user['cust_id']}")
            messagebox.showinfo("Success",
                f"Account opened!\nNo: {acc_no}\nType: {t}\nBalance: ₹{amount:,.2f}")
            show_accounts(app)
        except Error as e:
            messagebox.showerror("DB Error", str(e))

    W.btn(card, "OPEN ACCOUNT →", open_acct, row=6, column=0, padx=12)
