"""Run:  python -m unittest test_analyse"""
import unittest

import analyse


class TestAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.data = analyse.load(analyse.HERE / "pakistan-electricity.csv")

    def test_incomplete_years_are_removed(self):
        self.assertFalse(self.data[analyse.SOURCES].isna().any().any())
        self.assertEqual(self.data.index.min(), 2000)

    def test_years_are_unique_and_consecutive(self):
        years = list(self.data.index)
        self.assertEqual(years, list(range(years[0], years[-1] + 1)))

    def test_sources_add_up_to_reported_total(self):
        self.assertLess(analyse.mix_gap(self.data), 0.05)

    def test_shares_total_one_hundred(self):
        for total in analyse.shares(self.data).sum(axis=1):
            self.assertAlmostEqual(total, 100, places=6)


if __name__ == "__main__":
    unittest.main()
