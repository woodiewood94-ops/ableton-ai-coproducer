import unittest
from pathlib import Path
from studio_adapter import AdapterError, JsonAuditAdapter


class StudioAdapterTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(__file__).parent / "latin-slap-studio-assistant-audit.json"
        self.adapter = JsonAuditAdapter(self.path)

    def test_snapshot_is_read_only_and_capability_reported(self):
        result = self.adapter.inspect()
        self.assertEqual(result["mode"], "offline_snapshot")
        self.assertTrue(result["capabilities"]["read_audit"])
        self.assertFalse(result["capabilities"]["write"])
        self.assertGreater(len(result["findings"]), 0)

    def test_mutations_are_refused(self):
        with self.assertRaises(AdapterError):
            self.adapter.propose(["remove empty track"])
        with self.assertRaises(AdapterError):
            self.adapter.apply({"execution_allowed": True})


if __name__ == "__main__":
    unittest.main()
