#!/usr/bin/env bash
# base.mp4 + overlay.webm (transparent) + mix.wav -> final.mp4 with a warm film grade, grain, vignette and fade out.
# usage: bash composite.sh <project> [duration]
set -euo pipefail
P="$1"; D="${2:-$(python3 -c "import json;print(json.load(open('$P/shots.json'))['duration'])")}"
FS=$(python3 -c "print(max(0,$D-0.8))")
# grain: 0 by default (moving grain reads as shimmering pixels on 3D renders); set "grain": 2-4 in shots.json for a film look
GR=$(python3 -c "import json;print(json.load(open('$P/shots.json')).get('grain',0))")
NOISE=""; [ "$GR" != "0" ] && NOISE=",noise=alls=$GR:allf=t"
ffmpeg -nostdin -loglevel error -y -i "$P/base.mp4" -c:v libvpx-vp9 -i "$P/overlay.webm" -i "$P/mix.wav" \
  -filter_complex "[0:v]fps=30,scale=1080:1920,eq=contrast=1.06:saturation=1.1:gamma=0.98,colorbalance=rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,vignette=angle=PI/5$NOISE,format=yuv420p[g];[1:v]fps=30,scale=1080:1920,format=yuva420p[o];[g][o]overlay=0:0:format=auto,fade=t=out:st=$FS:d=0.7,format=yuv420p[v];[2:a]afade=t=out:st=$FS:d=0.8[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -maxrate 14M -bufsize 28M -profile:v high -r 30 -c:a aac -b:a 320k -ar 48000 -t "$D" -movflags +faststart "$P/final.mp4"
echo "final -> $P/final.mp4"
