# Harvest Transaction Service

from datetime import date

from app.extensions import db
from app.models import Account, Transaction

# Retrieves only the specified user's transactions
# in chronological order, using IDs to resolve date ties.

def get_user_transactions(user_id):
    """Retrieve transactions belonging to a user."""

    return Transaction.query.filter_by(
        user_id=user_id
    ).order_by(
        Transaction.transaction_date,
        Transaction.id
    ).all()


def create_transaction(
    user_id,
    account_id,
    transaction_type,
    amount_cents,
    transaction_date,
    description=None
):
    """Record a deposit or withdrawal for an owned account."""

    # Validates user and account identifiers before
    # attempting to retrieve database records.

    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    if type(account_id) is not int or account_id <= 0:
        raise ValueError("Invalid account ID.")

    # Restricts financial activity to supported transaction types.

    if transaction_type not in ("deposit", "withdrawal"):
        raise ValueError("Invalid transaction type.")

    # Requires positive integer-cent amounts within
    # SQLite's signed 64-bit integer storage limit.

    if type(amount_cents) is not int:
        raise ValueError("Transaction amount must be integer cents.")

    if amount_cents <= 0:
        raise ValueError("Transaction amount must be positive.")

    if amount_cents > 9223372036854775807:
        raise ValueError("Transaction amount exceeds storage limit.")

    # Validates the transaction date and normalizes optional
    # descriptions before enforcing their character limit.

    if type(transaction_date) is not date:
        raise ValueError("Invalid transaction date.")

    if description is not None:

        if not isinstance(description, str):
            raise ValueError("Description must be text.")

        description = description.strip()

        if len(description) > 255:
            raise ValueError("Description cannot exceed 255 characters.")

    # Verifies that the requested account exists and belongs
    # to the specified user before recording financial activity.

    account = Account.query.filter_by(
        id=account_id,
        user_id=user_id
    ).first()

    if account is None:
        raise ValueError("Account not found.")

    # Restricts transactions to supported financial account types.

    if account.account_type not in (
        "checking", "savings", "cash"
    ):
        raise ValueError("Unsupported account type.")

    # Constructs a transaction using the validated
    # financial information and account references.

    transaction = Transaction(
        user_id=user_id,
        account_id=account_id,
        transaction_type=transaction_type,
        amount_cents=amount_cents,
        transaction_date=transaction_date,
        description=description
    )

    db.session.add(transaction)

    # Commits the transaction to persistent storage and rolls
    # back the database session if the commit fails.

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return transaction


def validate_allocation_amount(
    transaction_amount_cents,
    existing_allocations_cents,
    requested_allocation_cents
):
    """Check that an allocation does not exceed a transaction's amount."""

    # Validates that all amounts involved in the allocation
    # calculation use integer-cent monetary values.

    values = (
        transaction_amount_cents,
        existing_allocations_cents,
        requested_allocation_cents,
    )

    if any(type(value) is not int for value in values):
        raise ValueError("Allocation amounts must be integer cents.")

    # Ensures valid financial amounts before evaluating
    # whether sufficient unallocated funds remain.

    if transaction_amount_cents <= 0:
        raise ValueError("Transaction amount must be positive.")

    if existing_allocations_cents < 0:
        raise ValueError("Existing allocations cannot be negative.")

    if requested_allocation_cents <= 0:
        raise ValueError("Requested allocation must be positive.")

    # Prevents over-allocation by ensuring the combined
    # existing and requested allocations do not exceed
    # the original transaction amount.

    if existing_allocations_cents + requested_allocation_cents > transaction_amount_cents:
        raise ValueError("Allocation exceeds the transaction amount.")

    return True