import unittest
from datetime import date
from deadlines import status


class Tests(unittest.TestCase):
    def test_status(self):
        today = date(2026, 12, 25)
        self.assertEqual(status(date(2026, 12, 24), today), "1 day(s) ago")
        self.assertEqual(status(today, today), "today")
        self.assertEqual(status(date(2027, 1, 1), today), "in 7 day(s)")
