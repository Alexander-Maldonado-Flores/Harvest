from app.extensions import db


class Bucket(db.Model):
    __tablename__ = "buckets"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    name = db.Column(
        db.String(100),
        nullable=False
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
