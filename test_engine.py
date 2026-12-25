import json
import unittest
from engine import answer
from server import handle

P = [{"id": "x", "text": "The notice must be sent within 30 days."}]


class Tests(unittest.TestCase):
    def test_verifier(self):
        replies = iter([json.dumps({"claims": [
            {"claim": "30 days", "id": "x", "quote": "within 30 days"},
            {"claim": "60 days", "id": "x", "quote": "within 60 days"}]}),
            '{"label":"supported"}'])
        got = answer("notice days", P, lambda _: next(replies))["claims"]
        self.assertEqual([c["status"] for c in got], ["supported", "rejected: quote not found"])

    def test_deadline_api(self):
        out = handle("/deadlines", {"cheque": "2026-01-01", "presented": "2026-01-05", "informed": "2026-01-06"})
        self.assertEqual(out["dates"]["send_notice_by"], "2026-02-05")

class CounterTests(unittest.TestCase):
    def test_disputed_and_abstains(self):
        passages = P + [{"id": "y", "text": "An exception limits the 30 days notice."}]
        def fake(prompt):
            if prompt.startswith("Answer only"):
                return json.dumps({"claims": [{"claim": "notice in 30 days", "id": "x", "quote": "within 30 days"}]})
            return '{"label":"supported"}' if prompt.startswith("Does") else '{"ids":["y"]}'
        got = answer("notice days", passages, fake)
        self.assertEqual(got["claims"][0]["status"], "disputed")
        self.assertTrue(got["abstained"])
