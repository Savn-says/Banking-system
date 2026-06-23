from decimal import Decimal
from typing import Any

from database import get_cursor


class BankingError(Exception):
    pass


def _to_decimal(value: float | str | Decimal) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"))


def _record_transaction(
    cursor,
    account_id: int,
    tx_type: str,
    amount: Decimal,
    description: str,
) -> None:
    cursor.execute(
        """
        INSERT INTO transactions (account_id, type, amount, description)
        VALUES (%s, %s, %s, %s)
        """,
        (account_id, tx_type, amount, description),
    )


def create_account(name: str, email: str, phone: str, balance: float = 0) -> dict[str, Any]:
    amount = _to_decimal(balance)
    if amount < 0:
        raise BankingError("Initial balance cannot be negative.")

    with get_cursor(commit=True) as cursor:
        cursor.execute(
            """
            INSERT INTO accounts (name, email, phone, balance)
            VALUES (%s, %s, %s, %s)
            """,
            (name.strip(), email.strip().lower(), phone.strip(), amount),
        )
        account_id = cursor.lastrowid

        if amount > 0:
            cursor.execute(
                "INSERT INTO deposits (account_id, amount) VALUES (%s, %s)",
                (account_id, amount),
            )
            _record_transaction(
                cursor,
                account_id,
                "DEPOSIT",
                amount,
                "Initial account opening deposit",
            )

    return get_account(account_id)


def get_account(account_id: int) -> dict[str, Any]:
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM accounts WHERE account_id = %s", (account_id,))
        account = cursor.fetchone()

    if not account:
        raise BankingError(f"Account {account_id} not found.")
    return account


def get_all_accounts() -> list[dict[str, Any]]:
    with get_cursor() as cursor:
        cursor.execute("SELECT * FROM accounts ORDER BY account_id")
        return cursor.fetchall()


def update_account(
    account_id: int,
    name: str | None = None,
    email: str | None = None,
    phone: str | None = None,
) -> dict[str, Any]:
    get_account(account_id)

    fields: list[str] = []
    values: list[Any] = []

    if name is not None:
        fields.append("name = %s")
        values.append(name.strip())
    if email is not None:
        fields.append("email = %s")
        values.append(email.strip().lower())
    if phone is not None:
        fields.append("phone = %s")
        values.append(phone.strip())

    if not fields:
        raise BankingError("No fields provided to update.")

    values.append(account_id)

    with get_cursor(commit=True) as cursor:
        cursor.execute(
            f"UPDATE accounts SET {', '.join(fields)} WHERE account_id = %s",
            tuple(values),
        )

    return get_account(account_id)


def delete_account(account_id: int) -> None:
    get_account(account_id)

    with get_cursor(commit=True) as cursor:
        cursor.execute("DELETE FROM transactions WHERE account_id = %s", (account_id,))
        cursor.execute("DELETE FROM deposits WHERE account_id = %s", (account_id,))
        cursor.execute("DELETE FROM withdrawals WHERE account_id = %s", (account_id,))
        cursor.execute("DELETE FROM accounts WHERE account_id = %s", (account_id,))


def deposit(account_id: int, amount: float) -> dict[str, Any]:
    deposit_amount = _to_decimal(amount)
    if deposit_amount <= 0:
        raise BankingError("Deposit amount must be greater than zero.")

    get_account(account_id)

    with get_cursor(commit=True) as cursor:
        cursor.execute(
            "UPDATE accounts SET balance = balance + %s WHERE account_id = %s",
            (deposit_amount, account_id),
        )
        cursor.execute(
            "INSERT INTO deposits (account_id, amount) VALUES (%s, %s)",
            (account_id, deposit_amount),
        )
        _record_transaction(
            cursor,
            account_id,
            "DEPOSIT",
            deposit_amount,
            f"Cash deposit of {deposit_amount}",
        )

    return get_account(account_id)


