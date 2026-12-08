# 0003 — Sarvam Bulbul as the default realistic Marathi voice

Status: accepted · Date: 2026-12-08

## Context and problem
Viewers must understand every word; generic multilingual voices sound foreign in Marathi.

## Considered options
1. Sarvam Bulbul (Indian-language specialist). 2. Google Chirp 3 HD mr-IN. 3. ElevenLabs. 4. Edge (free). 5. Own recording.

## Decision outcome
Sarvam for final videos (voice picked by ear with `voice-samples`), Edge for free drafts, own recording when authenticity matters most.
Changing the provider needs a native-speaker comparison (spec 001 AC-4).

## Consequences
+ Natural Marathi. − No word timestamps: captions/lip timing are estimated until spec 001 lands. − Paid API.

## Confirmation
`tests/test_explainer.py::test_sarvam_provider_parses_audio`; spec 002 AC-5 rejects silent builds.
