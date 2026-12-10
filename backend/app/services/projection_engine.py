# Harvest Financial Projection Engine

from datetime import date, timedelta
from decimal import Decimal, localcontext

from app.services.account_service import (
    get_user_accounts,
    calculate_account_balance
)

from app.services.schedule_service import (
    generate_calendar_events
)

from app.services.interest_service import (
    calculate_interest,
    parse_annual_rate,
    round_to_cents
)

from app.services.scenario_service import (
    generate_scenario_events
)

# Restricts the projection engine to supported
# asset accounts such as checking, savings and cash.

SUPPORTED_ASSET_TYPES = (
    "checking",
    "savings",
    "cash"
)

# Limits projection duration and event volume
# to control computational workload.

MAX_PROJECTION_DAYS = 3650
MAX_PROJECTION_EVENTS = 20000


def prepare_interest_settings(balances, interest_settings):
    """Validate optional account-level interest assumptions."""

    # Initializes optional account-specific interest
    # assumptions and validates the settings structure.

    if interest_settings is None:
        interest_settings = {}

    if not isinstance(interest_settings, dict):
        raise ValueError(
            "Interest settings must be a dictionary."
        )

    settings = {}

    for account_id, options in interest_settings.items():

        if type(account_id) is not int:
            raise ValueError("Invalid interest account ID.")

        if account_id not in balances:
            raise ValueError(
                "Interest account not found."
            )

        if not isinstance(options, dict):
            raise ValueError(
                "Account interest settings must be a dictionary."
            )

        annual_rate = options.get("annual_rate", "0")
        model = options.get("interest_model", "none")
        frequency = options.get("compounds_per_year", 12)

        # Reuses the interest service to validate rates,
        # calculation models and compounding frequencies.

        calculate_interest(
            principal_cents=0,
            annual_rate=annual_rate,
            days=0,
            interest_model=model,
            compounds_per_year=frequency
        )

        settings[account_id] = {
            "annual_rate": parse_annual_rate(annual_rate),
            "interest_model": model,
            "compounds_per_year": frequency
        }

    return settings


def accrue_projection_interest(
    balances,
    accrued_interest,
    settings,
    days
):
    """Accrue estimated interest between financial events."""

    if days <= 0:
        return

    # Converts the elapsed interval between financial
    # events into fractional years for interest calculations.

    years = Decimal(days) / Decimal("365")

    for account_id, options in settings.items():

        rate = options["annual_rate"]
        model = options["interest_model"]

        if model == "none" or rate == 0:
            continue

        # Includes previously accrued interest in the principal
        # only when using the compound interest model.

        principal = balances[account_id]

        if model == "compound":
            principal += accrued_interest[account_id]

        # Prevents interest earnings from being calculated
        # on nonpositive principal balances.

        if principal <= 0:
            continue

        if model == "simple":

            interest = principal * rate * years

        else:

            periods = Decimal(
                options["compounds_per_year"]
            )

            growth_factor = (
                Decimal("1") + rate / periods
            ) ** (periods * years)

            interest = principal * (
                growth_factor - Decimal("1")
            )

        # Accumulates unrounded interest to avoid
        # repeated rounding during the projection.

        accrued_interest[account_id] += interest


def projected_total(balances, accrued_interest):
    """Return combined projected balance in integer cents."""

    # Combines each account balance with its accrued
    # interest and rounds individual account totals to cents.

    return sum(
        round_to_cents(
            balances[account_id]
            + accrued_interest[account_id]
        )
        for account_id in balances
    )


def generate_projection(
    user_id,
    end_date,
    interest_settings=None,
    hypothetical_schedules=None
):
    """Generate a read-only financial projection."""

    # Establishes a high-precision Decimal context
    # for the entire financial projection.

    with localcontext() as context:

        context.prec = 50

        return _generate_projection(
            user_id,
            end_date,
            interest_settings,
            hypothetical_schedules
        )


