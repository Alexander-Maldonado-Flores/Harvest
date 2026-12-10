# Harvest Recurrence Service

from calendar import monthrange
from datetime import date, timedelta

# Defines the recurrence frequencies supported
# by Harvest's scheduling and projection services.

SUPPORTED_FREQUENCIES = (
    "once",
    "daily",
    "weekly",
    "biweekly",
    "monthly",
    "yearly"
)

# Limits recurrence iterations to prevent
# excessive processing of long-running schedules.

MAX_OCCURRENCES = 10000


def calculate_monthly_occurrence(start_date, months):

    """Calculate a monthly occurrence using the original day."""

    # Converts the original year and month into a continuous
    # month index so recurrence offsets can cross year boundaries.

    month_index = (
        start_date.year * 12
        + start_date.month - 1
        + months
    )

    # Converts the adjusted month index back into
    # its corresponding calendar year and month.

    year, month = divmod(month_index, 12)

    month += 1

    # Determines the final valid day of the destination month
    # and adjusts the original day when necessary.

    last_day = monthrange(year, month)[1]

    day = min(start_date.day, last_day)

    return date(year, month, day)


def generate_occurrence_dates(
    start_date,
    frequency,
    range_start,
    range_end,
    end_date=None
):

    """Generate scheduled dates within an inclusive date range."""

    # Validates recurrence dates, supported frequency
    # and chronological date range boundaries.

    dates = (start_date, range_start, range_end)

    if any(type(value) is not date for value in dates):
        raise ValueError("Invalid recurrence date.")

    if frequency not in SUPPORTED_FREQUENCIES:
        raise ValueError("Unsupported recurrence frequency.")

    if range_start > range_end:
        raise ValueError("Invalid date range.")

    if end_date is not None:

        if type(end_date) is not date:
            raise ValueError("Invalid recurrence end date.")

        if end_date < start_date:
            raise ValueError(
                "End date cannot precede start date."
            )

    # Restricts recurrence generation to the earlier
    # of the requested range end and schedule end date.

    effective_end = range_end

    if end_date is not None:
        effective_end = min(range_end, end_date)

    if start_date > effective_end:
        return []

    occurrences = []

    current_date = start_date

    index = 0

    # Generates recurrence dates within the supported
    # iteration limit and effective ending date.

    while current_date <= effective_end:

        if index >= MAX_OCCURRENCES:
            raise ValueError(
                "Recurrence exceeds supported occurrence limit."
            )

        # Includes only occurrences falling within
        # the requested calendar or projection range.

        if current_date >= range_start:
            occurrences.append(current_date)

        # Stops recurrence generation after processing
        # a one-time financial transaction.

        if frequency == "once":
            break

        index += 1

        # Calculates each occurrence relative to the
        # original start date to maintain consistent recurrence
        # intervals and avoid cumulative calendar drift.

        try:

            if frequency == "daily":

                current_date = (
                    start_date + timedelta(days=index)
                )

            elif frequency == "weekly":

                current_date = (
                    start_date + timedelta(weeks=index)
                )

            elif frequency == "biweekly":

                current_date = (
                    start_date + timedelta(weeks=index * 2)
                )

            elif frequency == "monthly":

                current_date = calculate_monthly_occurrence(
                    start_date,
                    index
                )

            elif frequency == "yearly":

                current_date = calculate_monthly_occurrence(
                    start_date,
                    index * 12
                )

        except (OverflowError, ValueError):

            # No further occurrence fits Python's date range.
            break

    return occurrences