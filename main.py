"""
╔══════════════════════════════════════════════════════════════════════════════╗
║          SoFi Banking Management System — Micro Project 03                  ║
║          CO1: Core Python | CO3: OOP | CO4: File/GUI/Database               ║
╚══════════════════════════════════════════════════════════════════════════════╝

Entry point — run this file to launch the application.
    python main.py
"""

import tkinter as _tk
from gui.app import BankingApp

if __name__ == "__main__":
    print("=" * 62)
    print("  SoFi Banking Management System — Micro Project 03")
    print("  CO1 · CO3 · CO4  |  OOP · GUI · Database · File I/O")
    print("=" * 62)
    try:
        app = BankingApp()
    except Exception as e:
        root = _tk.Tk(); root.withdraw()
        _tk.messagebox.showerror("Startup Error", str(e))
        raise
