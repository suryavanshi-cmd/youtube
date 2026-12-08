# 0005 — AGENTS.md for shared instructions, CLAUDE.md imports it

Status: accepted · Date: 2026-12-08

## Context and problem
Claude Code and Codex both work on this repo. Claude Code reads AGENTS.md only when no CLAUDE.md exists.

## Decision outcome
Commands, codebase map, non-obvious rules and safety live in `AGENTS.md`. `CLAUDE.md` starts with `@AGENTS.md` and adds only
Claude-specific workflow (skills, subagents, hooks). Both stay under 200 lines; no architecture tours, no `@import` of specs or docs.

## Confirmation
`tests/test_explainer.py::test_claude_code_layout` checks the import and the line limits.
