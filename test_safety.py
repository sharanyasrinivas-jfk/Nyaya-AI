import unittest
from citations import analyse
from privacy import mask


class Tests(unittest.TestCase):
    # Format-only strings, not real cases or people.
    def test_citations(self):
        got = analyse("Distinguished: (2000) 1 SCC 1 and 2000 INSC 1.")
        self.assertEqual(len(got["citations"]), 2)
        self.assertEqual(got["review_flags"], ["distinguished"])

    def test_mask(self):
        out = mask("a@b.com ABCDE1234F 9876543210 1111 2222 3333")
        self.assertEqual(out, "[EMAIL] [PAN] [PHONE] [AADHAAR]")
