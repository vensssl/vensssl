"""Shared by every section of the film: sets, run cycle, desk with dossiers, small helpers. Import with `from shared import *`."""
from shots import *
import shots
ASSET = os.path.join(HERE, "../assets/")
def light_warm(tgt=(0, 0, 1.2), k=1.):  # the key and cool fill used in all day scenes; camera side is -Y
    light("AREA", Vector(tgt) + Vector((-3.2, -4.5, 2.2)), 170 * k, (1, .84, .68), 3.2, target=tgt); light("AREA", Vector(tgt) + Vector((3.4, -2.6, .4)), 40 * k, (.62, .74, 1), 2.5, target=tgt)
def set_stadium(m, people=True, sign="FINISH"):
    """Finish line of the stadium. Track is flat within 1.6 m of the origin; crowd faces -Y. Finish line at y=1."""
    S = Vector((1, .42, .52)); sky(S, strength=.9); sun(S, 9, (1, .68, .36)); light("AREA", (0, 4.5, 7), 900, (1, .80, .58), 9, target=(0, 14, 2.5))
    ground(m["dirt"], 34, 30, (0, 4, 0), .0, 60); pebbles(m["dirt"], 420, -3.5, 3.5, -3.8, 5, 3); g = ground(m["grass"], 60, 6, (0, 9.4, .03), .05, 60)
    line = mat("chalk", (.80, .77, .70), .95, vary=.5, vscale=14, col2=(.45, .30, .18)); patch(line, lambda u, v: Vector((lerp(-7, 7, u), 1.02 + .16 * (v - .5) + .01 * math.sin(u * 60), .047 + .02 * noise.noise(Vector((u * 9, v, 0))))), 80, 4)
    stand(m, -17, 17, 11.5, 7, 4)
    for x in (-3.6, 3.6): box(m["white"], .17, .17, 3.5, loc=(x, 1.1, 1.75)); ball(m["gold"], .13, None, (x, 1.1, 3.6)); [box(m["red"], .178, .178, .22, loc=(x, 1.1, .5 + i * .6)) for i in range(5)]
    patch(mat("banner", (.74, .69, .58), .85, bump=(50, .2), vary=.2, vscale=2), lambda u, v: Vector((lerp(-3.5, 3.5, u), 1.1 + .05 * math.sin(u * 14), 2.72 + .62 * v - .10 * math.sin(u * pi))), 60, 6); text(sign, mat("bred", (.36, .02, .02), .8), .50, None, (0, 1.02, 2.94), (pi / 2, 0, 0), "rye.ttf", .002)
    bunting(m, (-3.6, 1.1, 3.45), (-12, 10, 5.2), 12, .5, .5); bunting(m, (3.6, 1.1, 3.45), (12, 10, 5.2), 12, .5, .5)
    for i, x in enumerate((-15, -9, 9, 15)): flag(m, (x, 13.6, 6.6), 3.2, 2.1, i)
    rs = random.Random(5)
    for sd in (-1, 1) if people else ():  # people at the rope
        for i in range(9): person(m, rs.randrange(14), (sd * (3.35 + .15 * rs.random() + i * .95), 4.2 + rs.uniform(-.25, .5) + i * .15, 0), sd * -.35 * -1 * .8, rs.choice([0, 1, 2, 3]), rs.uniform(.95, 1.05))

