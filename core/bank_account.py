import hashlib
from core.base_entity import BaseEntity


class BankAccount(BaseEntity):
    """CO3 — Encapsulated bank account with protected balance + private PIN."""
    TYPES = ("Savings", "Checking", "Fixed Deposit")

    def __init__(self, account_number, holder_name, account_type, balance=0.0):
        super().__init__()
        self.account_number = account_number       # public
        self.holder_name    = holder_name          # public
        self.account_type   = account_type         # public
        self._balance       = float(balance)       # protected
        self.__pin_hash     = None                 # private

    @property
    def balance(self):                             # read-only public interface
        return self._balance

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self._balance += amount
        return self._balance

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self._balance:
            raise ValueError("Insufficient funds.")
        self._balance -= amount
        return self._balance

    def set_pin(self, pin: str):
        self.__pin_hash = hashlib.sha256(pin.encode()).hexdigest()

    def verify_pin(self, pin: str) -> bool:
        return self.__pin_hash == hashlib.sha256(pin.encode()).hexdigest()

    def validate(self) -> bool:
        return bool(self.account_number and self.holder_name and
                    self.account_type in self.TYPES)

    def to_dict(self):
        return {
            "account_number": self.account_number,
            "holder_name":    self.holder_name,
            "account_type":   self.account_type,
            "balance":        self._balance,
        }


class SavingsAccount(BankAccount):
    """CO3 — Inheritance: Savings with interest rate."""
    INTEREST_RATE = 0.04

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._interest_rate = self.INTEREST_RATE   # protected

    def apply_interest(self):
        interest = self._balance * self._interest_rate / 12
        self._balance += interest
        return interest


class CheckingAccount(BankAccount):
    """CO3 — Inheritance: Checking with overdraft limit (CO3 polymorphism)."""

    def __init__(self, *args, overdraft_limit=500, **kwargs):
        super().__init__(*args, **kwargs)
        self._overdraft_limit = overdraft_limit    # protected

    def withdraw(self, amount: float):             # overridden — polymorphism
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        if amount > self._balance + self._overdraft_limit:
            raise ValueError("Exceeds overdraft limit.")
        self._balance -= amount
        return self._balance
