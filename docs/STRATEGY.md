# Content strategy — Marathi explainer videos

What we make, for whom, and the rules every video follows. Agents read this before writing a script
(`topic-researcher`, `marathi-scriptwriter`, `scene-director`, `publisher`).

## 1. Audience and promise
- **Who:** Marathi speakers, 14–45, curious but not technical; watching on a phone, often with sound low.
- **Promise:** "एका मिनिटात, अगदी सोप्या मराठीत, खरं आणि अचूक." (simple, accurate, fast).
- **Voice of the channel:** friendly elder sibling — warm, never preachy, never clickbait-false.

## 2. Formats
| Format | Length | Scenes | Look | Example |
|---|---|---|---|---|
| Quick Short | 45–60 s | 8–13 | neon or cartoon | `explainers/zero-to-ai` |
| Deep Short | 90–180 s | 15–20 | cartoon + presenter | `explainers/gpu-deep-dive` |
| Presenter explainer | 120–180 s | 16–20 | cartoon, `host.mode: half` | `explainers/fastest-cpu-gpu-2026` |
Shorts can run up to 3 minutes; keep the first version of a topic ≤ 60 s and make a deep version if it performs.

## 3. Story structure (every video)
1. **Hook (0–3 s):** a question, a surprising number, or a contradiction. Never "नमस्कार मित्रांनो".
2. **Basics (1–2 scenes):** the smallest idea needed to understand the rest (pixel, switch, bit).
3. **Mechanism (40–60 %):** how it works, one idea per scene, each scene shows what it says.
4. **Real-world numbers (1–3 scenes):** latest facts with sources (`spec_card`, `counter_stat`).
5. **Why it matters / what's next:** one scene; label rumours as "बातम्यांनुसार".
6. **Recap (1 scene):** 3–4 analogies in a list. **Outro:** callback to hook + one CTA.

## 4. Simple-Marathi rules (the core differentiator)
- 8–16 words per scene, one idea, active voice, present tense, "आपण/तुम्ही".
- Explain every technical idea with a **home analogy** first, term second:
  | Idea | Analogy |
  |---|---|
  | transistor | बटण — चालू = 1, बंद = 0 |
  | clock speed | हृदयाचे ठोके / टिक-टिक |
  | CPU | काही हुशार आचारी, प्रत्येकजण वेगळा पदार्थ |
  | GPU | हजारो मदतनीस एकाच वेळी पोळ्या लाटतात |
  | cache / RAM / SSD | ओट्यावरचा डबा / कपाट / गोडाऊन |
  | bandwidth | रस्ता / महामार्ग (lanes) |
  | parallel | एकाच वेळी |
  | algorithm | पाककृती (recipe) |
- On screen: Devanagari everywhere (आरटीएक्स 5090); keep only digits/units Latin. In the handwritten Kalam headline
  font use Devanagari digits (५) — Latin 5 looks like ऽ.
- In `voiceover`, spell English terms as spoken (सीपीयू, जीपीयू, एआय) and numbers as words when ambiguous.

## 5. Visual rules
- 9:16, 1080×1920, white cartoon (`#FFFFFF` — mandatory default for all `marathi_sense` videos; dark neon only for non-Marathi-Sense or legacy fixtures); one look per video.
  Exception: the hand-made **archive** look (`theme.style: "archive"`, `docs/styles/ARCHIVE_STYLE.md`) is also approved for `marathi_sense` learning / study-skills videos.
- Every scene **shows** the claim (number, diagram, comparison) — never decoration.
- Change template every scene; 1–3 "wow" moments (Blender 3D or a big reveal).
- Safe zones: headline top (~y 180–300), visuals y 440–1380, nothing important bottom 330 px / right 150 px.
- Presenter: `corner` for dense diagrams, `half` for talk-heavy explaining, `full` for intro/outro.

