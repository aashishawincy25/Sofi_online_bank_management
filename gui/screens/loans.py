import tkinter as tk
import re, random, string
from tkinter import messagebox
from config import C, F
from gui.widgets import W
from analytics.chart_engine import ChartEngine
from services.file_handler import FileHandler


def show_loan_apply(app):
    app._clear_content()
    card = app._make_card("🏛  Apply for a Loan", 560)
    card.columnconfigure(0, weight=1)

    def _read(entry_widget, placeholder):
        val = entry_widget.get().strip()
        return "" if val == placeholder else val

    def _indian_fmt(n: float) -> str:
        if n >= 1_00_00_000: return f"₹{n / 1_00_00_000:.2f} Crore"
        elif n >= 1_00_000:  return f"₹{n / 1_00_000:.2f} Lakh"
        return f"₹{n:,.0f}"

    tk.Label(card, text="Loan Type", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=2, column=0, sticky="w", padx=12)
    lt = W.combo(card, ["Personal", "Home", "Auto", "Student"], row=3, column=0, padx=12)

    PH_AMT, PH_RATE, PH_TENURE = "e.g. 500000", "e.g. 8.5", "e.g. 60"

    tk.Label(card, text="Loan Amount (₹)", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=4, column=0, sticky="w", padx=12)

    _amt_frame = tk.Frame(card, bg=C["card"])
    _amt_frame.grid(row=5, column=0, sticky="ew", padx=12, pady=3)
    e_amt = tk.Entry(_amt_frame, bg=C["panel"], fg=C["gray"],
                     insertbackground=C["teal"], relief="flat", font=F["mono"],
                     highlightthickness=1, highlightcolor=C["teal"],
                     highlightbackground=C["border"])
    e_amt.pack(fill="x", ipady=8)
    e_amt.insert(0, PH_AMT)
    e_amt._placeholder = PH_AMT

    def _amt_vcmd_fn(P):
        return P == "" or bool(re.fullmatch(r'\d*\.?\d*', P))

    _vcmd = card.register(_amt_vcmd_fn)

    def _amt_focus_in(ev):
        if e_amt.get() == PH_AMT:
            e_amt.config(validate="none")
            e_amt.delete(0, "end")
            e_amt.config(fg=C["white"], validate="key",
                         validatecommand=(_vcmd, "%P"))

    def _amt_focus_out(ev):
        if not e_amt.get().strip():
            e_amt.config(validate="none")
            e_amt.insert(0, PH_AMT)
            e_amt.config(fg=C["gray"])

    e_amt.bind("<FocusIn>",  _amt_focus_in)
    e_amt.bind("<FocusOut>", _amt_focus_out)

    amt_preview = tk.Label(card, text="", bg=C["card"], fg=C["gold"], font=F["small"])
    amt_preview.grid(row=6, column=0, sticky="w", padx=20, pady=(0, 4))

    def _update_preview(*_):
        raw = _read(e_amt, PH_AMT)
        try:
            amt_preview.config(text=f"  ↳ {_indian_fmt(float(raw))}" if raw else "")
        except Exception:
            amt_preview.config(text="")

    e_amt.bind("<KeyRelease>", _update_preview)

    tk.Label(card, text="Interest Rate (% / year)", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=7, column=0, sticky="w", padx=12)
    e_rate = W.entry(card, PH_RATE, row=8, column=0, padx=12)

    tk.Label(card, text="Tenure (months)  — e.g. 60 = 5 Years", bg=C["card"],
             fg=C["gray"], font=F["small"]).grid(row=9, column=0, sticky="w", padx=12)
    e_tenure = W.entry(card, PH_TENURE, row=10, column=0, padx=12)

    W.btn(card, "📐  Calculate EMI", lambda: calc_emi(),
          color=C["teal2"], row=11, column=0, padx=12)

    emi_lbl = tk.Label(card, text="", bg=C["card"], fg=C["teal"],
                       font=("Consolas", 10), wraplength=500, justify="left")
    emi_lbl.grid(row=12, column=0, padx=12, pady=6, sticky="w")

    W.btn(card, "APPLY FOR LOAN →", lambda: do_apply(), row=13, column=0, padx=12)

    def calc_emi():
        raw_amt    = _read(e_amt,    PH_AMT)
        raw_rate   = _read(e_rate,   PH_RATE)
        raw_tenure = _read(e_tenure, PH_TENURE)
        errors = []
        if not raw_amt:    errors.append("• Loan Amount is required.")
        if not raw_rate:   errors.append("• Interest Rate is required.")
        if not raw_tenure: errors.append("• Tenure is required.")
        if errors:
            emi_lbl.config(fg=C["red"], text="\n".join(errors)); return
        try:
            p = float(raw_amt)
            if p <= 0: raise ValueError
        except ValueError:
            emi_lbl.config(fg=C["red"], text="⚠ Invalid loan amount."); return
        try:
            annual_rate = float(raw_rate)
            if annual_rate <= 0: raise ValueError
        except ValueError:
            emi_lbl.config(fg=C["red"], text="⚠ Invalid interest rate."); return
        try:
            n = int(raw_tenure)
            if n <= 0: raise ValueError
        except ValueError:
            emi_lbl.config(fg=C["red"], text="⚠ Invalid tenure (must be whole months)."); return

        r         = annual_rate / 100 / 12
        emi       = (p * r * (1 + r)**n) / ((1 + r)**n - 1) if r else p / n
        total_pay = emi * n
        interest  = total_pay - p
        emi_lbl.config(fg=C["green"], text=(
            f"✅  Monthly EMI    : {_indian_fmt(emi)}  (₹{emi:,.2f})\n"
            f"    Total Payable : {_indian_fmt(total_pay)}  (₹{total_pay:,.2f})\n"
            f"    Total Interest: {_indian_fmt(interest)}  (₹{interest:,.2f})"))

    def do_apply():
        raw_amt    = _read(e_amt,    PH_AMT)
        raw_rate   = _read(e_rate,   PH_RATE)
        raw_tenure = _read(e_tenure, PH_TENURE)
        if not raw_amt or not raw_rate or not raw_tenure:
            messagebox.showerror("Validation",
                "Please fill in all fields:\n• Loan Amount\n• Interest Rate\n• Tenure"); return
        try:
            amt  = float(raw_amt)
            rate = float(raw_rate)
            ten  = int(raw_tenure)
            if amt <= 0 or rate <= 0 or ten <= 0:
                raise ValueError("All values must be positive.")
        except ValueError as ve:
            messagebox.showerror("Validation", f"Invalid input: {ve}"); return

        r   = rate / 100 / 12
        emi = (amt * r * (1 + r)**ten) / ((1 + r)**ten - 1) if r else amt / ten
        lid = "LN" + ''.join(random.choices(string.digits, k=10))

        try:
            app.db.create("loans", {
                "loan_id":       lid,
                "cust_id":       app.current_user["cust_id"],
                "loan_type":     lt.get(),
                "principal":     amt,
                "interest_rate": rate,
                "tenure_months": ten,
                "emi":           round(emi, 2),
            })
        except Exception as ex:
            messagebox.showerror("DB Error", f"Could not save loan:\n{ex}"); return

        FileHandler.log_transaction(
            f"LOAN APPLIED: {lid} | ₹{amt:.2f} @ {rate}% | {ten}mo "
            f"by {app.current_user['cust_id']}")
        messagebox.showinfo("Loan Applied! ✅",
            f"Loan submitted successfully!\n\n"
            f"Loan ID  : {lid}\nType     : {lt.get()}\n"
            f"Amount   : ₹{amt:,.2f}\nEMI      : ₹{emi:,.2f}/month\n"
            f"Status   : Pending (Admin will review)")
        show_my_loans(app)


