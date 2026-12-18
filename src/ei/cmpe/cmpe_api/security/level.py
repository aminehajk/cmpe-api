from enum import Enum


class SecurityLevel(int, Enum):
    """
    Security level for the application.
    Inherits from int to support Pydantic v2 validation.
    """

    ANONYMOUS = 0
    USER = 1
    ADMIN = 2

    def __lt__(self, other):
        if isinstance(other, SecurityLevel):
            return self.value < other.value
        raise TypeError(f"cannot compare between '{self.__class__}' and '{other.__class__}'")

    def __gt__(self, other):
        return not self < other

    def __le__(self, other):
        return self < other or self == other

    def __ge__(self, other):
        return not self < other

    def __eq__(self, other):
        if isinstance(other, SecurityLevel):
            return self.value == other.value
        return self.value == other

    def __hash__(self):
        return hash(self.value)
