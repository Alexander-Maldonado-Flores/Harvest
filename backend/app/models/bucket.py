from app.extensions import db

# Defines the savings bucket model used to organize
# existing funds into different financial categories.

class Bucket(db.Model):
    __tablename__ = "buckets"

    # Uniquely identifies each bucket so related
    # financial records can reference it.

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Associates each savings bucket with an existing
    # user through a required foreign key.

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # Stores the required name used to identify
    # the savings bucket.

    name = db.Column(
        db.String(100),
        nullable=False
    )

    # Automatically records when the savings bucket
    # was created.

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.current_timestamp(),
        nullable=False
    )

    # Supports archiving buckets without permanently
    # deleting their associated financial records.

    archived_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )
