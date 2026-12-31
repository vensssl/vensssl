"""close portraits of everybody"""
import sys; from karoo import *; from crew import *; import rset
for n in sys.argv[2].split(","):
    reset(); world((.50, .47, .44), .6); light("AREA", (-2.6, -3.4, 3.8), 260, (1, .86, .68), 1.6, target=(0, 0, .9)); light("AREA", (2.6, -3.5, 1.6), 60, (.75, .85, 1.), 2.5, target=(0, 0, 1.)); c = CREW[n](); c.pose(mouth="flat"); h = c.hipz + c.hc + c.H * .6; b = c.hipz + c.z0 - .03; g = Vector((0, 0, (h + b) / 2)); cam = Cam(50, 0); cam.at(g + Vector((-.55, -1.6, .15)) * (h - b) * 1.0, g); rset.setup(380, 520, 8, expo=.2, threads=2); rset.shoot(f"{sys.argv[1]}/{n}.png")
