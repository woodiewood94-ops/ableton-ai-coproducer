import unittest
from request_router import classify


class RequestRouterTests(unittest.TestCase):
    def test_studio_assistant_route_is_connected(self):
        self.assertEqual(classify("audit and organize this session")["status"], "connected")
        self.assertEqual(classify("audit and organize this session")["role"], "Studio Assistant")

    def test_other_roles_are_deferred_not_dispatched(self):
        self.assertEqual(classify("suggest EQ and compression")["status"], "deferred")
        self.assertEqual(classify("write gentle chords")["status"], "deferred")

    def test_unknown_request_needs_clarification(self):
        self.assertEqual(classify("help me decide")["status"], "needs_clarification")

    def test_ambiguous_request_needs_clarification(self):
        result = classify("audit the mix session")
        self.assertEqual(result["status"], "needs_clarification")
        self.assertIn("Studio Assistant", result["candidate_roles"])
        self.assertIn("Studio Engineer / Mix Expert", result["candidate_roles"])


if __name__ == "__main__":
    unittest.main()
