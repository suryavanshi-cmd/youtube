id: phone-battery-80-ai
scene: 7
out: build/phone-battery-80-ai/codex_blender/scene_7
seconds: 7
backdrop: explainers/phone-battery-80-ai/assets/gemini_phone_80.png
render: full
build:
  - Start from build/ai-bridge-demo/blender/scene.blend (the 3D battery you built earlier). Open it as a separate scene/file; keep the user's current scene untouched and re-activate it when done.
  - Extend to 7 s (210 frames at 30 fps). Fill rises 20% -> 80% between 0.3 s and 3.0 s, then STOPS at 80% with a small "bump" (a brief squash/overshoot) to show the charger cutting off.
  - At 3.2 s a small Latin label "AUTO STOP" appears under the battery, and a thin red (#E63946) line marks the 80% level on the scale.
  - Camera push-in continues gently to the end; last 0.5 s settles.
  - The fill must render as a saturated GREEN (#2ECC71) glowing bar, never blown out to white: keep emission strength low.
  - The red 80% marker line sits exactly at the top edge of the fill when it stops.
  - Render the full animation with EEVEE at 100% (1080x1920) as JPEG (quality 90) frames named 0001.jpg ... 0210.jpg into explainers/phone-battery-80-ai/assets/codex_battery/ (create the folder). Also save the .blend to the out folder.
