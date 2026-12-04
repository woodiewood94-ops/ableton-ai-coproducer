"""Generate both Producer decision paths for handover evidence."""
import json
from pathlib import Path
from orchestrator import AuditJsonStudioAssistant, CoProducer


def build(decision):
    audit = Path(__file__).parent / "latin-slap-studio-assistant-audit.json"
    adapter = AuditJsonStudioAssistant(audit)
    cp = CoProducer("latin-slap-demo", specialist=adapter, project_adapter=adapter,
                    clock=lambda: "2026-12-04T09:00:00+00:00")
    proposal = cp.handle("Audit the untidy project and propose safe cleanup.")
    result = cp.approve(proposal, approval_id="handover-approve-001") if decision == "approved" else cp.reject(proposal, reason="Producer wants a narrower proposal")
    return {"artifact_type": "offline_demo", "decision": decision, "live_state_claim": False,
            "proposal": proposal, "decision_record": result, "events": cp.export()["events"]}


if __name__ == "__main__":
    out = Path("handover-demo-approved.json")
    out.write_text(json.dumps(build("approved"), indent=2) + "\n")
    Path("handover-demo-rejected.json").write_text(json.dumps(build("rejected"), indent=2) + "\n")
    print("wrote approved and rejected offline demos")
