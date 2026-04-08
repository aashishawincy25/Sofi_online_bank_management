import re
import datetime


class Validator:
    """CO1 — Input validation using regex and Python builtins."""

    @staticmethod
    def email(e: str) -> bool:
        return bool(re.match(r'^[\w\.-]+@[\w\.-]+\.\w{2,}$', e))

    @staticmethod
    def phone(p: str) -> bool:
        return bool(re.match(r'^\+?[\d\s\-]{7,15}$', p))

    @staticmethod
    def password(pw: str) -> bool:
        return len(pw) >= 6

    @staticmethod
    def amount(a) -> bool:
        try:    return float(a) > 0
        except: return False

    @staticmethod
    def not_empty(*fields) -> bool:
        return all(str(f).strip() for f in fields)

    @staticmethod
    def date_format(d: str) -> bool:
        try:    datetime.datetime.strptime(d, "%Y-%m-%d"); return True
        except: return False
