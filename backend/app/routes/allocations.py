# Harvest Allocation API
# Reuse reference:
# https://flask.palletsprojects.com/en/stable/blueprints/

from flask import Blueprint, current_app, jsonify, request

from app.services.allocation_service import (
    get_user_allocations,
    create_allocation
)


allocations_bp = Blueprint("allocations", __name__)


def serialize_allocation(allocation):

    return {
        "id": allocation.id,
        "transaction_id": allocation.transaction_id,
        "bucket_id": allocation.bucket_id,
        "amount_cents": allocation.amount_cents
    }


@allocations_bp.get("/allocations")
def list_allocations():

    user_id = current_app.config.get("DEMO_USER_ID")

    if type(user_id) is not int or user_id <= 0:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    allocations = get_user_allocations(user_id)

    result = []

    for allocation in allocations:
        result.append(
            serialize_allocation(allocation)
        )

    return jsonify(result), 200


@allocations_bp.post("/allocations")
def add_allocation():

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
        allocation = create_allocation(
            user_id,
            data.get("transaction_id"),
            data.get("bucket_id"),
            data.get("amount_cents")
        )

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    return jsonify(
        serialize_allocation(allocation)
    ), 201