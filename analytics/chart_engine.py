from collections import defaultdict
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure


class ChartEngine:
    """CO4 — Data visualisation with Matplotlib."""

    STYLE = {
        "bg":     "#0D1730",
        "fg":     "#E8F4FF",
        "grid":   "#1A3050",
        "teal":   "#00D4E8",
        "gold":   "#F5C842",
        "green":  "#22D37A",
        "red":    "#F04060",
        "purple": "#8B5CF6",
        "orange": "#F97316",
    }

    @classmethod
    def _apply_dark(cls, fig, ax):
        s = cls.STYLE
        fig.patch.set_facecolor(s["bg"])
        ax.set_facecolor(s["bg"])
        ax.tick_params(colors=s["fg"], labelsize=8)
        ax.xaxis.label.set_color(s["fg"])
        ax.yaxis.label.set_color(s["fg"])
        ax.title.set_color(s["teal"])
        for spine in ax.spines.values():
            spine.set_edgecolor(s["grid"])
        ax.yaxis.grid(True, color=s["grid"], linestyle="--", alpha=0.5)
        ax.set_axisbelow(True)

    @classmethod
    def transaction_line(cls, transactions: list) -> Figure:
        """Line chart: running balance over time."""
        fig = Figure(figsize=(7, 3.2), dpi=90)
        ax  = fig.add_subplot(111)
        cls._apply_dark(fig, ax)
        if not transactions:
            ax.text(0.5, 0.5, "No transaction data", transform=ax.transAxes,
                    ha="center", va="center", color=cls.STYLE["fg"])
            ax.set_title("Balance Over Time")
            return fig
        dates    = [t["txn_date"] for t in transactions]
        balances = [float(t["balance_after"]) for t in transactions]
        ax.plot(dates, balances, color=cls.STYLE["teal"], linewidth=2, marker="o",
                markersize=4, markerfacecolor=cls.STYLE["gold"])
        ax.fill_between(dates, balances, alpha=0.15, color=cls.STYLE["teal"])
        ax.set_title("Balance Over Time", fontsize=11, fontweight="bold")
        ax.set_ylabel("Balance (₹)", fontsize=9)
        fig.autofmt_xdate(rotation=30)
        fig.tight_layout()
        return fig

    @classmethod
    def txn_type_bar(cls, transactions: list) -> Figure:
        """Bar chart: transaction count by type."""
        fig = Figure(figsize=(5, 3.2), dpi=90)
        ax  = fig.add_subplot(111)
        cls._apply_dark(fig, ax)
        counts = defaultdict(int)
        for t in transactions:
            counts[t["txn_type"]] += 1
        if not counts:
            ax.text(0.5, 0.5, "No data", transform=ax.transAxes,
                    ha="center", va="center", color=cls.STYLE["fg"])
            ax.set_title("Transactions by Type")
            return fig
        labels  = list(counts.keys())
        values  = list(counts.values())
        palette = [cls.STYLE["teal"], cls.STYLE["gold"],
                   cls.STYLE["green"], cls.STYLE["purple"]]
        bars = ax.bar(labels, values,
                      color=[palette[i % len(palette)] for i in range(len(labels))],
                      width=0.5, edgecolor=cls.STYLE["bg"])
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    str(val), ha="center", va="bottom",
                    color=cls.STYLE["fg"], fontsize=8)
        ax.set_title("Transactions by Type", fontsize=11, fontweight="bold")
        ax.set_ylabel("Count", fontsize=9)
        fig.tight_layout()
        return fig

    @classmethod
    def monthly_flow(cls, transactions: list) -> Figure:
        """Grouped bar: monthly deposits vs withdrawals."""
        fig = Figure(figsize=(7, 3.2), dpi=90)
        ax  = fig.add_subplot(111)
        cls._apply_dark(fig, ax)
        monthly = defaultdict(lambda: {"Deposit": 0, "Withdrawal": 0})
        for t in transactions:
            month = str(t["txn_date"])[:7]
            if t["txn_type"] in ("Deposit", "Withdrawal"):
                monthly[month][t["txn_type"]] += float(t["amount"])
        if not monthly:
            ax.text(0.5, 0.5, "No data", transform=ax.transAxes,
                    ha="center", va="center", color=cls.STYLE["fg"])
            ax.set_title("Monthly Cash Flow")
            return fig
        months = sorted(monthly.keys())[-8:]
        deps   = [monthly[m]["Deposit"]    for m in months]
        wdws   = [monthly[m]["Withdrawal"] for m in months]
        x, w   = range(len(months)), 0.35
        ax.bar([i - w/2 for i in x], deps, width=w,
               label="Deposits",    color=cls.STYLE["green"])
        ax.bar([i + w/2 for i in x], wdws, width=w,
               label="Withdrawals", color=cls.STYLE["red"])
        ax.set_xticks(list(x))
        ax.set_xticklabels([m[5:] for m in months], rotation=30, fontsize=8)
        ax.set_title("Monthly Cash Flow", fontsize=11, fontweight="bold")
        ax.set_ylabel("Amount (₹)", fontsize=9)
        ax.legend(facecolor=cls.STYLE["bg"], edgecolor=cls.STYLE["grid"],
                  labelcolor=cls.STYLE["fg"], fontsize=8)
        fig.tight_layout()
        return fig

    @classmethod
    def balance_pie(cls, accounts: list) -> Figure:
        """Pie chart: balance distribution across accounts."""
        fig = Figure(figsize=(5, 3.4), dpi=90)
        ax  = fig.add_subplot(111)
        fig.patch.set_facecolor(cls.STYLE["bg"])
        ax.set_facecolor(cls.STYLE["bg"])
        if not accounts:
            ax.text(0.5, 0.5, "No accounts", transform=ax.transAxes,
                    ha="center", va="center", color=cls.STYLE["fg"])
            ax.set_title("Balance Distribution")
            return fig
        labels = [f"{a['account_type']}\n{a['account_number'][-6:]}"
                  for a in accounts if float(a["balance"]) > 0]
        sizes  = [float(a["balance"]) for a in accounts if float(a["balance"]) > 0]
        if not sizes:
            ax.text(0.5, 0.5, "All balances are ₹0", transform=ax.transAxes,
                    ha="center", va="center", color=cls.STYLE["fg"])
            ax.set_title("Balance Distribution")
            return fig
        palette = [cls.STYLE["teal"], cls.STYLE["gold"],
                   cls.STYLE["purple"], cls.STYLE["orange"]]
        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels,
            colors=[palette[i % len(palette)] for i in range(len(sizes))],
            autopct="%1.1f%%", startangle=140, pctdistance=0.8,
            wedgeprops=dict(edgecolor=cls.STYLE["bg"], linewidth=2))
        for t in texts + autotexts:
            t.set_color(cls.STYLE["fg"]); t.set_fontsize(8)
        ax.set_title("Balance Distribution", fontsize=11, fontweight="bold",
                     color=cls.STYLE["teal"])
        fig.tight_layout()
        return fig

    @classmethod
    def loan_status_donut(cls, loans: list) -> Figure:
        """Donut chart: loan status breakdown."""
        fig = Figure(figsize=(5, 3.4), dpi=90)
        ax  = fig.add_subplot(111)
        fig.patch.set_facecolor(cls.STYLE["bg"])
        ax.set_facecolor(cls.STYLE["bg"])
        counts = defaultdict(int)
        for l in loans:
            counts[l["status"]] += 1
        if not counts:
            ax.text(0.5, 0.5, "No loans", transform=ax.transAxes,
                    ha="center", va="center", color=cls.STYLE["fg"])
            ax.set_title("Loan Status")
            return fig
        labels = list(counts.keys())
        sizes  = list(counts.values())
        colors = {"Pending": cls.STYLE["gold"], "Approved": cls.STYLE["green"],
                  "Rejected": cls.STYLE["red"],  "Closed":   cls.STYLE["purple"]}
        clrs   = [colors.get(l, cls.STYLE["teal"]) for l in labels]
        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, colors=clrs,
            autopct="%1.0f%%", startangle=90, pctdistance=0.75,
            wedgeprops=dict(width=0.5, edgecolor=cls.STYLE["bg"], linewidth=2))
        for t in texts + autotexts:
            t.set_color(cls.STYLE["fg"]); t.set_fontsize(8)
        ax.set_title("Loan Status Overview", fontsize=11, fontweight="bold",
                     color=cls.STYLE["teal"])
        fig.tight_layout()
        return fig

    @classmethod
    def admin_stats_bar(cls, stats: dict) -> Figure:
        """Horizontal bar: admin summary stats."""
        fig = Figure(figsize=(6, 3), dpi=90)
        ax  = fig.add_subplot(111)
        cls._apply_dark(fig, ax)
        labels  = list(stats.keys())
        values  = list(stats.values())
        palette = [cls.STYLE["teal"], cls.STYLE["green"],
                   cls.STYLE["gold"], cls.STYLE["red"]]
        bars = ax.barh(labels, values,
                       color=[palette[i % len(palette)] for i in range(len(labels))],
                       height=0.5, edgecolor=cls.STYLE["bg"])
        for bar, val in zip(bars, values):
            ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height()/2,
                    str(val), va="center", color=cls.STYLE["fg"], fontsize=9)
        ax.set_title("System Overview", fontsize=11, fontweight="bold")
        ax.set_xlabel("Count", fontsize=9)
        ax.invert_yaxis()
        fig.tight_layout()
        return fig
