#!/bin/bash
# everything in order: the tape for the televisions first, then all shots, then the cover
cd "$(dirname "$0")"; while pgrep -f "render.py tape" > /dev/null; do sleep 2; done; ~/bl/bin/python tapes.py > ../out/chain.txt; ./final.sh hook squirt glass ink bulb toast lamp rub pola flash photo walk note cctv sand sofa tv show juice train >> ../out/chain.txt 2>&1; echo ALL DONE >> ../out/chain.txt
