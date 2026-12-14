#!/bin/bash
# Run the video factory on this Mac every day at 09:00 local time (launchd). The cadence in
# factory/schedule.json decides lesson / Short / rest day. If the Mac sleeps through 09:00, launchd runs it on wake.
#   bash deploy/macos/install-factory.sh            install / update
#   bash deploy/macos/install-factory.sh run-now    start one run now (log: logs/factory-YYYY-MM.log)
#   bash deploy/macos/install-factory.sh stop       remove the schedule
# Env overrides: MX_FACTORY_HOUR (default 9), MX_FACTORY_MINUTE (default 0).
set -euo pipefail
LABEL="com.marathisense.factory"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
UID_N="$(id -u)"
case "${1:-}" in
  stop) launchctl bootout "gui/$UID_N/$LABEL" 2>/dev/null || true; rm -f "$PLIST"; echo "removed $LABEL"; exit 0 ;;
  run-now) launchctl kickstart "gui/$UID_N/$LABEL"; echo "started; tail -f $ROOT/logs/factory-$(date +%Y-%m).log"; exit 0 ;;
esac
[[ -x "$ROOT/.venv/bin/python" ]] || { echo "Missing $ROOT/.venv — create it first (python3 -m venv .venv)"; exit 1; }
command -v claude >/dev/null || echo "note: 'claude' not on PATH; new episodes won't be written when the queue runs out"
FFDIR="$(dirname "$(command -v ffmpeg || echo /opt/homebrew/bin/ffmpeg)")"
CLDIR="$(dirname "$(command -v claude || echo "$HOME/.local/bin/claude")")"
# Copy the runner out of the shared checkout, so switching branches there can't break the schedule.
SCRIPT="$HOME/Library/Application Support/marathisense/local-factory.sh"
mkdir -p "$(dirname "$SCRIPT")"; cp "$ROOT/scripts/local-factory.sh" "$SCRIPT"; chmod +x "$SCRIPT"
mkdir -p "$ROOT/logs" "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>$SCRIPT</string></array>
  <key>EnvironmentVariables</key><dict>
    <key>PATH</key><string>$FFDIR:$CLDIR:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string>
    <key>MX_MAIN_REPO</key><string>$ROOT</string>
  </dict>
  <key>StartCalendarInterval</key><dict>
    <key>Hour</key><integer>${MX_FACTORY_HOUR:-9}</integer>
    <key>Minute</key><integer>${MX_FACTORY_MINUTE:-0}</integer>
  </dict>
  <key>ProcessType</key><string>Background</string>
  <key>LowPriorityIO</key><true/>
  <key>Nice</key><integer>5</integer>
  <key>StandardOutPath</key><string>$ROOT/logs/factory-launchd.log</string>
  <key>StandardErrorPath</key><string>$ROOT/logs/factory-launchd.log</string>
</dict></plist>
PL
launchctl bootout "gui/$UID_N/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$UID_N" "$PLIST"
echo "installed: daily at ${MX_FACTORY_HOUR:-9}:$(printf %02d "${MX_FACTORY_MINUTE:-0}") — run one now with: bash $0 run-now"
