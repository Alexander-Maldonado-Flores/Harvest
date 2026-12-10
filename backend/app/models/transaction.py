
from app.extensions import db

# Defines the transaction model used to record completed
# deposits and withdrawals within financial accounts.

class Transaction(db.Model):
    __tablename__ = "transactions"

    # Uniquely identifies each financial transaction.

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Associates each transaction with a user and financial
    # account through required foreign key relationships.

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

    # Identifies whether the transaction represents
    # a deposit or withdrawal.

    transaction_type = db.Column(
        db.String(20),
        nullable=False
    )

    # Stores transaction amounts as integer cents to maintain
    # monetary precision during financial calculations.

    amount_cents = db.Column(
        db.BigInteger,
        nullable=False
    )

    # Records the required transaction date and allows
    # an optional description of the financial activity.

    transaction_date = db.Column(
        db.Date,
        nullable=False
    )

    description = db.Column(
        db.String(255),
        nullable=True
    )

    # Enforces database-level financial rules by restricting
    # transaction types and requiring positive monetary amounts.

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