def set_road(m, tele=True):
    """Dusty country road along Y, fences, corn, trees, hills. Road is x in -2.6..2.6, almost flat (ruts at x=+-0.98)."""
    S = Vector((-.75, .75, .62)); sky(S, hor=(.95, .74, .48), mid=(.36, .56, .80), top=(.07, .22, .55), cloud=(1, .93, .82), amt=.9, strength=.85); sun(S, 9.5, (1, .78, .48))
    rut = lambda x, y: -.05 * math.exp(-((abs(x) - .98) / .16) ** 2) + .02 * math.exp(-(x / .4) ** 2); ground(m["dirt"], 12, 70, (0, 22, 0), .05, 170, rut); pebbles(m["dirt"], 500, -3, 3, -3, 9, 6, (.01, .05))
    bank = lambda x, y: .22 * ss(3.2, 5, abs(x)) + .5 * noise.noise(Vector((x * .05, y * .05, 3))) * ss(6, 20, abs(x)); g = [ground(m["grass"], 44, 80, (sd * 25.2, 28, -.03), .08, 80, bank) for sd in (-1, 1)]
    for sd in (-1, 1):
        blades(m["grass"], 6000, (min(sd * 2.9, sd * 5.4), max(sd * 2.9, sd * 5.4), -2, 26), (.10, .34), 3 + sd, .012); blades(m["straw"], 2500, (min(sd * 3, sd * 5.2), max(sd * 3, sd * 5.2), -2, 26), (.15, .42), 9 + sd, .009)
        for i in range(17):  # rail fence
            y = -2 + i * 2.2; x = sd * 5.0; box(m["wood"], .13, .13, 1.25, loc=(x, y, .78), rot=(0, .04 * math.sin(i * 2), 0)); [rod(m["wood"], (x, y, .62 + k * .33 + .03 * math.sin(i)), (x, y + 2.2, .62 + k * .33 + .03 * math.sin(i + 1)), .045) for k in range(3)]
        cm = mat("cornl", (.17, .25, .045), .7, vary=.8, vscale=3, col2=(.33, .30, .08)); corn = once_("corn", lambda: blades(cm, 900, (-.9, .9, -.9, .9), (1.2, 2.3), 5, .035)); [inst(corn, None, (sd * (6.6 + i * 1.7), y * 1.8, .2), (0, 0, i * 1.57 + y)) for i in range(6) for y in range(0, 26)]
    for i, (x, y, h) in enumerate(((-7, 17, 7), (-13, 26, 9), (8.5, 21, 7.5), (15, 32, 10), (-9, 38, 9), (6.2, 44, 9), (21, 24, 8), (-22, 34, 10))): tree(m, (x, y, .2), h, i, n=2200)
    for i in range(6): y = 6 + i * 9; box(m["wood"], .16, .16, 6.4, loc=(-4.3, y, 3.2)); box(m["wood"], 1.3, .10, .12, loc=(-4.3, y, 5.9)); [tube(m["black"], [(-4.3 + dx, y + 9 * k, 6.0 - 1.4 * k * (1 - k)) for k in np.linspace(0, 1, 9)], .012, n=5) for dx in (-.55, .55)]
    hm = mat("hill", (.16, .22, .13), .95, vary=.5, vscale=.25)
    for i in range(11): lathe([(15, -1), (9.5, 2.0), (4, 4.0 + i % 3), (.1, 4.6 + i % 3)], hm, 24, loc=(-55 + i * 11, 78 + 5 * (i % 2), 0))

def set_fair(m, sign=True):
    """World's Fair promenade. Walkable paving y<5.5, big sign at (-1.42, .55)."""
    S = Vector((.85, .75, .34)); sky(S, hor=(1.0, .64, .36), mid=(.55, .56, .66), top=(.12, .22, .48), cloud=(1, .76, .58), amt=.85, strength=.8); sun(S, 9, (1, .68, .36))
    pv = stone_paving(); mesh("pave", [(-30, -8, 0), (30, -8, 0), (30, 6.4, 0), (-30, 6.4, 0)], [(0, 1, 2, 3)], pv, False); balustrade(m, (-22, 6.0, 0), (22, 6.0, 0), .58); water((0, 30, -1.0), 130, 48)
    palace(m, (-5, 52, -.8), 34, 8.5, 7, True, 0, 18); palace(m, (-34, 40, -.8), 24, 6.5, 6, False, .75, 12); palace(m, (30, 56, -.8), 26, 6.5, 6, False, -.35, 12); bigwheel(m, (22, 40, -.8), 10.5, .25)
    for i, (x, y) in enumerate(((-24, 50), (-14, 47), (6, 47), (13, 48), (-29, 46), (17, 50), (34, 50))): tree(m, (x, y, -.8), 6.5 + i % 3, i, n=1500)
    boat(m, (.6, 24, -.95), .22, (1, 2, 5)); boat(m, (9.5, 21, -.95), -.3, (4, 3, 7)); boat(m, (-13, 25, -.95), .1, (8, 10, 9))
    for x in (-17, -10.2, -3.4, 3.4, 10.2, 17): lamppost(m, (x, 5.35, 0), 3.4)
    for i, x in enumerate((-13.6, -6.8, 6.8, 13.6)): flag(m, (x, 5.6, 0), 6.0, 1.7, i, (None, "red", "blue", None)[i])
    rs = random.Random(8); pos = [(-6.2, 3.6), (-5.2, 3.9), (-4.0, 4.7), (-2.95, 4.6), (-.15, 4.6), (2.9, 4.3), (3.9, 4.0), (4.9, 4.5), (6.2, 3.8), (7.2, 4.4), (-7.6, 4.4), (-8.7, 3.8), (8.8, 4.0), (10, 4.6), (4.3, 2.4), (5.6, 2.1)]
    for i, (x, y) in enumerate(pos): away = i % 3 != 0; person(m, rs.randrange(14), (x, y, 0), pi + rs.uniform(-.5, .5) if away else rs.uniform(-.6, .6), rs.choice([0, 0, 0, 1]), rs.uniform(.94, 1.03))
    for i, (x, y, c_) in enumerate(((-4.45, 4.35, (.74, .68, .58)), (3.4, 4.05, (.62, .20, .20)), (7.75, 4.1, (.30, .42, .55)))): parasol(m, c_, (x, y, 1.98), (.12, .12, i))
    if not sign: return
    # sign: huge fair, tiny olympics
    e = own("sign", empty(None, (-1.42, .55, 0), (0, 0, .16))); bd = mat("board", (.30, .025, .02), .55, vary=.35, vscale=3, coat=.2, bump=(20, .15)); L = [box(m["white"], .13, .13, 2.75, loc=(x, .10, 1.375)) for x in (-.72, .72)] + [box(bd, 2.05, .07, 1.02, loc=(0, 0, 2.03), bev=.02)] + [box(m["gold"], 2.15, .10, .07, loc=(0, -.01, z)) for z in (1.50, 2.56)] + [box(m["gold"], .07, .10, 1.10, loc=(x, -.01, 2.03)) for x in (-1.04, 1.04)] + [ball(m["gold"], .10, None, (x, .10, 2.80), n=16) for x in (-.72, .72)]; join(L).parent = e
    n = 17
    for i in range(n): [ball(m["bulb"], .026, e, (-1.04 + 2.08 * i / (n - 1), -.075, z), n=10) for z in (1.50, 2.56)]
    for i in range(1, 8): [ball(m["bulb"], .026, e, (x, -.075, 1.50 + 1.06 * i / 8), n=10) for x in (-1.04, 1.04)]
    cr = mat("signcream", (.86, .74, .48), .5, emit=.12); text("WORLD'S", cr, .36, e, (0, -.05, 2.27), (pi / 2, 0, 0), "rye.ttf", .012); text("FAIR", cr, .50, e, (0, -.05, 1.83), (pi / 2, 0, 0), "rye.ttf", .012)
    ar = empty(e, (.12, -.02, 1.17), (0, .13, 0)); A = [(-.34, -.075), (.24, -.075), (.24, -.125), (.40, 0), (.24, .125), (.24, .075), (-.34, .075)]; mesh("arrow", [(x, y, z) for y in (-.0, .03) for x, z in A], [tuple(range(7)), tuple(range(13, 6, -1))] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)], mat("arrowc", (.80, .72, .55), .7, vary=.4, vscale=6, bump=(20, .2)), False, ar); ar.scale = (1.35,) * 3; text("olympics", m["ink"], .105, ar, (-.04, -.004, 0), (pi / 2, 0, 0), "rye.ttf", .0008); ball(m["iron"], .012, ar, (-.29, -.004, .03), n=8)
    box(m["white"], .05, .05, 1.5, e, (.12, .045, .75))

