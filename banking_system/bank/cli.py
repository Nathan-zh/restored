"""Command-line interface for interacting with the banking system."""

from __future__ import annotations

import logging
from typing import Callable

from .exceptions import BankingError, ValidationError
from .services import Bank


class BankingCLI:
    """Interactive command-line interface for the Bank service."""

    def __init__(self, bank: Bank, logger: logging.Logger):
        self.bank = bank
        self.logger = logger
        self.actions: dict[str, tuple[str, Callable[[], None]]] = {
            "1": ("Create customer", self.create_customer),
            "2": ("Create employee", self.create_employee),
            "3": ("Open account", self.open_account),
            "4": ("Deposit", self.deposit),
            "5": ("Withdraw", self.withdraw),
            "6": ("Transfer", self.transfer),
            "7": ("Apply for loan", self.apply_loan),
            "8": ("Issue credit card", self.issue_credit_card),
            "9": ("List customers", self.list_customers),
            "10": ("Show customer summary", self.show_customer_summary),
            "0": ("Save and exit", self.exit_cli),
        }
        self.running = True

    def run(self) -> None:
        """Start the CLI loop until user exits."""
        self.logger.info("Welcome to the Banking System CLI")
        while self.running:
            self._print_menu()
            choice = input("Choose an option: ").strip()
            action = self.actions.get(choice)

            if action is None:
                self.logger.warning("Invalid menu option selected: %s", choice)
                print("Invalid choice. Please try again.")
                continue

            try:
                action[1]()
            except BankingError as error:
                self.logger.warning("Operation failed: %s", error)
                print(f"Error: {error}")
            except ValueError as error:
                self.logger.warning("Invalid numeric input: %s", error)
                print(f"Input error: {error}")
            except Exception as error:  # pragma: no cover
                self.logger.exception("Unexpected error occurred")
                print(f"Unexpected error: {error}")

    def _print_menu(self) -> None:
        print("\n--- Banking System Menu ---")
        for key, item in sorted(self.actions.items(), key=lambda x: int(x[0])):
            print(f"{key}. {item[0]}")

    def create_customer(self) -> None:
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()
        address = input("Address: ").strip()
        phone = input("Phone: ").strip()

        customer = self.bank.create_customer(first_name, last_name, address, phone)
        self.bank.save()
        print(f"Customer created with ID: {customer.customer_id}")

    def create_employee(self) -> None:
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()
        role = input("Role: ").strip()
        branch = input("Branch: ").strip()

        employee = self.bank.create_employee(first_name, last_name, role, branch)
        self.bank.save()
        print(f"Employee created with ID: {employee.employee_id}")

    def open_account(self) -> None:
        customer_id = input("Customer ID: ").strip()
        account_type = input("Account type (checking/savings): ").strip().lower()
        initial_deposit = self._ask_float("Initial deposit: ")

        account = self.bank.open_account(customer_id, account_type, initial_deposit)
        self.bank.save()
        print(f"Account {account.account_id} ({account.account_type}) created.")

    def deposit(self) -> None:
        account_id = input("Account ID: ").strip()
        amount = self._ask_float("Deposit amount: ")

        new_balance = self.bank.deposit(account_id, amount)
        self.bank.save()
        print(f"New balance: ${new_balance:.2f}")

    def withdraw(self) -> None:
        account_id = input("Account ID: ").strip()
        amount = self._ask_float("Withdrawal amount: ")

        new_balance = self.bank.withdraw(account_id, amount)
        self.bank.save()
        print(f"New balance: ${new_balance:.2f}")

    def transfer(self) -> None:
        from_account_id = input("From Account ID: ").strip()
        to_account_id = input("To Account ID: ").strip()
        amount = self._ask_float("Transfer amount: ")

        self.bank.transfer(from_account_id, to_account_id, amount)
        self.bank.save()
        print("Transfer completed successfully.")

    def apply_loan(self) -> None:
        customer_id = input("Customer ID: ").strip()
        principal = self._ask_float("Loan principal: ")
        interest_rate = self._ask_float("Annual interest rate (example 0.08): ")
        term_months = self._ask_int("Term in months: ")

        loan = self.bank.create_loan(customer_id, principal, interest_rate, term_months)
        self.bank.save()
        print(
            "Loan created with ID: "
            f"{loan.loan_id}, monthly payment: ${loan.monthly_payment:.2f}"
        )

    def issue_credit_card(self) -> None:
        customer_id = input("Customer ID: ").strip()
        credit_limit = self._ask_float("Credit limit: ")
        interest_rate = self._ask_float("Annual interest rate (example 0.22): ")

        card = self.bank.issue_credit_card(customer_id, credit_limit, interest_rate)
        self.bank.save()
        print(f"Credit card issued with ID: {card.card_id}")

    def list_customers(self) -> None:
        if not self.bank.customers:
            print("No customers found.")
            return

        print("\nCustomers:")
        for customer in self.bank.customers.values():
            print(f"- {customer.customer_id}: {customer.full_name} | {customer.phone}")

    def show_customer_summary(self) -> None:
        customer_id = input("Customer ID: ").strip()
        summary = self.bank.customer_summary(customer_id)

        customer = summary["customer"]
        print(f"\nCustomer: {customer['customer_id']} - {customer['first_name']} {customer['last_name']}")
        print(f"Address: {customer['address']} | Phone: {customer['phone']}")

        print("\nAccounts:")
        if summary["accounts"]:
            for account in summary["accounts"]:
                print(
                    f"- {account['account_id']} ({account['account_type']}), "
                    f"balance ${account['balance']:.2f}"
                )
        else:
            print("- None")

        print("\nLoans:")
        if summary["loans"]:
            for loan in summary["loans"]:
                print(
                    f"- {loan['loan_id']}, principal ${loan['principal']:.2f}, "
                    f"rate {loan['interest_rate']:.2%}, term {loan['term_months']} months"
                )
        else:
            print("- None")

        print("\nCredit Cards:")
        if summary["credit_cards"]:
            for card in summary["credit_cards"]:
                print(
                    f"- {card['card_id']}, limit ${card['credit_limit']:.2f}, "
                    f"balance ${card['balance']:.2f}"
                )
        else:
            print("- None")

    def exit_cli(self) -> None:
        self.bank.save()
        self.running = False
        print("Data saved. Goodbye!")

    @staticmethod
    def _ask_float(prompt: str) -> float:
        value = float(input(prompt).strip())
        if value < 0:
            raise ValidationError("Value cannot be negative.")
        return value

    @staticmethod
    def _ask_int(prompt: str) -> int:
        value = int(input(prompt).strip())
        if value <= 0:
            raise ValidationError("Value must be a positive integer.")
        return value
