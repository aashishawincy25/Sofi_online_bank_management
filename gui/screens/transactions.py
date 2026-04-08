import tkinter as tk
from tkinter import filedialog, messagebox
from config import C, F
from gui.widgets import W
from services.validator import Validator
from services.file_handler import FileHandler


def show_deposit(app):
    app._clear_content()
    card = app._make_card("💰  Deposit Funds", 520)

    accts = app.db.read(
        "accounts", "cust_id=%s AND status='Active'",
        (app.current_user["cust_id"],),
        cols="account_number,account_type,balance")
    if not accts:
        tk.Label(card, text="No active accounts.",
                 bg=C["card"], fg=C["gray"],
                 font=F["body"]).grid(row=2, column=0, padx=12)
        return
    acc_opts = [f"{a['account_number']} ({a['account_type']}) — ₹{float(a['balance']):,.2f}"
                for a in accts]

    tk.Label(card, text="Select Account", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=2, column=0, sticky="w", padx=12)
    sel = W.combo(card, acc_opts, row=3, column=0, padx=12)

    tk.Label(card, text="Amount (₹)", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=4, column=0, sticky="w", padx=12)
    amt = W.entry(card, "e.g. 500.00", row=5, column=0, padx=12)

    tk.Label(card, text="Description (optional)", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=6, column=0, sticky="w", padx=12)
    desc = W.entry(card, "e.g. Salary credit", row=7, column=0, padx=12)

    result = tk.Label(card, text="", bg=C["card"], fg=C["green"], font=F["h2"])
    result.grid(row=9, column=0, padx=12)

    def do_deposit():
        if not sel.get(): messagebox.showerror("Validation", "Select account."); return
        acc_no = sel.get().split(" ")[0]
        a_str  = amt.get()
        if a_str == "e.g. 500.00": a_str = ""
        if not Validator.amount(a_str):
            messagebox.showerror("Validation", "Enter valid amount > 0."); return
        amount  = float(a_str)
        rows    = app.db.read("accounts", "account_number=%s", (acc_no,))
        new_bal = float(rows[0]["balance"]) + amount
        app.db.update("accounts", {"balance": new_bal}, "account_number=%s", (acc_no,))
        d = desc.get()
        if d == "e.g. Salary credit": d = "Deposit"
        app.db.create("transactions", {
            "txn_id":         app._txn_id(),
            "account_number": acc_no,
            "txn_type":       "Deposit",
            "amount":         amount,
            "balance_after":  new_bal,
            "description":    d or "Deposit",
        })
        FileHandler.log_transaction(
            f"DEPOSIT: ₹{amount:.2f} → {acc_no} | New bal=₹{new_bal:.2f}")
        result.config(text=f"✓  ₹{amount:,.2f} deposited. New balance: ₹{new_bal:,.2f}")
        amt.delete(0, "end"); desc.delete(0, "end")

    W.btn(card, "DEPOSIT →", do_deposit, color=C["green"], row=8, column=0, padx=12)


def show_withdraw(app):
    app._clear_content()
    card = app._make_card("💸  Withdraw Funds", 520)

    accts = app.db.read(
        "accounts", "cust_id=%s AND status='Active'",
        (app.current_user["cust_id"],),
        cols="account_number,account_type,balance")
    if not accts:
        tk.Label(card, text="No active accounts.",
                 bg=C["card"], fg=C["gray"],
                 font=F["body"]).grid(row=2, column=0, padx=12)
        return
    acc_opts = [f"{a['account_number']} ({a['account_type']}) — ₹{float(a['balance']):,.2f}"
                for a in accts]

    tk.Label(card, text="Select Account", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=2, column=0, sticky="w", padx=12)
    sel = W.combo(card, acc_opts, row=3, column=0, padx=12)

    tk.Label(card, text="Amount (₹)", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=4, column=0, sticky="w", padx=12)
    amt = W.entry(card, "e.g. 200.00", row=5, column=0, padx=12)

    result = tk.Label(card, text="", bg=C["card"], fg=C["gold"], font=F["h2"])
    result.grid(row=8, column=0, padx=12)

    def do_withdraw():
        if not sel.get(): messagebox.showerror("Validation", "Select account."); return
        acc_no = sel.get().split(" ")[0]
        a_str  = amt.get()
        if a_str == "e.g. 200.00": a_str = ""
        if not Validator.amount(a_str):
            messagebox.showerror("Validation", "Enter valid amount."); return
        amount  = float(a_str)
        rows    = app.db.read("accounts", "account_number=%s", (acc_no,))
        curr    = float(rows[0]["balance"])
        if amount > curr:
            messagebox.showerror("Insufficient",
                f"Balance: ₹{curr:,.2f}\nRequested: ₹{amount:,.2f}"); return
        new_bal = curr - amount
        app.db.update("accounts", {"balance": new_bal}, "account_number=%s", (acc_no,))
        app.db.create("transactions", {
            "txn_id":         app._txn_id(),
            "account_number": acc_no,
            "txn_type":       "Withdrawal",
            "amount":         amount,
            "balance_after":  new_bal,
            "description":    "Withdrawal",
        })
        FileHandler.log_transaction(
            f"WITHDRAWAL: ₹{amount:.2f} ← {acc_no} | New bal=₹{new_bal:.2f}")
        result.config(text=f"✓  ₹{amount:,.2f} withdrawn. New balance: ₹{new_bal:,.2f}")
        amt.delete(0, "end")

    W.btn(card, "WITHDRAW →", do_withdraw, color=C["gold"], row=7, column=0, padx=12)


