from app.extensions import db


# Defines the financial goal model used to establish
# savings targets and optional completion dates.

class Goal(db.Model):
    __tablename__ = "goals"

    # Uniquely identifies each financial goal.

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Associates each financial goal with its owner
    # through a required foreign key.

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # Optionally associates a financial goal with a savings
    # bucket through a foreign key.

    bucket_id = db.Column(
        db.Integer,
        db.ForeignKey("buckets.id"),
        nullable=True
    )

    # Stores the required name used to identify the goal.

    name = db.Column(
        db.String(100),
        nullable=False
    )

    # Stores the required financial target as integer cents
    # to maintain consistent monetary precision.

    target_amount_cents = db.Column(
        db.BigInteger,
        nullable=False
    )

    # Stores an optional target date for achieving
    # the financial goal.

    target_date = db.Column(
        db.Date,
        nullable=True
    )

    # Automatically records when the financial goal was created.

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.current_timestamp(),
        nullable=False
    )

    # Supports archiving a financial goal while retaining
    # its database record.

    archived_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )