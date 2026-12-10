# Harvest Calendar API
# Reuse reference:
# https://flask.palletsprojects.com/en/stable/blueprints/

from datetime import date

from flask import Blueprint, current_app, jsonify, request

from app.services.schedule_service import (
    get_user_schedules,
    create_schedule,
    generate_calendar_events
)

# Groups REST API endpoints for scheduled transactions
# and financial calendar event generation.

calendar_bp = Blueprint("calendar", __name__)


def parse_date(value, field_name, required=True):
    """Validate and parse a canonical ISO date."""

    # Allows optional dates while enforcing canonical
    # ISO formatting for supplied date values.

    if value is None and not required:
        return None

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


def serialize_schedule(schedule):
    """Convert a scheduled transaction into JSON data."""

    # Converts scheduled transaction records into
    # JSON-compatible data for the frontend.

    return {
        "id": schedule.id,
        "account_id": schedule.account_id,
        "transaction_type": schedule.transaction_type,
        "amount_cents": schedule.amount_cents,
        "description": schedule.description,
        "frequency": schedule.frequency,
        "start_date": schedule.start_date.isoformat(),
        "end_date": (
            schedule.end_date.isoformat()
            if schedule.end_date is not None
            else None
        )
    }


@calendar_bp.get("/schedules")
def list_schedules():

    user_id = current_app.config.get("DEMO_USER_ID")

    if type(user_id) is not int or user_id <= 0:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    schedules = get_user_schedules(user_id)

    result = []

    for schedule in schedules:
        result.append(
            serialize_schedule(schedule)
        )

    return jsonify(result), 200


@calendar_bp.post("/schedules")
def add_schedule():

    user_id = current_app.config.get("DEMO_USER_ID")

    if type(user_id) is not int or user_id <= 0:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A JSON object is required."
        }), 400

    try:

        # Parses required and optional schedule dates
        # before creating a planned financial transaction.

        start_date = parse_date(
            data.get("start_date"),
            "Start date"
        )

        end_date = parse_date(
            data.get("end_date"),
            "End date",
            required=False
        )

        # Delegates schedule validation and persistence
        # to the scheduling service.

        schedule = create_schedule(
            user_id=user_id,
            account_id=data.get("account_id"),
            transaction_type=data.get(
                "transaction_type"
            ),
            amount_cents=data.get("amount_cents"),
            frequency=data.get("frequency"),
            start_date=start_date,
            end_date=end_date,
            description=data.get("description")
        )

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    return jsonify(
        serialize_schedule(schedule)
    ), 201


@calendar_bp.get("/calendar")
def list_calendar_events():

    user_id = current_app.config.get("DEMO_USER_ID")

    if type(user_id) is not int or user_id <= 0:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    try:

        # Retrieves and validates the requested calendar
        # date range from HTTP query parameters.

        range_start = parse_date(
            request.args.get("start_date"),
            "Start date"
        )

        range_end = parse_date(
            request.args.get("end_date"),
            "End date"
        )

        # Generates planned financial occurrences
        # within the requested calendar date range.

        events = generate_calendar_events(
            user_id,
            range_start,
            range_end
        )

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    return jsonify(events), 200