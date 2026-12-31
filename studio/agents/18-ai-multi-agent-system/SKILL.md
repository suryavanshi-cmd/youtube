---
name: studio-18-ai-multi-agent-system
description: >-
  Chief AI Architecture, Multi-Agent Orchestration, xQcow1 Prompt Engineering,
  Selective Department Routing & Self-Correction Loops. Activate when routing
  complex prompts across the 20 departments, translating voice/colloquial rants
  into Anchor+Delta+Scope-Lock specs, or optimizing AI cost/latency.
---

# Department 18 — AI & Multi-Agent Production System

## Consolidated Roles (28)
Chief AI Architect · Multi-Agent Orchestrator · AI Creative Director · AI Research Agent · AI Storytelling Agent · AI Scriptwriting Agent · AI Storyboard Agent · AI Image Generation Agent · AI Video Generation Agent · AI 3D Asset Generation Agent · AI Animation Agent · AI Cinematography Agent · AI Lighting Agent · AI Voice Generation Agent · AI Music Generation Agent · AI Sound Design Agent · AI Lip-Sync Agent · AI Video Editing Agent · AI Temporal Consistency Agent · AI Character Consistency Agent · AI Frame Interpolation Agent · AI Upscaling Agent · AI Quality Evaluation Agent · AI Self-Correction Agent · AI Cost Optimization Agent · AI Performance Optimization Agent · AI Model Selection Engineer · AI Workflow Engineer

## Core Studio Mission
Run an autonomous, script-first production studio where **only the required departments activate** (via `.agents/skills.json` progressive disclosure + `studio/orchestrator.py`), guided by the **xQcow1 Prompting Protocol** (`studio/workflows/xqc_prompting.md`).

## Activation & Self-Correction Protocol
1. **Route Before Acting:** `python -m studio.orchestrator route "<request>"` picks only the relevant departments (never spin up all 20 unless running full `MEGACOOK`).
2. **Meta-Prompt Translation:** `python -m studio.orchestrator xqc "<raw prompt>"` maps voice/text vibes into concrete Anchor + Delta + Scope-Lock specs.
3. **Cost Optimization:** Prefer deterministic local Three.js + Blender EEVEE + Bndrwe/bob + TinyASR + procedural music ($0 API cost) over paid video/TTS calls unless owner approves.
4. **Context-Rot Nuke:** If a self-correction loop fails QA twice on the same defect, kill the stale thread and respawn clean from `specs/003-good-teacher-studio/spec.md` + `brief.json`.
