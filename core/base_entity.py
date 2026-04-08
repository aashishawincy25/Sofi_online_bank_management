import datetime
import random
import string
from abc import ABC, abstractmethod


class BaseEntity(ABC):
    """Abstract base — protected + private attributes (CO3 access specifiers)."""

    def __init__(self):
        self._created_at = datetime.datetime.now()   # protected
        self.__entity_id = self._generate_id()       # private

    def _generate_id(self):                          # protected method
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

    @property
    def entity_id(self):                             # public getter (CO3 property)
        return self.__entity_id

    @property
    def created_at(self):
        return self._created_at

    @abstractmethod
    def validate(self) -> bool:
        pass

    def __repr__(self):
        return f"<{self.__class__.__name__} id={self.entity_id}>"
