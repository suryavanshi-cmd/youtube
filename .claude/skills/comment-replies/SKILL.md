---
name: comment-replies
description: First-hour comment responder — fetch a new video's comments, sort the ones worth answering (questions first, spam skipped) and draft warm, short Marathi replies for Gaurav to paste. Drafts only, never posts. Use in the first hour after a video goes public, or when asked to answer comments.
argument-hint: "<youtube_video_id> [channel id]"
---

# /comment-replies — draft replies in the first hour (Gaurav posts them)

Video: $ARGUMENTS (channel default `marathi_sense`).

1. On the Mac: `python -m growth comments <youtube_id> --channel <channel>` → `growth/data/comments/<id>.json`
   with `to_reply` (unanswered; questions first, then by likes) and `skipped` (spam, already answered, ours).
   Read-only API call. If it fails for OAuth, tell Gaurav to run `python -m dashboard auth <channel>` once.
2. Draft one reply per comment in `growth/data/replies/<youtube_id>-YYYY-MM-DD.md` as a table:
   comment (short) | kind | draft reply. Rules:
   - Same language mix as the commenter; default simple Marathi with English tech words. 1–2 sentences.
   - Questions: answer correctly from the video's `research.md` / `factcheck.md`; if the answer is not there, say
     it will come in a future part (and add it to `growth/data/topics.json` as a candidate) — never guess facts.
   - Thank specific praise specifically ("GPU चा भाग आवडला, छान!"). End some replies with a question back to keep
     the thread going; invite next-part votes when a poll is running.
   - Negative or rude: calm, factual, or recommend "leave / hide in Studio". Never argue. No promises of marks, jobs
     or money; no medical, legal or financial advice.
   - Spam / scam links: recommend "hide user" in Studio; no reply.
3. Pick one comment to pin (best question or a next-part poll) and say why.
4. Post the drafts to Gaurav in the thread. Posting replies, hearting or pinning is done by him in YouTube Studio.
   Automatic posting needs his explicit approval later and a separate change; do not add API writes here.
