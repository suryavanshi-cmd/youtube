"""Manual one-off YouTube uploader (kept for backwards compatibility).

The implementation lives in agents/publisher/youtube.py. Usage is unchanged:
    python upload.py --authorize
    python upload.py --file videos/video.mp4 --title "First video" --not-made-for-kids
"""
from agents.publisher.youtube import main

if __name__ == "__main__":
    main()
