# Marathi script style for explainer Shorts

## Voice
- Conversational standard Marathi (पुणेरी-neutral), not textbook. Use "आपण" for inclusive, "तुम्ही" for address.
- Active verbs, present tense: "संगणक शिकतो", not "संगणकाद्वारे शिकले जाते".
- One idea per scene. 8–16 words. If a line needs a comma and an "आणि" twice, split the scene.
- Rhythm: question → reveal → why it matters. End lines on a strong word (the noun you want remembered).

## Hooks that work (first 3 seconds)
- Surprising number: "भारतात रोज ___ UPI व्यवहार होतात!"
- Contradiction: "शिवाजी महाराजांच्या किल्ल्यांवर तोफा होत्या, पण…"
- Direct question: "फक्त ० आणि १ पासून एआय कशी बनली?"
- Never start with "नमस्कार मित्रांनो" — it costs the first second.

## TTS-safe spelling (edge mr-IN voices)
| On screen (ost) | In voiceover |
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
