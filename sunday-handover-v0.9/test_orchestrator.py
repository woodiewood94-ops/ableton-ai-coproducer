import unittest
from orchestrator import CoProducer, AuditJsonStudioAssistant
from pathlib import Path
from event_store import EventStore
from studio_adapter import JsonAuditAdapter
from tempfile import TemporaryDirectory


class OrchestratorTests(unittest.TestCase):
    def setUp(self):
        self.cp = CoProducer("poc", clock=lambda: "2026-12-04T09:00:00+00:00")

    def test_request_routes_and_preserves_context(self):
        proposal = self.cp.handle("audit and propose cleanup")
        self.assertEqual(proposal["specialist"], "Studio Assistant")
        self.assertEqual(self.cp.context["genre"], "Afro Bass House")
        self.assertEqual([e.kind for e in self.cp.events], ["request_received", "request_classified", "task_delegated", "specialist_observation", "proposal_created"])

    def test_existing_audit_export_is_consumed_read_only(self):
        audit = Path(__file__).resolve().parent / "latin-slap-studio-assistant-audit.json"
        specialist = AuditJsonStudioAssistant(audit)
        cp = CoProducer("latin-slap", specialist=specialist, clock=lambda: "2026-12-04T09:00:00+00:00")
        proposal = cp.handle("review the existing audit")
        observation = cp.events[3].body
        self.assertEqual(observation["source"], str(audit))
        self.assertTrue(observation["evidence"]["read_only"])
        self.assertGreater(len(observation["findings"]), 0)
        self.assertFalse(proposal["applied"])

    def test_approval_is_exact_and_non_mutating(self):
        proposal = self.cp.handle("audit")
        plan = self.cp.approve(proposal, approval_id="a1")
        self.assertFalse(plan["execution_allowed"])
        self.assertFalse(proposal["applied"])

    def test_bypass_and_non_producer_are_rejected(self):
        proposal = self.cp.handle("audit")
        with self.assertRaises(ValueError):
            self.cp.approve(proposal, approval_id="a2", actor="Co-Producer")
        with self.assertRaises(ValueError):
            self.cp.approve(proposal | {"applied": True}, approval_id="a3")

    def test_export_is_reproducible_and_connector_free(self):
        proposal = self.cp.handle("audit")
        self.cp.approve(proposal, approval_id="a4")
        exported = self.cp.export()
        self.assertFalse(exported["live_connected"])
        self.assertEqual(exported["event_count"], 7)

    def test_rejection_is_explicit_and_persisted(self):
        with TemporaryDirectory() as tmp:
            store = EventStore(Path(tmp) / "events.sqlite3")
            cp = CoProducer("poc", clock=lambda: "2026-12-04T09:00:00+00:00", store=store)
            proposal = cp.handle("audit")
            decision = cp.reject(proposal, reason="Need a narrower cleanup proposal")
            self.assertEqual(decision["status"], "rejected")
            self.assertEqual(store.read()[-1]["kind"], "producer_rejection")
            self.assertEqual(len(store.read()), 6)

    def test_non_producer_cannot_reject(self):
        proposal = self.cp.handle("audit")
        with self.assertRaises(ValueError):
            self.cp.reject(proposal, reason="no", actor="Co-Producer")

    def test_event_store_rejects_replay_and_out_of_order(self):
        with TemporaryDirectory() as tmp:
            store = EventStore(Path(tmp) / "events.sqlite3")
            store.append("one", {}, "2026-12-04T09:00:00+00:00", event_id="e1")
            with self.assertRaisesRegex(ValueError, "replayed"):
                store.append("one", {}, "2026-12-04T09:00:00+00:00", event_id="e1")
            with self.assertRaisesRegex(ValueError, "out of order"):
                store.append("older", {}, "2026-12-04T08:59:00+00:00", event_id="e2")

    def test_demo_export_cannot_be_misread_as_live_state(self):
        proposal = self.cp.handle("audit")
        self.cp.approve(proposal, approval_id="a5")
        exported = self.cp.export()
        self.assertEqual(exported["artifact_type"], "offline_demo")
        self.assertFalse(exported["live_state_claim"])

    def test_adapter_snapshot_enters_shared_context_before_delegation(self):
        adapter = JsonAuditAdapter(Path(__file__).parent / "latin-slap-studio-assistant-audit.json")
        cp = CoProducer("latin-slap", project_adapter=adapter, clock=lambda: "2026-12-04T09:00:00+00:00")
        cp.handle("audit project")
        self.assertEqual(cp.events[2].kind, "project_snapshot")
        self.assertEqual(cp.context["project_snapshot_mode"], "offline_snapshot")
        self.assertEqual(cp.events[3].kind, "task_delegated")

    def test_approved_and_rejected_paths_are_distinct(self):
        proposal = self.cp.handle("audit")
        approved = self.cp.approve(proposal, approval_id="approval-path")
        self.assertFalse(approved["execution_allowed"])
        cp2 = CoProducer("poc", clock=lambda: "2026-12-04T09:00:00+00:00")
        rejected = cp2.reject(cp2.handle("audit"), reason="needs revision")
        self.assertEqual(rejected["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
