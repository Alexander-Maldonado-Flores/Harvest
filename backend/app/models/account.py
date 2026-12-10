from app.extensions import db

# Defines the financial account model and maps it to the accounts table
# in the Harvest database.

class Account(db.Model):
    __tablename__ = "accounts"

    # Uniquely identifies each financial account.

    id = db.Column(db.Integer, primary_key=True)

    # Links the financial account to its owner through the user's primary key.

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # Stores the account name and financial account type used to identify and
    # categorize accounts.

    name = db.Column(
        db.String(100),
        nullable=False
    )

    account_type = db.Column(
        db.String(30),
        nullable=False
    )

    # Stores the initial account balance as integer cents to avoid floating-point
    # errors in monetary storage. Defaults to zero when no opening balance is
    # supplied.

    opening_balance_cents = db.Column(
        db.BigInteger,
        nullable=False,
        default=0
    )

    # Automatically records when the financial account was created using the
    # database's current timestamp.

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.current_timestamp(),
        nullable=False
    )