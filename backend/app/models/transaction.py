
from app.extensions import db


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    account_id = db.Column(
        db.Integer,
        db.ForeignKey("accounts.id"),
        nullable=False
    )

    transaction_type = db.Column(
        db.String(20),
        nullable=False
    )

    amount_cents = db.Column(
        db.BigInteger,
        nullable=False
    )

    transaction_date = db.Column(
        db.Date,
        nullable=False
    )

    description = db.Column(
        db.String(255),
        nullable=True
    )

    __table_args__ = (
        db.CheckConstraint(
            "transaction_type IN ('deposit', 'withdrawal')",
            name="ck_transaction_type"
        ),
        db.CheckConstraint(
            "amount_cents > 0",
            name="ck_transaction_positive_amount"
        ),
    )
