import tempfile
import unittest
from pathlib import Path
from engine import load_passages, split_paragraphs


class Tests(unittest.TestCase):
    def test_numbered(self):
        self.assertEqual(len(split_paragraphs("1. The first\nline.\n2. The second.")), 2)

    def test_pdf(self):
        try:
            from reportlab.pdfgen import canvas
            import pdfplumber  # noqa: F401
        except ImportError:
            self.skipTest("PDF libraries not installed")
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "judgments").mkdir()
            (root / "passages.json").write_text("[]")
            c = canvas.Canvas(str(root / "judgments" / "case.pdf"))
            c.drawString(72, 750, "1. The appellant issued a cheque.")
            c.drawString(72, 730, "2. The cheque was returned unpaid.")
            c.save()
            self.assertEqual([p["id"] for p in load_passages(root)], ["case-p1", "case-p2"])
