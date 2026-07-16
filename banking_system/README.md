# Python OOP Mini-Project: Banking System

This project is a command-line banking system built with object-oriented Python.
It models customers, employees, accounts, loans, and credit cards. Data is persisted
in a JSON file so the system can recover previous state between runs.

## Features

- Object-oriented domain model with separate classes for:
  - `Customer`
  - `Employee`
  - `Account` (base class)
  - `CheckingAccount` and `SavingsAccount` (inheritance)
  - `Loan`
  - `CreditCard`
- Service layer (`Bank`) for business operations.
- JSON persistence (`data/bank_data.json`).
- CLI interface for user input and actions.
- Logging:
  - INFO and higher printed to console.
  - WARNING and ERROR logs stored in `logs/banking.log`.
- Exception handling for validation, missing records, and business rule errors.

## Project Structure

```text
banking_system/
|-- bank/
|   |-- __init__.py
|   |-- cli.py
|   |-- exceptions.py
|   |-- logger_config.py
|   |-- models.py
|   |-- services.py
|   `-- storage.py
|-- data/
|   `-- bank_data.json
|-- logs/
|   `-- .gitkeep
|-- UML.md
|-- README.md
`-- main.py
```

## How to Run

1. Open a terminal in the project root.
2. Run:

```bash
python3 main.py
```

3. Use the menu options to create customers, open accounts, make transactions,
   and manage products such as loans and credit cards.

## Example Operations

- Create customer records
- Create employee records
- Open checking/savings accounts
- Deposit and withdraw funds
- Transfer funds between accounts
- Apply for loans (with monthly payment calculation)
- Issue credit cards
- View customer product summary

## Data and Logging

- Persistent data file: `data/bank_data.json`
- Log file: `logs/banking.log`

The app saves data after each successful write operation and again on exit.

## OOP Design Notes

- Inheritance is used for account variants (`CheckingAccount`, `SavingsAccount`).
- Encapsulation is used through property methods (for example, account balance).
- Service classes separate business logic from I/O and persistence.

## PEP-8 and Documentation

- Code follows PEP-8 style conventions.
- Classes and methods include docstrings.
- Additional inline comments are used only where context helps readability.
