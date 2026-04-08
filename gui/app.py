import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import random, string

from config import C, F
from services.database_manager import DatabaseManager
from services.file_handler import FileHandler
from gui.widgets import W

# Auth
from gui.auth.login_screen  import build_login, admin_login
from gui.auth.register_screen import build_register

# Dashboards
from gui.dashboard.user_dashboard  import build_dashboard, show_home
from gui.dashboard.admin_dashboard import (
    build_admin_dashboard, admin_home, admin_customers,
    admin_accounts, admin_transactions, admin_loans, admin_charts
)

# Screens
from gui.screens.accounts     import show_accounts, show_open_account
from gui.screens.transactions import (show_deposit, show_withdraw,
                                      show_transfer, show_transactions)
from gui.screens.analytics    import show_analytics
from gui.screens.loans        import show_loan_apply, show_my_loans
from gui.screens.profile      import show_profile, show_change_pw, show_log_viewer


class BankingApp:
    """CO3 — Main application class orchestrating all modules."""

    def __init__(self):
        self.db           = DatabaseManager()
        self.current_user = None

        self.root = tk.Tk()
        self.root.title("SoFi Banking System")
        self.root.geometry("1360x820")
        self.root.configure(bg=C["bg"])
        self.root.resizable(True, True)
        self.root.minsize(900, 600)

        W.style_treeview()
        self._build_login()
        self.root.mainloop()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _clear_root(self):
        for w in self.root.winfo_children(): w.destroy()

    def _clear_content(self):
        if hasattr(self, "content"):
            for w in self.content.winfo_children(): w.destroy()

    def _make_card(self, title: str, width=500) -> tk.Frame:
        outer = tk.Frame(self.content, bg=C["bg"])
        outer.pack(fill="both", expand=True, padx=40, pady=24)
        card = tk.Frame(outer, bg=C["card"],
                        highlightthickness=1, highlightbackground=C["teal"])
        card.pack(anchor="nw", ipadx=24, ipady=18)
        card.columnconfigure(0, weight=1)
        card.configure(width=width)
        tk.Label(card, text=title, bg=C["card"], fg=C["teal"],
                 font=F["h1"]).grid(row=0, column=0, sticky="w", padx=12, pady=(8, 2))
        tk.Frame(card, bg=C["teal"], height=2).grid(
            row=1, column=0, sticky="ew", padx=12, pady=(0, 10))
        return card

    def _txn_id(self):
        return "TXN" + ''.join(random.choices(string.digits, k=10))

    def _acc_no(self):
        return "ACC" + ''.join(random.choices(string.digits, k=10))

    def _export_tree_to_csv(self, tree: ttk.Treeview, columns: tuple, title="Export"):
        rows = [tree.item(r)["values"] for r in tree.get_children()]
        if not rows:
            messagebox.showinfo("Export", "No data to export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title=f"Save {title} as CSV")
        if not path: return
        data = [dict(zip(columns, row)) for row in rows]
        if FileHandler.export_to_csv(data, list(columns), path):
            messagebox.showinfo("Exported", f"Data exported to:\n{path}")
        else:
            messagebox.showerror("Export Error", "Could not write file.")

    # ── Auth ──────────────────────────────────────────────────────────────────

    def _build_login(self):       build_login(self)
    def _build_register(self):    build_register(self)
    def _admin_login(self):       admin_login(self)

    # ── Customer dashboard ────────────────────────────────────────────────────

    def _build_dashboard(self):   build_dashboard(self)
    def _show_home(self):         show_home(self)
    def _show_accounts(self):     show_accounts(self)
    def _show_open_account(self): show_open_account(self)
    def _show_deposit(self):      show_deposit(self)
    def _show_withdraw(self):     show_withdraw(self)
    def _show_transfer(self):     show_transfer(self)
    def _show_transactions(self): show_transactions(self)
    def _show_analytics(self):    show_analytics(self)
    def _show_loan_apply(self):   show_loan_apply(self)
    def _show_my_loans(self):     show_my_loans(self)
    def _show_profile(self):      show_profile(self)
    def _show_change_pw(self):    show_change_pw(self)
    def _show_log_viewer(self):   show_log_viewer(self)

    # ── Admin dashboard ───────────────────────────────────────────────────────

    def _build_admin_dashboard(self):  build_admin_dashboard(self)
    def _admin_home(self):             admin_home(self)
    def _admin_customers(self):        admin_customers(self)
    def _admin_accounts(self):         admin_accounts(self)
    def _admin_transactions(self):     admin_transactions(self)
    def _admin_loans(self):            admin_loans(self)
    def _admin_charts(self):           admin_charts(self)

    # ── Logout ────────────────────────────────────────────────────────────────

    def _logout(self):
        if self.current_user:
            FileHandler.log_transaction(f"LOGOUT: {self.current_user['cust_id']}")
        self.current_user = None
        self._build_login()