def show_transfer(app):
    app._clear_content()
    card = app._make_card("🔄  Transfer Funds", 520)

    accts = app.db.read(
        "accounts", "cust_id=%s AND status='Active'",
        (app.current_user["cust_id"],),
        cols="account_number,balance")
    if not accts:
        tk.Label(card, text="No active accounts.",
                 bg=C["card"], fg=C["gray"],
                 font=F["body"]).grid(row=2, column=0, padx=12)
        return
    acc_opts = [f"{a['account_number']} — ₹{float(a['balance']):,.2f}" for a in accts]

    tk.Label(card, text="From Account", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=2, column=0, sticky="w", padx=12)
    from_cb = W.combo(card, acc_opts, row=3, column=0, padx=12)

    tk.Label(card, text="To Account Number", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=4, column=0, sticky="w", padx=12)
    to_acc = W.entry(card, "Destination account no.", row=5, column=0, padx=12)

    tk.Label(card, text="Amount (₹)", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=6, column=0, sticky="w", padx=12)
    amt = W.entry(card, "e.g. 150.00", row=7, column=0, padx=12)

    result = tk.Label(card, text="", bg=C["card"], fg=C["teal"], font=F["h2"])
    result.grid(row=9, column=0, padx=12)

    def do_transfer():
        if not from_cb.get(): messagebox.showerror("Validation", "Select source."); return
        from_no = from_cb.get().split(" ")[0]
        to_no   = to_acc.get().strip()
        if to_no == "Destination account no.": to_no = ""
        if not to_no:
            messagebox.showerror("Validation", "Enter destination account number."); return
        if from_no == to_no:
            messagebox.showerror("Validation", "Cannot transfer to same account."); return
        a_str = amt.get().strip()
        if a_str == "e.g. 150.00": a_str = ""
        if not Validator.amount(a_str):
            messagebox.showerror("Validation", "Enter a valid amount."); return
        amount  = float(a_str)
        dest    = app.db.read("accounts", "account_number=%s AND status='Active'", (to_no,))
        if not dest:
            messagebox.showerror("Not Found", "Destination account not found or inactive."); return
        src     = app.db.read("accounts", "account_number=%s", (from_no,))
        src_bal = float(src[0]["balance"])
        if amount > src_bal:
            messagebox.showerror("Insufficient",
                f"Insufficient funds.\nAvailable: ₹{src_bal:,.2f}"); return
        new_src = src_bal - amount
        new_dst = float(dest[0]["balance"]) + amount
        app.db.update("accounts", {"balance": new_src}, "account_number=%s", (from_no,))
        app.db.update("accounts", {"balance": new_dst}, "account_number=%s", (to_no,))
        for acc, bal, note in [
            (from_no, new_src, "Transfer out"),
            (to_no,   new_dst, "Transfer in"),
        ]:
            app.db.create("transactions", {
                "txn_id":         app._txn_id(),
                "account_number": acc,
                "txn_type":       "Transfer",
                "amount":         amount,
                "balance_after":  bal,
                "description":    note,
            })
        FileHandler.log_transaction(
            f"TRANSFER: ₹{amount:.2f} from {from_no} → {to_no}")
        result.config(text=f"✓  ₹{amount:,.2f} transferred to {to_no}")
        to_acc.delete(0, "end"); amt.delete(0, "end")

    W.btn(card, "TRANSFER →", do_transfer, row=8, column=0, padx=12)


def show_transactions(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=24, pady=18)
    f.columnconfigure(0, weight=1)
    f.rowconfigure(1, weight=1)

    W.section_lbl(f, "📜  Transaction History", row=0, column=0)

    txns = app.db.execute(
        """SELECT t.txn_id, t.account_number, t.txn_type,
                  t.amount, t.balance_after, t.description, t.txn_date
           FROM transactions t
           JOIN accounts a ON t.account_number=a.account_number
           WHERE a.cust_id=%s ORDER BY t.txn_date DESC""",
        (app.current_user["cust_id"],), fetch=True)

    cols = ("TXN ID", "Account", "Type", "Amount", "Balance After", "Description", "Date")
    tree = W.make_tree(f, cols, row=1, height=20)
    for t in txns:
        tree.insert("", "end", values=(
            t["txn_id"], t["account_number"], t["txn_type"],
            f"₹{float(t['amount']):,.2f}",
            f"₹{float(t['balance_after']):,.2f}",
            t["description"] or "—",
            str(t["txn_date"])[:16]))
    if not txns:
        tree.insert("", "end", values=("—", "No transactions", "—", "—", "—", "—", "—"))

    btn_frame = tk.Frame(f, bg=C["bg"])
    btn_frame.grid(row=2, column=0, sticky="w", pady=8)

    def export_csv():
        app._export_tree_to_csv(tree, cols, "Transactions")

    def export_statement():
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All", "*.*")],
            title="Save Account Statement")
        if path:
            if FileHandler.generate_statement(txns, app.current_user["full_name"], path):
                messagebox.showinfo("Saved", f"Statement saved:\n{path}")

    tk.Button(btn_frame, text="📥 Export CSV", command=export_csv,
              bg=C["purple"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left", padx=(0, 8))
    tk.Button(btn_frame, text="📄 Export Statement (.txt)", command=export_statement,
              bg=C["teal2"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left")
