def validate_allocation_amount(
    transaction_amount_cents,
    existing_allocations_cents,
    requested_allocation_cents
):
    """Check that an allocation does not exceed a transaction's amount."""

    values = (
        transaction_amount_cents,
        existing_allocations_cents,
        requested_allocation_cents,
    )

    if any(type(value) is not int for value in values):
        raise ValueError("Allocation amounts must be integer cents.")

    if transaction_amount_cents <= 0:
        raise ValueError("Transaction amount must be positive.")

    if existing_allocations_cents < 0:
        raise ValueError("Existing allocations cannot be negative.")

    if requested_allocation_cents <= 0:
        raise ValueError("Requested allocation must be positive.")

    if existing_allocations_cents + requested_allocation_cents > transaction_amount_cents:
        raise ValueError("Allocation exceeds the transaction amount.")

    return True