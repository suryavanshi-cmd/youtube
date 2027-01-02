# 008 — Channel tokens: health check and automatic refresh

Owner request (Gaurav, 2027-01-02): manage many YouTube channels and Instagram accounts with Google/Meta tokens kept
in secrets and refreshed automatically, and show which ones are missing or expired. ADR 0014.

## Scope
`factory/tokens.py`, `token-health.yml`, token names in `daily-factory.yml`, `upload.yml`, `explainer/instagram.py`.
Out of scope: posting to Instagram from the factory; enabling channels; any change to publishing approval.

## Acceptance criteria
- **AC-1** Given a channel's YouTube token, when `check` runs, then Google's token endpoint decides: works → `ok`;
  works but the sign-in is time-limited → `expiring`; `invalid_grant` → `expired`; bad file or client → `invalid`;
  no clear answer → `unknown`; nothing saved → `missing`.
- **AC-2** Given an Instagram token and user id, when `check` runs, then the Graph API decides the same way. `IG…` tokens
  use graph.instagram.com, others graph.facebook.com, and a non-renewable token with under 14 days left is `expiring`.
- **AC-3** The run fails only when a saved token is `expired` or `invalid`. No token value is ever printed.
- **AC-4** Given an `IG…` token, when `refresh-instagram` runs, then the renewed token replaces the GitHub secret over
  stdin. Without `SECRETS_ADMIN_TOKEN` nothing is renewed and the run says why.
- **AC-5** Every channel in `channels.json` is wired in all three workflows, under one naming rule.
