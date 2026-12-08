# 0001 — Generate all visuals in code

Status: accepted · Date: 2026-12-07

## Context and problem
Videos need to be accurate, repeatable, cheap per video, and free of rights problems.

## Considered options
1. Deterministic code: canvas templates + Blender bpy. 2. AI video generation. 3. Stock footage.

## Decision outcome
Option 1. Every frame is a pure function of time, so renders are reproducible and editable by changing a brief.

## Consequences
+ No licensing risk, exact diagrams and numbers, cheap re-renders. − New visual ideas need a new template.

## Confirmation
`tests/test_explainer.py::test_templates_have_files`; renders contain no external media except `image_kenburns` with a credit.
