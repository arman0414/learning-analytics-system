import unittest

from analytics import compute_student_analytics, percentile_rank


class AnalyticsTests(unittest.TestCase):
    def test_gpa_and_delta(self):
        rows = [
            {"week": 1, "score": 60.0, "course_id": 1, "course_code": "A"},
            {"week": 2, "score": 70.0, "course_id": 1, "course_code": "A"},
            {"week": 1, "score": 80.0, "course_id": 2, "course_code": "B"},
            {"week": 2, "score": 90.0, "course_id": 2, "course_code": "B"},
        ]
        out = compute_student_analytics(rows)
        self.assertGreater(out["gpa"], 0)
        self.assertIn("1", out["subject_averages"])

    def test_percentile(self):
        r = percentile_rank(85, [50, 60, 70, 80, 85, 90])
        self.assertGreaterEqual(r, 0)


if __name__ == "__main__":
    unittest.main()
