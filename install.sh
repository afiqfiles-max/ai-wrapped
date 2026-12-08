#!/usr/bin/env bash
# One-time setup. Run by the AI agent from the repo root: bash install.sh
set -euo pipefail
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1   # no usage data or update pings leave this machine
cd "$(dirname "$0")"
need() { command -v "$1" >/dev/null 2>&1 || { echo "MISSING: $1. $2"; exit 1; }; }
need node "Install Node.js 22 or newer (https://nodejs.org)."
need ffmpeg "Install ffmpeg (apt install ffmpeg / brew install ffmpeg / winget install ffmpeg)."
need python3 "Install Python 3.10 or newer."
node -e 'process.exit(+process.versions.node.split(".")[0] >= 22 ? 0 : 1)' || { echo "Node.js 22 or newer is needed (found $(node -v))."; exit 1; }
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --disable-pip-version-check pillow
npm install --no-audit --no-fund --silent --no-package-lock
bash scripts/doctor.sh
