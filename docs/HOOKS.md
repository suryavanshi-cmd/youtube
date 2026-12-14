# Hooks, titles and thumbnails (one unit)

For every lesson and Short. Checked by `python -m growth package explainers/<id>` (WARN only).
Method adapted from the public repo github.com/chaitanya7517/yt-agents (prompts/hooks.md, prompts/titles.md,
thumbnail agent). That repo has no licence, so the rules are rewritten here for our audience (11th–12th and college
students, simple Marathi with English tech words) and every example is ours.

## Hook rules
- The hook is sentence 1 of scene 1. No greeting, no channel name, no "आज आपण बघणार आहोत", no subscribe ask before it.
- It does three jobs: confirms what the title and thumbnail promised, opens a question the viewer cannot close yet,
  and shows that an answer exists in this video.
- One idea. A hook with two promises keeps neither.
- Specific beats big: a number, a name, an object, a year ("१७५ अब्ज parameters", "१९५८ चा Perceptron") beats
  "खूप मोठं", "भारी".
- It must be drawable as ONE picture, and that picture is frame 1, already moving (never a title card).
- Never invent a fact to make a hook stronger. No source in research.md → use a different formula.

## Write 5, keep 2
Write 5 hooks from different formulas. Score each check 0–2 (max 10):
1. `stop` — stops the scroll in 2 s (frame 1 + first words)?
2. `open_loop` — opens a question the video answers only near the end?
3. `specific` — a number / name / object / date?
4. `match` — matches the title and thumbnail?
5. `drawable` — one picture?
Keep the top 2 in `explainers/<id>/packaging.json` with their scores. Scene 1 voiceover starts with the winner (≥ 7/10).

| Formula | Shape | Our example |
|---|---|---|
| `paradox` | something that sounds impossible, stated flat | "ChatGPT ला एकही शब्द समजत नाही. तरी तो तुमचा निबंध लिहितो." |
| `then_now` | one everyday thing, two eras | "१९४६ चा computer एका खोलीएवढा होता. आज तो तुमच्या खिशात आहे, लाखपट वेगाने." |
| `number` | a figure they did not know, then its consequence | "तुमच्या phone मध्ये पंधरा अब्ज transistors आहेत. प्रत्येक फक्त on किंवा off." |
| `their_question` | the viewer's own question, from comments | "AI खरंच विचार करतो का?" |
| `mistake` | what they probably believe wrong now | "AI internet वर search करून उत्तर देतो, असं वाटतं? नाही." (only with a source) |
| `flip` | the accepted idea, then reject it | "सगळे म्हणतात coding शिकायला maths लागतं. पहिल्या पायरीला फक्त हो/नाही लागतं." |
| `hidden_reason` | an odd object or rule, reason withheld | "Keyboard वर A B C क्रमाने का नसतात?" |
| `imagine_you` | second person, present tense | "समजा, तुम्ही एका machine ला मांजर ओळखायला शिकवताय, पण तिला डोळेच नाहीत..." |

## Ladder formula — "X कसं बनलं" (fits शून्य ते AI)
- Start with the most primitive version and ONE enemy (speed, memory, errors, heat).
- 4–7 rungs, 5–8 s each: "पण [enemy beats it, visibly]. म्हणून [concrete fix]. यालाच म्हणतात [name]."
- Every failure is drawable; every fix is concrete. A false relief ("आता सगळं ठीक?") right before the next failure.
- The last fix is the least obvious; the last line names the thing in the title.
- Picture: ONE diagram that grows, so change keeps people watching, not cuts.

## A Short cut from the weekly lesson
- 20–55 s that make sense alone: the first sentence needs nothing before it, there is a turn, it ends on a line.
- Write a NEW first line (the lesson's line assumes context) and score it like any hook.
- On-screen text in the first 2 s uses different words from the spoken line.
- Loop: the last line sets up something the first line answers. End with "पूर्ण lesson channel वर" + the next-part ask.

## Long lesson (12–15 min): first 60 s
- 0–5 s: the most surprising true fact, matching thumbnail and title exactly.
- 5–20 s: sharpen it with one specific detail that matters to a student (exam, phone, career).
- 20–40 s: promise exactly what they will be able to do or explain by the end.
- 40–60 s: a second open question answered only later. Re-hook every 30–45 s after that (PR 10 lesson blocks).

## Titles — write 10, pick 1
Two per angle: `curiosity` (hold back one detail), `number` (a real number from research.md), `stakes` (what a student
loses by not knowing), `story` (one person, one moment), `contrast` ("तुम्हाला वाटतं X… खरं Y").
- ≤ 60 characters; the subject and the search phrase from `growth/data/keywords.md` in the first 40.
- Fully paid off in the video. No fake shock, no claims missing from research.md, no guaranteed marks or jobs.

## Thumbnails — 2 ideas that test different things
- One clear subject (an object, a diagram moment or a hand pointing), high contrast, readable at 160×90.
- ≤ 4 words, different words from the title (same promise). Bottom-right corner empty (duration badge).
- Per idea, write: subject, words, the ONE emotion (curiosity / surprise / fear of missing out) and the CTR risk
  (why someone would scroll past). Two ideas differ in idea (object vs face), not just colour.
- Honest: it shows something really in the video.

## packaging.json
```json
{"keyword": "neural network marathi",
 "hooks": [{"text": "...", "formula": "number", "checks": {"stop": 2, "open_loop": 2, "specific": 2, "match": 2, "drawable": 1}}],
 "titles": [{"text": "...", "angle": "curiosity"}],
 "thumbnails": [{"words": "मेंदू की गणित?", "subject": "glowing neuron vs calculator", "emotion": "curiosity", "ctr_risk": "looks like a maths lecture"}]}
```
