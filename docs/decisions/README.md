# Architecture decision records (MADR 4.0)

`NNNN-title-with-dashes.md`. Each has Context, Options, Decision, Consequences and **Confirmation** (how compliance is checked).

| ADR | Decision |
|---|---|
| 0001 | Visuals are generated in code (canvas + Blender), not by AI video models |
| 0002 | Marathi captions are burned with libass, not drawn in Blender |
| 0003 | Sarvam Bulbul is the default realistic Marathi voice; Edge for free drafts |
| 0004 | Uploads are private; a human publishes from YouTube Studio |
| 0005 | Shared agent instructions live in AGENTS.md; CLAUDE.md imports it |
| 0006 | "archive" hand-made style is a third theme (runtime background/grain/cuts), not a fork of cartoon |
| 0008 | "studio" realistic look is per-scene Blender templates + render profiles + a content-addressed scene cache |
| 0009 | Profit and policy over volume: weekly long-form lesson + 3 Shorts (accepted); every release passes the growth policy gate |
| 0010 | Google Chirp 3 HD (Charon) is the voice for the series and daily cloud videos (refines 0003) |
| 0011 | Manim as a third scene engine (`engine: "manim"`) for code and process animation |
| 0012 | rust-blender-mcp (Blender 5.2.5 app) is for look-development and inspection; headless bpy stays the renderer |
| 0013 | Factory videos that pass QA + policy gate are uploaded as scheduled public (18:00 IST, ≥24 h later) so the owner can cancel |
| 0014 | Channel tokens: one naming rule, weekly live test, Instagram tokens renewed into GitHub secrets |
