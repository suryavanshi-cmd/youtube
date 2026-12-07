# Analytics agent

**Job:** learn from what we published and feed it back to research.

1. Export from YouTube Studio → Analytics → Advanced mode → Export current view (CSV).
2. Import and report:

```bash
python -m agents analytics import --channel marathi_sense --csv ~/Downloads/Table\ data.csv
python -m agents analytics report --channel marathi_sense
```

The report (`logs/reports/analytics-*.md`) lists median views, average % viewed,
best retention and engagement, and suggestions. Paste it into the research prompt,
or use `prompt.md` with an LLM for deeper notes.

Pulling metrics straight from the YouTube Analytics API needs an extra OAuth scope
(`yt-analytics.readonly`); the current upload token doesn't have it. That is the
next step once a channel is live.
