# 0014 — Channel tokens live in GitHub secrets, are tested weekly and renew themselves

- Status: accepted (Gaurav asked for auto-refreshed Google/Meta tokens in secrets, 2027-01-02)

## Context
14 channels are registered but the workflows passed YouTube tokens for two, and nothing noticed a dead token until an
upload failed (`invalid_grant`, 2026-12-27). Instagram tokens last 60 days and had no renewal.

## Decision
One naming rule in `factory/tokens.py`. `token-health.yml` runs every Monday 09:00 IST: it renews Instagram Login tokens,
writes them back as GitHub secrets, then tests every token. Google refresh tokens need no rewriting, so they are only
tested. Writing secrets needs a fine-grained token (`SECRETS_ADMIN_TOKEN`, this repository, Secrets: read and write),
because the workflow's own `GITHUB_TOKEN` cannot do it. Graph API moves from v21.0 (ends 2027-01-21) to v25.0.

Instagram posting is one manual run per video and account. Ticking `approve_publish` there is the owner's approval of that
video; the factory itself never posts to Instagram. Parallel runs share no file, so many accounts can post at once.

## Consequences
A dead token turns the weekly run red. The repository is public, so the status table is public too: it holds channel
names and statuses, never values. Facebook Login user tokens cannot be renewed without a login; the check warns
14 days ahead. Spec: `specs/008-channel-tokens`.

## Confirmation
`tests/test_tokens.py` (spec 008 AC-1…AC-6).
