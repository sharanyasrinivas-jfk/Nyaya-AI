import unittest
from server import handle


class Tests(unittest.TestCase):
    def test_every_date_has_a_basis(self):
        out = handle("/deadlines", {"cheque": "2026-01-01", "presented": "2026-01-05",
                                    "informed": "2026-01-06", "notice_sent": "2026-01-10",
                                    "notice_received": "2026-01-12"})
        self.assertEqual({e["step"] for e in out["explanation"]}, set(out["dates"]))
