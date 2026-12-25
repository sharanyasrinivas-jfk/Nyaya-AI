import unittest
from evidence import compare


class Tests(unittest.TestCase):
    # Synthetic strings: they test the code, not real-world accuracy.
    def test_mismatch_and_match(self):
        r = compare({"memo.txt": "Cheque No. 123456 for Rs. 50,000",
                     "notice.txt": "cheque number: 123456\nsum of ₹5,000.00"})
        self.assertEqual(r["cheque number"]["status"], "consistent where found")
        self.assertEqual(r["amount"]["status"], "CHECK: differs")
        self.assertEqual(r["cheque date"]["status"], "not found")
