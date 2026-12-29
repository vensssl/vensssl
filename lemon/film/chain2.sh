#!/bin/bash
# after the main chain: shots that were changed meanwhile, then the cover
cd "$(dirname "$0")"; until grep -q "ALL DONE" ../out/chain.txt; do sleep 5; done; rm -rf ../out/final/squirt; ./final.sh squirt >> ../out/chain2.txt 2>&1; ~/bl/bin/python render.py cover --still 0 --w 1080 --spp 40 --thr .015 --threads 4 --out ../out/cover > ../out/cover.log 2>&1; ~/bl/bin/python cover.py >> ../out/chain2.txt 2>&1; echo SECOND DONE >> ../out/chain2.txt
