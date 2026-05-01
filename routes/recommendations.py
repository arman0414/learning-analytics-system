from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from database import fetch_scores_for_student
from recommender import recommend_for_student

bp = Blueprint("recommendations", __name__, url_prefix="/api/recommendations")


def _conn():
    return current_app.config["CONN"]()


@bp.get("")
def recommendations():
    sid = request.args.get("student_id", type=int)
    if not sid:
        return jsonify({"error": "student_id query param required"}), 400
    conn = _conn()
    try:
        rows = fetch_scores_for_student(conn, sid)
        recs = recommend_for_student(rows)
        return jsonify({"student_id": sid, "recommendations": recs})
    finally:
        conn.close()
