# Harvest Account API
# Reuse reference:
# https://flask.palletsprojects.com/en/stable/blueprints/

from flask import Blueprint, current_app, jsonify, request

from app.services.account_service import (
    get_user_accounts,
    calculate_account_balance,
    create_account
)


accounts_bp = Blueprint("accounts", __name__)


@accounts_bp.get("/accounts")
def list_accounts():

    user_id = current_app.config.get("DEMO_USER_ID")

    if type(user_id) is not int or user_id <= 0:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    accounts = get_user_accounts(user_id)

    result = []

    for account in accounts:

        balance = None

        if account.account_type in (
            "checking", "savings", "cash"
        ):
            balance = calculate_account_balance(
                user_id,
                account.id
            )

        result.append({
            "id": account.id,
            "name": account.name,
            "account_type": account.account_type,
            "balance_cents": balance
        })

    return jsonify(result), 200


@accounts_bp.post("/accounts")
def add_account():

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
        account = create_account(
            user_id,
            data.get("name"),
            data.get("account_type"),
            data.get("opening_balance_cents", 0)
        )

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    return jsonify({
        "id": account.id,
        "name": account.name,
        "account_type": account.account_type,
        "balance_cents": account.opening_balance_cents
    }), 201