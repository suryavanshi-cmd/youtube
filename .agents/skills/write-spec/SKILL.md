---
name: write-spec
description: Interview the owner and write a feature or bug spec with numbered acceptance criteria to specs/<NNN-name>/spec.md. Use before changing pipeline code, captions, timing, voices, rendering or publishing.
argument-hint: "<short feature or bug description>"
---

# /write-spec

Change: $ARGUMENTS

1. Read `specs/README.md`, `specs/000-template/spec.md`, related ADRs in `docs/decisions/` and `codex/` notes.
2. Interview the owner until you could write the spec: problem, who notices, scope, out of scope, unchanged
   behaviour, edge cases (Marathi text, repeated words, fps, missing keys, silent builds). Ask a few questions at a time.
3. Pick the next free number and write `specs/<NNN-name>/spec.md` from the template. Each AC is testable:
   Given / when / then with an observable result. Bug specs list unchanged behaviour.
4. Add the spec to the table in `specs/README.md`.
5. Stop. Recommend: build it in a fresh session from the spec, then run the `spec-reviewer` agent on the diff.
