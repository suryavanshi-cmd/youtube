"""One-off: upload, publish and playlist शून्य ते AI parts 5, 6, 8, 9, 10, 11.

The owner asked (14 Dec 2026) for these to be uploaded, published (not made for kids, AI disclosure on)
and added to the series playlist automatically once YouTube's daily upload cap resets.
Idempotent: a part whose title is already on the channel is not uploaded again.

Run from the main checkout (where the YouTube sign-ins live):
  cd ~/youtube-automation && YT_BASE=$PWD .venv/bin/python .claude/worktrees/zero-to-ai-13/tools/upload_pending_parts.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parent
BASE = Path(os.environ.get("YT_BASE", WT))
sys.path.insert(0, str(HERE))
import youtube_publish as yp  # noqa: E402

PLAYLIST = "PLPyTrumxMAd0"
# (part, folder, playlist position after parts 1-4 + intro are in place)
PARTS = [(5, "05-neural-networks", 5), (6, "06-chatgpt", 6), (8, "08-lora", 8),
         (9, "09-rag", 9), (10, "10-ai-agents", 10), (11, "11-quantization", 11)]


def meta(folder: str) -> dict:
    b = json.loads((WT / "explainers" / f"zero-to-ai-{folder}" / "brief.json").read_text(encoding="utf-8"))
    d = b.get("description", "")
    if "http" not in d and b.get("sources"):
        d += "\n\nस्रोत:\n" + "\n".join(b["sources"])
    d += f"\n\n▶ सगळे भाग क्रमाने: https://www.youtube.com/playlist?list={PLAYLIST}"
    if "AI (Google" not in d:
        d += "\nया व्हिडिओतील आवाज AI (Google Chirp 3 HD) ने बनवला आहे."
    return {"title": b["title"][:100], "description": d[:4900], "tags": b.get("tags", [])}


def main() -> int:
    yt = yp.service()
    on_channel = {v["snippet"]["title"]: v["id"] for v in yp.list_videos(None)}
    in_playlist = set()
    tok = None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=PLAYLIST, maxResults=50, pageToken=tok).execute()
        in_playlist |= {i["contentDetails"]["videoId"] for i in r["items"]}
        tok = r.get("nextPageToken")
        if not tok:
            break
    failed = 0
    for part, folder, pos in PARTS:
        m = meta(folder)
        vid = on_channel.get(m["title"])
        if not vid:
            cmd = [sys.executable, str(BASE / "upload.py"), "--file", str(WT / "videos" / f"zero-to-ai-{folder}.mp4"),
                   "--title", m["title"], "--description", m["description"], "--privacy", "private",
                   "--not-made-for-kids", "--tags", *m["tags"]]
            out = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True)
            found = re.search(r"v=([A-Za-z0-9_-]{11})", out.stdout + out.stderr)
            if not found:
                print(f"भाग {part}: upload FAILED\n{(out.stdout + out.stderr)[-600:]}")
                failed += 1
                continue
            vid = found.group(1)
            print(f"भाग {part}: uploaded {vid}")
        yp.publish([vid])
        if vid not in in_playlist:
            yt.playlistItems().insert(part="snippet", body={"snippet": {
                "playlistId": PLAYLIST, "position": pos,
                "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
            in_playlist.add(vid)
            print(f"भाग {part}: added to playlist at {pos}")
    print("DONE" if not failed else f"{failed} part(s) failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