def withdraw(account_id: int, amount: float) -> dict[str, Any]:
    withdrawal_amount = _to_decimal(amount)
    if withdrawal_amount <= 0:
        raise BankingError("Withdrawal amount must be greater than zero.")

    account = get_account(account_id)
    if Decimal(str(account["balance"])) < withdrawal_amount:
        raise BankingError("Insufficient balance.")

    with get_cursor(commit=True) as cursor:
        cursor.execute(
            "UPDATE accounts SET balance = balance - %s WHERE account_id = %s",
            (withdrawal_amount, account_id),
        )
        cursor.execute(
            "INSERT INTO withdrawals (account_id, amount) VALUES (%s, %s)",
            (account_id, withdrawal_amount),
        )
        _record_transaction(
            cursor,
            account_id,
            "WITHDRAWAL",
            withdrawal_amount,
            f"Cash withdrawal of {withdrawal_amount}",
        )

    return get_account(account_id)


def transfer(from_account_id: int, to_account_id: int, amount: float) -> dict[str, Any]:
    transfer_amount = _to_decimal(amount)
    if transfer_amount <= 0:
        raise BankingError("Transfer amount must be greater than zero.")
    if from_account_id == to_account_id:
        raise BankingError("Cannot transfer to the same account.")

    sender = get_account(from_account_id)
    get_account(to_account_id)

    if Decimal(str(sender["balance"])) < transfer_amount:
        raise BankingError("Insufficient balance for transfer.")

    with get_cursor(commit=True) as cursor:
        cursor.execute(
            "UPDATE accounts SET balance = balance - %s WHERE account_id = %s",
            (transfer_amount, from_account_id),
        )
        cursor.execute(
            "UPDATE accounts SET balance = balance + %s WHERE account_id = %s",
            (transfer_amount, to_account_id),
        )
        _record_transaction(
            cursor,
            from_account_id,
            "TRANSFER",
            transfer_amount,
            f"Transfer to account {to_account_id}",
        )
        _record_transaction(
            cursor,
            to_account_id,
            "TRANSFER",
            transfer_amount,
            f"Transfer from account {from_account_id}",
        )

    return {
        "from_account": get_account(from_account_id),
        "to_account": get_account(to_account_id),
        "amount": float(transfer_amount),
    }


def get_transactions(account_id: int | None = None) -> list[dict[str, Any]]:
    with get_cursor() as cursor:
        if account_id is not None:
            get_account(account_id)
            cursor.execute(
                """
                SELECT t.*, a.name AS account_name
                FROM transactions t
                JOIN accounts a ON t.account_id = a.account_id
                WHERE t.account_id = %s
                ORDER BY t.transaction_date DESC
                """,
                (account_id,),
            )
        else:
            cursor.execute(
                """
                SELECT t.*, a.name AS account_name
                FROM transactions t
                JOIN accounts a ON t.account_id = a.account_id
                ORDER BY t.transaction_date DESC
                """
            )
        return cursor.fetchall()


def get_deposits(account_id: int | None = None) -> list[dict[str, Any]]:
    with get_cursor() as cursor:
        if account_id is not None:
            get_account(account_id)
            cursor.execute(
                """
                SELECT d.*, a.name AS account_name
                FROM deposits d
                JOIN accounts a ON d.account_id = a.account_id
                WHERE d.account_id = %s
                ORDER BY d.deposit_date DESC
                """,
                (account_id,),
            )
        else:
            cursor.execute(
                """
                SELECT d.*, a.name AS account_name
                FROM deposits d
                JOIN accounts a ON d.account_id = a.account_id
                ORDER BY d.deposit_date DESC
                """
            )
        return cursor.fetchall()


def get_withdrawals(account_id: int | None = None) -> list[dict[str, Any]]:
    with get_cursor() as cursor:
        if account_id is not None:
            get_account(account_id)
            cursor.execute(
                """
                SELECT w.*, a.name AS account_name
                FROM withdrawals w
                JOIN accounts a ON w.account_id = a.account_id
                WHERE w.account_id = %s
                ORDER BY w.withdrawal_date DESC
                """,
                (account_id,),
            )
        else:
            cursor.execute(
                """
                SELECT w.*, a.name AS account_name
                FROM withdrawals w
                JOIN accounts a ON w.account_id = a.account_id
                ORDER BY w.withdrawal_date DESC
                """
            )
        return cursor.fetchall()