## 6. Retention tactics (Fast, Hooked, "Next-Next-Next" Momentum)
- **Zero slow openings (0–2.5 s):** Hit with a shocking verified fact, contradiction, or high-stakes question immediately; set `voice_override: {"rate": "+12%"}` and `theme.fx: {"enabled": true, "three": true, "hook_punch": true}`.
- **Fast cut rhythm (3.0–5.5 s/scene on Shorts):** Use tight breathing pauses (`lead: 0.08`, `tail: 0.18`) and energetic voice pace (`rate: "+8%"` to `"+10%"`, `mr-IN-Chirp3-HD-Orus` for high-energy Shorts) so there is zero dead air between cuts.
- **Micro-hooks every 2nd scene ("next, next, next"):** Never close a scene flatly—bridge into the next second with a forward curiosity loop (*"पण थांबा — खरी गडबड आता सुरू होते…"*, *"पुढचा आकडा बघून थक्क व्हाल!"*, *"यामागचं खरं कारण पुढच्या सेकंदात बघा!"*).
- **Visual & audio magnetism every 1.0–1.5 s:** Visible motion in the first `0.25 s`, `params.cam` zoom/pan keyframes, word-synced `cues` with micro-SFX (`pop`, `tick`, `whoosh`, `ding`, `buzz`), progress bar + scene counter, and karaoke captions.
- **Seamless loop payoff:** Final line connects straight back into Scene 1's opening words, driving >100% average percentage viewed while staying 100% factual and source-backed.

## 7. Accuracy and trust
- Every number/date/name → `research.md` with an https source; ≥ 2 sources for surprising numbers.
- `fact-checker` (independent agent) must PASS before final render.
- Vendor claims are attributed ("ॲपलच्या मते"); rumours are labelled; conflicting figures are rounded honestly ("~20 TB/s").
- Put "(माहिती <month year> पर्यंतची)" in descriptions of fast-moving topics.

## 8. Voice strategy
| Need | Provider | Notes |
|---|---|---|
| Best Google Chirp 3 HD (`mr-IN`) | `google` | `GOOGLE_TTS_API_KEY` **or** `gcloud auth application-default print-access-token` + `x-goog-user-project`; default on new factory briefs |
| Most natural Sarvam (`mr-IN`) | `sarvam` (Bulbul) | `shubh` / `manan` (M), `shreya` / `ishita` (F); 48 kHz; needs `SARVAM_API_KEY` |
| Free drafts | `edge` | `mr-IN-AarohiNeural` (F), `mr-IN-ManoharNeural` (M) |
| Your own voice | `file` | record per scene; best authenticity |

Recommended `mr-IN` Chirp 3 HD voices (`python -m explainer voice-samples <brief> --provider google`):
- **Male**: `mr-IN-Chirp3-HD-Charon` (calm, deep, authoritative — tech/finance), `mr-IN-Chirp3-HD-Orus` (crisp, energetic — fast YouTube tutorials), `mr-IN-Chirp3-HD-Puck` (warm, conversational — storytelling)
- **Female**: `mr-IN-Chirp3-HD-Aoede` (smooth, expressive — all-around explainer), `mr-IN-Chirp3-HD-Kore` (steady, neutral — structured demos), `mr-IN-Chirp3-HD-Leda` (gentle, engaging — step-by-step guides)

Pick by ear with `python -m explainer voice-samples`. Keep one voice per channel for brand consistency.

## 9. Packaging and publishing
- Title: Marathi first, main keyword in the first 40 chars, ≤ 100 chars, ends `#Shorts` for Shorts.
- Description: hook line, 2 value lines, sources (auto-appended), AI-voice note (auto), 3–5 hashtags.
- Tags: 5–10 (Marathi + English keyword pairs).
- Upload **private**, review in Studio (AI/synthetic disclosure setting, made-for-kids), then publish manually.
- Series: build playlists by theme (संगणक कसा चालतो, AI सोप्या भाषेत, इतिहास).

## 10. Measure and iterate
After 48 h read Studio analytics: % viewed vs swiped away, average view duration, retention dips.
- Dip at 0–3 s → stronger hook. Dip mid-video → that scene's visual or line is weak; shorten it.
- Note learnings in `explainers/<id>/notes.md`; the scriptwriter reads past notes before new scripts.
