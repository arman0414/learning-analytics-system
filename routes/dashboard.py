from __future__ import annotations

from flask import Blueprint, current_app, jsonify

from analytics import class_wide_stats
from database import fetch_all_scores, list_students

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


def _conn():
    return current_app.config["CONN"]()


@bp.get("")
def dashboard():
    conn = _conn()
    try:
        rows = fetch_all_scores(conn)
        subject_avgs, student_avgs, at_risk = class_wide_stats(rows)
        top5 = sorted(student_avgs, key=lambda x: x[1], reverse=True)[:5]
        return jsonify(
            {
                "avg_scores_by_subject": subject_avgs,
                "top_students": [{"student_id": sid, "avg": round(avg, 2)} for sid, avg in top5],
                "at_risk_student_ids": at_risk,
                "student_count": len(list_students(conn)),
            }
        )
    finally:
        conn.close()
