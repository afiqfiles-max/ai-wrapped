#!/usr/bin/env bash
# Build the compositions from data/wrapped.json and render the MP4.
#   bash scripts/render.sh          lite: no motion blur (default, faster)
#   bash scripts/render.sh --full   engine motion blur on (slower)
set -euo pipefail
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1   # no usage data or update pings leave this machine
cd "$(dirname "$0")/.."
FULL=""; [ "${1:-}" = "--full" ] && FULL="--full"
.venv/bin/python build/gen.py $FULL
npx --no-install hyperframes check >/dev/null || { echo "check failed: npx hyperframes check"; exit 1; }
mkdir -p renders
# about 800 MB per Chrome worker (measured 614-1264 MB); too many workers makes HyperFrames abort and retry slower
WORKERS=$(free -m 2>/dev/null | awk '/Mem:/ { w = int(($7 - 600) / 800); print (w < 1 ? 1 : (w > 4 ? 4 : w)) }')
npx --no-install hyperframes render -f 24 -w "${WORKERS:-2}" -o renders/master.mp4
bash scripts/finish.sh renders/master.mp4 renders/wrapped.mp4
echo "DONE renders/wrapped.mp4"
