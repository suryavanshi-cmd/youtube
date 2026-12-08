---
name: new-scene-template
description: Create a new reusable scene template (2D canvas or Blender 3D) for the explainer pipeline and register it. Use when no existing template can show a scene's idea.
argument-hint: "<template_name> [html|blender] <what it should show>"
---

# /new-scene-template

Request: $ARGUMENTS

1. Run `python -m explainer templates` — confirm nothing existing fits (prefer reuse with new params).
2. Read `.claude/skills/marathi-explainer/references/templates-howto.md`.
3. html (default):
   - write `explainer/html/templates/<name>.js` with a header comment listing params; set `fluid: true`;
   - add `"<name>"` to `explainer/html/templates/index.json`;
   - add `"html:<name>"` (use + example params) to `explainer/templates.py`.
   blender: write `explainer/blender/templates/<name>.py` (`build`, `update`), register `"blender:<name>"`.
4. Put it in a scene of a brief and check `still` at 3 times (early / middle / end) in both looks if html
   (a cartoon brief and a neon brief). Read every PNG; fix overlaps with the presenter and safe zones.
5. `python -m unittest discover -s tests` must pass. Document it in one line in the template catalogue.