def show_my_loans(app):
    app._clear_content()
    f = tk.Frame(app.content, bg=C["bg"])
    f.pack(fill="both", expand=True, padx=24, pady=18)
    f.columnconfigure(0, weight=1)

    W.section_lbl(f, "📋  My Loans", row=0, column=0)

    loans = app.db.read("loans", "cust_id=%s", (app.current_user["cust_id"],))

    if loans:
        chart_f = tk.Frame(f, bg=C["bg"])
        chart_f.grid(row=1, column=0, sticky="w", pady=(0, 8))
        W.embed_chart(chart_f, ChartEngine.loan_status_donut(loans), row=0, col=0)

    cols = ("Loan ID", "Type", "Principal", "Rate %", "Tenure", "EMI", "Status", "Applied")
    tree = W.make_tree(f, cols, row=2, height=max(6, len(loans)))
    for l in loans:
        tree.insert("", "end", values=(
            l["loan_id"], l["loan_type"],
            f"₹{float(l['principal']):,.2f}",
            l["interest_rate"], l["tenure_months"],
            f"₹{float(l['emi'] or 0):,.2f}",
            l["status"], str(l["applied_at"])[:10]))
    if not loans:
        tree.insert("", "end", values=("—", "No loans found", "—", "—", "—", "—", "—", "—"))

    btn_f = tk.Frame(f, bg=C["bg"])
    btn_f.grid(row=3, column=0, sticky="w", pady=8)

    tk.Button(btn_f, text="📥 Export CSV",
              command=lambda: app._export_tree_to_csv(tree, cols, "Loans"),
              bg=C["purple"], fg=C["white"], font=F["body"],
              relief="flat", cursor="hand2", pady=6, padx=14).pack(side="left")
