"""Run:  python -m unittest test_train"""
import unittest

import train


class TestTraining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = train.load()
        cls.results = train.run(cls.data)

    def test_target_matches_pass_mark(self):
        self.assertTrue((self.data.loc[self.data["at_risk"] == 1, "G3"] < 10).all())

    def test_final_grade_is_never_a_feature(self):
        for columns in train.FEATURE_SETS.values():
            self.assertNotIn("G3", columns)

    def test_every_student_is_scored_once(self):
        for result in self.results.values():
            self.assertEqual(sum(result["confusion"].values()), len(self.data))

    def test_models_find_more_at_risk_students_than_baseline(self):
        baseline = self.results["baseline (always pass)"]["recall"]
        for name in train.FEATURE_SETS:
            self.assertGreater(self.results[name]["recall"], baseline)


if __name__ == "__main__":
    unittest.main()
