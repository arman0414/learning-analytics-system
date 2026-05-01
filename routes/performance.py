from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from analytics import compute_student_analytics, percentile_rank
from database import fetch_all_scores, fetch_scores_for_student, insert_score

bp = Blueprint("performance", __name__, url_prefix="/api/performance")


def _conn():
    return current_app.config["CONN"]()


@bp.post("")
def post_score():
    data = request.get_json(force=True, silent=True) or {}
    for k in ("student_id", "course_id", "score", "week"):
        if k not in data:
            return jsonify({"error": f"{k} required"}), 400
    conn = _conn()
    try:
        insert_score(
            conn,
            {
                "student_id": int(data["student_id"]),
                "course_id": int(data["course_id"]),
                "week": int(data["week"]),
                "score": float(data["score"]),
            },
        )
        return jsonify({"ok": True}), 201
    finally:
        conn.close()


@bp.get("/<int:sid>")
def student_performance(sid: int):
    conn = _conn()
    try:
        rows = fetch_scores_for_student(conn, sid)
        analytics = compute_student_analytics(rows)
        all_rows = fetch_all_scores(conn)
        from analytics import class_wide_stats

        _, student_avgs, _ = class_wide_stats(all_rows)
        my_scores = [float(r["score"]) for r in rows]
        my_avg = sum(my_scores) / len(my_scores) if my_scores else 0.0
        class_avgs = [avg for _, avg in student_avgs]
        analytics["percentile_rank"] = percentile_rank(my_avg, class_avgs)

        trend = [{"week": r["week"], "score": r["score"], "course": r["course_code"]} for r in rows]
        return jsonify({"scores": trend, "analytics": analytics})
    finally:
        conn.close()
