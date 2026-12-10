# Harvest Scheduled Transaction Model

from app.extensions import db

# Defines planned financial transactions used for
# calendar scheduling and future financial projections.

class ScheduledTransaction(db.Model):

    __tablename__ = "scheduled_transactions"

    # Uniquely identifies each scheduled transaction.

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Associates each scheduled transaction with a user
    # and the financial account affected by the activity.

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

    # Determines whether the planned activity is
    # a deposit or withdrawal.

    transaction_type = db.Column(
        db.String(20),
        nullable=False
    )

    # Stores the planned transaction amount as integer
    # cents to maintain monetary precision.

    amount_cents = db.Column(
        db.BigInteger,
        nullable=False
    )

    # Allows an optional description of the scheduled
    # financial activity.

    description = db.Column(
        db.String(255),
        nullable=True
    )

    # Determines how often the scheduled transaction
    # occurs, including one-time and recurring activity.

    frequency = db.Column(
        db.String(20),
        nullable=False
    )

    # Establishes the required starting date and optional
    # ending date of the scheduled financial activity.

    start_date = db.Column(
        db.Date,
        nullable=False
    )

    end_date = db.Column(
        db.Date,
        nullable=True
    )

    # Automatically records when the scheduled
    # transaction was created.

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.current_timestamp(),
        nullable=False
    )

    # Supports archiving scheduled transactions
    # without permanently deleting their records.

    archived_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    # Enforces database-level validation of transaction
    # types, amounts, recurrence frequencies and date ranges.

    __table_args__ = (

        # Restricts scheduled activity to deposits and withdrawals.

        db.CheckConstraint(
            "transaction_type IN ('deposit', 'withdrawal')",
            name="ck_schedule_transaction_type"
        ),

        # Prevents zero or negative scheduled transaction amounts.

        db.CheckConstraint(
            "amount_cents > 0",
            name="ck_schedule_positive_amount"
        ),

        # Restricts recurrence frequencies to the
        # scheduling options supported by Harvest.

        db.CheckConstraint(
            "frequency IN "
            "('once', 'daily', 'weekly', "
            "'biweekly', 'monthly', 'yearly')",
            name="ck_schedule_frequency"
        ),

        # Allows an unspecified end date while preventing
        # schedules from ending before their start date.

        db.CheckConstraint(
            "end_date IS NULL OR end_date >= start_date",
            name="ck_schedule_date_range"
        ),

    )