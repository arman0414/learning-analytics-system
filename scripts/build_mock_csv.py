#!/usr/bin/env python3
"""Generate mock_data/students.csv and scores.csv."""
from __future__ import annotations

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
random.seed(123)


def main() -> None:
    mock = ROOT / "mock_data"
    mock.mkdir(exist_ok=True)

    students = [(i, f"Student {i:02d}") for i in range(1, 21)]
    with (mock / "students.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name"])
        w.writerows(students)

    rows = []
    courses = [1, 2, 3, 4, 5]
    for sid in range(1, 21):
        base = random.uniform(55, 85)
        trend = random.choice([-1.2, 0.4, 1.5])
        for week in range(1, 11):
            for cid in courses:
                noise = random.uniform(-6, 6)
                score = max(0, min(100, base + trend * week + noise + random.uniform(-3, 3)))
                rows.append(
                    {
                        "student_id": sid,
                        "course_id": cid,
                        "week": week,
                        "score": round(score, 1),
                    }
                )

    # trim to ~200 rows
    rows = rows[:200]

    with (mock / "scores.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["student_id", "course_id", "week", "score"])
        w.writeheader()
        w.writerows(rows)

    print("wrote students + scores", mock)


if __name__ == "__main__":
    main()
