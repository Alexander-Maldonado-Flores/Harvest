# Harvest Goal API
# Reuse reference:
# https://flask.palletsprojects.com/en/stable/blueprints/

from datetime import date

from flask import Blueprint, current_app, jsonify, request

from app.services.goal_service import (
    get_user_goals,
    create_goal,
    get_goal_summary
)

# Groups REST API endpoints for financial goal management.

goals_bp = Blueprint("goals", __name__)


@goals_bp.get("/goals")
def list_goals():

    user_id = current_app.config.get("DEMO_USER_ID")

    if type(user_id) is not int or user_id <= 0:
        return jsonify({
            "error": "Demo user is not configured."
        }), 503

    goals = get_user_goals(user_id)

    result = []

    # Combines stored goal information with calculated
    # funding progress for the frontend.

    for goal in goals:

        result.append(
            get_goal_summary(user_id, goal.id)
        )

    return jsonify(result), 200


@goals_bp.post("/goals")
def add_goal():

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

    # Validates the optional target date and converts
    # its ISO string representation into a date object.

    target_date = data.get("target_date")

    if target_date is not None:

        if not isinstance(target_date, str):
            return jsonify({
                "error": "Target date must use YYYY-MM-DD."
            }), 400

        try:
            parsed_date = date.fromisoformat(target_date)

            if parsed_date.isoformat() != target_date:
                raise ValueError("Invalid date format.")

            target_date = parsed_date

        except ValueError:
            return jsonify({
                "error": "Target date must use YYYY-MM-DD."
            }), 400

    try:

        # Delegates goal creation and financial validation
        # to the goal service.

        goal = create_goal(
            user_id=user_id,
            name=data.get("name"),
            target_amount_cents=data.get(
                "target_amount_cents"
            ),
            bucket_id=data.get("bucket_id"),
            target_date=target_date
        )

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400

    return jsonify(
        get_goal_summary(user_id, goal.id)
    ), 201