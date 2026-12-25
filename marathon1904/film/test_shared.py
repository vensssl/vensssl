from shared import *
def a():
    m = M(); set_stadium(m); light_warm(); cam = Cam(40, 4); c = Char(**LORZ); own("lorz", c.root); P = people()
    def f(t): k, v = gait(c, t); c.pose(loc=(0, 1.5 - v * t, 0), mouth="grin", lid=blink(t), **k); cheer(t, P); cam.at((-2.6, -2.6, 1.1), (0, 1.0 - v * t, 1.1), t=t)
    return f
def b():
    m = M(); set_desk(m); cam = Cam(45, 4); d = [dossier(m, w, n, i + 1) for i, (w, n) in enumerate((("lorz", "FRED\nLORZ"), ("sullivan", "JAMES\nSULLIVAN"), ("felix", "FELIX\nCARVAJAL")))]; st = stamp("CHEATER", parent=d[0])
    def f(t):
        for i, e in enumerate(d): e.location = (-1.02 + i * 1.02, .0 - .06 * (i % 2), .01 + drop(t, .2 + i * .4)); e.rotation_euler = (0, 0, (.10, -.06, .08)[i])
        st.scale = (hit(t, 1.5),) * 3; cam.at((0, -1.3, 2.6), (0, 0, 0), t=t)
    return f
def c():
    m = M(); set_road(m); light_warm(); cam = Cam(40, 4); r = Char(**RUN5); own("r", r.root)
    def f(t): k, v = gait(r, t); r.pose(loc=(0, 2 - v * t, .02), **k); cam.at((1.6, -3.2, 1.3), (0, 1 - v * t, 1), t=t)
    return f
SHOTS = {1: (0, 2, a, dict(expo=.3, haze=HAZE["finish"])), 2: (2, 4, b, {}), 3: (4, 6, c, dict(expo=.25, haze=HAZE["car"]))}
