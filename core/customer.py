from core.base_entity import BaseEntity
from services.validator import Validator


class Customer(BaseEntity):
    """CO3 — Customer entity with validation."""

    def __init__(self, cust_id, full_name, email, phone, address="", dob=None):
        super().__init__()
        self.cust_id   = cust_id       # public
        self.full_name = full_name
        self.email     = email
        self._phone    = phone         # protected
        self._address  = address
        self.__dob     = dob           # private

    @property
    def phone(self):   return self._phone

    @property
    def address(self): return self._address

    @property
    def dob(self):     return self.__dob   # controlled access

    def validate(self) -> bool:
        return (bool(self.cust_id) and
                Validator.email(self.email) and
                Validator.phone(self._phone))
