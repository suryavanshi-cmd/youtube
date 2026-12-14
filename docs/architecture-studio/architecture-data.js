/**
 * Editable Architecture & Algorithm Blueprint Data
 * ---------------------------------------------------------------------------
 * Single source of truth for the YouTube & Instagram Automation Studio diagram.
 * Human engineers or AI agents can edit nodes, edges, algorithms, compute
 * tiers, UX rules, and optimization suggestions right here (or via the UI
 * Editor and export updated JSON/Markdown back into this file).
 */

window.STUDIO_ARCHITECTURE = {
  meta: {
    title: "YouTube & Instagram Automation Studio — Unified Architecture & Optimized v2",
    version: "2.0.0-blueprint",
    updatedAt: "2026-12-10",
    branches: {
      main: {
        ref: "3f587ee + local upgrades (main)",
        summary: "Marathi Explainer Video Factory (explainer/, 40 HTML Canvas templates + 6 Blender 3D templates, 5 viral strategy generators in factory/strategies.py, Sarvam/Google/Edge/ElevenLabs TTS + WhisperX aligner hook, cue-synced micro-SFX, A/B covers, analytics bandit, IG container flow)"
      },
      agentsStructure: {
        ref: "320b195 (origin/claude/agents-structure)",
        summary: "10-Agent Gated Studio Pipeline (agents/, SQLite BEGIN IMMEDIATE job FSM, 13-check QC, human review gate, atomic IST scheduler, YouTube publisher, CSV analytics, 10 channels)"
      }
    },
    tests: "31+ unit tests across tests/test_explainer.py & tests/test_factory.py"
  },

  layers: [
    { id: "strategy",   label: "1. Research & Strategy",        color: "#4F46E5", bg: "#EEF2FF", border: "#C7D2FE" },
    { id: "compliance", label: "2. Compliance & Safety Gates",  color: "#D97706", bg: "#FFFBEB", border: "#FDE68A" },
    { id: "audio",      label: "3. Voice, Alignment & Audio",   color: "#7C3AED", bg: "#F5F3FF", border: "#DDD6FE" },
    { id: "render",     label: "4. Visual Render & GPU/3D",     color: "#059669", bg: "#ECFDF5", border: "#A7F3D0" },
    { id: "qc",         label: "5. Automated QC & Human Review",color: "#DC2626", bg: "#FEF2F2", border: "#FECACA" },
    { id: "publish",    label: "6. Schedule, Publish & UX",     color: "#0284C7", bg: "#F0F9FF", border: "#BAE6FD" },
    { id: "compute",    label: "7. Colab GPU / TPU & Cloud",    color: "#0D9488", bg: "#F0FDFA", border: "#99F6E4" }
  ],

  computeBadges: {
    "mac":       { label: "Mac Mini (Local)",     color: "#334155", bg: "#F1F5F9" },
    "colab-gpu": { label: "Colab GPU (L4/A100)",  color: "#047857", bg: "#D1FAE5" },
    "colab-tpu": { label: "Colab TPU (v5e/v2-8)", color: "#0F766E", bg: "#CCFBF1" },
    "cloud-api": { label: "Paid API / Cloud",     color: "#6D28D9", bg: "#EDE9FE" },
    "human":     { label: "Human-in-the-Loop",    color: "#B45309", bg: "#FEF3C7" }
  },

  /**
   * Wide Diagram Coordinates (virtual canvas: 2100 x 1080)
   * Modes: "current_split" | "unified_v1" | "optimized_v2"
   */
  nodes: [
    // --- TOP ROW: CONTROL, STRATEGY, COMPLIANCE, REVIEW, PUBLISH ---
    {
      id: "analytics",
      title: "Analytics & Retention Loop",
      subtitle: "Feedback -> Research",
      layer: "strategy",
      compute: "mac",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "partial",
      branch: "agents + main",
      x: 60, y: 120, w: 230, h: 112,
      files: ["explainer/analytics.py", "workers/colab_tpu_worker.py", "agents/analytics/agent.py"],
      inputs: ["YouTube Studio / IG Insights CSV", "YT Analytics API (v2)"],
      outputs: ["logs/studio.sqlite3 metrics", "Bandit strategy recommendation"],
      gate: "Flags avg_view_pct < 75% & feeds wins/losses to Thompson-Sampling bandit",
      bottleneck: "Manual CSV import works today; direct API pulls need yt-analytics.readonly & IG Insights tokens.",
      optimization: "Automate 48h API pulls into explainer/analytics.py for zero-touch Thompson Sampling."
    },
    {
      id: "research",
      title: "Research Agent",
      subtitle: "Cited Original Ideas",
      layer: "strategy",
      compute: "cloud-api",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "agents + main",
      x: 340, y: 120, w: 230, h: 112,
      files: ["agents/research/agent.py", ".claude/agents/topic-researcher.md"],
      inputs: ["config/channels.json", "Analytics suggestions"],
      outputs: ["briefs/ideas/<channel>-<date>.json (1-10 ideas)"],
      gate: "Factual ideas MUST have >=1 HTTPS source URL",
      bottleneck: "Uses manual prompt or local Ollama qwen2.5:7b; no cross-channel semantic deduplication.",
      optimization: "Use Frontier API (Claude/Gemini) + Colab TPU embedding index to block topic overlap across 10 channels."
    },
    {
      id: "scriptwriter",
      title: "Scriptwriter Agent",
      subtitle: "Analogy-First 9:16 Brief",
      layer: "strategy",
      compute: "cloud-api",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "agents + main",
      x: 620, y: 120, w: 230, h: 112,
      files: ["agents/scriptwriter/agent.py", ".claude/agents/marathi-scriptwriter.md", "docs/STRATEGY.md"],
      inputs: ["Idea JSON", "STRATEGY.md rules (8-16 words/scene, home analogy)"],
      outputs: ["briefs/drafts/<ch>-<hash>.json"],
      gate: "Never sets rights_confirmed or synthetic_media_reviewed = true",
      bottleneck: "Local 7B Ollama struggles with natural Pune-Marathi idioms & Devanagari spoken spelling.",
      optimization: "Fine-tune Gemma/Qwen Marathi LoRA on Colab TPU v5e-1 or route to Claude/Gemini with few-shot Marathi corpus."
    },
    {
      id: "compliance",
      title: "Compliance & Fact Gate",
      subtitle: "MANDATORY Pre-Media Gate",
      layer: "compliance",
      compute: "human",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "agents + main",
      x: 900, y: 120, w: 240, h: 112,
      files: ["agents/compliance/agent.py", "agents/core/brief.py", ".claude/agents/fact-checker.md", ".claude/hooks/validate-brief.sh"],
      inputs: ["Draft brief.json", "Asset files + license proofs"],
      outputs: ["State: compliant (or blocked_compliance)"],
      gate: "Blocks Content-ID evasion phrases, missing HTTPS citations, unconfirmed rights, missing made_for_kids",
      bottleneck: "Manual fact checking against HTTPS sources slows multi-channel throughput.",
      optimization: "Keep independent fact-checker gate; add automated URL claim-verifier pass before human sign-off."
    },
    {
      id: "reviewer",
      title: "Human Review Gate",
      subtitle: "Stills + Contact Sheet + Watch",
      layer: "qc",
      compute: "human",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "agents + main",
      x: 1190, y: 120, w: 230, h: 112,
      files: ["agents/reviewer/agent.py", ".claude/agents/render-qa.md"],
      inputs: ["final.mp4", "QC stills (10/50/90%) + contact.jpg"],
      outputs: ["State: approved (or rejected -> brief_ready)"],
      gate: "Explicit --approve --by <name> logged to SQLite events",
      bottleneck: "Local file inspection on Mac; no mobile-preview safe-zone overlay check.",
      optimization: "Serve interactive review card with YT Shorts / IG Reels safe-zone HUD overlay + R2 signed URL."
    },
    {
      id: "scheduler",
      title: "Atomic Slot Scheduler",
      subtitle: "Daily Caps (IST)",
      layer: "publish",
      compute: "mac",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "agents",
      x: 1470, y: 120, w: 230, h: 112,
      files: ["agents/scheduler/agent.py", "config/channels.json"],
      inputs: ["approved job", "slots table (Asia/Kolkata day)"],
      outputs: ["State: scheduled (idempotent <job_id>:<platform>)"],
      gate: "Global cap 5/day IST + per-channel 1/day limit via BEGIN IMMEDIATE",
      bottleneck: "Local SQLite only safe on one Mac mini; GitHub CI runners cannot share caps.",
      optimization: "Migrate jobs/events/slots/metrics to Supabase/Neon Postgres for Colab + Mac + CI concurrency."
    },
    {
      id: "publisher",
      title: "4-Gate Publisher",
      subtitle: "YT Data v3 + IG Graph (v2)",
      layer: "publish",
      compute: "cloud-api",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "partial",
      branch: "agents + upload.py",
      x: 1750, y: 120, w: 260, h: 112,
      files: ["explainer/instagram.py", "agents/publisher/agent.py", "upload.py", ".claude/hooks/guard-upload.sh"],
      inputs: ["scheduled job", "OAuth tokens", "R2 HTTPS URL (for IG)"],
      outputs: ["YouTube video_id", "Instagram Reels media_id + preflight"],
      gate: "publishing_enabled + channel.enabled + publish-preflight + --approve-publish",
      bottleneck: "Instagram Graph API container client is built (explainer/instagram.py); needs Cloudflare R2 URL staging + live Meta token.",
      optimization: "Upload final.mp4 to Cloudflare R2 -> pass presigned HTTPS URL to explainer.instagram.publish_reel()."
    },

    // --- MIDDLE ROW: ORCHESTRATION & MEDIA PRODUCTION PIPELINE ---
    {
      id: "orchestrator",
      title: "Orchestrator & State FSM",
      subtitle: "SHA-256 Brief -> Resumable DAG",
      layer: "compliance",
      compute: "mac",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "agents",
      x: 60, y: 360, w: 260, h: 120,
      files: ["agents/orchestrator/agent.py", "agents/core/state.py", "agents/__main__.py"],
      inputs: ["brief.json -> SHA-256 job_id"],
      outputs: ["logs/studio.sqlite3 (jobs, events, slots, metrics)"],
      gate: "Strict ALLOWED state transitions with BEGIN IMMEDIATE audit log",
      bottleneck: "Production chain stops at solid-bg text RendererAgent; does not invoke explainer/ yet.",
      optimization: "Bridge Orchestrator -> Explainer Renderer (Playwright/Blender) so every job gets rich animated visuals."
    },
    {
      id: "narrator",
      title: "Narrator & TTS Router",
      subtitle: "Sarvam / Chirp 3 / ElevenLabs / Edge",
      layer: "audio",
      compute: "cloud-api",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "agents + main",
      x: 370, y: 360, w: 250, h: 120,
      files: ["agents/narrator/agent.py", "explainer/tts.py"],
      inputs: ["scenes[].narration", "Voice provider env keys"],
      outputs: ["Per-scene WAV (48kHz)", "timing.json (frame-snapped)"],
      gate: "Scene <=20s, total <=90s (or <=180s Deep Short); fail on empty audio (<0.3s)",
      bottleneck: "agents/narrator only uses macOS say/espeak/files; Sarvam/Google lack native word timestamps.",
      optimization: "Unify on explainer/tts.py + run WhisperX / MMS forced alignment on Colab GPU for exact ms word sync."
    },
    {
      id: "captions",
      title: "Karaoke ASS & HarfBuzz",
      subtitle: "Devanagari {\\kf} Subtitles",
      layer: "audio",
      compute: "mac",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "main (explainer)",
      x: 670, y: 360, w: 240, h: 120,
      files: ["explainer/captions.py"],
      inputs: ["timing.json word spans", "SIL OFL fonts (Mukta/Baloo2/Kalam)"],
      outputs: ["captions.ass with {\\kf} word sweep + OST headline"],
      gate: "<=22 chars/chunk (15 with half-body host), <=4 words, libass shaping",
      bottleneck: "Grapheme-weight heuristic drifts on fast English-in-Marathi loanwords (सीपीयू, आरटीएक्स).",
      optimization: "Feed WhisperX forced-aligned word boundaries from Colab GPU into captions.py for zero-drift karaoke."
    },
    {
      id: "html_engine",
      title: "Deterministic Canvas Engine",
      subtitle: "40 Templates + Camera + IK Host",
      layer: "render",
      compute: "mac",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "main (explainer)",
      x: 960, y: 360, w: 255, h: 120,
      files: ["explainer/html/runtime.js", "explainer/engines/html_engine.py", "explainer/html/templates/index.json"],
      inputs: ["Pure frame(t), mulberry32(seed), cameraAt(cam), cue(id)"],
      outputs: ["image2pipe JPEG/PNG -> scene video"],
      gate: "100% pure deterministic frame(t); safe-zone stage (y 440-1380)",
      bottleneck: "Mac headless Chrome captures sequentially at ~10-20 fps; shard scenes to Colab GPU for scale.",
      optimization: "Parallelize scene shards on Colab GPU + h264_nvenc encoding across 10 channels."
    },
    {
      id: "blender_engine",
      title: "Blender 3D & GPU Gen-B-Roll",
      subtitle: "6 bpy Templates + Cycles/OptiX",
      layer: "render",
      compute: "colab-gpu",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "main + v2 Colab",
      x: 1265, y: 360, w: 255, h: 120,
      files: ["explainer/engines/blender_engine.py", "explainer/blender/lib.py", "explainer/blender/templates/*.py"],
      inputs: ["build(ctx)/update(ctx,t)", "Compositor Glare Bloom"],
      outputs: ["3D 'Wow' scenes (chip_flythrough, neural_net_3d, etc.)"],
      gate: "Blender 4.2-5.x compatible; EEVEE or Cycles fallback",
      bottleneck: "Mac M-series renders 0.5-1.5 s/frame (~2-4 min for one 3s 3D clip); no AI video B-roll yet.",
      optimization: "Offload Cycles OptiX + Flux.1/Wan2.1 B-roll + LivePortrait presenter to Colab L4/A100 GPU (10-30x faster)."
    },
    {
      id: "music_mix",
      title: "BPM Synth & FFmpeg Mix",
      subtitle: "Sidechain Duck + -14 LUFS",
      layer: "audio",
      compute: "mac",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "main + agents",
      x: 1570, y: 360, w: 230, h: 120,
      files: ["explainer/music.py", "explainer/assemble.py", "agents/renderer/agent.py"],
      inputs: ["Scene cuts on BPM grid", "Per-scene VO WAVs", "ASS captions"],
      outputs: ["final.mp4 (H.264 yuv420p, AAC 48kHz, -14 LUFS, -1 dBTP)"],
      gate: "Single video encode (CRF 18/20) + sidechaincompress ratio 8 + faststart",
      bottleneck: "Procedural additive synth works well for tech/playful, less variety for epic/cinema/food channels.",
      optimization: "Use Colab TPU/GPU MusicGen/Stable Audio for channel-tailored stems + NVENC h264_nvenc encode."
    },
    {
      id: "qc_gate",
      title: "13-Check Automated QC",
      subtitle: "Streams + Loudnorm + Blank Gate",
      layer: "qc",
      compute: "mac",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "agents + main",
      x: 1850, y: 360, w: 210, h: 120,
      files: ["agents/qc/agent.py", "explainer/qa.py"],
      inputs: ["final.mp4", "expected narration duration"],
      outputs: ["State: qc_passed (or qc_failed)", "3 stills (10/50/90%) + contact.jpg"],
      gate: "1080x1920, 30fps, yuv420p, faststart, -14+-1.5 LUFS, black<=10%, luma contrast>=32",
      bottleneck: "Checks technical validity only; does not detect Devanagari clipping or YT/IG UI overlap.",
      optimization: "Add OCR/VLM safe-zone collision check on contact.jpg + scene-1 hook motion detector (<0.3s)."
    },

    // --- BOTTOM ROW: ACCELERATION, STORAGE, UX, GOVERNANCE ---
    {
      id: "claude_governance",
      title: "Claude Code Agentic Layer",
      subtitle: "7 Subagents, 5 Skills, 2 Hooks",
      layer: "compliance",
      compute: "mac",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "main (.claude/)",
      x: 60, y: 630, w: 260, h: 118,
      files: [".claude/settings.json", ".claude/hooks/guard-upload.sh", ".claude/hooks/validate-brief.sh", ".claude/skills/make-video/SKILL.md"],
      inputs: ["Tool calls (Bash, Edit/Write)", "Path-scoped rules"],
      outputs: ["Blocks public upload.py & secret leaks", "Auto-validates briefs"],
      gate: "PreToolUse guard-upload.sh + PostToolUse validate-brief.sh",
      bottleneck: "Two separate agent rosters exist (.claude/agents/* vs agents/* CLI).",
      optimization: "Align .claude/agents/*.md so chat subagents invoke unified `python -m agents` + `explainer` stages."
    },
    {
      id: "colab_gpu",
      title: "Colab GPU Worker (L4 / A100 / H100)",
      subtitle: "OptiX 3D + GenAI B-Roll + WhisperX",
      layer: "compute",
      compute: "colab-gpu",
      modes: ["optimized_v2"],
      status: "optimized-v2",
      branch: "Proposed v2",
      x: 380, y: 630, w: 280, h: 118,
      files: ["workers/colab_gpu_worker.ipynb (proposed)"],
      inputs: ["Job bundle from R2/Drive", "Blender bpy / Flux.1 / Wan2.1 / WhisperX"],
      outputs: ["4K/1080p B-roll & 3D clips", "Exact ms word timestamps", "NVENC MP4"],
      gate: "Signed artifact manifest + license tag (synthetic_media_reviewed)",
      bottleneck: "Not yet wired; currently all rendering runs sequentially on Mac CPU/Metal.",
      optimization: "Use Colab Pro/Pro+ L4 (24GB) for Blender OptiX + WhisperX, A100/H100 for Wan2.1/Flux.1 B-roll."
    },
    {
      id: "colab_tpu",
      title: "Colab TPU Worker (v5e / v2-8)",
      subtitle: "JAX/XLA LoRA, Embeddings & Bandit",
      layer: "compute",
      compute: "colab-tpu",
      modes: ["optimized_v2"],
      status: "optimized-v2",
      branch: "Proposed v2",
      x: 710, y: 630, w: 280, h: 118,
      files: ["workers/colab_tpu_trainer.ipynb (proposed)"],
      inputs: ["10-channel scripts & transcripts", "48h YT/IG retention curves"],
      outputs: ["Marathi LoRA weights", "Deduplication vector index", "MusicGen stems", "Hook Bandit scores"],
      gate: "Never used for OpenGL/Playwright (routed strictly to XLA matrix workloads)",
      bottleneck: "TPUs are idle/unused today; local Ollama 7B lacks Marathi nuance & retention modeling.",
      optimization: "Batch-run semantic dedup, Marathi Gemma LoRA fine-tuning, and retention curve prediction on TPU v5e."
    },
    {
      id: "cloud_storage_db",
      title: "Cloud Queue & Asset Store",
      subtitle: "Supabase Postgres + Cloudflare R2",
      layer: "compute",
      compute: "cloud-api",
      modes: ["optimized_v2"],
      status: "optimized-v2",
      branch: "Proposed v2",
      x: 1040, y: 630, w: 270, h: 118,
      files: ["agents/core/state.py (migrate from SQLite)"],
      inputs: ["Distributed Mac / Colab / CI state updates", "Rendered MP4s"],
      outputs: ["Transactional daily caps", "Zero-egress HTTPS MP4 URLs for IG Graph API"],
      gate: "Advisory locks / serializable transactions + short-lived signed URLs",
      bottleneck: "SQLite is single-machine only; Instagram Graph API REQUIRES a public HTTPS video URL.",
      optimization: "Replace local SQLite with Postgres and add R2 upload step before Instagram container creation."
    },
    {
      id: "channels_registry",
      title: "10-Channel Portfolio & OAuth",
      subtitle: "mr / hi / en Multi-Brand Isolation",
      layer: "publish",
      compute: "cloud-api",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "partial",
      branch: "agents + factory",
      x: 1360, y: 630, w: 260, h: 118,
      files: ["config/channels.json", "docs/SECRETS.md"],
      inputs: ["<PREFIX>_YOUTUBE_TOKEN_JSON", "<PREFIX>_IG_TOKEN (v2)"],
      outputs: ["Channel-isolated voice, theme, daily_limit=1"],
      gate: "All 10 disabled by default; zero cross-brand duplicate uploads",
      bottleneck: "Upload OAuth scope cannot verify channel identity; 9 of 10 channels have no tokens yet.",
      optimization: "Add channels.list(mine=True) pre-flight channel-ID assertion before uploading any video."
    },
    {
      id: "ux_distribution",
      title: "YT Shorts & IG Reels UX Layer",
      subtitle: "Safe Zones, Hooks, Looping & Disclosure",
      layer: "publish",
      compute: "cloud-api",
      modes: ["current_split", "unified_v1", "optimized_v2"],
      status: "live",
      branch: "main STRATEGY + v2 IG",
      x: 1670, y: 630, w: 340, h: 118,
      files: ["docs/STRATEGY.md", "explainer/html/runtime.js"],
      inputs: ["Mobile 9:16 retention psychology", "YT & IG UI overlay specs"],
      outputs: ["0.3s pop-in, sound-off karaoke, 4:5 IG grid safe framing, synthetic label"],
      gate: "Bottom 330px & right 150px kept clear; callback outro for >100% APV loop",
      bottleneck: "IG 4:5 grid crop & IG container status polling not yet enforced in QC/Publisher.",
      optimization: "Add dual YT/IG safe-zone mask in preview + IG trial-reels / 48h hook A/B feedback loop."
    }
  ],

  edges: [
    // Primary pipeline flow
    { from: "analytics",    to: "research",     type: "feedback", label: "48h retention & dip notes" },
    { from: "research",     to: "scriptwriter", type: "data",     label: "cited idea JSON" },
    { from: "scriptwriter", to: "compliance",   type: "gate",     label: "draft brief (flags=false)" },
    { from: "compliance",   to: "orchestrator", type: "gate",     label: "compliant state" },
    { from: "orchestrator", to: "narrator",     type: "data",     label: "dispatch voice" },
    { from: "narrator",     to: "captions",     type: "data",     label: "timing.json" },
    { from: "narrator",     to: "html_engine",  type: "data",     label: "scene_i durations" },
    { from: "narrator",     to: "blender_engine", type: "data",   label: "3D scene durations" },
    { from: "captions",     to: "music_mix",    type: "data",     label: "ASS karaoke" },
    { from: "html_engine",  to: "music_mix",    type: "data",     label: "2D canvas MP4s" },
    { from: "blender_engine", to: "music_mix",  type: "data",     label: "3D / GenAI clips" },
    { from: "music_mix",    to: "qc_gate",      type: "data",     label: "final.mp4 (-14 LUFS)" },
    { from: "qc_gate",      to: "reviewer",     type: "gate",     label: "qc_passed + 3 stills" },
    { from: "reviewer",     to: "scheduler",    type: "gate",     label: "human approved" },
    { from: "scheduler",    to: "publisher",    type: "gate",     label: "reserved IST slot" },
    { from: "publisher",    to: "ux_distribution", type: "publish", label: "YT Shorts + IG Reels" },
    { from: "ux_distribution", to: "analytics", type: "feedback", label: "views, APV, swipe-away" },

    // Governance & v2 Cloud/Colab offloads
    { from: "claude_governance", to: "compliance", type: "gate", label: "validate-brief.sh" },
    { from: "claude_governance", to: "publisher",  type: "gate", label: "guard-upload.sh" },
    { from: "narrator",     to: "colab_gpu",    type: "offload-gpu", label: "WhisperX align (v2)" },
    { from: "colab_gpu",    to: "captions",     type: "offload-gpu", label: "exact word ms (v2)" },
    { from: "colab_gpu",    to: "blender_engine", type: "offload-gpu", label: "OptiX + Flux/Wan2.1 (v2)" },
    { from: "analytics",    to: "colab_tpu",    type: "offload-tpu", label: "retention curves (v2)" },
    { from: "colab_tpu",    to: "research",     type: "offload-tpu", label: "dedup + bandit hooks (v2)" },
    { from: "colab_tpu",    to: "scriptwriter", type: "offload-tpu", label: "Marathi LoRA (v2)" },
    { from: "orchestrator", to: "cloud_storage_db", type: "data", label: "Postgres FSM (v2)" },
    { from: "cloud_storage_db", to: "publisher", type: "publish", label: "R2 HTTPS URL -> IG (v2)" },
    { from: "channels_registry", to: "publisher", type: "gate", label: "per-channel OAuth + caps" }
  ],

  algorithms: [
    {
      id: "algo-fsm",
      title: "1. Idempotent Job Hashing & SQLite BEGIN IMMEDIATE FSM",
      badge: "Orchestration & Safety",
      sourceFile: "agents/core/state.py & agents/core/brief.py",
      complexity: "O(1) hash + ACID serializable state move",
      summary: "Turns every brief into a deterministic SHA-256 job ID so re-runs never duplicate work, while strict ALLOWED transitions + atomic slot reservations guarantee daily publishing caps.",
      steps: [
        { name: "Canonical Digest", detail: "json.dumps(brief, sort_keys=True, separators=(',',':')) -> SHA-256 = job_id." },
        { name: "Atomic Transition", detail: "BEGIN IMMEDIATE checks to_state in ALLOWED[current_state] before UPDATE + INSERT INTO events." },
        { name: "Slot Cap Lock", detail: "Scheduler checks global slots(day) <= 5 (IST) and per-channel+platform <= 1 atomically." },
        { name: "v2 Optimization", detail: "Swap SQLite for Supabase/Neon Postgres + advisory locks so Mac Mini, Colab & GitHub Actions share caps safely." }
      ],
      formula: "job_id = SHA256(canonical(brief))   |   valid ⇔ s_next ∈ ALLOWED[s_curr]"
    },
    {
      id: "algo-canvas",
      title: "2. Deterministic Frame Engine, 2-Bone IK & Hand-Drawn Boil",
      badge: "Visual Synthesis",
      sourceFile: "explainer/html/runtime.js & explainer/engines/html_engine.py",
      complexity: "O(N_frames × scene_primitives), 100% parallelizable",
      summary: "Every frame is a pure function frame(t) with seeded mulberry32 PRNG—allowing arbitrary frame sharding across GPUs/CPUs with zero temporal flicker or state drift.",
      steps: [
        { name: "Pure Frame(t)", detail: "t = f / fps; zero Math.random() or Date.now(). Playwright pipes canvas.toDataURL bytes to ffmpeg image2pipe." },
        { name: "8Hz Boil Strokes", detail: "roughStroke() samples points & jitters ±1.1px via seed = hash(shape) + floor(t × 8) across 2 ink passes." },
        { name: "2-Bone Arm IK", detail: "Law of cosines solves elbow angle from shoulder S, hand H, lengths L1, L2; half-mode clamps θ ∈ [-57°, -9°]." },
        { name: "Auto-Pointing & Lip-Sync", detail: "Templates emit state.hostTarget=[x,y]; speech() gates mouth openness = 0.25 + 0.75|sin((t-start)·13 + hash)|." }
      ],
      formula: "a = arccos((L₁² + d² - L₂²) / (2·L₁·d)),  d = min(|H-S|, L₁+L₂-1)"
    },
    {
      id: "algo-timing",
      title: "3. Frame-Snapped Timing, Grapheme Alignment & Karaoke ASS",
      badge: "Audio-Visual Sync",
      sourceFile: "explainer/tts.py & explainer/captions.py",
      complexity: "O(W_words) greedy 4-word lookahead + HarfBuzz shaping",
      summary: "Scenes expand cleanly to whole-frame boundaries to prevent A/V drift, while Devanagari grapheme weighting (or v2 WhisperX alignment) drives libass {\\kf} karaoke highlights.",
      steps: [
        { name: "Frame Snap", detail: "need_i = 0.15 + vo_i + 0.35; scene_i = ceil(max(planned_i, need_i) × fps) / fps." },
        { name: "Timestamp Alignment", detail: "Greedy 4-word lookahead on normalized tokens [\\w\\u0900-\\u097F]; gaps interpolated linearly." },
        { name: "Grapheme Fallback", detail: "For Sarvam/Google without timestamps: weight w = (base_letters_without_matras + 1.2) / Σ." },
        { name: "v2 Colab GPU Upgrade", detail: "Run WhisperX / wav2vec2 forced alignment on Colab L4 for ±20ms Devanagari & loanword sync." }
      ],
      formula: "scene_i = ⌈max(planned_i, 0.15 + vo_i + 0.35) · fps⌉ / fps"
    },
    {
      id: "algo-audio",
      title: "4. Procedural BPM Synth, Sidechain Ducking & EBU R128 Mix",
      badge: "Audio Engineering",
      sourceFile: "explainer/music.py & explainer/assemble.py",
      complexity: "Single-pass FFmpeg filtergraph + NumPy additive DSP",
      summary: "Synthesizes key-locked chord progressions on a BPM grid where scene cut timestamps automatically trigger risers and sub-impacts, then sidechain-ducks music under Marathi VO.",
      steps: [
        { name: "BPM Grid & Cuts", detail: "Minor i–VI–III–VII or major I–V–vi–IV; noise-sweep risers end at cut_i, sub-drop/pop lands on cut_i." },
        { name: "Soft Clip & Master", detail: "tanh(1.4x)/tanh(1.4) saturation -> peak -1 dBFS -> 0.6s fade-out." },
        { name: "Sidechain Duck", detail: "VO adelay(start_i + lead) -> amix -> sidechaincompress(key=VO, ratio=8, attack=15ms, release=350ms)." },
        { name: "Broadcast Loudnorm", detail: "FFmpeg loudnorm I=-14 LUFS, TP=-1.5 dBTP, LRA=11 +faststart (single H.264 CRF 18 pass)." }
      ],
      formula: "y_master = tanh(1.4·x) / tanh(1.4)  →  Sidechain(R=8, A=15ms, Rel=350ms)  →  -14 LUFS"
    },
    {
      id: "algo-blender",
      title: "5. Version-Agnostic Blender 3D + v2 Colab OptiX / GenAI",
      badge: "3D & Generative GPU",
      sourceFile: "explainer/blender/render_scene.py & blender_engine.py",
      complexity: "O(N_frames) GPU raytracing / GenAI diffusion",
      summary: "Avoids brittle Blender fcurve/keyframe APIs by driving every object via build(ctx)/update(ctx,t), enabling clean offload from Mac CPU/EEVEE to Colab L4/A100 Cycles OptiX.",
      steps: [
        { name: "Stateless Scene Graph", detail: "build(ctx) constructs meshes/lights once; update(ctx, t) computes transforms & shader params from t." },
        { name: "Compositor Bloom", detail: "Adapts Glare node tree across Blender 4.x (scene.node_tree) and 5.x (compositor node_group)." },
        { name: "Draft Subsampling", detail: "--draft renders every 2nd frame at 540×960 with 8 samples and holds frames for fast iteration." },
        { name: "v2 Colab GPU Routing", detail: "Execute Cycles OPTIX + Flux.1/Wan2.1 B-roll + LivePortrait lip-sync on Colab L4/A100 (10-30x speedup)." }
      ],
      formula: "frame_f = Compositor(Glare(Render_OptiX(update(ctx, f/fps))))"
    },
    {
      id: "algo-bandit",
      title: "6. Proposed v2: Closed-Loop Retention & Thompson-Sampling Hook Optimizer",
      badge: "Optimized Growth Algo (v2)",
      sourceFile: "Proposed: agents/analytics + Colab TPU worker",
      complexity: "Multi-Armed Bandit + Cosine Dedup across 10 channels",
      summary: "Replaces static CSV summaries with automated 48h YouTube + Instagram retention curve attribution, cross-channel semantic deduplication, and Bayesian hook-style selection.",
      steps: [
        { name: "48h Curve Pull", detail: "Fetch YT Analytics second-by-second retention + IG Reels plays/reach/saves/shares via official APIs." },
        { name: "Scene-Level Attribution", detail: "Map retention drops to timing.json scene_i boundaries (0-3s hook loss vs mid-scene visual boredom)." },
        { name: "TPU Semantic Dedup", detail: "Encode candidate ideas on Colab TPU v5e; reject ideas with cosine_sim > 0.82 to recent 90 days." },
        { name: "Thompson Sampling", detail: "Sample Beta(α_hook, β_hook) per hook archetype (question, contradiction, stat_shock) to balance explore/exploit." }
      ],
      formula: "θ_k ~ Beta(α_k + wins_k, β_k + losses_k),   accept(idea) ⇔ max_j cos(e_idea, e_j) < 0.82"
    }
  ],

  uxAndPlatforms: {
    safeZones: {
      canvas: { width: 1080, height: 1920 },
      zones: [
        { id: "top_sys", label: "Status / IG Top Bar", y: 0, h: 170, color: "#94A3B8", note: "Keep clear of headline" },
        { id: "headline", label: "Headline Safe Zone (OST)", y: 180, h: 130, color: "#4F46E5", note: "Kalam / Baloo2 headline; use Devanagari digits (५)" },
        { id: "stage", label: "Primary Visual Stage", y: 440, h: 940, color: "#059669", note: "680px high when half-body host is active; 910px full" },
        { id: "ig_grid_crop", label: "IG 4:5 Profile Grid Crop (y 285-1635)", y: 285, h: 1350, color: "#EC4899", note: "IG profile grid crops 1080×1920 to center 1080×1350!" },
        { id: "yt_right_rail", label: "YT / IG Right Action Rail (150px)", x: 930, y: 860, w: 150, h: 730, color: "#F59E0B", note: "Like, Comment, Share, Remix buttons — never place key numbers here" },
        { id: "bottom_ui", label: "Bottom Overlay Danger Zone (330px)", y: 1590, h: 330, color: "#DC2626", note: "Channel handle, caption, audio ticker — zero vital visuals or captions here" }
      ]
    },
    funnel: [
      { window: "0.0s – 0.3s", goal: "Stop the Scroll", ytSignal: "Viewed vs Swiped Away", igSignal: "3-Second Plays / Reach", tactic: "Mandatory visual pop-in at t=0.05s; zero static title cards or 'नमस्कार मित्रांनो'." },
      { window: "0.3s – 3.0s", goal: "Lock Curiosity", ytSignal: "Early Drop-off Slope", igSignal: "Hook Retention %", tactic: "Question / contradiction / surprising number + sound-off Marathi karaoke hook." },
      { window: "3.0s – 45s", goal: "Sustain Dopamine & Clarity", ytSignal: "Average View Duration", igSignal: "Watch Time & Saves", tactic: "Home analogy BEFORE technical term; template switch + visual beat every ~1.5s; 1 idea per scene." },
      { window: "45s – 60s+", goal: "Trigger Loop & Shares", ytSignal: "APV > 100% (Rewatches)", igSignal: "Sends per Reach (DM Shares)", tactic: "Outro answers hook's open loop; audio/visual callback bridges seamlessly back to t=0." }
    ],
    platforms: [
      {
        name: "YouTube Shorts",
        color: "#DC2626",
        spec: "9:16 (1080×1920), up to 180s (35-60s sweet spot for APV >100%), #Shorts tag",
        apiStatus: "Built in upload.py & agents/publisher/youtube.py (Data API v3, private by default)",
        algorithmDrivers: [
          "Viewed vs. Swiped Away ratio (target >70-75% viewed)",
          "Average Percentage Viewed (APV >100% via seamless loop triggers feed expansion)",
          "Shares & Subscriptions gained per 1k views",
          "Mandatory containsSyntheticMedia / AI-voice disclosure in Studio & description"
        ],
        gapsAndFixes: [
          "Gap: 9/10 channels lack <PREFIX>_YOUTUBE_TOKEN_JSON & upload scope cannot verify channel identity.",
          "Fix: Add channels.list(mine=True) assertion in youtube.py + wire yt-analytics.readonly API."
        ]
      },
      {
        name: "Instagram Reels",
        color: "#DB2777",
        spec: "9:16 (1080×1920), optimal 30-90s, center 4:5 (1080×1350) safe for Profile Grid",
        apiStatus: "Planned (agents/publisher/agent.py currently raises GateError)",
        algorithmDrivers: [
          "Sends per Reach (DM shares) = #1 viral signal for non-follower distribution",
          "Saves per Reach (strongest for 'home analogy' educational explainers)",
          "Watch time & replay rate (first 3s visual hook + clean 4:5 profile grid crop)",
          "IG Graph API requires public HTTPS video_url + container polling (IN_PROGRESS -> FINISHED -> media_publish)"
        ],
        gapsAndFixes: [
          "Gap: IG Graph API cannot upload local MP4 bytes directly from Mac.",
          "Fix: Upload final.mp4 to Cloudflare R2 -> pass presigned HTTPS URL to POST /{ig-user-id}/media -> poll status -> publish."
        ]
      }
    ]
  },

  computeAndSubscriptions: [
    {
      tier: "Google Colab GPU (L4 24GB / A100 40-80GB / H100)",
      badge: "colab-gpu",
      costProfile: "Colab Pro (~$10/mo) / Pro+ (~$50/mo) / Compute Units",
      bestFor: "CUDA / OptiX Rendering, Parallel Video Encoding, Diffusion B-Roll, Forced Alignment",
      workloads: [
        { task: "Blender Cycles OptiX 3D Scenes", speedup: "10–30× vs Mac", detail: "Renders chip_flythrough, neural_net_3d at 1080×1920 in seconds instead of minutes." },
        { task: "WhisperX / wav2vec2 Marathi Alignment", speedup: "±20ms accuracy", detail: "Replaces grapheme heuristic for Sarvam/Google/recorded VO so karaoke {\kf} never drifts." },
        { task: "Generative B-Roll (Flux.1 + Wan2.1 / CogVideoX)", speedup: "Solves Gap #1", detail: "Replaces solid-color text cards in agents/renderer with rich licensed synthetic B-roll." },
        { task: "NVENC Parallel FFmpeg + Playwright Shards", speedup: "4–8× batch", detail: "Renders multiple scenes/channels in parallel using h264_nvenc." }
      ],
      avoidFor: "Do NOT pay for A100 just to run pure CPU ffmpeg concat or lightweight SQLite orchestration."
    },
    {
      tier: "Google Colab TPU (v2-8 / v5e-1 / v5e-8)",
      badge: "colab-tpu",
      costProfile: "Included in Colab Pro/Pro+ / TPU Compute Units",
      bestFor: "JAX / PyTorch XLA Matrix & Transformer Workloads (Batch ML, Fine-Tuning, Audio Gen)",
      workloads: [
        { task: "Marathi Scriptwriter LoRA Fine-Tuning", speedup: "High XLA throughput", detail: "Fine-tune Gemma-2 / Qwen-2.5 on your best Pune-Marathi scripts & home analogies." },
        { task: "MusicGen / Stable Audio Neural Stems", speedup: "Batch stem gen", detail: "Generate mood-matched non-copyright background beds for Epic Bharat / Cinema Lens / Tiny Tales." },
        { task: "10-Channel Semantic Dedup Embeddings", speedup: "100k vectors/min", detail: "Embed all past scripts & trending topics to prevent cannibalization across 10 channels." },
        { task: "Retention Curve Predictor (Multi-Modal)", speedup: "XLA batch eval", detail: "Score draft scripts + audio pacing against past 48h YT/IG retention drops before rendering." }
      ],
      avoidFor: "Do NOT try to run Blender OpenGL/OptiX, Playwright Chromium, or FFmpeg on TPUs (no CUDA/GPU rasterizer)."
    },
    {
      tier: "Paid Subscriptions & Managed Cloud Stack",
      badge: "cloud-api",
      costProfile: "Pay-per-use + Low Fixed SaaS ($0-$40/mo cloud infra)",
      bestFor: "Best-in-Class Voice Quality, Frontier Reasoning, Distributed Locks & IG Hosting",
      workloads: [
        { task: "Sarvam Bulbul v3 + ElevenLabs Pro + Google Chirp 3 HD", speedup: "Native Marathi prosody", detail: "Sarvam for authentic Marathi/Hindi, ElevenLabs for English channels + exact character timestamps." },
        { task: "Claude Pro/Max / Anthropic & Gemini APIs", speedup: "Zero-drift JSON", detail: "Replaces local 7B Ollama for Research, Fact-Checking & Scriptwriting." },
        { task: "Cloudflare R2 + Supabase/Neon Postgres", speedup: "Enables IG + CI", detail: "Zero-egress HTTPS URLs required by IG Graph API + ACID Postgres replacing local SQLite." },
        { task: "YouTube Analytics API + Meta Graph API", speedup: "Auto-feedback", detail: "Automated 48h retention & DM-share pulls replacing manual Studio CSV exports." }
      ],
      avoidFor: "Avoid unverified scraping APIs or third-party auto-reupload tools (violates compliance gate)."
    }
  ],

  channels: [
    { id: "marathi_sense",    name: "Marathi Sense",    lang: "mr", topic: "Maharashtra culture and history",     tts: "Sarvam Bulbul (shubh/shreya)", visual: "Explainer Canvas + Blender 3D", status: "disabled (legacy token)" },
    { id: "ai_tomorrow",      name: "AI Tomorrow",      lang: "en", topic: "AI tools and agents",                 tts: "ElevenLabs (char timestamps)",  visual: "Neon Canvas + neural_net_3d",   status: "disabled" },
    { id: "epic_bharat",      name: "Epic Bharat",      lang: "hi", topic: "Indian epics with source attribution",tts: "Sarvam Bulbul (Hindi)",         visual: "Flux.1 B-Roll + KenBurns",      status: "disabled" },
    { id: "cricket_decode",   name: "Cricket Decode",   lang: "hi", topic: "Cricket statistics and history",      tts: "Sarvam / Google Chirp 3 HD",    visual: "bar_chart + timeline + stat",   status: "disabled" },
    { id: "cinema_lens",      name: "Cinema Lens",      lang: "hi", topic: "Original film analysis",              tts: "Sarvam / Recorded VO",          visual: "compare_split + quote_card",    status: "disabled" },
    { id: "money_simplified", name: "Money Simplified", lang: "hi", topic: "Financial literacy",                  tts: "Sarvam Bulbul (Hindi)",         visual: "Cartoon Host + flow_chain",     status: "disabled" },
    { id: "curious_universe", name: "Curious Universe", lang: "en", topic: "Science and space",                   tts: "ElevenLabs / Chirp 3 HD",       visual: "orbit_core + globe_arcs 3D",    status: "disabled" },
    { id: "tiny_tales_studio",name: "Tiny Tales Studio",lang: "en", topic: "Original fictional animation",        tts: "ElevenLabs Expressive",         visual: "Wan2.1 / Blender Stylized 3D",  status: "disabled" },
    { id: "taste_of_bharat",  name: "Taste of Bharat",  lang: "hi", topic: "Indian food culture",                 tts: "Sarvam Bulbul (Hindi)",         visual: "Licensed Footage + Cartoon",    status: "disabled" },
    { id: "developer_mind",   name: "Developer Mind",   lang: "en", topic: "Software engineering",                tts: "ElevenLabs / Chirp 3 HD",       visual: "code_typing + simt_warp",       status: "disabled" }
  ],

  suggestions: [
    {
      id: "SUG-01",
      priority: "P0",
      target: "Unified Repo",
      title: "Bridge agents/renderer & agents/narrator to main's explainer/ engines",
      impact: "Replaces basic drawtext solid-background cards with 30 Canvas templates, 6 Blender 3D scenes, IK presenter, karaoke ASS & procedural music.",
      effort: "Medium",
      status: "proposed"
    },
    {
      id: "SUG-02",
      priority: "P0",
      target: "Instagram + Cloud",
      title: "Cloudflare R2 SigV4 Stager (explainer/storage.py) + IG Container Publisher (explainer/instagram.py)",
      impact: "Both R2 SigV4 HTTPS URL staging (r2-upload) and IG container polling are implemented; configure MX_R2_* & IG token when going live.",
      effort: "Low",
      status: "accepted"
    },
    {
      id: "SUG-03",
      priority: "P1",
      target: "Colab GPU",
      title: "Offload CTC/WhisperX Marathi Forced Alignment (workers/colab_gpu_worker.py) + Blender OptiX",
      impact: "10–30× faster 3D renders and ±20ms exact Marathi word sync via MX_ALIGNER_URL for Sarvam/Google TTS.",
      effort: "Medium",
      status: "accepted"
    },
    {
      id: "SUG-04",
      priority: "P1",
      target: "Database & Caps",
      title: "Migrate SQLite FSM (jobs/events/slots/metrics) to Supabase/Neon Postgres",
      impact: "Enables safe concurrent execution across Mac Mini, Colab workers, and GitHub Actions without violating 5/day IST cap.",
      effort: "Low-Medium",
      status: "proposed"
    },
    {
      id: "SUG-05",
      priority: "P1",
      target: "YT/IG UX & QC",
      title: "Dual YT Shorts + IG 4:5 Safe-Zone Preview Overlay & Audit CLI (python -m explainer audit)",
      impact: "Preview HUD shows right rail (150px), bottom bar (330px), and IG 4:5 center crop; audit checks hook speed & Kalam digits.",
      effort: "Low",
      status: "accepted"
    },
    {
      id: "SUG-06",
      priority: "P2",
      target: "Colab TPU",
      title: "Deploy Colab TPU Dedup Index, Thompson Hook Bandit & Retention Scorer (workers/colab_tpu_worker.py)",
      impact: "Prevents topic overlap across 10 channels (cos < 0.82), learns best hook archetypes via Beta sampling, and scores scripts.",
      effort: "High",
      status: "accepted"
    },
    {
      id: "SUG-07",
      priority: "P2",
      target: "OAuth & Analytics",
      title: "Add channels.list(mine=True) Token Verification + Automated 48h Analytics Pull",
      impact: "Eliminates wrong-channel upload risk and closes the YT Analytics + IG Insights feedback loop automatically.",
      effort: "Low",
      status: "proposed"
    }
  ]
};
