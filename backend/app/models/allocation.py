from app.extensions import db


class Allocation(db.Model):
    __tablename__ = "allocations"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    transaction_id = db.Column(
        db.Integer,
        db.ForeignKey("transactions.id"),
        nullable=False
    )

    bucket_id = db.Column(
        db.Integer,
        db.ForeignKey("buckets.id"),
        nullable=False
    )

    amount_cents = db.Column(
        db.BigInteger,
        nullable=False
    )

    __table_args__ = (
        db.CheckConstraint(
            "amount_cents > 0",
            name="ck_allocation_positive_amount"
        ),
    )