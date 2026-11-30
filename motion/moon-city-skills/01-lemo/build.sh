#!/bin/sh
# Render the opener. LIB = a clone of github.com/lemomo-ai/lemo-opuscar with `npm install` done.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
: "${LIB:?set LIB to the lemo-opuscar library folder}"
cd "$LIB"
node core/render/events.mjs "$HERE"
node core/render/video.mjs "$HERE" --fps 24 --workers 4 --size 1080x1920 --out "$HERE/out/video.mp4"
