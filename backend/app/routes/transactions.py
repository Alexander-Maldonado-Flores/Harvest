# Harvest Transaction API
# Reuse reference:
# https://flask.palletsprojects.com/en/stable/blueprints/

from datetime import date

from flask import Blueprint, current_app, jsonify, request

from app.services.transaction_service import (
    get_user_transactions,
    create_transaction
)

# Groups REST API endpoints for confirmed
# financial transactions.

transactions_bp = Blueprint("transactions", __name__)


def serialize_transaction(transaction):

    # Converts a transaction model into a JSON-compatible
    # dictionary with a standardized ISO-format date.

    return {
        "id": transaction.id,
        "account_id": transaction.account_id,
        "transaction_type": transaction.transaction_type,
        "amount_cents": transaction.amount_cents,
        "transaction_date": transaction.transaction_date.isoformat(),
        "description": transaction.description
    }


@transactions_bp.get("/transactions")
def list_transactions():

    user_id = current_app.config.get("DEMO_USER_ID")

    if type(user_id) is not int or user_id <= 0:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    # Retrieves the configured user's transactions
    # for delivery to the frontend.

    transactions = get_user_transactions(user_id)

    result = []

    for transaction in transactions:
        result.append(
            serialize_transaction(transaction)
        )

    return jsonify(result), 200


@transactions_bp.post("/transactions")
def add_transaction():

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

        # Parses the supplied transaction date and requires
        # the canonical YYYY-MM-DD format.

        raw_date = data.get("transaction_date")

        if not isinstance(raw_date, str):
            raise ValueError(
                "Transaction date must use YYYY-MM-DD."
            )

        transaction_date = date.fromisoformat(raw_date)

        if transaction_date.isoformat() != raw_date:
            raise ValueError(
                "Transaction date must use YYYY-MM-DD."
            )

        # Delegates financial validation, account ownership
        # checks and transaction persistence to the service layer.

        transaction = create_transaction(
            user_id,
            data.get("account_id"),
            data.get("transaction_type"),
            data.get("amount_cents"),
            transaction_date,
            data.get("description")
        )

    # Returns an HTTP 400 response when transaction
    # input or financial validation fails.

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    return jsonify(
        serialize_transaction(transaction)
    ), 201