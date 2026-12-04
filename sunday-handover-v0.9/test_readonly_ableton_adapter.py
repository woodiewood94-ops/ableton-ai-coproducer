import unittest
from readonly_ableton_adapter import ReadOnlyAbletonAdapter
from studio_adapter import AdapterError


class ReadOnlyAbletonTests(unittest.TestCase):
    def report(self):
        return {"set_path": "/project/test.als", "set_hash": "a" * 64, "bridge_id": "bridge-1", "port": 9878}

    def test_identity_and_read_only_capabilities(self):
        adapter = ReadOnlyAbletonAdapter(self.report)
        result = adapter.inspect({"project_id": "p"})
        self.assertEqual(result["mode"], "live_read_only")
        self.assertFalse(result["capabilities"]["write"])

    def test_incomplete_identity_and_mutations_are_rejected(self):
        with self.assertRaisesRegex(AdapterError, "incomplete"):
            ReadOnlyAbletonAdapter(lambda: {"port": 9878}).inspect()
        adapter = ReadOnlyAbletonAdapter(self.report)
        with self.assertRaises(AdapterError):
            adapter.apply({})


if __name__ == "__main__":
    unittest.main()
