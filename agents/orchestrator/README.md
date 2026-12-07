# Orchestrator

**Job:** run the agents in order, keep state, and resume after a crash.

```
brief_ready ─compliance─▶ compliant ─narrator─▶ narrated ─renderer─▶ rendered ─qc─▶ qc_passed
     ▲  │                                                              │
     │  └─▶ blocked_compliance                                         └─▶ qc_failed
     │
qc_passed ─reviewer(human)─▶ approved ─scheduler─▶ scheduled ─publisher─▶ published
          └─▶ rejected                                       └─▶ publish_failed (retry)
```

- `python -m agents run --brief briefs/examples/original_story.json` runs production up to QC.
- It always stops at `qc_passed`; a person approves with `python -m agents review`.
- Same brief = same job id (SHA-256 of the brief), so re-running never duplicates.
- Every transition is logged in the `events` table: `python -m agents jobs --job <id>`.
- `blocked_compliance`, `qc_failed` and `rejected` jobs can be re-run after fixing the cause.