# ---------- movement ----------
def gait(ch, t, f=1.5, st=.24, lift=.10, ph=0., run=True, arms=True, lean=.12):
    """Run/walk cycle as pose() arguments plus the ground speed that keeps the feet from sliding.
    k, v = gait(ch, t); ch.pose(loc=(x, y0 - v * t, 0), **k)   (characters run towards -Y; turn with rz)"""
    def foot(p):
        p %= 1
        if p < .5: return -st + 4 * st * p, 0., (-.25 * (1 - p / .1) if p < .1 else .55 * ss(.36, .5, p))       # stance: heel strike, flat, toe-off
        q = (p - .5) * 2; return st - 2 * st * ss(0, 1, q), lift * math.sin(pi * q), .55 * (1 - ss(0, .3, q)) + .7 * math.sin(pi * q) * (1 if run else .4) - .25 * ss(.8, 1, q)
    a = f * t + ph; l, r = foot(a), foot(a + .5); c = math.cos(2 * pi * a); k = dict(fL=(.115, l[0], l[1], l[2]), fR=(-.115, r[0], r[1], r[2]), hz=-.055 + .025 * abs(math.sin(2 * pi * a)) - (.03 if run else 0), lean=(lean, .02 * c, .05 * c))
    if arms: X = .33 + .05 * (ch.sh - 1) / .3 + .60 * max(0, ch.fat - 1.05); W = .16 if ch.fat > 1.2 else .20; k.update(L=(X, -.10 + W * c, .22 if run else .03), R=(-X, -.10 - W * c, .22 if run else .03)); k.update(dict(pL=(1, .25, .1), pR=(-1, .25, .1)) if ch.fat > 1.2 else {})
    return k, 4 * st * f * ch.root.scale.x
def cheer(t, crowd, amp=.10, f=1.9):
    """Bounce crowd figures. crowd = [(object, base z, phase)] from people()."""
    for o, z, p in crowd: o.location.z = z + amp * max(0, math.sin(2 * pi * f * t + p)) ** 1.5
def people():
    """All instanced crowd figures currently in the scene, for cheer()."""
    r = random.Random(4); D = {q.data for k, q in MESH.items() if k.startswith("folk")}; return [(anim(o), o.location.z, r.uniform(0, 6.3)) for o in bpy.data.objects if o.type == "MESH" and o.data in D and o.location.y < 500]
