# Developer Handoff Message

This package is the frozen Sunday Co‑Producer orchestration proof of concept.

## What is ready

- Central request routing.
- Shared project context.
- Read-only Studio Assistant audit adapter.
- Evidence-backed findings and proposals.
- Producer-only approval and rejection.
- Append-only event history with replay and ordering checks.
- Ambiguous-request clarification.
- Reproducible approved and rejected demos.
- **17 offline tests passing.**

## What is intentionally not enabled

- No Ableton Live connection.
- No DAW mutation.
- No automatic execution.
- No Session Musician, Engineer, or Mastering dispatch.
- No claim that the demo output represents current Live state.

## First recommended developer task

Implement a read-only AbletonMCP-backed `StudioProjectAdapter` using the existing
`inspect(context)` seam. Return verified identity, capabilities, session context,
and audit findings. Keep `execution_allowed: false` until approval, target, and
rollback checks are independently implemented and tested.

The package is a starting point for integration, not a production-ready Live
controller.
