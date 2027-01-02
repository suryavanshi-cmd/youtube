"""Scene template catalogue.

Single source of truth the agents read (`python -m explainer templates`).
Each entry must have an implementation:
  html:<name>    -> explainer/html/templates/<name>.js   (listed in index.json)
  blender:<name> -> explainer/blender/templates/<name>.py
Marathi text is fine in html params. Blender params must be Latin/digits only
(Blender has no Devanagari shaping); Marathi for blender scenes lives in
ost/voiceover, which the caption layer renders.
"""
from __future__ import annotations

T: dict[str, dict] = {
    # ------------------------------------------------------------------ html
    "html:hook_burst": {
        "use": "Opening hook. Charge ring, spark burst, giant slam text. 3-4s.",
        "params": {"big": "0 1", "sub": "short line (optional)", "icons": ["robot", "brain"], "color": "#hex (optional)"},
    },
    "html:binary_bits": {
        "use": "Digital basics: square wave -> bits -> byte.",
        "params": {"bits": "01001101", "label": "8 Bits = 1 Byte", "value": "77 (optional)"},
    },
    "html:icon_grid": {
        "use": "2-9 concepts at once (types, parts, examples).",
        "params": {"items": [{"icon": "brain", "label": "शिकणे"}], "cols": "2|3 (optional)"},
    },
    "html:flow_chain": {
        "use": "Process / pipeline / data path, 2-5 steps, packets stream.",
        "params": {"nodes": [{"icon": "database", "label": "SSD"}], "direction": "vertical|horizontal"},
    },
    "html:counter_stat": {
        "use": "One big number that matters (₹, %, population, speed).",
        "params": {"value": 1400000000, "prefix": "₹", "suffix": "+", "decimals": 0, "label": "...", "sub": "...", "ring": 0.8, "indian": True},
    },
    "html:qr_scan": {
        "use": "QR code explainers: an animated QR-style grid (illustrative, not scannable) in modes bits / finders / sizes / repair.",
        "params": {"mode": "plain|bits|finders|sizes|repair", "label": "...", "sub": "...", "n": 25, "loss": 0.3},
    },
    "html:bar_chart": {
        "use": "Compare 2-7 quantities; highlight the winner.",
        "params": {"bars": [{"label": "भारत", "value": 42}], "unit": "%", "highlight": 0, "max": 100, "title": "..."},
    },
    "html:neural_net": {
        "use": "ML / deep learning: forward pass, backprop, falling loss.",
        "params": {"layers": [3, 5, 5, 2], "inputs": ["x1", "x2", "x3"], "outputs": ["मांजर", "कुत्रा"], "backprop": True, "loss": True},
    },
    "html:orbit_fusion": {
        "use": "Many things combine into one (multimodal, ecosystem, ingredients).",
        "params": {"center": "AI", "items": [{"icon": "text", "label": "Text"}], "fuse_at": 0.55, "outputs": ["..."]},
    },
    "html:denoise_steps": {
        "use": "Diffusion: picture dissolves into noise (forward), noise clears into a picture (reverse), or 3 seeds -> 3 pictures.",
        "params": {"mode": "reverse", "picture": "house", "steps_from": 1000, "steps_to": 0, "label": "खरखर → चित्र", "latent": False},
    },
    "html:sound_wave": {
        "use": "Voice AI: sound as a wave, samples (numbers), spectrogram, vocoder (picture -> sound), audio tokens. params.mode picks one.",
        "params": {"mode": "wave", "label": "हवेची थरथर → रेषा", "caption": "", "count_to": 16000, "slices": "२५ ms", "rows_label": "८० Mel पट्टे", "vocoder": "वोकोडर"},
    },
    "html:cycle_loop": {
        "use": "Repeating cycle / feedback loop (water cycle, agent loop, habit loop).",
        "params": {"steps": ["Goal", "Plan", "Act", "Verify"], "center": "Agent", "center_icon": "robot", "laps": 1.5},
    },
    "html:compare_split": {
        "use": "Before vs after, myth vs fact, A vs B.",
        "params": {"left": {"title": "पूर्वी", "icon": "book", "items": ["..."], "good": False},
                   "right": {"title": "आता", "icon": "robot", "items": ["..."], "good": True}, "vs": "VS"},
    },
    "html:timeline": {
        "use": "History / chronology, up to 10 events (auto-scroll).",
        "params": {"events": [{"year": "1947", "label": "स्वातंत्र्य", "icon": "flag"}]},
    },
    "html:tokens_attention": {
        "use": "LLMs / language: tokens, attention arcs, next-token probabilities.",
        "params": {"tokens": ["AI", "डेटा", "मधून"], "focus": 2, "next": [{"tok": "शिकते", "p": 0.71}, {"tok": "धावते", "p": 0.12}]},
    },
    "html:code_typing": {
        "use": "Programming: code types itself, output appears.",
        "params": {"lines": ["def hello():", "    print('नमस्कार')"], "title": "main.py", "output": "नमस्कार"},
    },
    "html:quote_card": {
        "use": "A key statement / definition / takeaway, word-by-word.",
        "params": {"text": "...", "highlight": ["शब्द"], "by": "— source"},
    },
    "html:list_reveal": {
        "use": "3-6 numbered points (reasons, tips, steps).",
        "params": {"title": "३ कारणं", "points": ["...", "...", "..."], "icons": ["bolt", "shield", "clock"]},
    },
    "html:image_kenburns": {
        "use": "A real photo/diagram you own or licensed, slow pan-zoom. Put file in explainers/<id>/assets/.",
        "params": {"src": "explainers/<id>/assets/photo.jpg", "label": "...", "credit": "Photo: ... (CC BY)", "zoom": [1.0, 1.15], "pan": [-0.03, 0.03]},
    },
    "html:image_seq": {
        "use": "Play pre-rendered frames full-bleed (Codex/Blender render, AI frames). Holds the last frame. Files <dir>/0001.jpg...",
        "params": {"seq": {"dir": "explainers/<id>/assets/clip", "count": 210, "ext": "jpg", "pad": 4, "fps": 30}, "label": "...", "credit": "..."},
    },
    "html:three_hanuman": {
        "use": "Real Three.js (WebGL) 3D scene: an original procedural Lord Hanuman (crown, gada, tail, rigged limbs) with orbiting/dollying camera, sky/sun/moon/ocean/Lanka/Sanjeevani mountain/diyas/embers/petals/halo. Full-bleed. Needs explainer/html/vendor/three.module.min.js.",
        "params": {"pose": "stand_bless|anjali|leap|leap_up|carry|mace|portrait", "cam": {"from": [20, 8, 6.5, 1.5], "to": [-20, 12, 4.8, 1.6]}, "env": {"sky": ["#14103a", "#ff9a3c"], "stars": True, "sun": [0, 5, -9, 2.4], "ocean": True, "diyas": True, "embers": True, "petals": True, "halo": True}, "fly": [[-3, 1, 0], [3, 2.5, 0]], "big": "जय बजरंगबली!", "credit": "3D: मूळ Three.js मॉडेल"},
    },
    "html:three_parallax": {
        "use": "Real Three.js (WebGL) 3D cinematic image-to-video animator: full-bleed depth-displaced painting with 3D perspective camera choreography (push_in, drone_glide, orbit, tilt_up, sea_track, coronation_dolly, hero_rise), shader wind/water/torch flicker, and 3D particles (embers, drifting mist, volumetric sunbeams, smoke, marigold petals).",
        "params": {"src": "explainers/<id>/assets/image.jpg", "motion": "push_in|drone_glide|orbit|tilt_up|sea_track|coronation_dolly|hero_rise", "depth": 0.36, "wind": True, "water": False, "flicker": False, "embers": True, "mist": True, "rays": True, "petals": False, "smoke": False, "bpm": 120, "label": "...", "credit": "..."},
    },
    "html:three_shivaji": {
        "use": "Real Three.js (WebGL) stylized cartoon-realistic 3D character animation for Chhatrapati Shivaji Maharaj, Rajmata Jijabai, Maratha Mavala warriors, and noble white warhorse across 7 animated 3D scenes (horse_ride, shivneri_dawn, raireswar_oath, pratapgad_battle, maratha_navy, raigad_coronation, bhagwa_flag).",
        "params": {"mode": "horse_ride|shivneri_dawn|raireshwar_oath|pratapgad_battle|maratha_navy|raigad_coronation|bhagwa_flag", "bpm": 112, "label": "...", "credit": "..."},
    },
    "html:three_krishna": {
        "use": "Real Three.js (WebGL) 3D scene: an original procedural Lord Krishna (peacock feather morpankh, bansuri flute, pitambara dhoti, vaijayanti garland, makhan matki, Govardhan hill) with Vrindavan trees, Yamuna river + lotuses, monsoon rain, fireflies, music notes, cosmos galaxy, diyas, petals, halo. Full-bleed.",
        "params": {"pose": "flute|govardhan|makhan|bless|teach|dance", "cam": {"from": [-16, 8, 5.4, 1.35], "to": [16, 10, 4.6, 1.45]}, "env": {"sky": ["#0B102B", "#2A4D8F"], "stars": True, "moon": [2, 5, -14, 2.0], "vrindavan": True, "yamuna": True, "rain": False, "fireflies": True, "notes": True, "cosmos": False, "diyas": False, "petals": True, "halo": True}, "big": "जय श्री कृष्ण!", "credit": "3D: Original Three.js"},
    },
    "html:three_good_teacher": {
        "use": "10x Stylized NPR Three.js (WebGL) 3D engine for Good Teacher (10x @littlebitbetter7 visual essays): articulated Professor Nova + porcelain Learner characters with inverted-hull ink outlines, speech-synced mouth visemes, and 8 3D visual metaphor stages (hook_paradox, treadmill_trap, leverage_scale, compound_stairs, mind_vault, iceberg_truth, chalk_holo_board, mentor_spotlight).",
        "params": {"stage": "hook_paradox|treadmill_trap|leverage_scale|compound_stairs|mind_vault|iceberg_truth|chalk_holo_board|mentor_spotlight", "world": "obsidian|editorial", "whip": True, "dutch": 0, "cam": {"from": [-16, 10, 6.2, 1.35], "to": [12, 12, 5.2, 1.45]}, "badge": "GOOD TEACHER", "big": "THE TRAP", "sub": "optional subtitle", "board_title": "LEVERAGE CURVE", "board_metric": "37.7x"},
    },
    "html:gt_minimal_codist": {
        "use": "10x Ultra-Minimalistic Codist x Kurzgesagt x coilbook luminous vector explainer for Good Teacher (#0C1115 >85% negative-space starfield, thin glowing outlines + 14% translucent fills, animated daily tile matrices, sweeping Bezier arcs, velvet amber/blue halos, 1% -> 37.78x compounding hook & deep topic breakdowns for study/gym/sleep/eating/behavior).",
        "params": {"mode": "hook_37x|deep_example", "topic": "study|gym|sleep|eating|behavior", "example_tag": "STUDY · 20 MIN / DAY", "example_sub": "120+ HRS DEEP MASTERY / YR", "headline": "optional", "steps": []},
    },
    "html:gt_minimal_kurzgesagt": {
        "use": "Version 2 10x Kurzgesagt Cosmic Minimalism x Codist Kinetic Arcs for Good Teacher: box-free luxury editorial minimalism showing ONE iconic visual per beat (365-day cosmic orbital dial + electric +1% spark -> monumental borderless 37.78x solar corona + Multi-Head luminous arcs -> volumetric isometric study book & ascending knowledge constellation).",
        "params": {"mode": "hook_37x_v2", "topic": "study|gym|sleep|eating|behavior", "example_tag": "STUDY · 20 MIN / DAY", "example_sub": "1% DAILY  →  120+ HOURS / YEAR", "seed": 202},
    },
    "html:gt_viral_minimal": {
        "use": "10x High-Retention Viral Shorts Engine for Good Teacher with 4 distinct Swiss/Cosmic art themes (palette: white = pure White BG + Black Ink Swiss Grid, black = pure Pitch-Black BG + Pure White Ink Noir, black_pop = pure Pitch-Black BG + Crisp White Writing + Bold Yellow/Red/Green/Blue Accents, cosmic = Kurzgesagt Indigo x Codist Luminous) across 6 rich educational scenes.",
        "params": {"mode": "hook_37x_split|ice_threshold|step1_floor_cue|step2_upgrade_1pct|step3_never_miss_twice|proof_120hrs_loop", "palette": "white|black|black_pop|cosmic", "simple": False, "seed": 303},
    },
    "html:gt_modern_intuitive": {
        "use": "2026 Modern Apple-Bento & Visual-Metaphor Shorts Engine for Good Teacher (scale_orb_hook, ice_thermometer, clock_habit_link, recall_bento_grid, chain_link_note, bento_121_loop) supporting 5 themes: black_pop, white_pop, white_mono, black_mono, and bw_flip (dynamic alternating White <-> Black scenes with sleek dark caption dock).",
        "params": {"mode": "scale_orb_hook|ice_thermometer|clock_habit_link|recall_bento_grid|chain_link_note|bento_121_loop", "palette": "black_pop|white_pop|white_mono|black_mono|bw_flip", "flip_side": "dark|light"},
    },
    "html:outro_cta": {
        "use": "Last scene: channel + subscribe/follow CTA, loops nicely.",
        "params": {"channel": "मराठी सेन्स", "line": "अशाच माहितीसाठी फॉलो करा", "button": "SUBSCRIBE", "icon": "bulb"},
    },
    # ---------------------------------------------------- html, cartoon-first (fluid, any style)
    "html:host_talk": {
        "use": "Presenter scene: hand-written title card; set params.host={mode:'full', pose:'wave'|'wow'|'talk', say:'...'}.",
        "params": {"title": "जीपीयू म्हणजे काय?", "sub": "...", "icons": ["chip", "bolt"], "host": {"mode": "full", "pose": "wave"}},
    },
    "html:pixel_zoom": {
        "use": "Screen -> pixels -> one pixel = R,G,B numbers. Basics of graphics.",
        "params": {"res": "1920 × 1080", "total": "20,73,600 पिक्सेल", "rgb": [255, 200, 61]},
    },
    "html:cpu_vs_gpu": {
        "use": "Few smart cores vs thousands of simple cores; or a picture-painting race.",
        "params": {"phase": "cpu|gpu|race", "cpu_label": "CPU", "gpu_label": "GPU", "note": "..."},
    },
    "html:triangle_raster": {
        "use": "Graphics pipeline: vertices -> triangle -> pixels -> shading.",
        "params": {"steps": ["Vertices", "Raster", "Shade"]},
    },
    "html:gpu_anatomy": {
        "use": "Inside a GPU: chip (SMs, L2, VRAM) or one SM (cores, tensor cores, scheduler, registers, shared memory).",
        "params": {"level": "chip|sm", "labels": {"sm": "SM", "vram": "VRAM"}},
    },
    "html:simt_warp": {
        "use": "SIMT: 32 threads, one instruction; phase diverge shows if/else halves waiting.",
        "params": {"phase": "lockstep|diverge", "program": ["LOAD x", "x = x * 2", "STORE x"], "cond": "if (x > 0)"},
    },
    "html:memory_highway": {
        "use": "Memory bandwidth as roads: narrow vs very wide highway feeding the cores.",
        "params": {"top": {"label": "CPU RAM", "value": "~90 GB/s", "lanes": 2}, "bottom": {"label": "GPU HBM3", "value": "3,350 GB/s", "lanes": 10}, "note": "..."},
    },
    "html:matrix_multiply": {
        "use": "Why AI loves GPUs: dot product per cell, all cells in parallel, tensor-core tile.",
        "params": {"phase": "dot|parallel|tensor", "note": "..."},
    },
    "html:spec_card": {
        "use": "One chip's key facts, popping in one by one; the presenter points at each fact automatically.",
        "params": {"name": "थ्रेडरिपर प्रो 9995WX", "maker": "एएमडी", "kind": "cpu|gpu|ai", "badge": "नंबर 1",
                   "stats": [{"icon": "users", "label": "कोअर्स", "value": "96"}]},
    },
    "html:switches": {
        "use": "Transistor = tiny switch: ON/OFF bulb = 1/0, then zoom out to billions on a chip.",
        "params": {"count": "९२ अब्ज", "on_label": "चालू = 1", "off_label": "बंद = 0", "caption": "ट्रान्झिस्टर"},
    },
    "html:clock_tick": {
        "use": "Clock speed as a heartbeat: ticking clock speeds up, pulse wave, ticks per second.",
        "params": {"ghz": 5.4, "big": "540 कोटी", "label": "ठोके / सेकंद"},
    },
    "html:kitchen": {
        "use": "CPU vs GPU as a kitchen: few chefs cooking different dishes vs many helpers rolling चपात्या together.",
        "params": {"phase": "cpu|gpu", "title": "सीपीयू", "dishes": ["वरण", "भाजी", "भात", "आमटी"], "helpers": 48, "unit": "पोळ्या"},
    },
    "html:memory_shelves": {
        "use": "Memory hierarchy as a kitchen: cache = counter box, RAM = cupboard, SSD = godown (closer = faster).",
        "params": {"items": [{"name": "कॅशे", "what": "ओट्यावरचा डबा", "time": "क्षणात", "icon": "bolt"}]},
    },
    "html:binary_count": {
        "use": "Binary place values with bulbs (count 0..15), one fixed number (mode show, value = to), or a letter → its number → 8 bits.",
        "params": {"mode": "count|show|letter", "bits": 4, "to": 15, "letter": "A", "code": 65, "label": "दशांश संख्या"},
    },
    "html:logic_gates": {
        "use": "AND / OR / NOT / XOR gate or a half adder, switches cycle through the truth table.",
        "params": {"gate": "AND|OR|NOT|XOR|adder", "title": "आणि (AND)", "rule": "दोन्ही चालू तरच दिवा"},
    },
    "html:learn_line": {
        "use": "Machine learning: points, a guessed line, error bars shrink as the line learns (gradient descent).",
        "params": {"x_label": "अभ्यासाचे तास", "y_label": "गुण", "tries": 12, "try_label": "प्रयत्न", "err_label": "चूक"},
    },
    "html:neuron_math": {
        "use": "One neuron: inputs × weights → sum → squash to 0..1 → answer.",
        "params": {"inputs": [{"label": "ढग", "x": 0.9, "w": 2.0}], "bias": -1.0, "question": "पाऊस पडेल?"},
    },
    "html:word_map": {
        "use": "Meaning map (embeddings): similar words cluster; arrows show relations.",
        "params": {"words": [{"w": "राजा", "x": 0.2, "y": 0.3, "g": 0}], "groups": ["माणसं"], "arrows": [["पुरुष", "राजा"]], "note": "..."},
    },
    # ---------------------------------------------------- html, viral tech pack (ByteByteGo / Fireship / Branch / IG Saves)
    "html:system_arch": {
        "use": "ByteByteGo-style color-coded architecture flow with live request packets and optional cache branch.",
        "params": {"load": "10k req/s", "nodes": [{"id": "client", "icon": "phone", "label": "User", "role": "client"}],
                   "branch": {"from": 1, "label": "KV CACHE", "hit": "HIT", "cue": "cache"}},
    },
    "html:bug_vs_fix": {
        "use": "Fireship-style failure/error shock card flipping into an optimized green fix with sparks.",
        "params": {"bad": {"title": "O(n²) Recompute", "code": "for t in tokens: recompute_all()", "stat": "SLOW"},
                   "good": {"title": "KV Cache Reuse", "code": "cache.append(k, v)  # O(n)", "stat": "10× FAST"}, "fix_cue": "fix"},
    },
    "html:cine_globe": {
        "use": "Cinematic dark 3D Earth (three.js): wire shell, glowing city arcs with light pulses, slow dolly. Hooks, 'connected world', internet/data/AI scale.",
        "params": {"seed": 7, "arcs": 14, "label": "जग जोडलेलं आहे", "sub": "Data • Network", "orbit": 0.06, "dolly": [6.4, 4.6], "color": "#5BC8FF", "accent": "#FFB547"},
    },
    "html:pause_question": {
        "use": "Long-lesson retrieval check: question + options, viewer countdown, then the right answer glows with a reason.",
        "params": {"label": "थांबा! विचार करा", "question": "...?", "options": ["A", "B", "C"], "answer": 1, "why": "कारण ...", "think": 5},
    },
    "html:recap_quiz": {
        "use": "End-of-lesson 3-question recap quiz, answers revealed one by one, plus a comment prompt.",
        "params": {"title": "३ प्रश्नांची उजळणी", "items": [{"q": "...?", "a": "..."}], "prompt": "Comment मध्ये मित्राला २ वाक्यांत समजवा"},
    },
    "html:algo_race": {
        "use": "Live head-to-head algorithm/inference speed simulation racing two strategies with token counters.",
        "params": {"slow": {"title": "No Cache", "sub": "O(n²)"}, "fast": {"title": "KV Cache", "sub": "O(n)"}, "tokens": 18, "badge": "10× वेगवान!"},
    },
    "html:phone_screen": {
        "use": "One big phone filling the stage: fake SMS thread (debit alert / scam link, optional red stamp, tap) or a dial-pad call.",
        "params": {"mode": "sms|call", "name": "BK-ALERT", "msgs": [{"from": "BK-ALERT", "text": "...", "big": "-₹२५,०००", "kind": "debit|link|normal"}], "link": "text to tap", "tap": 1.8, "stamp": {"text": "₹२५,०००", "sub": "परत?", "at": 0.9}, "coins": True, "number": "1930", "banner": "..."},
    },
    "html:macro_zoom": {
        "use": "Branch Education continuous macro-to-micro zoom across 3-5 nested layers.",
        "params": {"layers": [{"label": "फोन", "sub": "Prompt", "icon": "phone"}, {"label": "GPU क्लस्टर", "sub": "Weights", "icon": "chip"}]},
    },
    "html:cheat_sheet": {
        "use": "High-contrast reference cheat-sheet card with SAVE badge engineered for Instagram Saves and DM Sends.",
        "params": {"title": "CHEAT SHEET", "badge": "SAVE 📌", "rows": [{"tag": "01", "title": "Tokens", "detail": "~0.75 words", "icon": "text"}]},
    },
    "html:epic_story": {
        "use": "Full-bleed cinematic 2D illustration shot (theme.style 'epic', 16:9): parallax, camera moves, rays, embers, dip transitions. Hanuman's leap to Lanka.",
        "params": {"shot": "hook|shore|sage|grow|takeoff|ocean|mainaka|serpent|city|landing", "title": "...", "title_at": [0.3, 4.5], "sub": "...",
                   "in": "cut|black|white", "out": "cut|black|white", "cam": {"z0": 1.0, "z1": 1.12, "x0": -30, "x1": 30, "y0": 0, "y1": 0}, "shake": 0},
    },
    # ---------------------------------------------------- html, archive style (theme.style = "archive"; docs/styles/ARCHIVE_STYLE.md)
    "html:archive_type": {
        "use": "Archive kinetic type: words hard-snap in, marker circle/underline/strike on one word, handwritten note, blinking cursor. Hooks and punchlines.",
        "params": {"lines": ["तुम्ही ते", "सांगत नाही."], "circle": "सांगत", "underline": "", "strike": "", "note": "हेच गुपित", "cursor": True,
                   "canvas": "paper|void|red", "align": "left|center"},
    },
    "html:archive_sketch": {
        "use": "Red-marker construction drawing, stroke by stroke, labels stamped in: rule grid, wheel, golden spiral, step flow, or a data curve (points; review=True draws a sawtooth of reviews).",
        "params": {"mode": "grid|wheel|spiral|steps|curve", "title": "३ नियम", "items": ["आठवा", "पुन्हा", "शिकवा"], "mark": 1, "links": [[0, 2]], "loop": True, "canvas": "paper",
                   "points": [{"x": "२० मि", "y": 58}], "ylabel": "वाचलेली मेहनत", "unit": "%", "start": "शिकलं", "review": False},
    },
    "html:archive_thermal": {
        "use": "Thermal/heat-map subject on black with an orbiting ring and short side text. params.src = your own photo (gradient-mapped); without it a drawn head profile.",
        "params": {"src": "explainers/<id>/assets/me.jpg (optional)", "words": ["तुम्ही सांगत", "नाही."], "side": "right|left", "ring": True, "threshold": 0.12},
    },
    "html:archive_pixels": {
        "use": "8-bit sprite wheel whip-spins on paper, then hard cuts on black: one pixel sprite + one word each with sparkle and cursor. Lists of 2-5 ideas.",
        "params": {"title": "...", "items": [{"sprite": "camera|heart|book|bulb|coin|star|chip|pencil|globe", "word": "कृती"}]},
    },
    "html:archive_duo": {
        "use": "Two original silhouette mascots on red (idea blob vs logic block): labels, speech bubbles, blink/bob on 2s, fist-bump. Any 'two sides' idea.",
        "params": {"left": {"label": "कल्पना", "say": "..."}, "right": {"label": "शिस्त", "say": "..."}, "bump": 0.72},
    },
    "html:archive_3d": {
        "use": "Deterministic 3D perspective & isometric flow-diagram template for archive style: rotating 3D core with orbiting tool nodes ('cube_core'), multi-stage 3D extruded flow diagram with retry loop ('flow_3d'), or 3D VS comparison ('split_3d').",
        "params": {"mode": "cube_core|flow_3d|split_3d", "title": "...", "core": "AI", "nodes": ["Web", "Code", "Mail"], "steps": [{"label": "1. Goal", "sub": "..."}], "loop": True, "canvas": "void|paper|#FFD400"},
    },
    # --------------------------------------------------------------- blender
    "blender:chip_flythrough": {
        "use": "3D dive over a glowing circuit board to a central chip; pulses race along traces.",
        "params": {"label": "CPU (Latin/digits only)", "seed": 7, "color": "#00D4FF", "accent": "#FF6B00"},
    },
    "blender:neural_net_3d": {
        "use": "3D neural network: spheres in layers, glowing pulses, slow camera orbit.",
        "params": {"layers": [4, 6, 6, 3], "seed": 3},
    },
    "blender:data_towers": {
        "use": "3D bar chart: glowing towers rise to values, camera sweeps. Labels Latin/digits.",
        "params": {"values": [12, 30, 55, 90], "labels": ["2015", "2018", "2021", "2024"], "highlight": 3},
    },
    "blender:orbit_core": {
        "use": "3D glowing core with orbiting satellites and rings; satellites collapse into the core.",
        "params": {"count": 6, "fuse_at": 0.6, "label": "AI"},
    },
    "blender:globe_arcs": {
        "use": "Wireframe globe with light arcs between cities (internet, trade, travel).",
        "params": {"arcs": 14, "seed": 5, "focus": [19.07, 72.88]},
    },
    "blender:title_3d": {
        "use": "Extruded 3D title (Latin/digits only, e.g. 'AI', '2047', 'GDP'), dramatic light sweep.",
        "params": {"text": "AI", "sub": "optional Latin"},
    },
    # ------------------------------------------- blender, studio style (realistic objects; docs/styles/STUDIO_STYLE.md)
    "blender:dusk_wings": {
        "use": "Five-second twilight portrait. A traveler follows a luminous butterfly.",
        "params": {"seed": 45, "haze": 0.002, "grain": 0.022},
    },
    "blender:painterly_pass": {
        "use": "Painterly mountain pass, traveler reaction and slow camera move. Allow 5 seconds.",
        "params": {"seed": 17, "haze": 0.005, "grain": 0.035, "shutter": 0.5},
    },
    "blender:studio_gate": {
        "use": "Realistic PCB: toggle switches -> logic chip -> real glass bulb; steps through the truth table. NOT/AND/OR/XOR or a half adder (SUM + CARRY bulbs).",
        "params": {"gate": "AND", "rows": [[0, 0], [0, 1], [1, 0], [1, 1]], "hold": 1.0},
    },
    "blender:studio_switch": {
        "use": "Realistic transistor as an electric switch: battery, push-button gate, current pulses, bulb lights on press.",
        "params": {"press_at": 0.4, "label": "GATE"},
    },
    "blender:studio_chip": {
        "use": "Hero macro of a real-looking GPU package (die, gold capacitors), slow push-in, optional count-up number.",
        "params": {"count_to": 92200000000, "label": "GPU", "suffix": ""},
    },
    "blender:studio_pc": {
        "use": "One realistic PC motherboard for many shots: CPU (heat spreader), 2 RAM sticks, M.2 SSD, GPU card, copper buses. focus frames one part with a rim glow; 'flow' runs a data pulse SSD->RAM->CPU->GPU.",
        "params": {"focus": "all", "label": ""},
    },
    # ------------------------------------------- manim (code-driven animation; explainer/manim/, docs/decisions/0011)
    "manim:code_trace": {
        "use": "Real code executes step by step: current line lights up, variables panel updates, output prints. Use for any algorithm/loop the VO walks through.",
        "params": {"title": "generate.py", "code": ["cache = []", "for step in range(3):", "    cache.append(kv)", "    print(step)"],
                   "steps": [{"line": 1, "at": 0.1, "vars": {"cache": "[]"}}, {"line": 4, "at": {"word": "print"}, "out": "0"}]},
    },
    "manim:kv_cache": {
        "use": "Two panels generate the same tokens: recompute all K/V each step (1+2+3...) vs KV cache (new one only).",
        "params": {"tokens": ["मी", "शाळेत", "गेलो", "आणि"], "top": "Without cache", "bottom": "With KV cache"},
    },
    "manim:paged_kv": {
        "use": "GPU memory grid: reserve-max contiguous KV (red waste) then PagedAttention blocks + block table.",
        "params": {"requests": [{"name": "A", "len": 5, "max": 12}, {"name": "B", "len": 9, "max": 12}], "block": 4, "mode": "both", "switch_at": 0.5},
    },
    "manim:batching": {
        "use": "Static vs continuous batching as two GPU timelines with idle slots and 'all done at step N'.",
        "params": {"requests": [3, 8, 4, 6, 2, 5, 7, 3], "slots": 4},
    },
    # ------------------------------------------- blender, Good Teacher 10x NPR 3D studio
    "blender:gt_mentor_stage": {
        "use": "Stylized Blender 3D NPR hero shot: articulated Professor Nova with gold spectacles, Solidify ink outlines, Fresnel rim lighting, speech lip-sync, floating 3D holo-equation board, and extruded Latin headline/metric.",
        "params": {"world": "obsidian|editorial", "mood": "teach|warn", "label": "LEVERAGE", "metric": "37.7x", "bob_glb": ""},
    },
    "blender:gt_metaphor_3d": {
        "use": "Stylized Blender 3D NPR metaphor stage for Good Teacher: golden leverage scale, exponential compounding staircase, crimson hustle treadmill, or crystalline submerged iceberg (Latin/digits params only).",
        "params": {"mode": "scale|stairs|treadmill|iceberg", "world": "obsidian|editorial", "label": "LEVERAGE", "top_label": "10% RESULTS", "bot_label": "90% SYSTEMS"},
    },
}


def registry() -> dict[str, dict]:
    return T


def describe(engine: str | None = None) -> str:
    import json

    out = []
    for k, v in T.items():
        if engine and not k.startswith(engine + ":"):
            continue
        out.append(f"{k}\n  use:    {v['use']}\n  params: {json.dumps(v['params'], ensure_ascii=False)}")
    icons = ("chip database cloud gear brain eye mic image text video audio robot user users check cross lock "
             "shield bolt globe chart code rupee clock book star heart phone search tool leaf drop sun fort flag "
             "question bulb target network battery wifi")
    out.append(f"\nhtml icons: {icons}")
    out.append("styles: theme.style 'neon' (dark) | 'cartoon' (white paper, ink, hand-drawn). Any html template works in both.")
    out.append("host (cartoon presenter): brief.host.enabled; per scene params.host {mode: corner|half|full|off, pose: explain|talk|point|wow|think|wave|thumbs, say, at:[x,y], points:[[t,x,y]]}; half = big waist-up presenter explaining with hands")
    return "\n".join(out)
