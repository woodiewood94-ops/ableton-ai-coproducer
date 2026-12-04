"""Minimal, reproducible Co-Producer -> Studio Assistant orchestration PoC.

This demo is intentionally connector-free. Specialists return observations and
proposals; only a Producer approval for the exact proposal can produce an
execution plan. No Ableton call is made here.
"""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib, json
from pathlib import Path
from request_router import classify


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@dataclass
class Event:
    kind: str
    body: dict
    timestamp: str


class StudioAssistant:
    name = "Studio Assistant"

    def inspect(self, context):
        return {
            "specialist": self.name,
            "status": "observed",
            "findings": [
                {"id": "armed-track", "severity": "review", "message": "A track is armed while transport is stopped."},
                {"id": "empty-midi", "severity": "review", "message": "Two empty MIDI tracks have no devices or output."},
            ],
            "evidence": {"project_id": context["project_id"], "tempo_bpm": context["tempo_bpm"], "read_only": True},
            "recommendations": ["disarm the stopped tracking track", "remove or archive empty MIDI tracks"],
        }


class AuditJsonStudioAssistant(StudioAssistant):
    """Read-only adapter for the existing Studio Assistant audit export."""
    def __init__(self, audit_path):
        self.audit_path = str(audit_path)
        self.audit = json.loads(Path(audit_path).read_text())

    def inspect(self, context):
        session = self.audit.get("session", {})
        findings = self.audit.get("findings", [])
        proposals = self.audit.get("proposals", [])
        return {
            "specialist": self.name,
            "status": "observed",
            "source": self.audit_path,
            "findings": findings,
            "evidence": {"project_id": context["project_id"], "session": session, "read_only": True},
            "recommendations": [p.get("action") or p.get("summary") or p.get("title", "Review proposal") for p in proposals],
        }


class CoProducer:
    def __init__(self, project_id, *, specialist=None, clock=None, store=None, project_adapter=None):
        self.context = {"project_id": project_id, "tempo_bpm": 138, "genre": "Afro Bass House", "end_beat": 520}
        self.specialist = specialist or StudioAssistant()
        self.clock = clock or (lambda: datetime.now(timezone.utc).isoformat())
        self.events = []
        self.store = store
        self.project_adapter = project_adapter

    def _record(self, kind, body):
        timestamp = self.clock()
        self.events.append(Event(kind, body, timestamp))
        if self.store:
            self.store.append(kind, body, timestamp)

    def handle(self, request):
        self._record("request_received", {"request": request, "context": self.context.copy()})
        routing = classify(request)
        self._record("request_classified", routing)
        if routing["status"] != "connected":
            self._record("task_deferred", {"role": routing["role"], "reason": routing["status"]})
            return {"proposal_id": None, "project_id": self.context["project_id"], "specialist": routing["role"],
                    "status": routing["status"], "approval_required": True, "applied": False}
        if self.project_adapter:
            snapshot = self.project_adapter.inspect(self.context)
            self._record("project_snapshot", snapshot)
            self.context["project_snapshot_mode"] = snapshot.get("mode", "unknown")
        assignment = {"role": self.specialist.name, "reason": "session hygiene and audit request", "scope": "read_only"}
        self._record("task_delegated", assignment)
        observation = self.specialist.inspect(self.context)
        self._record("specialist_observation", observation)
        proposal = {"proposal_id": "sa-cleanup-001", "project_id": self.context["project_id"],
                    "specialist": self.specialist.name, "action": "review_cleanup", "changes": observation["recommendations"],
                    "approval_required": True, "applied": False}
        proposal["proposal_sha256"] = digest(proposal)
        self._record("proposal_created", proposal)
        return proposal

    def approve(self, proposal, *, approval_id, actor="Producer"):
        if actor != "Producer":
            raise ValueError("only Producer may approve")
        if proposal.get("applied") or proposal.get("proposal_sha256") != digest({k: v for k, v in proposal.items() if k != "proposal_sha256"}):
            raise ValueError("proposal identity or applied state is invalid")
        approval = {"approval_id": approval_id, "actor": actor, "proposal_sha256": proposal["proposal_sha256"], "scope": "implementation_plan_only"}
        self._record("producer_approval", approval)
        plan = {"plan_id": approval_id, "proposal_sha256": proposal["proposal_sha256"], "execution_allowed": False,
                "steps": proposal["changes"], "requires_specialist_gate": True}
        self._record("execution_plan_created", plan)
        return plan

    def reject(self, proposal, *, reason, actor="Producer"):
        if actor != "Producer":
            raise ValueError("only Producer may reject")
        if proposal.get("applied") or proposal.get("proposal_sha256") != digest({k: v for k, v in proposal.items() if k != "proposal_sha256"}):
            raise ValueError("proposal identity or applied state is invalid")
        decision = {"proposal_sha256": proposal["proposal_sha256"], "actor": actor, "reason": reason, "status": "rejected"}
        self._record("producer_rejection", decision)
        return decision

    def export(self):
        return {"artifact_type": "offline_demo", "live_state_claim": False,
                "context": self.context, "events": [asdict(event) for event in self.events],
                "event_count": len(self.events), "live_connected": False}


def run_demo():
    audit = Path(__file__).resolve().parent / "latin-slap-studio-assistant-audit.json"
    specialist = AuditJsonStudioAssistant(audit) if audit.exists() else StudioAssistant()
    cp = CoProducer("latin-slap-demo", specialist=specialist, project_adapter=specialist,
                    clock=lambda: "2026-12-04T09:00:00+00:00")
    proposal = cp.handle("Audit this untidy Afro Bass House project and propose safe cleanup.")
    plan = cp.approve(proposal, approval_id="producer-demo-001")
    return cp.export() | {"proposal": proposal, "plan": plan}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
