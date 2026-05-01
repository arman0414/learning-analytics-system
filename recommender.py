"""Rule-based study recommendations."""
from __future__ import annotations

from typing import Any, Dict, List


def recommend_for_student(rows: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """
    rows sorted by week for a single (student,course) ideally; here we bucket per course.
    """
    from collections import defaultdict

    by_course: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_course[int(r["course_id"])].append(r)

    out: List[Dict[str, str]] = []
    for cid, series in by_course.items():
        series_sorted = sorted(series, key=lambda x: int(x["week"]))
        last = float(series_sorted[-1]["score"])
        prev_three = [float(x["score"]) for x in series_sorted[-4:-1]] if len(series_sorted) >= 4 else []

        if last < 50:
            out.append(
                {
                    "course_id": str(cid),
                    "message": "Focus review",
                    "resource": f"https://example.edu/review/course/{cid}",
                }
            )
        elif last < 70:
            out.append(
                {
                    "course_id": str(cid),
                    "message": "Practice problems",
                    "resource": f"https://example.edu/practice/course/{cid}",
                }
            )
        else:
            out.append(
                {
                    "course_id": str(cid),
                    "message": "Advance to next topic",
                    "resource": f"https://example.edu/advanced/course/{cid}",
                }
            )

        if len(prev_three) == 3 and all(prev_three[i] > prev_three[i + 1] for i in range(2)):
            out.append(
                {
                    "course_id": str(cid),
                    "message": "Schedule tutoring session",
                    "resource": "https://example.edu/tutoring",
                }
            )

    # dedupe messages per course keeping tutoring if present
    merged: Dict[str, Dict[str, str]] = {}
    for item in out:
        key = item["course_id"]
        if item["message"].startswith("Schedule tutoring"):
            merged[key] = item
        elif key not in merged:
            merged[key] = item
    return list(merged.values())
