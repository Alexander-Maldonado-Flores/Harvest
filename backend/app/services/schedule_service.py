# Harvest Scheduling Service

from datetime import date

from app.extensions import db
from app.models import Account, ScheduledTransaction

from app.services.recurrence_service import (
    SUPPORTED_FREQUENCIES,
    generate_occurrence_dates
)

# Limits calendar event generation to prevent
# excessively large financial event collections.

MAX_CALENDAR_EVENTS = 10000


def get_user_schedules(user_id):
    """Retrieve active scheduled transactions."""

    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    # Retrieves active financial schedules in chronological
    # order while excluding archived records.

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

    # Validates financial identifiers, transaction types
    # and positive integer-cent amounts.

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

    # Validates recurrence frequency and ensures
    # the optional end date does not precede the start date.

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

    # Normalizes optional schedule descriptions
    # and enforces the maximum character length.

    if description is not None:

        if not isinstance(description, str):
            raise ValueError("Description must be text.")

        description = description.strip()

        if len(description) > 255:
            raise ValueError(
                "Description cannot exceed 255 characters."
            )

    # Verifies ownership and eligibility of the
    # financial account associated with the schedule.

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

    # Persists the planned transaction and rolls back
    # the database session if the commit fails.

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

    # Validates the inclusive date range requested
    # for calendar event generation.

    if type(range_start) is not date:
        raise ValueError("Invalid range start date.")

    if type(range_end) is not date:
        raise ValueError("Invalid range end date.")

    if range_start > range_end:
        raise ValueError("Invalid date range.")

    schedules = get_user_schedules(user_id)

    events = []

    # Processes active schedules and verifies their
    # associated financial account ownership.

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

        # Expands each recurring schedule into individual
        # occurrence dates within the requested date range.

        occurrence_dates = generate_occurrence_dates(
            start_date=schedule.start_date,
            frequency=schedule.frequency,
            range_start=range_start,
            range_end=range_end,
            end_date=schedule.end_date
        )

        # Converts recurrence dates into planned calendar
        # events while enforcing the maximum event limit.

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

    # Sorts calendar events chronologically and uses
    # schedule IDs to resolve events on the same date.

    events.sort(
        key=lambda event: (
            event["transaction_date"],
            event["schedule_id"]
        )
    )

    return events