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


SUPPORTED_ASSET_TYPES = (
    "checking",
    "savings",
    "cash"
)

MAX_PROJECTION_DAYS = 3650
MAX_PROJECTION_EVENTS = 20000


def prepare_interest_settings(balances, interest_settings):
    """Validate optional account-level interest assumptions."""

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

    years = Decimal(days) / Decimal("365")

    for account_id, options in settings.items():

        rate = options["annual_rate"]
        model = options["interest_model"]

        if model == "none" or rate == 0:
            continue

        principal = balances[account_id]

        if model == "compound":
            principal += accrued_interest[account_id]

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

        accrued_interest[account_id] += interest


def projected_total(balances, accrued_interest):
    """Return combined projected balance in integer cents."""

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

    accounts = get_user_accounts(user_id)

    balances = {}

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

    events = planned_events + hypothetical_events

    if len(events) > MAX_PROJECTION_EVENTS:
        raise ValueError(
            "Projection exceeds supported event limit."
        )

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

    events_by_date = {}

    for event in events:

        event_date = event["transaction_date"]

        if event_date not in events_by_date:
            events_by_date[event_date] = []

        events_by_date[event_date].append(event)

    previous_date = today

    for event_date in sorted(events_by_date):

        current_date = date.fromisoformat(event_date)

        elapsed_days = (
            current_date - previous_date
        ).days

        accrue_projection_interest(
            balances,
            accrued_interest,
            settings,
            elapsed_days
        )

        for event in events_by_date[event_date]:

            account_id = event["account_id"]
            amount = event["amount_cents"]

            if account_id not in balances:
                raise ValueError(
                    "Unsupported projection account."
                )

            is_hypothetical = (
                event["status"] == "hypothetical"
            )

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

        timeline.append({
            "date": event_date,
            "balance_cents": projected_total(
                balances,
                accrued_interest
            )
        })

        previous_date = current_date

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

    total_interest = sum(
        item["interest_earned_cents"]
        for item in account_results
    )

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

    baseline = generate_projection(
        user_id,
        end_date,
        interest_settings
    )

    alternative = generate_projection(
        user_id,
        end_date,
        interest_settings,
        hypothetical_schedules
    )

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