# Fact-check: zero-to-ai-13-diffusion (re-check 2)

Re-checked 2026-12-14 after the coordinator applied the round-1 fixes. Every scene's `voiceover`, `spoken_voiceover`, `ost` and `params` was read again,
including the new `denoise_steps` visuals in Hook, Noise, Seed and Recap.
Sources are the brief's own plus independent ones: arXiv/ar5iv full text, HF model card, Stability AI post, Carlini et al. 2023.
Numbers in `voiceover` and `spoken_voiceover` match in every scene: 512, 786,432, 2020, 1000, 16,384, 48, 2022, 2023, 50, 1, A100, 207, 13.

## Round-1 fixes: status
| Round-1 item | Now in brief | Status |
|---|---|---|
| ❌ Problem: DDPM credited with 512×512 / 7,86,432 | "DDPM सारखं थेट चित्रावर चालवलं, तर 512 × 512 चित्रासाठी…", sub "DDPM सारखं: १००० पायऱ्या · ५१२×५१२ = ७,८६,४३२ आकडे", seconds 10 | ✅ fixed |
| ⚠️ Seed definition | "सुरुवातीची खरखर एका आकड्यावरून ठरते — त्याला seed म्हणतात…" (spoken matches) | ✅ fixed |
| ⚠️ description "काम ४८ पट" | "latent युक्तीमुळे आकडे ४८ पट कमी होतात" | ✅ fixed |
| ⚠️ NewBrain "2022 पासून नव्या मॉडेल्समध्ये" | "मग 2022 च्या DiT पेपरपासून transformer — स्केचच्या तुकड्यांवर" (spoken matches) | ✅ fixed in voiceover (see item 13 for the on-screen leftover) |
| ⚠️ Recap absolute no-copying | "…बहुतेक वेळा शिकलेल्या नमुन्यांतून नवं बनवतं" | ✅ fixed |

Note: the coordinator said "invented next-token percentages" were removed from scene 8. Scene 8 (Prompt) had no percentages in round 1, and it is the same as before. That change doesn't apply to this brief; nothing more to do.

## Full claim table
| # | Scene / field | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|---|
| 1 | Pixels vo/params | 512×512×3 = 7,86,432 आकडे | ✅ | Arithmetic. Spoken "सात लाख शहाऐंशी हजार चारशे बत्तीस" is correct | none |
| 2 | Noise vo/params | Adding random numbers = noise. Little noise means the image is still visible, a lot means it is gone | ✅ | https://ar5iv.labs.arxiv.org/html/2006.11239 (Gaussian forward process) | none |
| 3 | Forward vo/ost | 2020 DDPM: noise added over 1000 small steps | ✅ | ar5iv 2006.11239 §4 "We set T=1000 for all experiments", https://arxiv.org/abs/2006.11239 | none |
| 4 | Training vo/params | Input is the noisy image and the step number, output is a noise prediction. Loss leads to a weight update | ✅ | DDPM §3.2, Algorithm 1 | none |
| 5 | Reverse vo | "लाखो चित्रांवर शिकून" | ✅ (understated) | SD v1 trained on LAION-2B(en) subsets: https://huggingface.co/CompVis/stable-diffusion-v1-4 | optional: "लाखो-कोट्यवधी चित्रांवर" |
| 6 | Reverse vo | Predict the noise, subtract a little, repeat | ✅ (simplified) | DDPM Algorithm 2. Each step also adds a little fresh noise, which is fine to leave out | none |
| 7 | Seed vo/params | The seed is a number that decides the starting noise. A different seed gives different noise and a different image | ✅ | https://huggingface.co/docs/diffusers/using-diffusers/reusing_seeds | none |
| 8 | Prompt vo | CLIP text encoder in SD v1. Attention to the text embeddings at every step | ✅ | HF SD v1-4 card ("ViT-L/14 text-encoder"), https://arxiv.org/abs/2103.00020, https://arxiv.org/abs/2112.10752 | none |
| 9 | Guidance vo/params | Predictions with and without the prompt, pushed along the difference with a dial | ✅ | https://arxiv.org/abs/2207.12598 | none |
| 10 | Problem vo/params | Pixel-space (DDPM-style) at 512×512 means 1000 network runs of 786,432 values each | ✅ | Framed as a hypothetical. 1000 = DDPM T. 786,432 = arithmetic | none |
| 11 | Latent vo/params/ost | SD v1 latent 64×64×4 = 16,384, 48× fewer values. The decoder rebuilds the image | ✅ | HF card: downsampling factor 8, latent H/f×W/f×4. 786,432/16,384 = 48 | none |
| 12 | NewBrain vo | DiT 2022 paper, transformer on latent ("स्केच") patches. U-Net before (DDPM, SD v1) | ✅ | https://arxiv.org/abs/2212.09748 (19 Dec 2022, "operates on latent patches"), DDPM §4 | none |
| 13 | NewBrain params.right.items[0] | "चित्राचे तुकडे (DiT, २०२२)" | ⚠️ | DiT works on **latent** patches, not image patches. The on-screen text now contradicts the corrected voiceover ("स्केचच्या तुकड्यांवर") | `"स्केचचे तुकडे (DiT, २०२२)"` |
| 14 | NewBrain vo | SD3 paper: straight path from noise to image, so fewer steps | ✅ | https://arxiv.org/abs/2403.03206 ("connects data and noise in a straight line"). Fig. 3 "Rectified flows are sample efficient" | none |
| 15 | Turbo vo/params | Stability AI claim, SDXL Turbo 2023: 50 → 1 step, 512×512 in 207 ms on an A100, teacher/student | ✅ | https://stability.ai/news-updates/stability-ai-sdxl-turbo ("from 50 to just one", "207ms" fp16 including encode and decode), https://arxiv.org/abs/2311.17042 (28 Nov 2023). Attributed as a vendor claim | none |
| 16 | Limits vo/params | SD v1 card: no legible text, faces/people may break. SD3 improved typography | ✅ | HF SD v1-4 card limitations. 2403.03206 abstract ("typography") | none |
| 17 | Recap vo | Mostly creates new images rather than copying | ✅ | https://arxiv.org/abs/2301.13188 (memorization happens but is rare). "बहुतेक वेळा" covers it | none |
| 18 | description | "आकडे ४८ पट कमी होतात" | ✅ | same as #11 | none |
| 19 | Hook / Outro / new denoise visuals | Starts from pure noise. Episode 13, next is 14. Pictures (house/cat/stars) are illustrations, not claims | ✅ | DDPM Algorithm 2 (x_T ~ N(0, I)) | none |

## Notes
- No exaggerated hook. Marathi technical terms are transliterated consistently.
- The voiceover changed, so run `python -m explainer validate` and then `voice` again before `render` (timing.json reuse gap, specs/001-audio-sync).
  I could not run `validate` from this role.

**Verdict: PASS** (0 ❌, 1 ⚠️: on-screen DiT label "चित्राचे तुकडे" should read "स्केचचे तुकडे" to match the voiceover).
