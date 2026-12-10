# Harvest Allocation Service

from datetime import date

from app.extensions import db
from app.models import Allocation, Transaction, Bucket, Account

# Reuses transaction allocation validation to maintain
# consistent financial rules across services.

from app.services.transaction_service import (
    validate_allocation_amount
)


def get_user_allocations(user_id):
    """Retrieve allocations belonging to a user."""

    # Retrieves allocation records belonging to
    # the specified user in consistent ID order.

    return Allocation.query.filter_by(
        user_id=user_id
    ).order_by(Allocation.id).all()


def create_allocation(
    user_id,
    transaction_id,
    bucket_id,
    amount_cents
):
    """Allocate funds from a deposit to a savings bucket."""

    # Requires positive integer identifiers for
    # all records involved in the allocation.

    identifiers = (
        user_id,
        transaction_id,
        bucket_id
    )

    if any(
        type(value) is not int or value <= 0
        for value in identifiers
    ):
        raise ValueError("Invalid allocation identifiers.")

    # Verifies transaction ownership and ensures only
    # completed deposits can fund current savings buckets.

    transaction = Transaction.query.filter_by(
        id=transaction_id,
        user_id=user_id
    ).first()

    if transaction is None:
        raise ValueError("Transaction not found.")

    if transaction.transaction_type != "deposit":
        raise ValueError("Only deposits can fund buckets.")

    if transaction.transaction_date > date.today():
        raise ValueError("Future deposits cannot fund current buckets.")

    # Confirms that the funding account belongs to the
    # user and is a supported financial account type.

    account = Account.query.filter_by(
        id=transaction.account_id,
        user_id=user_id
    ).first()

    if account is None:
        raise ValueError("Transaction account not found.")

    if account.account_type not in (
        "checking", "savings", "cash"
    ):
        raise ValueError("Unsupported funding account type.")

    # Requires an active savings bucket belonging
    # to the same user.

    bucket = Bucket.query.filter_by(
        id=bucket_id,
        user_id=user_id,
        archived_at=None
    ).first()

    if bucket is None:
        raise ValueError("Active bucket not found.")

    # Retrieves previous allocations from the same
    # transaction to calculate how much has already
    # been assigned to savings buckets.

    existing_allocations = Allocation.query.filter_by(
        transaction_id=transaction_id
    ).all()

    existing_total = sum(
        allocation.amount_cents
        for allocation in existing_allocations
    )

    # Prevents allocations from exceeding the original
    # deposit amount by validating the combined total.

    validate_allocation_amount(
        transaction.amount_cents,
        existing_total,
        amount_cents
    )

    allocation = Allocation(
        user_id=user_id,
        transaction_id=transaction_id,
        bucket_id=bucket_id,
        amount_cents=amount_cents
    )

    db.session.add(allocation)

    # Commits the validated allocation or rolls back
    # the database session if persistence fails.

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return allocation