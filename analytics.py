"""Aggregations: GPA, trends, percentiles."""
from __future__ import annotations

from collections import defaultdict
from statistics import mean
from typing import Any, Dict, List, Tuple


def _gpa_from_scores(scores: List[float]) -> float:
    if not scores:
        return 0.0
    # Map 0-100 to 0-4.0 scale linearly
    return round(mean(s / 100.0 * 4.0 for s in scores), 3)


def compute_student_analytics(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """rows: week, score, course_id, course_code"""
    if not rows:
        return {"gpa": 0.0, "subject_averages": {}, "weekly_series": [], "delta_last_two_weeks": 0.0}

    by_course: Dict[int, List[float]] = defaultdict(list)
    by_week: Dict[int, List[float]] = defaultdict(list)
    for r in rows:
        by_course[int(r["course_id"])].append(float(r["score"]))
        by_week[int(r["week"])].append(float(r["score"]))

    subject_avgs = {str(k): round(mean(v), 2) for k, v in by_course.items()}
    weekly_series = [
        {"week": w, "avg": round(mean(by_week[w]), 2)} for w in sorted(by_week)
    ]

    weeks_sorted = sorted(by_week)
    delta = 0.0
    if len(weeks_sorted) >= 2:
        w_last, w_prev = weeks_sorted[-1], weeks_sorted[-2]
        delta = mean(by_week[w_last]) - mean(by_week[w_prev])

    all_scores = [float(r["score"]) for r in rows]
    return {
        "gpa": _gpa_from_scores(all_scores),
        "subject_averages": subject_avgs,
        "weekly_series": weekly_series,
        "delta_last_two_weeks": round(delta, 3),
    }


def percentile_rank(student_avg: float, class_avgs: List[float]) -> float:
    if not class_avgs:
        return 100.0
    below = sum(1 for x in class_avgs if x < student_avg)
    return round(100.0 * below / len(class_avgs), 2)


def class_wide_stats(all_rows: List[Dict[str, Any]]) -> Tuple[Dict[str, float], List[Tuple[int, float]], List[int]]:
    """Returns subject averages, list of (student_id, overall_avg), at-risk ids."""
    by_student: Dict[int, List[float]] = defaultdict(list)
    by_course: Dict[int, List[float]] = defaultdict(list)
    for r in all_rows:
        sid = int(r["student_id"])
        cid = int(r["course_id"])
        sc = float(r["score"])
        by_student[sid].append(sc)
        by_course[cid].append(sc)

    subject_avgs = {str(k): round(mean(v), 2) for k, v in by_course.items()}
    student_avgs = [(sid, mean(vals)) for sid, vals in by_student.items()]
    student_avgs.sort(key=lambda x: x[1])

    overall_mean = mean([s for _, s in student_avgs]) if student_avgs else 0.0
    at_risk = [sid for sid, avg in student_avgs if avg < overall_mean - 8]
    return subject_avgs, student_avgs, at_risk
