#!/bin/bash
# gather the helpers' packed frames from claude/newyear-render-* into newyear/out/final; prints what is still missing
cd "$(dirname "$0")/../.."; PY=$HOME/bl/bin/python; git fetch -q origin '+refs/heads/claude/newyear-render-*:refs/remotes/origin/claude/newyear-render-*'; mkdir -p newyear/out/in newyear/out/final
for b in $(git for-each-ref --format='%(refname:short)' refs/remotes/origin | grep newyear-render); do for f in $(git ls-tree -r --name-only $b newyear/frames 2>/dev/null); do o=newyear/out/in/$(basename $f); [ -s $o ] || { git show $b:$f > $o; $PY newyear/film/unit.py unpack $o newyear/out/final; }; done; done
$PY - <<'P'
import sys, os; sys.path.insert(0, "newyear/film"); from unit import C
m = {s: [f for f in range(n) if not os.path.exists(f"newyear/out/final/{s}/{f:04d}.png")] for s, n in C.items()}; print("MISSING", sum(map(len, m.values())), {s: len(v) for s, v in m.items() if v})
P
