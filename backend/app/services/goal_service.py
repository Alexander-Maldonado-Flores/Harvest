# Harvest Goal Service

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from app.extensions import db
from app.models import Goal, User, Bucket

from app.services.bucket_service import calculate_bucket_funding


def get_user_goals(user_id):
    """Retrieve active financial goals belonging to a user."""

    # Retrieves active financial goals belonging to the
    # specified user while excluding archived goals.

    return Goal.query.filter_by(
        user_id=user_id,
        archived_at=None
    ).order_by(Goal.id).all()


def create_goal(
    user_id,
    name,
    target_amount_cents,
    bucket_id=None,
    target_date=None
):
    """Create a financial goal for an existing user."""

    # Validates the user identifier and normalizes
    # the financial goal name.

    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    if not isinstance(name, str):
        raise ValueError("Goal name must be text.")

    name = name.strip()

    if not name:
        raise ValueError("Goal name cannot be empty.")

    if len(name) > 100:
        raise ValueError("Goal name cannot exceed 100 characters.")

    # Requires a positive financial target stored as
    # integer cents within the database storage limit.

    if type(target_amount_cents) is not int:
        raise ValueError("Target amount must be integer cents.")

    if target_amount_cents <= 0:
        raise ValueError("Target amount must be positive.")

    if target_amount_cents > 9223372036854775807:
        raise ValueError("Target amount exceeds storage limit.")

    if target_date is not None:
        if type(target_date) is not date:
            raise ValueError("Invalid target date.")

    user = db.session.get(User, user_id)

    if user is None:
        raise ValueError("User does not exist.")

    # Verifies that an optional associated bucket
    # is active and belongs to the goal owner.

    if bucket_id is not None:

        if type(bucket_id) is not int or bucket_id <= 0:
            raise ValueError("Invalid bucket ID.")

        bucket = Bucket.query.filter_by(
            id=bucket_id,
            user_id=user_id,
            archived_at=None
        ).first()

        if bucket is None:
            raise ValueError("Active bucket not found.")

    goal = Goal(
        user_id=user_id,
        bucket_id=bucket_id,
        name=name,
        target_amount_cents=target_amount_cents,
        target_date=target_date
    )

    db.session.add(goal)

    # Commits the financial goal and rolls back
    # the database session if persistence fails.

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return goal


def calculate_goal_progress(user_id, goal_id):
    """Calculate recorded funding progress toward a goal."""

    goal = Goal.query.filter_by(
        id=goal_id,
        user_id=user_id,
        archived_at=None
    ).first()

    if goal is None:
        raise ValueError("Active goal not found.")

    target = goal.target_amount_cents

    if target <= 0:
        raise ValueError("Goal target must be positive.")

    # Retrieves recorded funding from the associated
    # bucket or defaults to zero for an independent goal.

    funding = 0

    if goal.bucket_id is not None:
        funding = calculate_bucket_funding(
            user_id,
            goal.bucket_id
        )

    # Calculates goal progress using Decimal arithmetic
    # and rounds the percentage to two decimal places
    # using conventional half-up rounding.

    percentage = (
        Decimal(funding)
        / Decimal(target)
        * Decimal("100")
    ).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    # Prevents the remaining target amount from becoming
    # negative when funding exceeds the financial goal.

    remaining = max(0, target - funding)

    return {
        "allocated_amount_cents": funding,
        "remaining_amount_cents": remaining,
        "progress_percentage": str(percentage),
        "is_completed": funding >= target
    }


def get_goal_summary(user_id, goal_id):
    """Prepare a financial goal and its calculated progress."""

    goal = Goal.query.filter_by(
        id=goal_id,
        user_id=user_id,
        archived_at=None
    ).first()

    if goal is None:
        raise ValueError("Active goal not found.")

    # Combines stored goal information with calculated
    # progress for consumption by the frontend.

    progress = calculate_goal_progress(
        user_id,
        goal_id
    )

    return {
        "id": goal.id,
        "name": goal.name,
        "bucket_id": goal.bucket_id,
        "target_amount_cents": goal.target_amount_cents,
        "target_date": (
            goal.target_date.isoformat()
            if goal.target_date is not None
            else None
        ),
        **progress
    }