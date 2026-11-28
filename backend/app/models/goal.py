from app.extensions import db


class Goal(db.Model):
    __tablename__ = "goals"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    bucket_id = db.Column(
        db.Integer,
        db.ForeignKey("buckets.id"),
        nullable=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    target_amount_cents = db.Column(
        db.BigInteger,
        nullable=False
    )

    target_date = db.Column(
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