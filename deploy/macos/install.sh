#!/bin/bash
# Install the dashboard as an always-on macOS service (launchd). Restarts on crash and at login.
#   bash deploy/macos/install.sh          install / update + start
#   bash deploy/macos/install.sh stop     stop and remove the service
set -euo pipefail
LABEL="com.studio.dashboard"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PY="$ROOT/.venv/bin/python"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
UID_N="$(id -u)"

if [[ "${1:-}" == "stop" ]]; then
  launchctl bootout "gui/$UID_N/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"; echo "stopped and removed $LABEL"; exit 0
fi
[[ -x "$PY" ]] || { echo "Missing $PY — create the venv first (python3 -m venv .venv)"; exit 1; }
PORT="${DASHBOARD_PORT:-8790}"
while lsof -nP -iTCP:"$PORT" -sTCP:LISTEN 2>/dev/null | grep -v "^COMMAND" | grep -qv python.*dashboard; do
  if launchctl print "gui/$UID_N/$LABEL" >/dev/null 2>&1; then break; fi
  echo "port $PORT is used by another app, trying $((PORT+1))"; PORT=$((PORT+1))
done
FFDIR="$(dirname "$(command -v ffmpeg || echo /opt/homebrew/bin/ffmpeg)")"
mkdir -p "$ROOT/logs" "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>-m</string><string>dashboard</string><string>serve</string><string>--port</string><string>$PORT</string></array>
  <key>WorkingDirectory</key><string>$ROOT</string>
  <key>EnvironmentVariables</key><dict>
    <key>PATH</key><string>$FFDIR:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string>
    <key>PYTHONUNBUFFERED</key><string>1</string>
  </dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>10</integer>
  <key>ProcessType</key><string>Background</string>
  <key>LowPriorityIO</key><true/>
  <key>Nice</key><integer>5</integer>
  <key>StandardOutPath</key><string>$ROOT/logs/dashboard.log</string>
  <key>StandardErrorPath</key><string>$ROOT/logs/dashboard.log</string>
</dict></plist>
PL
launchctl bootout "gui/$UID_N/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$UID_N" "$PLIST"
sleep 2
curl -fsS "http://127.0.0.1:$PORT/healthz" >/dev/null && echo "running: http://127.0.0.1:$PORT" || { echo "not up yet — see $ROOT/logs/dashboard.log"; tail -20 "$ROOT/logs/dashboard.log" 2>/dev/null; }
