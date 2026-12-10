from app.extensions import db

# Defines the allocation model used to distribute existing
# transaction funds among savings buckets.

class Allocation(db.Model):
    __tablename__ = "allocations"

    # Uniquely identifies each financial allocation

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Associates each allocation with a user through
    # a required foreign key relationship.

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # Links the allocation to its original financial
    # transaction to maintain traceability of funds.

    transaction_id = db.Column(
        db.Integer,
        db.ForeignKey("transactions.id"),
        nullable=False
    )

    # Identifies the savings bucket to which the
    # transaction funds are allocated.

    bucket_id = db.Column(
        db.Integer,
        db.ForeignKey("buckets.id"),
        nullable=False
    )

    # Stores the allocated monetary amount as integer cents
    # to maintain consistent financial precision.

    amount_cents = db.Column(
        db.BigInteger,
        nullable=False
    )

    # Enforces a positive allocation amount at the database
    # level to prevent zero or negative allocations.

    __table_args__ = (
        db.CheckConstraint(
            "amount_cents > 0",
            name="ck_allocation_positive_amount"
        ),
    )