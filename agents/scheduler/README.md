# Scheduler agent

**Job:** reserve publishing slots for approved jobs without breaking the caps.

- Global cap: `daily_limit` in `config/channels.json` (default 5 per IST day, counted across all channels and platforms).
- Per channel and platform: `channels[].daily_limit` (default 1).
- Same job twice = no extra slot (idempotent). If any slot would break a cap, none are taken (atomic).

```bash
python -m agents schedule --job <id>                     # today, all channel platforms
python -m agents schedule --job <id> --day 2026-12-08 --platform youtube
```

Slots live in local SQLite (`logs/studio.sqlite3`). That is enough for one Mac;
running from several machines or CI at once would need a shared database.
