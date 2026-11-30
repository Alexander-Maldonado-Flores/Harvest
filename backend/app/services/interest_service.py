# Harvest Interest Calculation Service

import re

from decimal import (
    Decimal,
    ROUND_HALF_UP,
    localcontext
)


SUPPORTED_INTEREST_MODELS = (
    "none",
    "simple",
    "compound"
)

SUPPORTED_COMPOUNDING_PERIODS = (
    1,
    2,
    4,
    12,
    365
)

MAX_INTEREST_DAYS = 3650


def parse_annual_rate(annual_rate):
    """Validate a fractional annual interest rate."""

    if not isinstance(annual_rate, str):
        raise ValueError(
            "Annual rate must be a decimal string."
        )

    if not re.fullmatch(
        r"(?:0|[1-9][0-9]*)(?:\.[0-9]{1,12})?",
        annual_rate
    ):
        raise ValueError(
            "Invalid annual interest rate."
        )

    rate = Decimal(annual_rate)

    if rate < 0 or rate > 1:
        raise ValueError(
            "Annual rate must be between 0 and 1."
        )

    return rate


def round_to_cents(amount):
    """Round a Decimal monetary value to integer cents."""

    return int(
        amount.quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def calculate_interest(
    principal_cents,
    annual_rate,
    days,
    interest_model="simple",
    compounds_per_year=12
):
    """Calculate estimated interest in integer cents."""

    if type(principal_cents) is not int:
        raise ValueError(
            "Principal must be integer cents."
        )

    if principal_cents < 0:
        raise ValueError(
            "Principal cannot be negative."
        )

    if principal_cents > 9223372036854775807:
        raise ValueError(
            "Principal exceeds storage limit."
        )

    if type(days) is not int or days < 0:
        raise ValueError(
            "Days must be a nonnegative integer."
        )

    if days > MAX_INTEREST_DAYS:
        raise ValueError(
            "Interest period exceeds supported range."
        )

    if interest_model not in SUPPORTED_INTEREST_MODELS:
        raise ValueError(
            "Unsupported interest model."
        )

    if (
        type(compounds_per_year) is not int
        or compounds_per_year
        not in SUPPORTED_COMPOUNDING_PERIODS
    ):
        raise ValueError(
            "Unsupported compounding frequency."
        )

    rate = parse_annual_rate(annual_rate)

    if (
        interest_model == "none"
        or principal_cents == 0
        or rate == 0
        or days == 0
    ):
        return 0

    with localcontext() as context:

        context.prec = 50

        principal = Decimal(principal_cents)

        years = (
            Decimal(days) / Decimal("365")
        )

        if interest_model == "simple":

            interest = (
                principal * rate * years
            )

        else:

            periods = Decimal(compounds_per_year)

            future_value = principal * (
                Decimal("1") + rate / periods
            ) ** (periods * years)

            interest = future_value - principal

        return round_to_cents(interest)