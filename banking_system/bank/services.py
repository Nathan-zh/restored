"""Service layer coordinating domain model operations."""

from __future__ import annotations

from typing import Any

from .exceptions import NotFoundError, ValidationError
from .models import (
    Account,
    CheckingAccount,
    CreditCard,
    Customer,
    Employee,
    Loan,
    SavingsAccount,
)
from .storage import JSONStorage


class Bank:
    """Main service object that manages customers, accounts, and products."""

    def __init__(self, storage: JSONStorage):
        self.storage = storage
        self.customers: dict[str, Customer] = {}
        self.employees: dict[str, Employee] = {}
        self.accounts: dict[str, Account] = {}
        self.loans: dict[str, Loan] = {}
        self.credit_cards: dict[str, CreditCard] = {}

    @classmethod
    def from_storage(cls, storage: JSONStorage) -> "Bank":
        """Build a bank service from persisted JSON data."""
        bank = cls(storage=storage)
        raw_data = storage.load()

        for item in raw_data["customers"]:
            customer = Customer.from_dict(item)
            bank.customers[customer.customer_id] = customer

        for item in raw_data["employees"]:
            employee = Employee.from_dict(item)
            bank.employees[employee.employee_id] = employee

        for item in raw_data["accounts"]:
            account = cls._account_from_dict(item)
            bank.accounts[account.account_id] = account

        for item in raw_data["loans"]:
            loan = Loan.from_dict(item)
            bank.loans[loan.loan_id] = loan

        for item in raw_data["credit_cards"]:
            card = CreditCard.from_dict(item)
            bank.credit_cards[card.card_id] = card

        return bank

    @staticmethod
    def _account_from_dict(data: dict[str, Any]) -> Account:
        """Hydrate account objects based on account_type value."""
        account_type = data.get("account_type", "").lower()
        if account_type == "checking":
            return CheckingAccount(
                account_id=data["account_id"],
                customer_id=data["customer_id"],
                initial_balance=data.get("balance", 0.0),
                monthly_fee=data.get("monthly_fee", 5.0),
            )

        if account_type == "savings":
            return SavingsAccount(
                account_id=data["account_id"],
                customer_id=data["customer_id"],
                initial_balance=data.get("balance", 0.0),
                interest_rate=data.get("interest_rate", 0.02),
            )

        raise ValidationError(f"Unknown account type: {account_type}")

    @staticmethod
    def _next_id(prefix: str, existing_ids: list[str]) -> str:
        """Generate the next sequential entity ID for a given prefix."""
        max_num = 0
        for item in existing_ids:
            if item.startswith(prefix):
                suffix = item.replace(prefix, "")
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
        return f"{prefix}{max_num + 1:04d}"

    def create_customer(
        self,
        first_name: str,
        last_name: str,
        address: str,
        phone: str,
    ) -> Customer:
        """Create and register a new customer."""
        customer_id = self._next_id("CUST", list(self.customers.keys()))
        customer = Customer(
            customer_id=customer_id,
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            address=address.strip(),
            phone=phone.strip(),
        )
        self.customers[customer_id] = customer
        return customer

    def create_employee(
        self,
        first_name: str,
        last_name: str,
        role: str,
        branch: str,
    ) -> Employee:
        """Create and register a new employee."""
        employee_id = self._next_id("EMP", list(self.employees.keys()))
        employee = Employee(
            employee_id=employee_id,
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            role=role.strip(),
            branch=branch.strip(),
        )
        self.employees[employee_id] = employee
        return employee

    def open_account(
        self,
        customer_id: str,
        account_type: str,
        initial_deposit: float,
    ) -> Account:
        """Open a checking or savings account for a customer."""
        customer = self.get_customer(customer_id)

        account_id = self._next_id("ACC", list(self.accounts.keys()))
        normalized_type = account_type.strip().lower()

        if normalized_type == "checking":
            account = CheckingAccount(
                account_id=account_id,
                customer_id=customer_id,
                initial_balance=initial_deposit,
            )
        elif normalized_type == "savings":
            account = SavingsAccount(
                account_id=account_id,
                customer_id=customer_id,
                initial_balance=initial_deposit,
            )
        else:
            raise ValidationError("Account type must be checking or savings.")

        self.accounts[account_id] = account
        customer.account_ids.append(account_id)
        return account

    def create_loan(
        self,
        customer_id: str,
        principal: float,
        interest_rate: float,
        term_months: int,
    ) -> Loan:
        """Create a loan for a customer."""
        customer = self.get_customer(customer_id)
        loan_id = self._next_id("LOAN", list(self.loans.keys()))

        loan = Loan(
            loan_id=loan_id,
            customer_id=customer_id,
            principal=float(principal),
            interest_rate=float(interest_rate),
            term_months=int(term_months),
        )
        self.loans[loan_id] = loan
        customer.loan_ids.append(loan_id)
        return loan

    def issue_credit_card(
        self,
        customer_id: str,
        credit_limit: float,
        interest_rate: float,
    ) -> CreditCard:
        """Issue a credit card for a customer."""
        customer = self.get_customer(customer_id)
        card_id = self._next_id("CARD", list(self.credit_cards.keys()))

        card = CreditCard(
            card_id=card_id,
            customer_id=customer_id,
            credit_limit=float(credit_limit),
            interest_rate=float(interest_rate),
        )
        self.credit_cards[card_id] = card
        customer.card_ids.append(card_id)
        return card

    def deposit(self, account_id: str, amount: float) -> float:
        """Deposit into an account and return new balance."""
        account = self.get_account(account_id)
        return account.deposit(amount)

    def withdraw(self, account_id: str, amount: float) -> float:
        """Withdraw from an account and return new balance."""
        account = self.get_account(account_id)
        return account.withdraw(amount)

    def transfer(self, from_account_id: str, to_account_id: str, amount: float) -> None:
        """Transfer funds between two accounts."""
        from_account = self.get_account(from_account_id)
        to_account = self.get_account(to_account_id)

        from_account.withdraw(amount)
        to_account.deposit(amount)

    def get_customer(self, customer_id: str) -> Customer:
        """Find customer by ID or raise an error."""
        customer = self.customers.get(customer_id)
        if customer is None:
            raise NotFoundError(f"Customer {customer_id} was not found.")
        return customer

    def get_account(self, account_id: str) -> Account:
        """Find account by ID or raise an error."""
        account = self.accounts.get(account_id)
        if account is None:
            raise NotFoundError(f"Account {account_id} was not found.")
        return account

    def save(self) -> None:
        """Persist all in-memory records to storage."""
        payload = {
            "customers": [customer.to_dict() for customer in self.customers.values()],
            "employees": [employee.to_dict() for employee in self.employees.values()],
            "accounts": [account.to_dict() for account in self.accounts.values()],
            "loans": [loan.to_dict() for loan in self.loans.values()],
            "credit_cards": [card.to_dict() for card in self.credit_cards.values()],
        }
        self.storage.save(payload)

    def customer_summary(self, customer_id: str) -> dict[str, Any]:
        """Return combined customer product summary."""
        customer = self.get_customer(customer_id)
        accounts = [self.accounts[item_id].to_dict() for item_id in customer.account_ids]
        loans = [self.loans[item_id].to_dict() for item_id in customer.loan_ids]
        cards = [self.credit_cards[item_id].to_dict() for item_id in customer.card_ids]

        return {
            "customer": customer.to_dict(),
            "accounts": accounts,
            "loans": loans,
            "credit_cards": cards,
        }
