import sys; sys.path.insert(0, "."); import clash, shots; from sec1 import *
a, b, n = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); reset(); shots.OWN.clear(); f = s101(); bad = 0
for i in range(n): t = a + (b - a) * i / (n - 1); f(t); bad += clash.report(shots.OWN, quiet=True, tag=" t=%.2f" % t)
print("DENSE %.1f-%.1f: %d" % (a, b, bad))
