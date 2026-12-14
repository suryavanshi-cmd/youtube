# Marathi script style for explainer Shorts

## Voice
- Conversational standard Marathi (पुणेरी-neutral), not textbook. Use "आपण" for inclusive, "तुम्ही" for address.
- Active verbs, present tense: "संगणक शिकतो", not "संगणकाद्वारे शिकले जाते".
- One idea per scene. 8–14 words. If a line needs a comma and an "आणि" twice, split the scene.
- Rhythm: question → reveal → why it matters. End lines on a strong word (the noun or number you want remembered).
- **Voice Persona Recipes (Sarvam Bulbul v3 / Google Chirp 3 HD):**
  - *High-Stakes Tech / Mystery:* `sarvam` `shubh` or `shreya` (`rate: "+6%"` on Scene 1 hook via `voice_override`, `"+0%"`–`"+2%"` on body, `"-3%"` on climax reveal; `temperature: 0.65`).
  - *Warm Elder Sibling Explainer:* `sarvam` `manan` or `ishita` (`rate: "+2%"`, `enable_preprocessing: true`).
  - *Epic History / Cinema / Finance:* `manan` or Google `mr-IN-Chirp3-HD-Charon` (`rate: "-2%"` to `"+0%"`).
- **Prosody Punctuation:** Put `—` before a shocking number (`"आणि किंमत? — तब्बल अठरा लाख!"`) for a natural 200 ms breath pause. Use `spoken_voiceover` for phonetics and keep clean English/digits in `voiceover` for captions.

## Hooks that work (first 3 seconds)
- Surprising number: "भारतात रोज ___ UPI व्यवहार होतात!"
- Contradiction: "शिवाजी महाराजांच्या किल्ल्यांवर तोफा होत्या, पण…"
- Direct question: "फक्त ० आणि १ पासून एआय कशी बनली?"
- Never start with "नमस्कार मित्रांनो" — it costs the first second.

## TTS-safe spelling
`voiceover` (captions) keeps English tech words and digits as the viewer should read them (GPU, token, 2024).
For TTS, add each term once to the brief's `pronunciation` map (`{"GPU": "जीपीयू"}`), which the voice step expands in every
scene; for a one-off line, write the whole phonetic line in that scene's `spoken_voiceover`:

| On screen / `voiceover` | In `spoken_voiceover` |
|---|---|
| AI | एआय |
| CPU / GPU / RAM | सीपीयू / जीपीयू / रॅम |
| UPI | यूपीआय |
| 5G | फाइव्ह जी |
| 2024 | दोन हजार चोवीस (or २०२४ if the voice reads it well — test with `still`/`voice`) |
| % | टक्के |
| ₹10 crore | दहा कोटी रुपये |
| vs | विरुद्ध / की |
- Avoid ASCII quotes/brackets in voiceover. Use "—" or "," for pauses; "?" and "!" change intonation.
- Listen to the result (`build/<id>/vo/NN.wav`); fix mispronunciations by re-spelling phonetically.

## Captions & OST
- OST = 2–5 word headline that complements (not repeats) the VO. English tech terms fine.
- Captions are auto-generated from VO and chunked to ≤ 22 chars; keep VO words short-ish so chunks read well.

## Facts
- Every number, date and name in VO must appear in `research.md` with a source. Round sensibly and say "सुमारे".
- Contested history/culture topics: state what sources say ("इतिहासकारांच्या मते…"), avoid absolute claims.
