# Harvest Financial Projection API

from datetime import date

from flask import (
    Blueprint,
    current_app,
    jsonify,
    request
)

from app.services.projection_engine import (
    generate_projection,
    compare_projections,
    MAX_PROJECTION_DAYS,
    MAX_PROJECTION_EVENTS
)

from app.services.interest_service import (
    SUPPORTED_INTEREST_MODELS,
    SUPPORTED_COMPOUNDING_PERIODS
)

from app.services.recurrence_service import (
    SUPPORTED_FREQUENCIES
)

from app.services.scenario_service import (
    MAX_SCENARIO_SCHEDULES
)

# Groups REST API endpoints for financial forecasting,
# hypothetical scenarios and projection capabilities.

projections_bp = Blueprint(
    "projections",
    __name__
)

# Retrieves and validates the configured prototype user.

def get_demo_user_id():

    user_id = current_app.config.get(
        "DEMO_USER_ID"
    )

    if type(user_id) is not int or user_id <= 0:
        return None

    return user_id

# Converts a canonical ISO date string into a
# Python date object for projection calculations.

def parse_projection_date(value):

    if not isinstance(value, str):
        raise ValueError(
            "End date must use YYYY-MM-DD."
        )

    try:

        parsed = date.fromisoformat(value)

        if parsed.isoformat() != value:
            raise ValueError("Noncanonical date.")

        return parsed

    except ValueError:

        raise ValueError(
            "End date must use YYYY-MM-DD."
        ) from None

# Normalizes account-specific interest settings
# received through JSON requests.

def parse_interest_settings(value):

    if value is None:
        return {}

    if not isinstance(value, dict):
        raise ValueError(
            "Interest settings must be an object."
        )

    settings = {}

    for account_id, options in value.items():

        # JSON object keys are strings.
        # Convert canonical positive IDs to integers.

        if (
            not isinstance(account_id, str)
            or not account_id.isascii()
            or not account_id.isdecimal()
            or len(account_id) > 19
            or account_id.startswith("0")
        ):
            raise ValueError(
                "Invalid interest account ID."
            )

        parsed_id = int(account_id)

        if parsed_id > 9223372036854775807:
            raise ValueError(
                "Interest account ID exceeds supported range."
            )

        settings[parsed_id] = options

    return settings

# Extracts and validates the projection date,
# interest assumptions and hypothetical schedules.

def parse_projection_request():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError(
            "Request body must be a JSON object."
        )

    end_date = parse_projection_date(
        data.get("end_date")
    )

    interest_settings = parse_interest_settings(
        data.get("interest_settings")
    )

    hypothetical_schedules = data.get(
        "hypothetical_schedules",
        []
    )

    if not isinstance(hypothetical_schedules, list):
        raise ValueError(
            "Hypothetical schedules must be a list."
        )

    return (
        end_date,
        interest_settings,
        hypothetical_schedules
    )


@projections_bp.post("/projections")
def create_projection():

    user_id = get_demo_user_id()

    if user_id is None:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    try:

        (
            end_date,
            interest_settings,
            hypothetical_schedules
        ) = parse_projection_request()

        # Executes a read-only financial forecast using
        # validated projection inputs.

        result = generate_projection(
            user_id=user_id,
            end_date=end_date,
            interest_settings=interest_settings,
            hypothetical_schedules=hypothetical_schedules
        )

        return jsonify(result), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400


@projections_bp.post("/projections/compare")
def create_projection_comparison():

    user_id = get_demo_user_id()

    if user_id is None:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    try:

        (
            end_date,
            interest_settings,
            hypothetical_schedules
        ) = parse_projection_request()

        # Compares baseline and hypothetical financial
        # projections to calculate scenario differences.

        result = compare_projections(
            user_id=user_id,
            end_date=end_date,
            interest_settings=interest_settings,
            hypothetical_schedules=hypothetical_schedules
        )

        return jsonify(result), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400


@projections_bp.get("/projections/capabilities")

# Exposes supported financial models, calculation limits
# and current prototype capabilities to API clients.

def projection_capabilities():

    return jsonify({
        "supported_account_types": [
            "checking",
            "savings",
            "cash"
        ],
        "supported_interest_models": list(
            SUPPORTED_INTEREST_MODELS
        ),
        "supported_compounding_periods": list(
            SUPPORTED_COMPOUNDING_PERIODS
        ),
        "supported_frequencies": list(
            SUPPORTED_FREQUENCIES
        ),
        "supported_transaction_types": [
            "deposit",
            "withdrawal"
        ],
        "max_projection_days": MAX_PROJECTION_DAYS,
        "max_projection_events": MAX_PROJECTION_EVENTS,
        "max_hypothetical_schedules": MAX_SCENARIO_SCHEDULES,
        "monetary_unit": "integer_cents",
        "annual_rate_format": "fractional_decimal_string",
        "interest_day_count": "Actual/365 Fixed",
        "supports_scenario_comparison": True,
        "supports_saved_projections": False,
        "supports_liabilities": False,
        "supports_loan_amortization": False,
        "projection_persistence": False
    }), 200