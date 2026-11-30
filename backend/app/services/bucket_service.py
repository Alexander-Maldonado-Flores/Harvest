# Harvest Bucket Service

from datetime import date

from app.extensions import db
from app.models import Bucket, User, Allocation, Transaction, Account


def get_user_buckets(user_id):
    """Retrieve all active savings buckets belonging to a user."""

    return Bucket.query.filter_by(
        user_id=user_id,
        archived_at=None
    ).order_by(Bucket.id).all()


def create_bucket(user_id, name):
    """Create a new savings bucket for an existing user."""

    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    if not isinstance(name, str):
        raise ValueError("Bucket name must be text.")

    name = name.strip()

    if not name:
        raise ValueError("Bucket name cannot be empty.")

    if len(name) > 100:
        raise ValueError("Bucket name cannot exceed 100 characters.")

    user = db.session.get(User, user_id)

    if user is None:
        raise ValueError("User does not exist.")

    bucket = Bucket(
        user_id=user_id,
        name=name
    )

    db.session.add(bucket)
    db.session.commit()

    return bucket


def calculate_bucket_funding(user_id, bucket_id):
    """Calculate recorded funding from eligible deposits."""

    bucket = Bucket.query.filter_by(
        id=bucket_id,
        user_id=user_id,
        archived_at=None
    ).first()

    if bucket is None:
        raise ValueError("Active bucket not found.")

    allocations = (
        Allocation.query
        .join(
            Transaction,
            Allocation.transaction_id == Transaction.id
        )
        .join(
            Account,
            Transaction.account_id == Account.id
        )
        .filter(
            Allocation.bucket_id == bucket_id,
            Allocation.user_id == user_id,
            Transaction.user_id == user_id,
            Account.user_id == user_id,
            Transaction.transaction_type == "deposit",
            Transaction.transaction_date <= date.today(),
            Account.account_type.in_(
                ("checking", "savings", "cash")
            )
        )
        .all()
    )

    return sum(
        allocation.amount_cents
        for allocation in allocations
    )