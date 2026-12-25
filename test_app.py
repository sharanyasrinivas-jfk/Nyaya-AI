import unittest
from datetime import date as d
from deadlines import timeline, add_months
from search import search


class Tests(unittest.TestCase):
    def test_timeline(self):
        out, warn = timeline(d(2026, 1, 1), d(2026, 1, 5), d(2026, 1, 6), d(2026, 1, 10), d(2026, 1, 12))
        self.assertEqual(out["send_notice_by"], d(2026, 2, 5))
        self.assertEqual(out["payment_due_by"], d(2026, 1, 27))
        self.assertEqual(out["file_complaint_by"], d(2026, 2, 28))
        self.assertEqual(warn, [])

    def test_month_end(self):
        self.assertEqual(add_months(d(2028, 1, 31), 1), d(2028, 2, 29))

    def test_bad_order(self):
        with self.assertRaises(ValueError):
            timeline(d(2026, 2, 1), d(2026, 1, 1), d(2026, 1, 2))

    def test_no_match(self):
        self.assertEqual(search("zebra", [{"text": "cheque notice"}]), [])


if __name__ == "__main__":
    unittest.main()
