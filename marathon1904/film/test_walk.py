from shared import *
def w():
    m = M(); set_stadium(m, people=False); light_warm((0, 0, .8)); cam = Cam(50, 5); C = [Char(**c) for c in (TR2, TR1, SULL)]; [own("c%d" % i, c.root) for i, c in enumerate(C)]
    def f(t):
        for i, c in enumerate(C): k, v = gait(c, t, .95, .21, .10, i * .33, i == 2, True, .08); c.pose(loc=((i - 1) * 1.15, 0, 0), rz=(.5, -.35, .3)[i], **k)
        cam.at((0, -4.2, 1.0), (0, 0, .72), t=t)
    return f
SHOTS = {1: (0, 1.1, w, dict(expo=.3))}
