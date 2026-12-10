# Harvest What-If Scenario Service

from datetime import date

from app.services.recurrence_service import (
    SUPPORTED_FREQUENCIES,
    generate_occurrence_dates
)

# Limits hypothetical schedules, generated events
# and monetary amounts to supported ranges.

MAX_SCENARIO_EVENTS = 10000
MAX_SCENARIO_SCHEDULES = 100
MAX_AMOUNT_CENTS = 9223372036854775807


def parse_scenario_date(value, field_name):

    # Requires hypothetical transaction dates to use
    # the canonical YYYY-MM-DD string format.

    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must use YYYY-MM-DD."
        )

    try:
        parsed = date.fromisoformat(value)

        if parsed.isoformat() != value:
            raise ValueError("Noncanonical date.")

        return parsed

    except ValueError:
        raise ValueError(
            f"{field_name} must use YYYY-MM-DD."
        ) from None


def generate_scenario_events(
    account_ids,
    range_start,
    range_end,
    hypothetical_schedules=None
):
    """Generate hypothetical events without database writes."""

    # Validates the scenario date range and the
    # structure of hypothetical schedule inputs.

    if type(range_start) is not date:
        raise ValueError("Invalid scenario start date.")

    if type(range_end) is not date:
        raise ValueError("Invalid scenario end date.")

    if range_start > range_end:
        raise ValueError("Invalid scenario date range.")

    if hypothetical_schedules is None:
        hypothetical_schedules = []

    if not isinstance(hypothetical_schedules, list):
        raise ValueError(
            "Hypothetical schedules must be a list."
        )

    if len(hypothetical_schedules) > MAX_SCENARIO_SCHEDULES:
        raise ValueError("Too many hypothetical schedules.")

    events = []

    # Processes hypothetical schedules using sequential
    # identifiers without creating database records.

    for index, schedule in enumerate(
        hypothetical_schedules,
        start=1
    ):

        if not isinstance(schedule, dict):
            raise ValueError(
                "Each hypothetical schedule must be an object."
            )

        # Restricts hypothetical activity to accounts
        # included in the current financial projection.

        account_id = schedule.get("account_id")

        if (
            type(account_id) is not int
            or account_id not in account_ids
        ):
            raise ValueError(
                "Scenario account not found."
            )

        # Validates hypothetical transaction types
        # and positive integer-cent monetary amounts.

        transaction_type = schedule.get(
            "transaction_type"
        )

        if transaction_type not in (
            "deposit",
            "withdrawal"
        ):
            raise ValueError(
                "Invalid scenario transaction type."
            )

        amount = schedule.get("amount_cents")

        if type(amount) is not int:
            raise ValueError(
                "Scenario amount must be integer cents."
            )

        if amount <= 0 or amount > MAX_AMOUNT_CENTS:
            raise ValueError(
                "Invalid scenario amount."
            )

        # Validates recurrence frequency and defaults
        # unspecified schedules to one-time transactions.

        frequency = schedule.get(
            "frequency",
            "once"
        )

        if frequency not in SUPPORTED_FREQUENCIES:
            raise ValueError(
                "Unsupported scenario frequency."
            )

        # Validates hypothetical schedule dates against
        # the projection range and schedule boundaries.

        start_date = parse_scenario_date(
            schedule.get("start_date"),
            "Scenario start date"
        )

        if start_date < range_start:
            raise ValueError(
                "Scenario cannot start before projection range."
            )

        end_date = schedule.get("end_date")

        if end_date is not None:

            end_date = parse_scenario_date(
                end_date,
                "Scenario end date"
            )

            if end_date < start_date:
                raise ValueError(
                    "Scenario end date cannot precede start date."
                )

        # Normalizes optional hypothetical transaction
        # descriptions and enforces their length limit.

        description = schedule.get("description")

        if description is not None:

            if not isinstance(description, str):
                raise ValueError(
                    "Scenario description must be text."
                )

            description = description.strip()

            if len(description) > 255:
                raise ValueError(
                    "Scenario description is too long."
                )

        # Reuses the recurrence service to generate
        # individual hypothetical financial event dates.

        occurrence_dates = generate_occurrence_dates(
            start_date=start_date,
            frequency=frequency,
            range_start=range_start,
            range_end=range_end,
            end_date=end_date
        )

        # Constructs temporary hypothetical event dictionaries
        # while enforcing the scenario event limit.

        for occurrence_date in occurrence_dates:

            if len(events) >= MAX_SCENARIO_EVENTS:
                raise ValueError(
                    "Scenario exceeds supported event limit."
                )

            events.append({
                "event_id": (
                    f"hypothetical:{index}:"
                    f"{occurrence_date.isoformat()}"
                ),
                "scenario_schedule_id": index,
                "account_id": account_id,
                "transaction_type": transaction_type,
                "amount_cents": amount,
                "frequency": frequency,
                "description": description,
                "transaction_date": occurrence_date.isoformat(),
                "status": "hypothetical"
            })

    # Returns hypothetical events in chronological order
    # using scenario schedule identifiers to resolve date ties.

    events.sort(
        key=lambda event: (
            event["transaction_date"],
            event["scenario_schedule_id"]
        )
    )

    return events