#!/usr/bin/env bash
# Loudness to -14 LUFS (social platforms) and faststart, picture untouched.
set -euo pipefail
in="$1"; out="$2"
ffmpeg -v error -y -i "$in" -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -movflags +faststart "$out"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$out"
