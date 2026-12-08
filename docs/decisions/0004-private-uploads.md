# 0004 — Private uploads, human publishing

Status: accepted · Date: 2026-12-07

## Context and problem
A wrong or unreviewed video in public damages the channel; AI-content disclosure must be set by a person.

## Decision outcome
`upload.py` uploads private by default. Public, unlisted or scheduled publishing only with the owner's explicit approval per video.

## Consequences
+ No accidental publishing. − One manual step in YouTube Studio per video.

## Confirmation
`.claude/hooks/guard-upload.sh` (PreToolUse) blocks `--privacy public|unlisted`, `--publish-at`, `--approve-publish`;
`publish-video` skill is user-invoked only.
