import os
import tempfile
import unittest
from datetime import date
import store
from server import handle


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        store.DB = os.path.join(self.tmp.name, "t.db")

    def tearDown(self):
        self.tmp.cleanup()

    def test_flow_and_isolation(self):
        for n in ("a", "b"):
            store.register(n, "long-password")
        a, b = (store.login(n, "long-password") for n in ("a", "b"))
        dates = {"cheque": "2026-12-01", "presented": "2026-12-02", "informed": "2026-12-03"}
        handle("/cases/add", {"title": "one", **dates}, a)
        self.assertEqual(store.dashboard("a", date(2026, 12, 25))[0]["date"], "2027-01-02")
        self.assertEqual(handle("/cases", {}, b)["cases"], [])

    def test_auth_required(self):
        with self.assertRaises(PermissionError):
            handle("/ask", {"question": "x"})
        store.register("c", "long-password")
        with self.assertRaises(PermissionError):
            store.login("c", "wrong-password")
