# Harvest Allocation Service

from datetime import date

from app.extensions import db
from app.models import Allocation, Transaction, Bucket, Account

from app.services.transaction_service import (
    validate_allocation_amount
)


def get_user_allocations(user_id):
    """Retrieve allocations belonging to a user."""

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

    bucket = Bucket.query.filter_by(
        id=bucket_id,
        user_id=user_id,
        archived_at=None
    ).first()

    if bucket is None:
        raise ValueError("Active bucket not found.")

    existing_allocations = Allocation.query.filter_by(
        transaction_id=transaction_id
    ).all()

    existing_total = sum(
        allocation.amount_cents
        for allocation in existing_allocations
    )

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

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return allocation