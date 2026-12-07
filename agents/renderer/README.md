# Renderer agent

**Job:** build the final vertical MP4 from the brief's scenes and the narrator's tracks.

- 1080x1920, 30 fps, H.264 yuv420p (CRF 20), AAC 48 kHz stereo 192 kbps, `+faststart`.
- Voice tracks are normalised to **-14 LUFS** with a **-1 dBTP** true-peak cap (`loudnorm`).
- Text cards use `drawtext`, which Homebrew's default `ffmpeg` lacks: `brew install ffmpeg-full` and put `/opt/homebrew/opt/ffmpeg-full/bin` first on PATH. macOS `.ttc` fonts such as `/System/Library/Fonts/Kohinoor.ttc` work. For Marathi/Hindi pass a licensed Devanagari font:
  `--font ~/Library/Fonts/NotoSansDevanagari-Regular.ttf`, then check shaping by eye in the QC stills.
- Output: `videos/jobs/<job>/final.mp4` (git-ignored).

This is the text-card renderer. Richer visuals (stock footage, generated b-roll,
animation) plug in here as new scene types; every such asset must be listed in the
brief's `assets` with its licence so the compliance gate can check it.
