"""Packaging check: hook, title and thumbnail as one unit, before a render and before going public. WARN only, never BLOCK
(the policy gate in policy.py owns blocking).

Method credit: the hook / title / thumbnail rules in github.com/chaitanya7517/yt-agents (prompts/hooks.md,
prompts/titles.md, .claude/agents/thumbnail.md). No licence there; the rules are rewritten for our channel in
docs/HOOKS.md and this checker is our own code.

Sidecar `explainers/<id>/packaging.json` (optional; brief.json stays unchanged):
  {"hooks": [{"text": "...", "formula": "number", "checks": {"stop": 2, "open_loop": 2, "specific": 1, "match": 2,
              "drawable": 2}}],                      # write 5, each check 0-2, score = sum (max 10)
   "titles": [{"text": "...", "angle": "curiosity|number|stakes|story|contrast"}],   # write 10, 2 per angle
   "thumbnails": [{"words": "≤4 words", "subject": "...", "emotion": "curiosity", "ctr_risk": "..."}],
   "keyword": "exact search phrase from growth/data/keywords.md",
   "click_test": [{"title": "...", "thumbnail": "...", "viewer": "12th student in Satara", "scores": {"clear": 2,
                   "curious": 2, "honest": 2, "readable": 1, "for_them": 2}, "would_click": true}]}   # spec 007
"""
from __future__ import annotations

import json
from pathlib import Path

HOOK_CHECKS = ("stop", "open_loop", "specific", "match", "drawable")
CLICK_CHECKS = ("clear", "curious", "honest", "readable", "for_them")  # "would I click?" (spec 007, title-thumbnail-review)
TITLE_ANGLES = ("curiosity", "number", "stakes", "story", "contrast")
GREETINGS = ("नमस्कार", "नमस्ते", "मित्रांनो", "hello", "hi guys", "welcome", "आज आपण बघणार", "आज आपण पाहणार")
TITLE_MAX = 60      # phone feed shows about 60 characters
SUBJECT_WITHIN = 40  # the subject / keyword must be in the first 40


def hook_score(h: dict) -> int:
    c = h.get("checks") or {}
    return sum(max(0, min(2, int(c.get(k, 0)))) for k in HOOK_CHECKS)


def _strip_tags(t: str) -> str:
    return t.replace("#Shorts", "").replace("#shorts", "").strip()


def check(brief: dict, pkg: dict | None) -> dict:
    warns, ok = [], []
    title = _strip_tags(brief.get("title", ""))
    if len(title) > TITLE_MAX:
        warns.append(f"title is {len(title)} chars (> {TITLE_MAX}); the phone feed cuts it")
    else:
        ok.append(f"title {len(title)} chars")
    scenes = brief.get("scenes") or []
    first_vo = (scenes[0].get("voiceover", "") if scenes else "").strip()
    if any(first_vo.lower().startswith(g.lower()) for g in GREETINGS):
        warns.append("scene 1 opens with a greeting; the hook must be sentence 1")
    if not pkg:
        warns.append("no packaging.json: write 5 hooks, 10 titles and 2 thumbnail ideas (docs/HOOKS.md)")
        return {"status": "WARN", "warn": warns, "pass": ok}

    hooks = pkg.get("hooks") or []
    if len(hooks) < 5:
        warns.append(f"{len(hooks)} hook options; write 5 from different formulas and keep the best 2")
    formulas = {h.get("formula") for h in hooks if h.get("formula")}
    if hooks and len(formulas) < min(3, len(hooks)):
        warns.append("hook options use too few formulas; try different ones, not rewordings")
    scored = sorted(((hook_score(h), h.get("text", "")) for h in hooks), reverse=True)
    if scored:
        best, text = scored[0]
        if best < 7:
            warns.append(f"best hook scores {best}/10 (< 7); write stronger ones")
        else:
            ok.append(f"best hook {best}/10")
        if first_vo and text and text.strip()[:20] not in first_vo:
            warns.append("scene 1 voiceover does not start with the best-scoring hook")

    titles = pkg.get("titles") or []
    if len(titles) < 10:
        warns.append(f"{len(titles)} title options; write 10 (2 per angle) and pick 1")
    missing = [a for a in TITLE_ANGLES if a not in {t.get("angle") for t in titles}]
    if titles and missing:
        warns.append(f"title angles missing: {', '.join(missing)}")
    kw = (pkg.get("keyword") or "").strip()
    if kw:
        pos = title.lower().find(kw.lower())
        if pos < 0 or pos > SUBJECT_WITHIN:
            warns.append(f"keyword '{kw}' is not in the title's first {SUBJECT_WITHIN} chars")
        else:
            ok.append("keyword early in title")

    thumbs = pkg.get("thumbnails") or []
    if len(thumbs) < 2:
        warns.append("fewer than 2 thumbnail ideas; test two different ideas (e.g. object vs face), not two colours")
    for i, t in enumerate(thumbs, 1):
        words = (t.get("words") or "").strip()
        if len(words.split()) > 4:
            warns.append(f"thumbnail {i}: {len(words.split())} words (max 4)")
        if words and words.lower() in title.lower():
            warns.append(f"thumbnail {i} repeats the title; say something different with the same promise")
        if not t.get("emotion"):
            warns.append(f"thumbnail {i}: name the one emotion it must trigger")
    warns += click_warnings(title, pkg.get("click_test") or [], ok)
    return {"status": "WARN" if warns else "PASS", "warn": warns, "pass": ok}


def click_score(row: dict) -> int:
    c = row.get("scores") or {}
    return sum(max(0, min(2, int(c.get(k, 0)))) for k in CLICK_CHECKS)


def click_warnings(title: str, rows: list[dict], ok: list[str]) -> list[str]:
    """Title + thumbnail pairs scored as a real viewer would see them on a phone (0-2 per check, max 10)."""
    if not rows:  # optional: spec 004 packaging passes without it; the title-thumbnail-review skill adds it
        return []
    w = []
    best = max(rows, key=click_score)
    if click_score(best) < 7:
        w.append(f"best title+thumbnail scores {click_score(best)}/10 on 'would I click' (< 7)")
    else:
        ok.append(f"would-click {click_score(best)}/10")
    if int((best.get("scores") or {}).get("honest", 0)) < 2:
        w.append("the best-clicking pair over-promises (honest < 2): the video must deliver what the title says")
    if _strip_tags(best.get("title", "")) and _strip_tags(best.get("title", "")) != title:
        w.append("brief title is not the best-scoring click_test title")
    return w


def check_dir(brief_dir: str | Path) -> dict:
    d = Path(brief_dir)
    brief = json.loads((d / "brief.json").read_text(encoding="utf-8"))
    p = d / "packaging.json"
    pkg = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    return {"video": brief.get("id", d.name), **check(brief, pkg)}
