"""Tests for the date logic in relist.py."""

import unittest
from datetime import date

from relist import compute_next_relist_date, days_until, is_due, new_listing, status_text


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


class TestStatusText(unittest.TestCase):
    def test_due_today(self):
        self.assertEqual(status_text(date(2026, 12, 17), today=date(2026, 12, 17)), "due today")

    def test_overdue(self):
        self.assertEqual(status_text(date(2026, 12, 15), today=date(2026, 12, 17)), "2 days overdue")

    def test_future(self):
        self.assertEqual(status_text(date(2026, 12, 20), today=date(2026, 12, 17)), "3 days")


class TestNewListing(unittest.TestCase):
    def test_new_listing_defaults(self):
        entry = new_listing("Vintage Jacket", "LVJ123", "2026-12-05")
        self.assertEqual(entry["title"], "Vintage Jacket")
        self.assertEqual(entry["item_id"], "LVJ123")
        self.assertEqual(entry["expires"], "2026-12-05")
        self.assertEqual(entry["next_relist_date"], "2026-12-12")
        self.assertEqual(entry["relist_after_days"], 7)
        self.assertEqual(entry["listing_days"], 30)
        self.assertEqual(entry["relist_attempts"], 0)
        self.assertEqual(entry["status"], "active")
        self.assertEqual(entry["notes"], "")

    def test_new_listing_custom_interval(self):
        entry = new_listing("Book", "BK001", "2026-12-05", relist_after_days=14)
        self.assertEqual(entry["next_relist_date"], "2026-12-19")


if __name__ == "__main__":
    unittest.main()
