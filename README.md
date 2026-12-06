# YouTube Automation

Upload existing videos using Python and YouTube Data API v3. Private by default; explicit approval for publishing.

## Setup
1. Create a YouTube channel and a Google Cloud project.
2. Enable YouTube Data API v3: https://console.cloud.google.com/apis/library/youtube.googleapis.com
3. Configure Google Auth Platform, add your Google account as a test user if required, and create a Desktop OAuth client: https://console.cloud.google.com/auth/clients
4. Download the OAuth JSON as client_secrets.json in this folder. Never commit it.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p videos
python upload.py --file videos/video.mp4 --title "First video" --not-made-for-kids
```

Choose the audience flag truthfully. First run opens Google authorization in your browser. Select the correct channel. The token is stored locally and refreshed when possible.

For public publishing add --privacy public --approve-publish. For scheduled publishing use --publish-at with a future ISO-8601 timestamp including timezone and --approve-publish. YouTube API/project restrictions may prevent public visibility. Check YouTube Studio after upload. External OAuth testing refresh tokens may expire after seven days.

The script uses resumable chunks and retries within a run. It does not persist upload sessions across process restarts or prevent duplicate uploads; verify Studio before rerunning after an uncertain failure. Do not upload content you lack permission to publish.

Official guide: https://developers.google.com/youtube/data/guides/uploading_a_video
