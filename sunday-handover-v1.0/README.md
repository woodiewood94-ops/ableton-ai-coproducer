# Sunday Handover v1.0

This flat bundle contains directly inspectable source, tests, audit evidence, and
review instructions. It is an offline/demo handover snapshot, not a live Ableton
state and not a mutating integration.

Run:

```sh
python3 -m unittest -q
```

Expected: 9 tests pass. `demo-output.json` declares `artifact_type: offline_demo`,
`live_state_claim: false`, and `execution_allowed: false` in its plan.

`handover-demo-approved.json` and `handover-demo-rejected.json` show both
Producer decision paths. They are offline evidence only.
