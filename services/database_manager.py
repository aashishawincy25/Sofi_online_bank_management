import mysql.connector
from mysql.connector import Error
from tkinter import messagebox
from config import DB_CONFIG


class DatabaseManager:
    """CO4 — Full MySQL CRUD operations."""

    def __init__(self):
        self.__conn = None       # private connection
        self._connect()
        self._setup_schema()

    def _connect(self):
        try:
            cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
            self.__conn = mysql.connector.connect(**cfg)
        except Error as e:
            messagebox.showerror("DB Connection Error",
                f"Cannot connect to MySQL:\n{e}\n\nEnsure MySQL is running.")
            raise

    def _setup_schema(self):
        cur = self.__conn.cursor(dictionary=True)
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cur.execute(f"USE {DB_CONFIG['database']}")

        cur.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id            INT AUTO_INCREMENT PRIMARY KEY,
                cust_id       VARCHAR(20)  UNIQUE NOT NULL,
                full_name     VARCHAR(100) NOT NULL,
                email         VARCHAR(100) UNIQUE NOT NULL,
                phone         VARCHAR(20)  NOT NULL,
                address       TEXT,
                dob           DATE,
                password_hash VARCHAR(64)  NOT NULL,
                created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                id             INT AUTO_INCREMENT PRIMARY KEY,
                account_number VARCHAR(20)  UNIQUE NOT NULL,
                cust_id        VARCHAR(20)  NOT NULL,
                account_type   ENUM('Savings','Checking','Fixed Deposit') NOT NULL,
                balance        DECIMAL(15,2) DEFAULT 0.00,
                status         ENUM('Active','Inactive','Frozen') DEFAULT 'Active',
                created_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cust_id) REFERENCES customers(cust_id) ON DELETE CASCADE
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id             INT AUTO_INCREMENT PRIMARY KEY,
                txn_id         VARCHAR(20) UNIQUE NOT NULL,
                account_number VARCHAR(20) NOT NULL,
                txn_type       ENUM('Deposit','Withdrawal','Transfer','Interest') NOT NULL,
                amount         DECIMAL(15,2) NOT NULL,
                balance_after  DECIMAL(15,2) NOT NULL,
                description    VARCHAR(255),
                txn_date       DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_number) REFERENCES accounts(account_number)
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS loans (
                id             INT AUTO_INCREMENT PRIMARY KEY,
                loan_id        VARCHAR(20) UNIQUE NOT NULL,
                cust_id        VARCHAR(20) NOT NULL,
                loan_type      ENUM('Personal','Home','Auto','Student') NOT NULL,
                principal      DECIMAL(15,2) NOT NULL,
                interest_rate  DECIMAL(5,2)  NOT NULL,
                tenure_months  INT NOT NULL,
                emi            DECIMAL(15,2),
                status         ENUM('Pending','Approved','Rejected','Closed') DEFAULT 'Pending',
                applied_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cust_id) REFERENCES customers(cust_id) ON DELETE CASCADE
            )
        """)

        # Migration: add 'emi' column if it doesn't exist
        cur.execute("""
            SELECT COUNT(*) AS cnt
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s
              AND TABLE_NAME   = 'loans'
              AND COLUMN_NAME  = 'emi'
        """, (DB_CONFIG["database"],))
        if cur.fetchone()["cnt"] == 0:
            cur.execute(
                "ALTER TABLE loans ADD COLUMN emi DECIMAL(15,2) AFTER tenure_months"
            )

        self.__conn.commit()
        cur.close()

    # ── Generic execute ────────────────────────────────────────────────────────
    def execute(self, query: str, params=None, fetch=False):
        try:
            cur = self.__conn.cursor(dictionary=True)
            cur.execute(f"USE {DB_CONFIG['database']}")
            cur.execute(query, params or ())
            if fetch:
                result = cur.fetchall()
                cur.close()
                return result
            self.__conn.commit()
            lid = cur.lastrowid
            cur.close()
            return lid
        except Error as e:
            self.__conn.rollback()
            raise e

    # ── CRUD wrappers ──────────────────────────────────────────────────────────
    def create(self, table: str, data: dict):
        """CO4 — CREATE (INSERT)"""
        cols         = ", ".join(data.keys())
        placeholders = ", ".join(["%s"] * len(data))
        return self.execute(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})",
                            tuple(data.values()))

    def read(self, table: str, where: str = "", params=None, cols="*") -> list:
        """CO4 — READ (SELECT)"""
        q = f"SELECT {cols} FROM {table}"
        if where: q += f" WHERE {where}"
        return self.execute(q, params, fetch=True)

    def update(self, table: str, data: dict, where: str, params):
        """CO4 — UPDATE"""
        sets = ", ".join(f"{k}=%s" for k in data.keys())
        return self.execute(f"UPDATE {table} SET {sets} WHERE {where}",
                            tuple(data.values()) + tuple(params))

    def delete(self, table: str, where: str, params):
        """CO4 — DELETE"""
        return self.execute(f"DELETE FROM {table} WHERE {where}", params)

    def close(self):
        if self.__conn and self.__conn.is_connected():
            self.__conn.close()
