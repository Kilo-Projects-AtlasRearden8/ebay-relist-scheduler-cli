"""Tests for the date logic in relist.py."""

import unittest
from datetime import date

from relist import compute_next_relist_date, days_until, is_due


class TestDateLogic(unittest.TestCase):
    def test_compute_next_relist_date_default_interval(self):
        self.assertEqual(
            compute_next_relist_date(date(2026, 12, 5), 7),
            date(2026, 12, 12),
        )

    def test_compute_next_relist_date_custom_interval(self):
        self.assertEqual(
            compute_next_relist_date(date(2026, 12, 5), 14),
            date(2026, 12, 19),
        )

    def test_is_due_on_due_date(self):
        self.assertTrue(is_due(date(2026, 12, 12), today=date(2026, 12, 12)))

    def test_is_due_when_overdue(self):
        self.assertTrue(is_due(date(2026, 12, 10), today=date(2026, 12, 12)))

    def test_is_not_due_before_due_date(self):
        self.assertFalse(is_due(date(2026, 12, 15), today=date(2026, 12, 12)))

    def test_days_until_positive(self):
        self.assertEqual(days_until(date(2026, 12, 15), today=date(2026, 12, 12)), 3)

    def test_days_until_zero(self):
        self.assertEqual(days_until(date(2026, 12, 12), today=date(2026, 12, 12)), 0)

    def test_days_until_negative_when_overdue(self):
        self.assertEqual(days_until(date(2026, 12, 10), today=date(2026, 12, 12)), -2)


if __name__ == "__main__":
    unittest.main()
