# UML Diagram (Class Model)

```mermaid
classDiagram
    class Customer {
        +str customer_id
        +str first_name
        +str last_name
        +str address
        +str phone
        +list account_ids
        +list loan_ids
        +list card_ids
        +set_address(new_address)
        +to_dict()
        +from_dict(data)
    }

    class Employee {
        +str employee_id
        +str first_name
        +str last_name
        +str role
        +str branch
        +to_dict()
        +from_dict(data)
    }

    class Account {
        <<abstract>>
        +str account_id
        +str customer_id
        +float balance
        +deposit(amount)
        +withdraw(amount)
        +to_dict()
    }

    class CheckingAccount {
        +float monthly_fee
        +charge_monthly_fee()
    }

    class SavingsAccount {
        +float interest_rate
        +apply_interest()
    }

    class Loan {
        +str loan_id
        +str customer_id
        +float principal
        +float interest_rate
        +int term_months
        +str status
        +float monthly_payment
        +to_dict()
        +from_dict(data)
    }

    class CreditCard {
        +str card_id
        +str customer_id
        +float credit_limit
        +float interest_rate
        +float balance
        +float available_credit
        +charge(amount)
        +make_payment(amount)
        +to_dict()
        +from_dict(data)
    }

    class Bank {
        +create_customer(...)
        +create_employee(...)
        +open_account(...)
        +create_loan(...)
        +issue_credit_card(...)
        +deposit(...)
        +withdraw(...)
        +transfer(...)
        +customer_summary(...)
        +save()
    }

    class JSONStorage {
        +load()
        +save(data)
        +empty_data()
    }

    class BankingCLI {
        +run()
        +create_customer()
        +create_employee()
        +open_account()
        +deposit()
        +withdraw()
        +transfer()
        +apply_loan()
        +issue_credit_card()
        +list_customers()
        +show_customer_summary()
    }

    Account <|-- CheckingAccount
    Account <|-- SavingsAccount

    Bank --> Customer
    Bank --> Employee
    Bank --> Account
    Bank --> Loan
    Bank --> CreditCard
    Bank --> JSONStorage

    BankingCLI --> Bank
```
