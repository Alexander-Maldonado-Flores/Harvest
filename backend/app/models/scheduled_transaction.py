# Harvest Scheduled Transaction Model

from app.extensions import db


class ScheduledTransaction(db.Model):

    __tablename__ = "scheduled_transactions"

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

    description = db.Column(
        db.String(255),
        nullable=True
    )

    frequency = db.Column(
        db.String(20),
        nullable=False
    )

    start_date = db.Column(
        db.Date,
        nullable=False
    )

    end_date = db.Column(
        db.Date,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.current_timestamp(),
        nullable=False
    )

    archived_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    __table_args__ = (

        db.CheckConstraint(
            "transaction_type IN ('deposit', 'withdrawal')",
            name="ck_schedule_transaction_type"
        ),

        db.CheckConstraint(
            "amount_cents > 0",
            name="ck_schedule_positive_amount"
        ),

        db.CheckConstraint(
            "frequency IN "
            "('once', 'daily', 'weekly', "
            "'biweekly', 'monthly', 'yearly')",
            name="ck_schedule_frequency"
        ),

        db.CheckConstraint(
            "end_date IS NULL OR end_date >= start_date",
            name="ck_schedule_date_range"
        ),

    )