def blink(t, every=2.7, ph=.4): x = (t + ph) % every; return max(0, 1 - abs(x - .1) / .09)
def bob(t, a=.012, f=.45, ph=0): return a * math.sin(2 * pi * f * t + ph)
# ---------- detective's desk ----------
def picture(path, w, h, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), rough=.45):
    """Flat print of an image, lying in XY and facing +Z."""
    n = "img" + path
    if n not in MATS:
        m = mat(n, (1, 1, 1), rough, coat=.25); nt = m.node_tree; i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.abspath(path), check_existing=True); nt.links.new(i.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    o = mesh("print", [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], MATS[n], False, parent, loc, rot); uv = o.data.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return o
def set_desk(m, k=1.):
    """Dark wooden desk under one lamp, seen from above. Table top is z=0, x -1.6..1.6, y -1..1."""
    world((.05, .07, .12), .5); L = [box(m["dark"], .42, 5.2, .05, loc=(-3.4 + i * .425, .6, -.025), bev=.006) for i in range(17)]; join(L)
    light("SPOT", (-.9, .9, 2.6), 420 * k, (1, .70, .38), .12, target=(0, 0, 0), spread=1.7); light("AREA", (2.2, -1.6, 2.), 14 * k, (.45, .62, 1), 1.6, target=(0, 0, 0))
    e = empty(None, (1.32, .72, 0)); join([cyl(m["brass"], .13, .03), tube(m["brass"], [(0, 0, .02), (0, .02, .3), (-.05, 0, .46), (-.16, -.02, .5)], .014), lathe([(.03, .12), (.06, .10), (.17, 0), (.165, -.005)], mat("lampgreen", (.02, .16, .08), .2, coat=1), 32, loc=(-.18, -.02, .42), cap=False)]).parent = e
    for i, (x, y, r) in enumerate(((-1.25, .55, .2), (-1.1, .62, -.12), (1.1, -.72, .3))): box(m["paper"], .5, .66, .004, loc=(x, y, .004 + i * .004), rot=(0, 0, r), bev=.001)
def dossier(m, who, name, no, loc=(0, 0, .01), rz=0.):
    """Suspect file: folder, photo with clip, typed name. Returns the empty to animate. who = driver trainer1 hicks trainer2 lorz felix sullivan runner7."""
    e = anim(empty(None, loc, (0, 0, rz))); fo = mat("folder", (.46, .31, .15), .8, bump=(40, .2), vary=.3, vscale=4); join([box(fo, 1.02, .78, .010, loc=(0, 0, .005), bev=.003), box(fo, .30, .10, .008, loc=(-.32, .42, .005), bev=.003), box(m["paper"], .94, .70, .004, loc=(.01, 0, .013), bev=.001), box(m["cream"], .40, .50, .004, loc=(-.24, .02, .018), bev=.001)]).parent = e
    picture(ASSET + "portraits/%s.jpg" % who, .35, .4375, e, (-.24, .03, .0212)); tube(m["steel"], [(-.27, .22, .024), (-.27, .30, .026), (-.24, .30, .026), (-.24, .20, .026), (-.255, .20, .026), (-.255, .28, .026)], .004, e, n=6)
    text("SUSPECT No. %s" % no, mat("stampred", (.45, .02, .02), .8), .066, e, (.22, .235, .017), None, "rye.ttf", .0003); text(name, m["ink"], .098, e, (.22, .115, .017), None, "rye.ttf", .0003, space=.85)
    for i in range(6): box(m["ink"], (.36, .30, .38, .26, .34, .20)[i], .007, .0006, e, (.22 - (.38 - (.36, .30, .38, .26, .34, .20)[i]) / 2, -.05 - i * .042, .0165), bev=0)
    return e
def stamp(s, col=(.55, .02, .02), size=.17, parent=None, loc=(0, 0, .03), rz=.22, w=None):
    """Rubber stamp print. Scale it from 1.8 to 1 in ~0.12 s when it hits."""
    e = anim(empty(parent, loc, (0, 0, rz))); q = mat("stamp%s" % (col,), col, .7); text(s, q, size, e, None, None, "rye.ttf", .0004); W = w or size * .62 * max(len(x) for x in s.split("\n")) + size * .5; H = size * (1.0 * len(s.split("\n")) + .55); tube(q, [(-W / 2, -H / 2, 0), (W / 2, -H / 2, 0), (W / 2, H / 2, 0), (-W / 2, H / 2, 0)], .010, e, closed=True, n=6); return e
def hit(t, t0, a=1.9): return 0. if t < t0 else 1 + (a - 1) * max(0, 1 - (t - t0) / .12) ** 2
def drop(t, t0, z=1.2, d=.28): k = clamp((t - t0) / d); return z * (1 - k) ** 2 if t >= t0 else 50.   # height of a thing thrown on the desk
