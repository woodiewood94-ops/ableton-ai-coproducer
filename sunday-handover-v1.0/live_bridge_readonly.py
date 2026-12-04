"""Transport-neutral read-only bridge client for future AbletonMCP wiring."""
from studio_adapter import AdapterError, StudioProjectAdapter


class LiveBridgeReadOnlyAdapter(StudioProjectAdapter):
    READ_COMMANDS = {"diagnostic_identity", "get_session_info", "get_track_info", "get_arrangement_clips"}

    def __init__(self, request, *, expected_identity):
        self.request = request
        self.expected_identity = expected_identity

    def _read(self, command, params=None):
        if command not in self.READ_COMMANDS:
            raise AdapterError("command is not read-only")
        return self.request(command, params or {})

    def inspect(self, context=None):
        identity = self._read("diagnostic_identity")
        for key, value in self.expected_identity.items():
            if identity.get(key) != value:
                raise AdapterError(f"bridge identity mismatch: {key}")
        session = self._read("get_session_info")
        return {"mode": "live_read_only", "live_state_claim": True,
                "capabilities": {"read": True, "write": False, "bounce": False},
                "identity": identity, "session": session, "context": context or {}}

    def propose(self, changes):
        raise AdapterError("read-only bridge cannot propose a Live mutation")

    def apply(self, plan):
        raise AdapterError("read-only bridge refuses mutation")
