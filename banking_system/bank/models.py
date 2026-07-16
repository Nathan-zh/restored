"""Domain models for the banking system."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .exceptions import InsufficientFundsError, ValidationError


@dataclass
class Customer:
    """Represents a bank customer."""

    customer_id: str
    first_name: str
    last_name: str
    address: str
    phone: str
    account_ids: list[str] = field(default_factory=list)
    loan_ids: list[str] = field(default_factory=list)
    card_ids: list[str] = field(default_factory=list)

    def set_address(self, new_address: str) -> None:
        """Update the customer address."""
        if not new_address.strip():
            raise ValidationError("Address cannot be empty.")
        self.address = new_address.strip()

    @property
    def full_name(self) -> str:
        """Return first name and last name as a single display name."""
        return f"{self.first_name} {self.last_name}".strip()

    def to_dict(self) -> dict[str, Any]:
        """Serialize customer to dictionary."""
        return {
            "customer_id": self.customer_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "address": self.address,
            "phone": self.phone,
            "account_ids": self.account_ids,
            "loan_ids": self.loan_ids,
            "card_ids": self.card_ids,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Customer":
        """Create customer object from dictionary."""
        return cls(**data)


@dataclass
class Employee:
    """Represents a bank employee."""

    employee_id: str
    first_name: str
    last_name: str
    role: str
    branch: str

    @property
    def full_name(self) -> str:
        """Return first name and last name as a single display name."""
        return f"{self.first_name} {self.last_name}".strip()

    def to_dict(self) -> dict[str, Any]:
        """Serialize employee to dictionary."""
        return {
            "employee_id": self.employee_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "role": self.role,
            "branch": self.branch,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Employee":
        """Create employee object from dictionary."""
        return cls(**data)


class Account:
    """Base class for all account types."""

    account_type = "generic"

    def __init__(self, account_id: str, customer_id: str, initial_balance: float = 0.0):
        self.account_id = account_id
        self.customer_id = customer_id
        self._balance = 0.0
        self.balance = initial_balance

    @property
    def balance(self) -> float:
        """Balance property getter."""
        return round(self._balance, 2)

    @balance.setter
    def balance(self, value: float) -> None:
        """Balance property setter with validation."""
        if value < 0:
            raise ValidationError("Balance cannot be negative.")
        self._balance = round(float(value), 2)

    def deposit(self, amount: float) -> float:
        """Deposit money and return updated balance."""
        if amount <= 0:
            raise ValidationError("Deposit amount must be greater than 0.")
        self._balance = round(self._balance + amount, 2)
        return self.balance

    def withdraw(self, amount: float) -> float:
        """Withdraw money and return updated balance."""
        if amount <= 0:
            raise ValidationError("Withdrawal amount must be greater than 0.")
        if amount > self._balance:
            raise InsufficientFundsError("Insufficient funds for withdrawal.")
        self._balance = round(self._balance - amount, 2)
        return self.balance

    def to_dict(self) -> dict[str, Any]:
        """Serialize account to dictionary."""
        return {
            "account_id": self.account_id,
            "customer_id": self.customer_id,
            "account_type": self.account_type,
            "balance": self.balance,
        }


class CheckingAccount(Account):
    """Checking account with a low monthly maintenance fee."""

    account_type = "checking"

    def __init__(
        self,
        account_id: str,
        customer_id: str,
        initial_balance: float = 0.0,
        monthly_fee: float = 5.0,
    ):
        super().__init__(account_id=account_id, customer_id=customer_id, initial_balance=initial_balance)
        self.monthly_fee = float(monthly_fee)

    def charge_monthly_fee(self) -> float:
        """Charge monthly maintenance fee if balance is sufficient."""
        if self.monthly_fee > self._balance:
            raise InsufficientFundsError("Cannot charge fee due to insufficient funds.")
        self._balance = round(self._balance - self.monthly_fee, 2)
        return self.balance

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data.update({"monthly_fee": self.monthly_fee})
        return data


class SavingsAccount(Account):
    """Savings account that supports interest accrual."""

    account_type = "savings"

    def __init__(
        self,
        account_id: str,
        customer_id: str,
        initial_balance: float = 0.0,
        interest_rate: float = 0.02,
    ):
        super().__init__(account_id=account_id, customer_id=customer_id, initial_balance=initial_balance)
        self.interest_rate = float(interest_rate)

    def apply_interest(self) -> float:
        """Apply simple interest to the account balance."""
        interest = self._balance * self.interest_rate
        self._balance = round(self._balance + interest, 2)
        return self.balance

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data.update({"interest_rate": self.interest_rate})
        return data


@dataclass
class Loan:
    """Represents a customer loan."""

    loan_id: str
    customer_id: str
    principal: float
    interest_rate: float
    term_months: int
    status: str = "approved"

    @property
    def monthly_payment(self) -> float:
        """Compute monthly payment using amortized loan formula."""
        monthly_rate = self.interest_rate / 12
        if monthly_rate == 0:
            return round(self.principal / self.term_months, 2)

        numerator = monthly_rate * (1 + monthly_rate) ** self.term_months
        denominator = (1 + monthly_rate) ** self.term_months - 1
        return round(self.principal * (numerator / denominator), 2)

    def to_dict(self) -> dict[str, Any]:
        """Serialize loan to dictionary."""
        return {
            "loan_id": self.loan_id,
            "customer_id": self.customer_id,
            "principal": self.principal,
            "interest_rate": self.interest_rate,
            "term_months": self.term_months,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Loan":
        """Create loan object from dictionary."""
        return cls(**data)


@dataclass
class CreditCard:
    """Represents a basic credit card product."""

    card_id: str
    customer_id: str
    credit_limit: float
    interest_rate: float
    balance: float = 0.0

    @property
    def available_credit(self) -> float:
        """Remaining available credit limit."""
        return round(self.credit_limit - self.balance, 2)

    def charge(self, amount: float) -> float:
        """Charge card and return new balance."""
        if amount <= 0:
            raise ValidationError("Charge amount must be greater than 0.")
        if amount > self.available_credit:
            raise ValidationError("Charge exceeds available credit.")
        self.balance = round(self.balance + amount, 2)
        return self.balance

    def make_payment(self, amount: float) -> float:
        """Pay card balance and return new balance."""
        if amount <= 0:
            raise ValidationError("Payment amount must be greater than 0.")
        if amount > self.balance:
            raise ValidationError("Payment cannot exceed card balance.")
        self.balance = round(self.balance - amount, 2)
        return self.balance

    def to_dict(self) -> dict[str, Any]:
        """Serialize credit card to dictionary."""
        return {
            "card_id": self.card_id,
            "customer_id": self.customer_id,
            "credit_limit": self.credit_limit,
            "interest_rate": self.interest_rate,
            "balance": self.balance,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CreditCard":
        """Create credit card object from dictionary."""
        return cls(**data)
