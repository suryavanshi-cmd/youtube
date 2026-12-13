# 0007 Studio dashboard with private-draft auto upload

- Status: accepted (2026-12-10)
- Context: owner wants every render filed with channel + timestamp, uploaded as a draft, and approved from one place.
- Decision: stdlib server + SQLite on the Mac (launchd KeepAlive). Auto-upload only as `private`; publishing needs the
  owner's Approve action (typed APPROVE) or Studio. Separate OAuth token per channel with `youtube` + `yt-analytics.readonly`.
- Consequences: no new dependencies; upload.py unchanged. Unaudited API projects can't make videos public via API — Studio publish.

## Confirmation
`tests/test_dashboard.py` (folder naming, ingest, silent skip, cost free tier, CSRF + path traversal).