def _generate_projection(
    user_id,
    end_date,
    interest_settings,
    hypothetical_schedules
):

    # Validates the user identifier, projection end date
    # and maximum supported forecasting period.

    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    if type(end_date) is not date:
        raise ValueError("Invalid projection end date.")

    today = date.today()

    if end_date < today:
        raise ValueError(
            "Projection end date cannot precede today."
        )

    if (end_date - today).days > MAX_PROJECTION_DAYS:
        raise ValueError(
            "Projection exceeds supported date range."
        )

    if hypothetical_schedules is None:
        hypothetical_schedules = []

    if not isinstance(hypothetical_schedules, list):
        raise ValueError(
            "Hypothetical schedules must be a list."
        )

    # Retrieves the user's financial accounts to establish
    # the starting point of the projection.

    accounts = get_user_accounts(user_id)

    balances = {}

    # Calculates current balances for supported asset accounts
    # and converts them to Decimal for projection calculations.

    for account in accounts:

        if account.account_type in SUPPORTED_ASSET_TYPES:

            balances[account.id] = Decimal(
                calculate_account_balance(
                    user_id,
                    account.id
                )
            )

    starting_balances = balances.copy()

    starting_balance = int(sum(balances.values()))

    # Tracks estimated interest separately from account
    # principal throughout the simulation.

    accrued_interest = {
        account_id: Decimal("0")
        for account_id in balances
    }

    settings = prepare_interest_settings(
        balances,
        interest_settings
    )

    total_deposits = 0
    total_withdrawals = 0

    hypothetical_deposits = 0
    hypothetical_withdrawals = 0

    # Generates future planned and hypothetical transactions
    # beginning after today's actual account balance.

    if end_date > today:

        range_start = today + timedelta(days=1)

        planned_events = generate_calendar_events(
            user_id,
            range_start,
            end_date
        )

        hypothetical_events = generate_scenario_events(
            account_ids=set(balances),
            range_start=range_start,
            range_end=end_date,
            hypothetical_schedules=hypothetical_schedules
        )

    else:

        if hypothetical_schedules:
            raise ValueError(
                "Hypothetical schedules require a future projection."
            )

        planned_events = []
        hypothetical_events = []

    # Combines existing financial schedules and hypothetical
    # scenario events into a single projection event collection.

    events = planned_events + hypothetical_events

    if len(events) > MAX_PROJECTION_EVENTS:
        raise ValueError(
            "Projection exceeds supported event limit."
        )

    # Establishes deterministic event ordering by date,
    # planned or hypothetical status and schedule identifier.

    events.sort(
        key=lambda event: (
            event["transaction_date"],
            event["status"] == "hypothetical",
            event.get(
                "schedule_id",
                event.get("scenario_schedule_id", 0)
            )
        )
    )

    timeline = [{
        "date": today.isoformat(),
        "balance_cents": starting_balance
    }]

    # Groups financial events by date so interest accrues
    # once between event dates rather than between
    # individual transactions occurring on the same day.

    events_by_date = {}

    for event in events:

        event_date = event["transaction_date"]

        if event_date not in events_by_date:
            events_by_date[event_date] = []

        events_by_date[event_date].append(event)

    previous_date = today

    # Processes financial events chronologically and
    # calculates interest over each elapsed time interval.

    for event_date in sorted(events_by_date):

        current_date = date.fromisoformat(event_date)

        elapsed_days = (
            current_date - previous_date
        ).days

        # Accrues interest before applying the financial
        # transactions occurring on the current event date.

        accrue_projection_interest(
            balances,
            accrued_interest,
            settings,
            elapsed_days
        )

        # Applies all deposits and withdrawals occurring
        # on the same financial event date.

        for event in events_by_date[event_date]:

            account_id = event["account_id"]
            amount = event["amount_cents"]

            if account_id not in balances:
                raise ValueError(
                    "Unsupported projection account."
                )

            # Identifies hypothetical activity so scenario
            # cash flows can be tracked separately.

            is_hypothetical = (
                event["status"] == "hypothetical"
            )

            # Updates account balances and cumulative cash
            # flows according to the financial event type.

            if event["transaction_type"] == "deposit":

                balances[account_id] += Decimal(amount)
                total_deposits += amount

                if is_hypothetical:
                    hypothetical_deposits += amount

            elif event["transaction_type"] == "withdrawal":

                balances[account_id] -= Decimal(amount)
                total_withdrawals += amount

                if is_hypothetical:
                    hypothetical_withdrawals += amount

            else:
                raise ValueError(
                    "Unsupported projection transaction."
                )

        # Records a projected balance after processing
        # all financial events occurring on this date.

        timeline.append({
            "date": event_date,
            "balance_cents": projected_total(
                balances,
                accrued_interest
            )
        })

        previous_date = current_date

    # Calculates interest from the final processed event
    # through the requested projection end date.

    remaining_days = (
        end_date - previous_date
    ).days

    accrue_projection_interest(
        balances,
        accrued_interest,
        settings,
        remaining_days
    )

    ending_balance = projected_total(
        balances,
        accrued_interest
    )

    if timeline[-1]["date"] != end_date.isoformat():

        timeline.append({
            "date": end_date.isoformat(),
            "balance_cents": ending_balance
        })

    # Prepares individual account results including original
    # balances, earned interest and projected balances.

    account_results = []

    for account in accounts:

        if account.id not in balances:
            continue

        interest_cents = round_to_cents(
            accrued_interest[account.id]
        )

        account_results.append({
            "account_id": account.id,
            "name": account.name,
            "account_type": account.account_type,
            "starting_balance_cents": int(
                starting_balances[account.id]
            ),
            "interest_earned_cents": interest_cents,
            "projected_balance_cents": round_to_cents(
                balances[account.id]
                + accrued_interest[account.id]
            )
        })

    # Aggregates rounded interest earnings across
    # all accounts included in the financial projection.

    total_interest = sum(
        item["interest_earned_cents"]
        for item in account_results
    )

    # Returns a structured projection summary containing
    # cash flows, interest, hypothetical activity,
    # account-level results and the financial timeline.

    return {
        "start_date": today.isoformat(),
        "end_date": end_date.isoformat(),
        "starting_balance_cents": starting_balance,
        "total_deposits_cents": total_deposits,
        "total_withdrawals_cents": total_withdrawals,
        "net_cash_flow_cents": (
            total_deposits - total_withdrawals
        ),
        "total_interest_cents": total_interest,
        "hypothetical_deposits_cents": hypothetical_deposits,
        "hypothetical_withdrawals_cents": hypothetical_withdrawals,
        "hypothetical_event_count": len(hypothetical_events),
        "projected_balance_cents": ending_balance,
        "accounts": account_results,
        "timeline": timeline
    }


def compare_projections(
    user_id,
    end_date,
    interest_settings=None,
    hypothetical_schedules=None
):
    """Compare a baseline against a hypothetical financial plan."""

    # Generates a baseline forecast using existing
    # financial schedules without hypothetical activity.

    baseline = generate_projection(
        user_id,
        end_date,
        interest_settings
    )

    # Generates an alternative forecast using the same
    # assumptions plus the proposed hypothetical schedules.

    alternative = generate_projection(
        user_id,
        end_date,
        interest_settings,
        hypothetical_schedules
    )

    # Measures the financial impact of the hypothetical
    # scenario by comparing projected balances and interest.

    difference = (
        alternative["projected_balance_cents"]
        - baseline["projected_balance_cents"]
    )

    interest_difference = (
        alternative["total_interest_cents"]
        - baseline["total_interest_cents"]
    )

    return {
        "baseline": baseline,
        "alternative": alternative,
        "difference_cents": difference,
        "interest_difference_cents": interest_difference
    }