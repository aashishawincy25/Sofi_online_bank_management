import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from config import C, F


class W:
    """CO3 — Reusable widget factory (modular, DRY)."""

    @staticmethod
    def label(parent, text, size=10, bold=False, color=None, **kw):
        weight = "bold" if bold else "normal"
        lbl = tk.Label(parent, text=text, bg=C["card"],
                       fg=color or C["white"],
                       font=("Consolas", size, weight))
        lbl.grid(**kw, sticky="w", pady=2)
        return lbl

    @staticmethod
    def heading(parent, text, **kw):
        lbl = tk.Label(parent, text=text, bg=C["card"],
                       fg=C["teal"], font=F["h1"])
        lbl.grid(**kw, sticky="w", pady=(10, 5))
        return lbl

    @staticmethod
    def entry(parent, placeholder="", show="", width=None, **kw):
        frame = tk.Frame(parent, bg=C["card"])
        frame.grid(**kw, sticky="ew", pady=3)
        e = tk.Entry(frame, bg=C["panel"], fg=C["white"],
                     insertbackground=C["teal"], relief="flat",
                     font=F["mono"], show=show,
                     highlightthickness=1,
                     highlightcolor=C["teal"],
                     highlightbackground=C["border"])
        if width:
            e.config(width=width)
        e.pack(fill="x", ipady=8)
        if placeholder:
            e.insert(0, placeholder)
            e.config(fg=C["gray"])
            def fi(ev, en=e, ph=placeholder):
                if en.get() == ph:
                    en.delete(0, "end"); en.config(fg=C["white"])
            def fo(ev, en=e, ph=placeholder):
                if not en.get():
                    en.insert(0, ph); en.config(fg=C["gray"])
            e.bind("<FocusIn>",  fi)
            e.bind("<FocusOut>", fo)
            e._placeholder = placeholder
        return e

    @staticmethod
    def btn(parent, text, cmd, color=None, fg=None, **kw):
        bc = color or C["teal"]
        fc = fg or (C["bg"] if bc == C["teal"] else C["white"])
        b = tk.Button(parent, text=text, command=cmd,
                      bg=bc, fg=fc,
                      font=F["h2"], relief="flat",
                      cursor="hand2", padx=16, pady=8,
                      activebackground=C["teal2"],
                      activeforeground=C["white"])
        b.grid(**kw, sticky="ew", pady=4)
        return b

    @staticmethod
    def combo(parent, values, default=None, **kw):
        cb = ttk.Combobox(parent, values=values, state="readonly",
                          font=F["mono"])
        cb.grid(**kw, sticky="ew", ipady=6, pady=(0, 4))
        if default and values:
            cb.set(default if default in values else values[0])
        elif values:
            cb.set(values[0])
        return cb

    @staticmethod
    def section_lbl(parent, text, **kw):
        lbl = tk.Label(parent, text=text,
                       bg=C["bg"], fg=C["teal"], font=F["h1"])
        lbl.grid(**kw, sticky="w", pady=(0, 8))
        return lbl

    @staticmethod
    def divider(parent, **kw):
        f = tk.Frame(parent, bg=C["teal"], height=2)
        f.grid(**kw, sticky="ew")
        return f

    @staticmethod
    def style_treeview():
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("Bank.Treeview",
                    background=C["card"],
                    fieldbackground=C["card"],
                    foreground=C["white"],
                    rowheight=30, font=F["small"],
                    borderwidth=0)
        s.configure("Bank.Treeview.Heading",
                    background=C["panel"],
                    foreground=C["teal"],
                    font=("Consolas", 9, "bold"),
                    relief="flat")
        s.map("Bank.Treeview",
              background=[("selected", C["teal2"])],
              foreground=[("selected", C["white"])])
        s.configure("TScrollbar",
                    background=C["panel"],
                    troughcolor=C["bg"],
                    arrowcolor=C["teal"])
        s.configure("TCombobox",
                    fieldbackground=C["panel"],
                    background=C["panel"],
                    foreground=C["white"],
                    selectbackground=C["teal2"],
                    selectforeground=C["white"])
        s.map("TCombobox",
              fieldbackground=[("readonly", C["panel"])],
              foreground=[("readonly", C["white"])])

    @staticmethod
    def make_tree(parent, columns: tuple, row=0, height=10, col=0) -> ttk.Treeview:
        frame = tk.Frame(parent, bg=C["bg"])
        frame.grid(row=row, column=col, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        tree = ttk.Treeview(frame, columns=columns, show="headings",
                            height=height, style="Bank.Treeview")
        vsb  = ttk.Scrollbar(frame, orient="vertical",   command=tree.yview)
        hsb  = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid( row=0, column=1, sticky="ns")
        hsb.grid( row=1, column=0, sticky="ew")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="center", minwidth=80)
        return tree

    @staticmethod
    def embed_chart(parent, figure: Figure, row=0, col=0, colspan=1):
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.configure(bg=C["bg"], highlightthickness=0)
        widget.grid(row=row, column=col, columnspan=colspan,
                    sticky="nsew", padx=4, pady=4)
        return canvas
