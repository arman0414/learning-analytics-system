import unittest

from recommender import recommend_for_student


class RecommenderTests(unittest.TestCase):
    def test_low_score_focus(self):
        rows = [{"week": 1, "score": 40.0, "course_id": 9, "course_code": "X"}]
        recs = recommend_for_student(rows)
        self.assertTrue(any("Focus review" in r["message"] for r in recs))

    def test_high_score_advance(self):
        rows = [{"week": 1, "score": 88.0, "course_id": 3, "course_code": "Y"}]
        recs = recommend_for_student(rows)
        self.assertTrue(any("Advance" in r["message"] for r in recs))


if __name__ == "__main__":
    unittest.main()
