#!/bin/bash
cd "$(dirname "$0")"; ./redraft.sh hook; while pgrep -f "render.py flight " >/dev/null || [ $(ls ../out/draft/flight | grep -c '[0-9].png$') -lt 128 ]; do sleep 4; done; mkdir -p ../out/draft/flight_old; for i in $(seq 62 127); do rm -f ../out/draft/flight/$(printf %04d $i).*; done; rmdir ../out/draft/flight_old; ./redraft.sh flight; echo Q > ../out/draft/log/q
