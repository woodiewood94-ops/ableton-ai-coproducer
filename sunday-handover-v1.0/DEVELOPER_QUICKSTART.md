# Developer Quick‑Start

## What this proves

The bundle demonstrates the offline orchestration loop:

`user request → Co‑Producer routing → Studio Assistant observation → unapplied proposal → Producer decision → non-mutating plan`

It does not connect to Ableton, call an AI provider, or apply a DAW change.

## Run the proof of concept

From this directory:

```sh
python3 -m unittest -q
python3 orchestrator.py > demo-output.json
```

Expected result: **9 tests pass**. The output must contain:

```json
"artifact_type": "offline_demo",
"live_state_claim": false,
"execution_allowed": false
```

## Architecture

- `orchestrator.py` — Co‑Producer routing, shared context, proposal and approval flow.
- `event_store.py` — append-only SQLite event history with replay and ordering checks.
- `test_orchestrator.py` — safety and integration tests.
- `studio-assistant-audit-spec.json` — specialist contract reference.
- `demo-output.json` — generated offline evidence, not live session state.

## Next integration seam

Implement a `StudioAssistant` adapter with the existing interface:

```python
observation = specialist.inspect(context)
```

The adapter may read a verified AbletonMCP audit snapshot, but it must remain
read-only. It should return findings, evidence, recommendations, and capability
status. The Co‑Producer should continue to create proposals only; execution must
remain behind a separate Producer approval and specialist-level gate.

The current PoC supports this seam through `CoProducer(project_adapter=...)`.
The adapter snapshot is recorded as a separate event before specialist delegation.

## Do not do yet

- Do not expose mutating Ableton tools directly to the Co‑Producer.
- Do not treat `demo-output.json` as current Live state.
- Do not connect additional specialist roles before this seam is reviewed.
- Do not remove the `execution_allowed: false` boundary in this prototype.
