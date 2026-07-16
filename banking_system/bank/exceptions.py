"""Custom exception types for the banking system."""


class BankingError(Exception):
    """Base class for all domain-specific banking exceptions."""


class ValidationError(BankingError):
    """Raised when input data is invalid."""


class NotFoundError(BankingError):
    """Raised when a requested entity does not exist."""


class InsufficientFundsError(BankingError):
    """Raised when withdrawal exceeds available account funds."""


class DuplicateRecordError(BankingError):
    """Raised when creating a record that already exists."""
