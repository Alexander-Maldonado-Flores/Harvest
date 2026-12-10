# Harvest Bucket API
# Reuse reference:
# https://flask.palletsprojects.com/en/stable/blueprints/

from flask import Blueprint, current_app, jsonify, request

from app.services.bucket_service import (
    get_user_buckets,
    create_bucket,
    calculate_bucket_funding
)

# Groups REST API endpoints for savings bucket management.

buckets_bp = Blueprint("buckets", __name__)


def serialize_bucket(bucket):

    # Serializes bucket information and its calculated
    # funding into a JSON-compatible dictionary.

    return {
        "id": bucket.id,
        "name": bucket.name,
        "allocated_amount_cents": calculate_bucket_funding(
            bucket.user_id,
            bucket.id
        )
    }


@buckets_bp.get("/buckets")
def list_buckets():

    user_id = current_app.config.get("DEMO_USER_ID")

    if type(user_id) is not int or user_id <= 0:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    # Retrieves active savings buckets belonging
    # to the configured prototype user.

    buckets = get_user_buckets(user_id)

    result = []

    for bucket in buckets:
        result.append(
            serialize_bucket(bucket)
        )

    return jsonify(result), 200


@buckets_bp.post("/buckets")
def add_bucket():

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

        # Delegates bucket validation and creation
        # to the bucket service.

        bucket = create_bucket(
            user_id,
            data.get("name")
        )

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    return jsonify(
        serialize_bucket(bucket)
    ), 201