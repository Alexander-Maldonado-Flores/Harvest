# Harvest Scheduling Service

from datetime import date

from app.extensions import db
from app.models import Account, ScheduledTransaction

from app.services.recurrence_service import (
    SUPPORTED_FREQUENCIES,
    generate_occurrence_dates
)


MAX_CALENDAR_EVENTS = 10000


def get_user_schedules(user_id):
    """Retrieve active scheduled transactions."""

    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    return ScheduledTransaction.query.filter_by(
        user_id=user_id,
        archived_at=None
    ).order_by(
        ScheduledTransaction.start_date,
        ScheduledTransaction.id
    ).all()


def create_schedule(
    user_id,
    account_id,
    transaction_type,
    amount_cents,
    frequency,
    start_date,
    end_date=None,
    description=None
):
    """Create a planned financial transaction."""

    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    if type(account_id) is not int or account_id <= 0:
        raise ValueError("Invalid account ID.")

    if transaction_type not in ("deposit", "withdrawal"):
        raise ValueError("Invalid transaction type.")

    if type(amount_cents) is not int:
        raise ValueError("Amount must be integer cents.")

    if amount_cents <= 0:
        raise ValueError("Amount must be positive.")

    if amount_cents > 9223372036854775807:
        raise ValueError("Amount exceeds storage limit.")

    if frequency not in SUPPORTED_FREQUENCIES:
        raise ValueError("Unsupported recurrence frequency.")

    if type(start_date) is not date:
        raise ValueError("Invalid start date.")

    if end_date is not None:

        if type(end_date) is not date:
            raise ValueError("Invalid end date.")

        if end_date < start_date:
            raise ValueError(
                "End date cannot precede start date."
            )

    if description is not None:

        if not isinstance(description, str):
            raise ValueError("Description must be text.")

        description = description.strip()

        if len(description) > 255:
            raise ValueError(
                "Description cannot exceed 255 characters."
            )

    account = Account.query.filter_by(
        id=account_id,
        user_id=user_id
    ).first()

    if account is None:
        raise ValueError("Account not found.")

    if account.account_type not in (
        "checking", "savings", "cash"
    ):
        raise ValueError("Unsupported account type.")

    schedule = ScheduledTransaction(
        user_id=user_id,
        account_id=account_id,
        transaction_type=transaction_type,
        amount_cents=amount_cents,
        frequency=frequency,
        start_date=start_date,
        end_date=end_date,
        description=description
    )

    db.session.add(schedule)

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return schedule


def generate_calendar_events(
    user_id,
    range_start,
    range_end
):
    """Generate planned events within an inclusive date range."""

    if type(range_start) is not date:
        raise ValueError("Invalid range start date.")

    if type(range_end) is not date:
        raise ValueError("Invalid range end date.")

    if range_start > range_end:
        raise ValueError("Invalid date range.")

    schedules = get_user_schedules(user_id)

    events = []

    for schedule in schedules:

        account = Account.query.filter_by(
            id=schedule.account_id,
            user_id=user_id
        ).first()

        if account is None:
            raise ValueError("Invalid schedule account ownership.")

        if account.account_type not in (
            "checking", "savings", "cash"
        ):
            raise ValueError("Unsupported schedule account type.")

        occurrence_dates = generate_occurrence_dates(
            start_date=schedule.start_date,
            frequency=schedule.frequency,
            range_start=range_start,
            range_end=range_end,
            end_date=schedule.end_date
        )

        for occurrence_date in occurrence_dates:

            if len(events) >= MAX_CALENDAR_EVENTS:
                raise ValueError(
                    "Calendar exceeds supported event limit."
                )

            events.append({
                "event_id": (
                    f"{schedule.id}:"
                    f"{occurrence_date.isoformat()}"
                ),
                "schedule_id": schedule.id,
                "account_id": schedule.account_id,
                "transaction_type": schedule.transaction_type,
                "amount_cents": schedule.amount_cents,
                "description": schedule.description,
                "frequency": schedule.frequency,
                "transaction_date": occurrence_date.isoformat(),
                "status": "planned"
            })

    events.sort(
        key=lambda event: (
            event["transaction_date"],
            event["schedule_id"]
        )
    )

    return events