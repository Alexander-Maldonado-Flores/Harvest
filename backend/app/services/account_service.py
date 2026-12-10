# Harvest Account Service

from datetime import date

from app.extensions import db
from app.models import Account, Transaction, User


def get_user_accounts(user_id):
    """Retrieve all financial accounts belonging to a user."""

    # Retrieves accounts belonging to the specified user
    # and returns them in consistent ID order.

    return Account.query.filter_by(
        user_id=user_id
    ).order_by(Account.id).all()


def calculate_account_balance(user_id, account_id):
    """Calculate the current balance of an asset account."""

    # Verifies account ownership before calculating
    # the current financial balance.

    account = Account.query.filter_by(
        id=account_id,
        user_id=user_id
    ).first()

    if account is None:
        raise ValueError("Account not found.")

    if account.account_type not in (
        "checking", "savings", "cash"
    ):
        raise ValueError("Unsupported asset account type.")

    # Retrieves transactions belonging to the account
    # and excludes future-dated financial activity.

    transactions = Transaction.query.filter(
        Transaction.account_id == account_id,
        Transaction.user_id == user_id,
        Transaction.transaction_date <= date.today()
    ).all()

    # Calculates the current balance by adding confirmed
    # deposits and subtracting withdrawals from the
    # account's opening balance.

    balance = account.opening_balance_cents

    for transaction in transactions:

        if transaction.transaction_type == "deposit":
            balance += transaction.amount_cents

        elif transaction.transaction_type == "withdrawal":
            balance -= transaction.amount_cents

    return balance


def create_account(
    user_id,
    name,
    account_type,
    opening_balance_cents=0
):
    """Create a financial account for an existing user."""

    # Validates the user identifier, account name
    # and supported financial account type.

    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    if not isinstance(name, str):
        raise ValueError("Account name must be text.")

    name = name.strip()

    if not name:
        raise ValueError("Account name cannot be empty.")

    if len(name) > 100:
        raise ValueError("Account name cannot exceed 100 characters.")

    if account_type not in (
        "checking", "savings", "cash"
    ):
        raise ValueError("Unsupported account type.")

    # Requires a nonnegative opening balance stored
    # as integer cents within SQLite's storage limit.

    if type(opening_balance_cents) is not int:
        raise ValueError("Opening balance must be integer cents.")

    if opening_balance_cents < 0:
        raise ValueError("Opening balance cannot be negative.")

    if opening_balance_cents > 9223372036854775807:
        raise ValueError("Opening balance exceeds storage limit.")

    # Confirms that the account owner exists
    # before creating the financial account.

    user = db.session.get(User, user_id)

    if user is None:
        raise ValueError("User does not exist.")

    account = Account(
        user_id=user_id,
        name=name,
        account_type=account_type,
        opening_balance_cents=opening_balance_cents
    )

    db.session.add(account)

    # Commits the new account and rolls back the
    # database session if persistence fails.

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return account