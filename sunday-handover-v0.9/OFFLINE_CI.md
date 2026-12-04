# Offline CI

The handover includes `.github/workflows/offline-tests.yml` for repository CI.
It runs on Ubuntu with Python 3.11 and does not require Ableton, macOS
Accessibility, AbletonMCP, plug-ins, or network credentials.

The workflow runs the complete unit suite and the approved/rejected demo fixtures.
Live integration remains a separate capability-gated milestone.
