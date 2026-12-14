id: phone-battery-80-ai
scene: 7
out: build/phone-battery-80-ai/codex_blender/scene_7
seconds: 7
render: full
build:
  - Open build/phone-battery-80-ai/codex_blender/scene_7/scene.blend (your previous render). Keep everything else the same.
  - BUG: the battery fill renders almost WHITE (blown out). It must read clearly as a saturated GREEN (#2ECC71-ish) glowing bar, like the green in still_001 of build/ai-bridge-demo/blender.
    Lower the emission strength / exposure so the colour holds; keep a soft glow.
  - Make the red 80% marker line sit exactly at the top edge of the fill when it stops.
  - Re-render all 210 frames, same settings, overwriting explainers/phone-battery-80-ai/assets/codex_battery/0001.jpg ... 0210.jpg. Save the .blend.
  - Check frames 0030, 0120 and 0210 yourself: the fill must be visibly green.
