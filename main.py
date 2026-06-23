"""Command-line banking management system."""

from decimal import Decimal

from banking_service import (
    BankingError,
    create_account,
    delete_account,
    deposit,
    get_account,
    get_all_accounts,
    get_deposits,
    get_transactions,
    get_withdrawals,
    transfer,
    update_account,
    withdraw,
)


def prompt(text: str) -> str:
    return input(text).strip()


def prompt_float(text: str) -> float:
    while True:
        value = prompt(text)
        try:
            return float(value)
        except ValueError:
            print("Please enter a valid number.")


def prompt_int(text: str) -> int:
    while True:
        value = prompt(text)
        try:
            return int(value)
        except ValueError:
            print("Please enter a valid integer.")


def print_accounts(accounts: list[dict]) -> None:
    if not accounts:
        print("\nNo accounts found.\n")
        return

    print("\n" + "-" * 90)
    print(f"{'ID':<6} {'Name':<22} {'Email':<26} {'Phone':<14} {'Balance':>12}")
    print("-" * 90)
    for account in accounts:
        balance = Decimal(str(account["balance"]))
        print(
            f"{account['account_id']:<6} "
            f"{account['name'][:21]:<22} "
            f"{account['email'][:25]:<26} "
            f"{account['phone']:<14} "
            f"{balance:>12.2f}"
        )
    print("-" * 90 + "\n")


def print_transactions(rows: list[dict]) -> None:
    if not rows:
        print("\nNo transactions found.\n")
        return

    print("\n" + "-" * 95)
    print(f"{'ID':<6} {'Account':<8} {'Name':<18} {'Type':<12} {'Amount':>12} {'Date':<20}")
    print("-" * 95)
    for row in rows:
        amount = Decimal(str(row["amount"]))
        date_str = str(row["transaction_date"])[:19]
        print(
            f"{row['transaction_id']:<6} "
            f"{row['account_id']:<8} "
            f"{row['account_name'][:17]:<18} "
            f"{row['type']:<12} "
            f"{amount:>12.2f} "
            f"{date_str:<20}"
        )
    print("-" * 95 + "\n")


def handle_create_account() -> None:
    name = prompt("Name: ")
    email = prompt("Email: ")
    phone = prompt("Phone: ")
    balance = prompt_float("Initial balance (0): ") if prompt("Add initial balance? (y/n): ").lower() == "y" else 0

    account = create_account(name, email, phone, balance)
    print(f"\nAccount created successfully! ID: {account['account_id']}\n")


def handle_view_accounts() -> None:
    print_accounts(get_all_accounts())


def handle_view_account() -> None:
    account_id = prompt_int("Account ID: ")
    account = get_account(account_id)
    print(f"\nAccount #{account['account_id']}")
    print(f"  Name:    {account['name']}")
    print(f"  Email:   {account['email']}")
    print(f"  Phone:   {account['phone']}")
    print(f"  Balance: {Decimal(str(account['balance'])):.2f}")
    print(f"  Created: {account['created_at']}\n")


def handle_update_account() -> None:
    account_id = prompt_int("Account ID: ")
    name = prompt("New name (leave blank to keep): ")
    email = prompt("New email (leave blank to keep): ")
    phone = prompt("New phone (leave blank to keep): ")

    account = update_account(
        account_id,
        name=name or None,
        email=email or None,
        phone=phone or None,
    )
    print(f"\nAccount {account['account_id']} updated successfully.\n")


def handle_delete_account() -> None:
    account_id = prompt_int("Account ID to delete: ")
    confirm = prompt(f"Delete account {account_id}? (yes/no): ")
    if confirm.lower() != "yes":
        print("Deletion cancelled.\n")
        return

    delete_account(account_id)
    print(f"\nAccount {account_id} deleted.\n")


def handle_deposit() -> None:
    account_id = prompt_int("Account ID: ")
    amount = prompt_float("Deposit amount: ")
    account = deposit(account_id, amount)
    print(f"\nDeposit successful. New balance: {Decimal(str(account['balance'])):.2f}\n")


def handle_withdraw() -> None:
    account_id = prompt_int("Account ID: ")
    amount = prompt_float("Withdrawal amount: ")
    account = withdraw(account_id, amount)
    print(f"\nWithdrawal successful. New balance: {Decimal(str(account['balance'])):.2f}\n")


def handle_transfer() -> None:
    from_id = prompt_int("From account ID: ")
    to_id = prompt_int("To account ID: ")
    amount = prompt_float("Transfer amount: ")
    result = transfer(from_id, to_id, amount)
    print(
        f"\nTransfer complete. "
        f"From balance: {Decimal(str(result['from_account']['balance'])):.2f}, "
        f"To balance: {Decimal(str(result['to_account']['balance'])):.2f}\n"
    )


def handle_transactions() -> None:
    choice = prompt("All transactions (a) or by account (b)? [a/b]: ").lower()
    if choice == "b":
        account_id = prompt_int("Account ID: ")
        print_transactions(get_transactions(account_id))
    else:
        print_transactions(get_transactions())


def handle_deposits_history() -> None:
    rows = get_deposits()
    if not rows:
        print("\nNo deposits found.\n")
        return
    for row in rows:
        print(
            f"#{row['deposit_id']} | Account {row['account_id']} ({row['account_name']}) | "
            f"{Decimal(str(row['amount'])):.2f} | {row['deposit_date']}"
        )
    print()


def handle_withdrawals_history() -> None:
    rows = get_withdrawals()
    if not rows:
        print("\nNo withdrawals found.\n")
        return
    for row in rows:
        print(
            f"#{row['withdrawal_id']} | Account {row['account_id']} ({row['account_name']}) | "
            f"{Decimal(str(row['amount'])):.2f} | {row['withdrawal_date']}"
        )
    print()


MENU = {
    "1": ("Create account", handle_create_account),
    "2": ("View all accounts", handle_view_accounts),
    "3": ("View account details", handle_view_account),
    "4": ("Update account", handle_update_account),
    "5": ("Delete account", handle_delete_account),
    "6": ("Deposit money", handle_deposit),
    "7": ("Withdraw money", handle_withdraw),
    "8": ("Transfer money", handle_transfer),
    "9": ("View transactions", handle_transactions),
    "10": ("View deposit history", handle_deposits_history),
    "11": ("View withdrawal history", handle_withdrawals_history),
    "0": ("Exit", None),
}


def main() -> None:
    print("\n" + "=" * 50)
    print("       BANKING MANAGEMENT SYSTEM")
    print("=" * 50)

    while True:
        print("\n--- Main Menu ---")
        for key, (label, _) in MENU.items():
            print(f"  {key}. {label}")

        choice = prompt("\nSelect option: ")

        if choice == "0":
            print("\nGoodbye!\n")
            break

        action = MENU.get(choice)
        if not action:
            print("Invalid option. Try again.")
            continue

        _, handler = action
        try:
            handler()
        except BankingError as exc:
            print(f"\nError: {exc}\n")
        except Exception as exc:
            print(f"\nUnexpected error: {exc}\n")


if __name__ == "__main__":
    main()
