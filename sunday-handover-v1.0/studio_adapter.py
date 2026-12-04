"""Capability-aware Studio Assistant adapter boundary.

The default implementation is an offline JSON snapshot. A future AbletonMCP
adapter must implement the same methods and explicitly report capabilities.
"""
import json
from pathlib import Path


class AdapterError(RuntimeError):
    pass


class StudioProjectAdapter:
    capabilities = {"read_audit": True, "write": False, "live": False}

    def inspect(self, context=None):
        raise NotImplementedError

    def propose(self, changes):
        raise AdapterError("adapter is read-only; proposals belong to the Co-Producer")

    def apply(self, plan):
        raise AdapterError("mutation is unavailable until an approved live adapter is installed")


class JsonAuditAdapter(StudioProjectAdapter):
    def __init__(self, path):
        self.path = str(path)
        self.payload = json.loads(Path(path).read_text())

    def inspect(self, context=None):
        return {"source": self.path, "mode": "offline_snapshot", "capabilities": self.capabilities.copy(),
                "session": self.payload.get("session", {}), "findings": self.payload.get("findings", []),
                "proposals": self.payload.get("proposals", [])}
