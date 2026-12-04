"""Read-only AbletonMCP adapter contract; transport is intentionally injected."""
from studio_adapter import AdapterError, StudioProjectAdapter


REQUIRED_IDENTITY = {"set_path", "set_hash", "bridge_id", "port"}


class ReadOnlyAbletonAdapter(StudioProjectAdapter):
    capabilities = {"read_audit": True, "identity": True, "write": False, "live": True}

    def __init__(self, inspector):
        self.inspector = inspector

    def inspect(self, context=None):
        report = self.inspector()
        if not REQUIRED_IDENTITY <= set(report):
            raise AdapterError("live identity is incomplete")
        return {"mode": "live_read_only", "capabilities": self.capabilities.copy(), "identity": report,
                "context": context or {}}

    def propose(self, changes):
        raise AdapterError("read-only adapter cannot propose or apply Live changes")

    def apply(self, plan):
        raise AdapterError("read-only adapter refuses mutation")
