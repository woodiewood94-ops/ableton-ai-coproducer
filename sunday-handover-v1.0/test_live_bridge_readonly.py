import unittest
from live_bridge_readonly import LiveBridgeReadOnlyAdapter
from studio_adapter import AdapterError


class LiveBridgeReadOnlyTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def request(command, params):
            self.calls.append(command)
            if command == "diagnostic_identity":
                return {"set_path": "/test/project.als", "set_hash": "b" * 64, "bridge_id": "b1", "port": 9878}
            return {"transport": "stopped", "tempo": 138}
        self.adapter = LiveBridgeReadOnlyAdapter(request, expected_identity={"bridge_id": "b1", "port": 9878})

    def test_identity_and_session_are_read(self):
        result = self.adapter.inspect({"project_id": "p"})
        self.assertEqual(self.calls, ["diagnostic_identity", "get_session_info"])
        self.assertFalse(result["capabilities"]["write"])
        self.assertFalse(result["capabilities"]["bounce"])

    def test_identity_mismatch_and_mutation_are_blocked(self):
        bad = LiveBridgeReadOnlyAdapter(lambda c, p: {"bridge_id": "wrong"}, expected_identity={"bridge_id": "b1"})
        with self.assertRaisesRegex(AdapterError, "identity mismatch"):
            bad.inspect()
        with self.assertRaises(AdapterError):
            self.adapter.apply({})


if __name__ == "__main__":
    unittest.main()
