#!/bin/bash
# Wait for the renders, rebuild all frames, finish.  PY=<python> film/assemble.sh
cd "$(dirname "$0")/.."; while pgrep -f "render.py .* --w 720" >/dev/null || pgrep -f render_all.sh >/dev/null; do sleep 15; done
rm -rf out/full
printf "burst\npres\nyard\nbed\nsmash\nsmug riot\ncourt hall\nmorning boss\ndrunk mug feet\n" | xargs -P 4 -I{} sh -c "$PY film/synth.py {}"
$PY film/finish.py && ls -la out/eggnog-riot.mp4
