#!/usr/bin/env bash
# Read-only readiness check. Prints one line per item; exit 1 when something blocks a render.
cd "$(dirname "$0")/.."
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1   # no usage data or update pings leave this machine
bad=0
ok() { echo "ok   $1"; }
no() { echo "FAIL $1"; bad=1; }
command -v node >/dev/null && ok "node $(node -v)" || no "node missing"
command -v ffmpeg >/dev/null && ok "ffmpeg" || no "ffmpeg missing"
[ -x .venv/bin/python ] && .venv/bin/python -c 'import PIL' 2>/dev/null && ok "python + pillow (.venv)" || no "run: bash install.sh"
[ -d node_modules/hyperframes ] && ok "hyperframes $(node -p 'require("./node_modules/hyperframes/package.json").version' 2>/dev/null)" || no "hyperframes not installed: bash install.sh"
npx --no-install hyperframes doctor >/tmp/aiw-doctor.log 2>&1 && ok "hyperframes doctor (browser found)" || echo "warn hyperframes doctor reported problems, see /tmp/aiw-doctor.log"
[ -f data/wrapped.json ] && { .venv/bin/python build/validate.py data/wrapped.json >/dev/null && ok "data/wrapped.json valid" || no "data/wrapped.json: run .venv/bin/python build/validate.py"; } || echo "todo data/wrapped.json not written yet"
free -m 2>/dev/null | awk '/Mem:/ { if ($7 < 1200) print "warn only " $7 " MB RAM free; close other apps before rendering"; else print "ok   " $7 " MB RAM free" }'
exit $bad
