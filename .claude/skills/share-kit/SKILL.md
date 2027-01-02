---
name: share-kit
description: Make ready-to-paste Marathi share messages for a new video — WhatsApp groups, Instagram caption and college/class groups — from the brief's own fact-checked text. Nothing is auto-posted. Use when a video goes public or when Gaurav asks for share text.
argument-hint: "<explainers/id> [https://youtu.be/...]"
---

# /share-kit — the first viewers come from people Gaurav knows

Target: $ARGUMENTS.

1. `python -m growth sharekit explainers/<id> --url <youtu.be link>` → `explainers/<id>/share.md` with three drafts
   filled only from the brief (title, hook line, on-screen headlines, link). No link yet → `{{VIDEO_URL}}` stays.
2. Polish each draft in natural spoken Marathi (keep English tech words), without adding claims not in the brief:
   - **WhatsApp groups** (family, society, friends): ≤ 5 lines, hook question first, 2–3 bullets, link, a soft ask
     to forward. Friendly, no ALL CAPS, no "urgent/viral" bait.
   - **Instagram** (Reel caption / Story): hook line, 2 bullets, "link in bio", 5–8 hashtags (#मराठी plus topic).
     For a Reel, the 60 s cut is the asset (`cut-short`); the caption must not over-promise.
   - **College / class group**: why it helps students (concept, project, interview basics), simple and respectful.
   - For Fakt 60 Seconds: everyday-life framing ("रोज वापरतो, पण कसं चालतं माहितीये?").
3. Never describe the voice as Gaurav's own or a human narrator; the video's AI disclosure stays on YouTube.
4. Hand the final text to Gaurav in the thread as copy blocks, one per platform. Rules: once per group, only groups
   he is in, no tagging, no spam chains. Never post to WhatsApp, Instagram or any platform from here.
