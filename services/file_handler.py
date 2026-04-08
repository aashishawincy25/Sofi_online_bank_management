import csv
import os
import datetime


class FileHandler:
    """CO4 — File handling: CSV export, transaction log, report generation."""

    LOG_FILE = os.path.join("data", "bank_transactions.log")

    @staticmethod
    def export_to_csv(data: list, columns: list, filename: str) -> bool:
        """Export any table data to CSV file."""
        try:
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                writer.writeheader()
                for row in data:
                    writer.writerow({k: row.get(k, "") for k in columns})
            return True
        except IOError as e:
            print(f"[FileHandler] CSV export error: {e}")
            return False

    @staticmethod
    def import_from_csv(filename: str) -> list:
        """Import CSV and return list of dicts."""
        rows = []
        try:
            with open(filename, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
        except IOError as e:
            print(f"[FileHandler] CSV import error: {e}")
        return rows

    @staticmethod
    def log_transaction(entry: str):
        """Append transaction to plain-text log (CO4 file writing)."""
        os.makedirs("data", exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(FileHandler.LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}]  {entry}\n")

    @staticmethod
    def read_log(n_lines: int = 50) -> list:
        """Read last n_lines from log (CO4 file reading)."""
        if not os.path.exists(FileHandler.LOG_FILE):
            return []
        with open(FileHandler.LOG_FILE, "r", encoding="utf-8") as f:
            return f.readlines()[-n_lines:]

    @staticmethod
    def generate_statement(transactions: list, customer_name: str, filename: str) -> bool:
        """Generate a formatted account statement text file."""
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write("=" * 60 + "\n")
                f.write("  SoFi Bank — Account Statement\n")
                f.write(f"  Customer : {customer_name}\n")
                f.write(f"  Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"{'Date':<20}{'Type':<14}{'Amount':>12}{'Balance':>14}  {'Description'}\n")
                f.write("-" * 75 + "\n")
                for t in transactions:
                    f.write(f"{str(t.get('txn_date',''))[:16]:<20}"
                            f"{t.get('txn_type',''):<14}"
                            f"₹{float(t.get('amount',0)):>11,.2f}"
                            f"₹{float(t.get('balance_after',0)):>13,.2f}  "
                            f"{t.get('description','')}\n")
                f.write("\n" + "=" * 60 + "\n")
            return True
        except IOError as e:
            print(f"[FileHandler] Statement error: {e}")
            return False
