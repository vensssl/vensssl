"""Section 5: Suspect Three, the man under the tree (164.13-205.22). Props and helpers come from sec4."""
from sec4 import *
SHARP1 = dict(tone=(.73, .47, .35), hair=(.030, .020, .015), eye=(.10, .16, .12), style="slick", hat="bowler", hatcol=(.13, .03, .035), stache="waxed", coat="suit", cols=((.20, .045, .05), (.05, .045, .05)), tie=(.55, .38, .08), pat="pin", seed=51, drunk=.12, tall=1.04,
              face=dict(w=.86, l=.22, jaw=.0, chin=.16, ridge=.09, cheek=.14), nshape="hook", nose=1.15, stub=.45, hs=.80, leg=1.34, sh=1.04, es=.76, browt=1.1)
SHARP2 = dict(tone=(.70, .41, .30), hair=(.34, .32, .29), eye=(.15, .12, .08), style="bald", beard="full", stache="brush", coat="suit", cols=((.10, .12, .16), (.05, .05, .06)), tie=(.04, .16, .12), pat="check", seed=52, drunk=.45, fat=1.34, hatcol=(.10, .065, .04),
              face=dict(w=1.12, l=.02, jaw=.30, chin=.05, ridge=.10, jowl=.12), nshape="bulb", nose=1.12, stub=0, hs=.86, leg=1.12, sh=1.24, es=.76, browt=1.5)
OFFI = dict(tone=(.74, .47, .36), hair=(.62, .60, .56), eye=(.12, .22, .34), style="short", hat="boater", beard="chops", stache="brush", coat="suit", cols=((.05, .09, .07), (.26, .24, .20)), tie=(.50, .36, .10), seed=53, drunk=.4, tall=1.02, fat=1.12,
            face=dict(w=1.0, l=.12, jaw=.22, chin=.10, ridge=.10, cheek=.04), nshape="long", nose=1.1, stub=0, hs=.82, leg=1.26, sh=1.14, es=.78, browt=1.6)
FE_G = dict(FELIX)
# ---------- props ----------
def letter(m, k=1.):
    e = anim(empty()); join([box(m["paper"], .30 * k, .20 * k, .008, bev=.001), box(m["red"], .040 * k, .050 * k, .0095, loc=(.110 * k, .060 * k, 0), bev=.001), tube(mat("post", (.05, .08, .22), .8), [(.055 * k + .030 * k * math.cos(a), .052 * k + .030 * k * math.sin(a), .0045) for a in np.linspace(0, 2 * pi, 25)[:-1]], .0016, closed=True, n=5)] + [box(m["ink"], (.13, .10, .12)[i] * k, .006 * k, .0092, loc=(-.02 * k, (-.012 - i * .028) * k, 0), bev=0) for i in range(3)]).parent = e; return e
def suitcase(m):
    """Grip bar along Y at the origin, body below."""
    cs = anim(empty()); lt = mat("case", (.20, .085, .035), .45, coat=.2, bump=(70, .25), vary=.3); hx = [(0, -.085, 0), (0, -.080, .045), (0, -.055, .062), (0, .055, .062), (0, .080, .045), (0, .085, 0)]
    join([box(lt, .16, .52, .34, loc=(0, 0, -.175), bev=.03, seg=4), tube(m["dark"], hx, .014, n=10)] + [box(m["dark"], .168, .035, .348, loc=(0, y, -.175), bev=.008) for y in (-.16, .16)] + [box(m["brass"], .175, .05, .04, loc=(0, y, -.07)) for y in (-.16, .16)]).parent = cs; return cs
def beret(m):
    e = anim(empty()); fe = mat("hatberet2", (.03, .09, .34), .75, sheen=.45, bump=(150, .3), vary=.25, vscale=5); join([ball(fe, 1, None, (0, 0, .045), None, (.30, .30, .050), n=48, fn=lambda p: p * (1 + .06 * noise.noise(p * 3))), tube(fe, [(-.20, .10, .080), (-.22, .11, .11)], .012)]).parent = e; return e
def apple(m, r=.05, hole=None, bite=None, n=48, bad=.42):
    """Apple centred at the origin. hole: direction of a worm tunnel. bite: list of directions that are eaten."""
    e = anim(empty()); sk = mat("appleskin", (.50, .030, .018), .22, coat=.7, vary=.9, vscale=2.2 / (r / .5) if r > .2 else 16, col2=(.52, .30, .04), bump=(9 / r, .03)); fl = mat("appleflesh", (.80, .68, .38), .5, bump=(160, .3)); br = mat("applebad", (.115, .048, .018), .6, coat=.2); H = Vector(hole).normalized() if hole else None; B = [(Vector(b).normalized() * 1.02, .52) for b in bite or ()]; tag = {}; soft = []
    if not sk.get("bad"):   # soft brown bruises painted by a vertex value
        sk["bad"] = 1; nt = sk.node_tree; I = nt.nodes["Principled BSDF"].inputs["Base Color"]; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "bruise"; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; nt.links.new(I.links[0].from_socket, x.inputs[6]); x.inputs[7].default_value = (.115, .048, .018, 1); nt.links.new(at.outputs["Fac"], x.inputs[0]); nt.links.new(x.outputs[2], I)
    def f(p):
        d = p.normalized(); a = math.acos(clamp(d.z, -1, 1)); b = pi - a; az = math.atan2(d.y, d.x); R = 1 - .42 * math.exp(-(a / .34) ** 2) - .24 * math.exp(-(b / .30) ** 2) + .035 * math.sin(az * 5) * ss(1.6, 2.7, a) + .05 * ss(2.2, .7, a); q = d * R; q.z *= .93; k = 0
        if H is not None:
            an = math.acos(clamp(d.dot(H), -1, 1))
            if an < .155: q = H * (q.length * .28) + (q - H * q.dot(H)) * 1.0; k = 2
            elif an < .215: k = 2; q = q * (1 + .015)
        for c, rb in B:
            if (q - c).length < rb:   # push the surface to the far side of the bite
                h = d.dot(c); s = h - math.sqrt(max(0, h * h - c.length_squared + rb * rb)); q = d * max(.30, s); k = 1
        tag[len(tag)] = k; soft.append(ss(bad - .07, bad + .05, noise.noise(d * 2.6 + Vector((3.3, 1, 2))) + .10 * noise.noise(d * 11))); return q * r
    v, fc = sph(1, n * 2, n + 8, f); o = mesh("apple", v, fc, sk, True, e); [o.data.materials.append(x) for x in (fl, br, br)]; o.data.attributes.new("bruise", "FLOAT", "POINT").data.foreach_set("value", soft)
    for p in o.data.polygons: T = [tag[i] for i in p.vertices]; p.material_index = max(set(T), key=T.count) if len(T) == 4 else 0
    tube(m["dark"], [(0, 0, r * .50), (r * .04, 0, r * .85), (r * .14, 0, r * 1.18)], r * .05, e, n=8, taper=lambda k: .8 + .5 * k)
    patch(m["tree"], lambda u, v: Vector((r * (.10 + .62 * u), r * .30 * (v - .5) * math.sin(u * pi) ** .7, r * (1.02 + .22 * math.sin(u * 2.4) - .10 * abs(v - .5)))), 12, 7, e, .003 * r / .05); return e
def core(m, r=.05):
    """Apple core lying along Y (rolls when it turns about Y)."""
    e = anim(empty()); fl = mat("appleflesh", (.80, .68, .38), .5, bump=(160, .3)); sk = mat("appleskin", (.50, .030, .018), .22, coat=.7, vary=.9, vscale=16, col2=(.52, .30, .04), bump=(180, .03)); W = lambda p, a: Vector((p.x * (1 + .10 * math.sin(a * 5 + p.z * 60)), p.y * (1 + .10 * math.sin(a * 5 + p.z * 60)), p.z)); Q = (-pi / 2, 0, 0)
    join([lathe(smoothprof([(r * .62, -r * .72), (r * .40, -r * .42), (r * .34, 0), (r * .42, r * .42), (r * .66, r * .72)], 5), fl, 32, rot=Q, fn=W), lathe(smoothprof([(r * .20, -r * .92), (r * .55, -r * .98), (r * .80, -r * .82), (r * .62, -r * .70)], 4), sk, 32, rot=Q), lathe(smoothprof([(r * .64, r * .70), (r * .86, r * .84), (r * .62, r * 1.02), (r * .16, r * .84)], 4), sk, 32, rot=Q), tube(m["dark"], [(0, r * .8, 0), (0, r * 1.2, r * .04), (0, r * 1.5, r * .16)], r * .05, n=8)] + [ball(m["ink"], 1, None, (r * .36 * math.cos(a), 0, r * .36 * math.sin(a)), None, (r * .05, r * .10, r * .05), n=8) for a in (1.4, 2.0, 5)]).parent = e; return e
def snail(m, num="36"):
    e = anim(empty()); bd = mat("snailb", (.42, .30, .17), .35, coat=.6, bump=(60, .3)); sh = mat("snails", (.40, .17, .06), .3, coat=.6, vary=.7, vscale=30, col2=(.70, .48, .24)); body = anim(empty(e)); L = [tube(bd, smoothprof([(-.17, 0, .012), (-.10, 0, .020), (.0, 0, .024), (.09, 0, .030), (.135, 0, .062), (.150, 0, .095)], 5), .026, n=14, taper=lambda k: .25 + 1.0 * ss(0, .35, k) - .22 * ss(.7, 1, k)), ball(bd, .026, None, (.155, 0, .102), n=16)]; join(L).parent = body
    P = [(( .012 + .0112 * a) * math.cos(a + 2.6), 0, (.012 + .0112 * a) * math.sin(a + 2.6)) for a in np.linspace(0, 4.4 * pi / 2.2, 46)]; g = join([tube(sh, P, .034, n=16, taper=lambda k: .35 + .75 * k), ball(sh, 1, None, (0, 0, 0), None, (.050, .030, .050), n=18)]); g.parent = e; g.location = (-.035, 0, .112)
    H = []
    for s in (-1, 1): h = anim(empty(e, (.160, s * .012, .118))); tube(bd, [(0, 0, 0), (.012, s * .010, .045)], .0058, h, n=8); ball(mat("bulbw", (.9, .88, .8), .2, coat=1), .0125, h, (.013, s * .011, .052), n=14); ball(m["black"], .0068, h, (.0215, s * .012 - .002, .0535), n=10); H.append(h)
    b = empty(e, (-.035, -.060, .118)); box(m["cream"], .075, .004, .056, b, (0, 0, 0), bev=.001); text(num, m["ink"], .050, b, (0, -.003, 0), (pi / 2, 0, 0), "rye.ttf", .0004); return e, H
def trousers(ch):
    """Long trouser legs over Felix's bare legs, until somebody cuts them. Returns {side: (upper, lower)}."""
    D = {}
    for k, (th, sh, ft, _) in ch.legs.items():
        u = anim(empty(th)); lathe(smoothprof([(.090, -.262), (.100, -.255), (.104, -.12), (.108, -.02), (.100, .05), (.06, .085)], 4), ch.pant, 32, parent=u, fn=lambda p, a: Vector((p.x * (1 + .025 * math.sin(a * 5 + p.z * 40)), p.y * (1 + .025 * math.sin(a * 5 + p.z * 40)), p.z)))
        l = anim(empty(sh)); join([lathe(smoothprof([(.080, -.225), (.090, -.222), (.092, -.12), (.096, .0), (.090, .03)], 4), ch.pant, 32, cap=False, fn=lambda p, a: Vector((p.x * (1 + .03 * math.sin(a * 6 + p.z * 50)), p.y * (1 + .03 * math.sin(a * 6 + p.z * 50)), p.z))), ball(ch.pant, .097, None, (0, 0, .0), n=20)]).parent = l; D[k] = (u, l)
    return D
def orchard(m, excl=None, near=True):
    """Apple orchard at golden hour. Flat grass near the origin, dirt race track along X at y 4.2..6.4."""
    S = Vector((.62, .80, .34)); sky(S, hor=(1.0, .66, .30), mid=(.62, .60, .56), top=(.16, .30, .50), glow=(1, .58, .18), cloud=(1, .80, .55), amt=.8, strength=.75); sun(S, 9, (1, .66, .30)); ground(m["grass"], 60, 50, (0, 14, 0), .05, 130, lambda x, y: .16 * ss(9, 20, y) + .12 * noise.noise(Vector((x * .15, y * .15, 2))) * ss(7, 14, y), 3.2)
    mesh("ground_track", [(-30, 4.2, .035), (30, 4.2, .035), (30, 6.4, .035), (-30, 6.4, .035)], [(0, 1, 2, 3)], m["dirt"], False)
    ar = mat("appler", (.50, .035, .02), .3, coat=.5, vary=.6, vscale=9, col2=(.50, .28, .04)); rs = random.Random(12)
    for i, (x, y, h) in enumerate(((-3.6, 2.7, 4.6), (3.9, 2.9, 4.8), (-7.6, 3.0, 5), (8.2, 3.0, 5), (-5.6, 7.8, 5), (-1.6, 7.9, 4.8), (2.4, 8.0, 5.1), (6.4, 7.8, 4.7), (-9.8, 8.2, 5), (10.4, 8.4, 5), (-3.7, 11.5, 5), (.6, 11.6, 5), (4.6, 11.8, 5), (-8, 12, 5), (9, 12, 5))): orch_tree(m, x, y, h, i, ar, rs)
    for sd in (4.05, 6.55):
        for i in range(12): box(m["white"], .05, .05, .62, loc=(-11 + i * 2, sd, .31), bev=.006)
        for i in range(11): tube(m["cream"], [(-11 + i * 2 + 2 * k, sd, .58 - .16 * 4 * k * (1 - k)) for k in np.linspace(0, 1, 9)], .010, n=5)
    if near: blades(m["grass"], 9000, (-4.5, 4.5, -2.6, 4.0), (.06, .20), 3, .010, excl); blades(m["straw"], 1600, (-4.5, 4.5, -2.4, 4.0), (.08, .24), 9, .007, excl)
    for i in range(26):
        x, y = rs.uniform(-4, 4), rs.uniform(.9, 3.8)
        if not (excl and excl(x, y)): ball(ar, .048, None, (x, y, .042), n=14)
def orch_tree(m, x, y, h, i, ar, rs):
    tree(m, (x, y, 0), h, i, n=2000); th = h * .34; L = []
    for j in range(16): a = rs.uniform(0, 6.3); q = h * rs.uniform(.20, .31); L.append(ball(ar, .060, None, (x + q * math.cos(a), y + q * math.sin(a), th * 1.35 + h * rs.uniform(.02, .30)), n=10))
    join(L)
def run_by(ch, t, x0, y, f=2.0, st=.28, ph=0., d=1, **k):
    """Run along the track: d=1 to the right (+X), -1 to the left."""
    g, v = gait(ch, t, f=f, st=st, lift=.14, ph=ph); ch.pose(loc=(x0 + d * v * t, y, .04), rz=d * pi / 2, **g, **k)

def s501():
    m = M(); set_desk(m, 1.05); cam = Cam(45, 4); a = dossier(m, "sullivan", "JAMES\nSULLIVAN", 2); st = stamp("NO POISON", parent=a, loc=(.03, -.12, .026), size=.13); b = dossier(m, "felix", "FELIX\nCARVAJAL", 3); own("fileA", a); own("fileB", b); lt = letter(m); own("letter", lt); pc = anim(empty()); box(m["cream"], .50, .345, .006, pc, (0, 0, .003), bev=.001); picture(ASSET + "cuba-postcard.jpg", .49, .335, pc, (0, 0, .0072)); own("postcard", pc); matte()
    def f(t):
        slide(a, t, .28, (-.42, -.02, .0), (-1.17, .06, .0), .05, .14, .5) if t > .28 else slide(a, t, 9, (-.42, -.02, 0), (0, 0, 0), .05, 0)
        deskdrop(b, t, .10, .08, .0, -.04, .0, .34); slide(pc, t, 3.35, (1.75, -1.35, .003), (.90, .08, .003), 1.6, .10, .55); slide(lt, t, 3.95, (1.5, -1.6, .010), (.80, -.27, .010), -1.5, -.16, .55)
        k = ss(.6, 2.9, t); q = ss(3.2, 4.4, t); c = vl((.0, -1.05, 2.55), (-.12, -.42, 1.02), k); g = vl((.05, -.02, 0), (-.10, .035, 0), k); cam.at(vl(c, (.42, -.62, 1.36), q), vl(g, (.46, .01, 0), q), t=t)
    return f

def die(m, s=.052):
    e = anim(empty()); iv = mat("ivory", (.82, .78, .66), .3, coat=.5); L = [box(iv, s, s, s, bev=.007, seg=3)]; o = s * .27; h = s * .5; P = {(0, 0, 1): [(0, 0)], (0, 0, -1): [(a, b) for a in (-o, o) for b in (-o, 0, o)], (1, 0, 0): [(-o, -o), (o, o)], (-1, 0, 0): [(-o, -o), (o, o), (-o, o), (o, -o), (0, 0)], (0, -1, 0): [(-o, -o), (0, 0), (o, o)], (0, 1, 0): [(-o, -o), (o, o), (-o, o), (o, -o)]}
    for n, pts in P.items():
        n = Vector(n); u = n.orthogonal().normalized(); w = n.cross(u); L += [ball(m["ink"], s * (.085 if len(pts) > 1 else .13), None, n * (h - s * .045) + u * a + w * b, n=10) for a, b in pts]
    join(L).parent = e; return e
def s502():
    m = M(); world((.10, .065, .04), .5); cam = Cam(46, 3.0); fx = Char(**FELIX); trousers(fx); a = Char(**SHARP1); b = Char(**SHARP2); own("felix", fx.root); own("sharpA", a.root); own("sharpB", b.root); BY, TZ = -.74, .76
    L = [box(m["dark"], .34, 7, .05, loc=(-3.4 + i * .345, 0, -.025), bev=.006) for i in range(21)]; join(L); L = [box(m["wood"], .30, .06, 3.2, loc=(-3.6 + i * .305, 1.9, 1.6), bev=.008) for i in range(25)]; join(L)
    for z in (1.42, 1.92): box(m["woodx"], 3.0, .24, .04, loc=(.0, 1.74, z), bev=.006)
    rs = random.Random(2); bc = [(.05, .12, .05), (.16, .05, .015), (.10, .10, .12), (.20, .12, .02)]
    for z in (1.44, 1.94):
        for i in range(15): r = rs.uniform(.035, .055); h = rs.uniform(.20, .32); lathe(smoothprof([(r * .9, 0), (r, .01), (r, h * .55), (r * .4, h * .75), (r * .35, h)], 4), mat("bot%d" % (i % 4), bc[i % 4], .08, coat=1, spec=.9), 18, loc=(-1.36 + i * .195, 1.73, z + .002))
    bl = join([lathe(smoothprof([(.27, 0), (.33, .16), (.35, .36), (.33, .56), (.28, .70)], 5), m["woodx"], 40), lathe([(.40, .70), (.42, .71), (.42, .75), (.41, TZ), (.001, TZ)], m["wood"], 48)] + [lathe([(r - .004, z - .025), (r + .008, z - .022), (r + .008, z + .022), (r - .004, z + .025)], m["iron"], 40, cap=False) for r, z in ((.318, .11), (.347, .28), (.345, .44), (.312, .61))]); bl.location = (0, BY, 0); own("barrel", bl)
    lp = empty(None, (0, BY + .15, 2.28)); join([lathe([(.02, .16), (.05, .14), (.24, .0), (.235, -.006)], m["iron"], 32, cap=False), rod(m["black"], (0, 0, .15), (0, 0, 1.4), .008), ball(m["bulb"], .055, None, (0, 0, .02), n=16)]).parent = lp
    light("SPOT", (0, BY + .10, 2.20), 150, (1, .66, .34), .10, target=(0, BY + .12, 0), spread=2.5); light("AREA", (0, -3.0, 1.7), 34, (1, .74, .50), 1.6, target=(0, 0, 1.1)); light("AREA", (-2.8, -.6, 2.2), 24, (.42, .56, 1), 1.2, target=(-.3, 0, 1.2)); light("AREA", (0, .9, 2.6), 24, (1, .62, .30), 1.4, target=(0, 1.8, 1.5))
    D = [die(m), die(m)]; [own("die%d" % i, d) for i, d in enumerate(D)]; cn = []
    for i, (n, dx, dy) in enumerate(((5, 0, 0), (3, .062, .010), (4, .020, -.060))): e = anim(empty()); join([cyl(m["gold"], .027, .0085, loc=(.003 * math.sin(j * 2.1), .003 * math.cos(j * 1.7), j * .0092), n=20, bev=.002) for j in range(n)]).parent = e; own("coins", e); cn.append((e, dx, dy))
    rk = anim(empty()); join([rod(m["wood"], (0, 0, 0), (0, 0, .52), .0095, 12), box(m["dark"], .020, .16, .030, loc=(.0, 0, .0), rot=(0, 0, 0), bev=.004)]).parent = rk; own("rake", rk)   # croupier rake
    def f(t):
        for i, d in enumerate(D):
            k = clamp((t + .30) / (1.02 + .14 * i)); s = 1 - (1 - k) ** 2; q = 1 - k; d.location = (lerp(.12 - .02 * i, (-.045, .075)[i], s), lerp(-.42, BY + (-.17, -.10)[i], s), TZ + .0265 + .023 * min(1, q * 9) + .20 * q * abs(math.cos(k * pi * 2.6)) * (k < 1)); d.rotation_euler = (q * 13 + 0, q * 9 * (1 if i else -1), (.3, -.5)[i] + q * 7)
        lose = ss(1.0, 1.35, t); g = ss(1.35, 2.35, t); rch = ss(.75, 1.25, t); br = lambda p: math.sin(t * 2.6 + p)
        fx.pose(loc=(0, .05, 0), lean=(.10 - .12 * lose, .015 * br(0), 0), head=(lerp(.12, .24, lose) - .10 * g, .10 * g, .05 * br(1) - .28 * g), look=(lerp(0, -.25, g), lerp(-.40, -.30, lose)), lid=max(.0 + .30 * g, blink(t, 1.6, .1)), brow=lerp(.7, .95, lose), brang=lerp(.0, -.62, lose), mouth="grin" if t < 1.0 else ("o" if t < 1.55 else "frown"), mo=1. if t < 1 else 1.15, L=vl((.33, -.24, .26 + .02 * br(0)), (.36, -.05, .02), g), R=vl((-.30, -.34, .20), (-.36, -.05, .02), lose), hz=-.012 - .03 * g)
        a.pose(loc=(-.80, BY + .12, 0), rz=1.10, lean=(.14 + .06 * rch * (1 - g), 0, 0), head=(.10, .06 * br(2), -.12), look=(-.12 + .30 * g, -.30 * (1 - g)), lid=max(.38, blink(t, 2.1, .7)), brow=.1, brow2=.9, brang=.18, mouth="grin" if t > 1.0 else "smile", mo=.9, R=(-.36, -.06, .02), hz=-.012)
        b.pose(loc=(.92, BY + .14, 0), rz=-1.02, lean=(.08 + .02 * br(3), 0, 0), head=(.12 - .16 * lose, .05 * br(4) + .10 * lose, .10), look=(.05, -.32 * (1 - lose)), lid=max(.25 + .3 * lose, blink(t, 1.9)), brow=.2, brang=.2, mouth="smile" if t < 1.1 else "open", mo=.6 + .3 * abs(math.sin(t * 11)), L=(.46, -.10, .10), R=(-.46, -.10, .10), pL=(1, .1, -.2), pR=(-1, .1, -.2), hz=-.012 + .010 * abs(math.sin(t * 11)) * lose)
        c0 = Vector((-.02, BY + .135, TZ)); c1 = Vector((-.285, BY + .10, TZ)); c = c0.lerp(c1, g); [setattr(e, "location", c + Vector((dx, dy, .0005))) for e, dx, dy in cn]
        T_ = c + Vector((.112, -.015, .020)); T_ = (T_ + Vector((-.36, .0, .15))).lerp(T_ + Vector((0, 0, .08 * (1 - ss(.75, 1, rch)))), ss(.0, .8, rch)); ph = lerp(.55, 1.0, g) + .72 * (1 - rch); dr_ = Vector((-math.cos(ph), .10, math.sin(ph))).normalized(); X_ = Vector((0, 1, 0)).cross(dr_).normalized(); matq(rk, X_, dr_.cross(X_), dr_); rk.location = T_; grasp(a, "L", T_ + dr_ * .40, dr_, (.35, -.25, -1), .019, pole=(.2, .7, -.5))
        k = ss(0, 2.8, t); cam.at(vl((.42, -3.55, 1.70), (.12, -3.10, 1.58), k), vl((0, BY + .3, 1.12), (0, -.2, 1.16), k), (0, BY, .9) if t < .9 else (0, -.2, 1.25), t=t)
    return f

def s503():
    m = M(); set_road(m); cam = Cam(44, 3.4); fx = Char(**FELIX); trousers(fx); own("felix", fx.root); thumb_hand(fx, "L"); cs = suitcase(m); own("suitcase", cs); wl = light("AREA", (0, 0, 0), 120, (1, .85, .68), 2.0); cr = own("cart", anim(empty())); Z = .82
    L = [box(m["woodx"], .235, 2.5, .05, loc=(-.60 + i * .24, 0, Z - .025), bev=.008) for i in range(6)] + [box(m["wood"], 1.5, .09, .10, loc=(0, y, Z - .10)) for y in (-1.1, 0, 1.1)] + [box(m["wood"], .07, .07, .62, loc=(sd * .70, y, Z + .24)) for sd in (-1, 1) for y in (-1.15, -.4, .4, 1.15)] + [box(m["wood"], .035, 2.42, .11, loc=(sd * .72, 0, Z + .18 + .24 * k)) for sd in (-1, 1) for k in (0, 1)] + [rod(m["iron"], (-.95, .15, .54), (.95, .15, .54), .035)]; join(L).parent = cr
    hy = mat("hay", (.52, .37, .11), .9, vary=.7, vscale=6, col2=(.66, .50, .20), bump=(40, .8)); rs = random.Random(5); hf = lambda p: (lambda q: Vector((q.x, q.y, max(q.z, .004))))(p * (1 + .12 * noise.noise(p * 2.5))); v, fc = [], []
    for i in range(5200):   # loose straw over the heap
        d = Vector((rs.gauss(0, 1), rs.gauss(0, 1), abs(rs.gauss(0, 1)))).normalized(); p = Vector((d.x * .62, .36 + d.y * .80, Z + .02 + d.z * 1.02)); 
        if p.y < -.36: continue
        u = Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, .7))).normalized() * rs.uniform(.05, .13); w = u.cross(d).normalized() * .0045; q = d * rs.uniform(.0, .06); k = len(v); v += [p - u + q - w, p + u + q - w, p + u + q + w, p - u + q + w]; fc.append((k, k + 1, k + 2, k + 3))
    mesh("strawheap", v, fc, m["straw"], False, cr); ball(hy, 1, cr, (0, .36, Z + .02), None, (.60, .72, 1.0), n=40, fn=hf)
    W = []
    for sd in (-1, 1): e = anim(wheel(m, .50, .09)); e.parent = cr; e.location = (sd * .90, .15, .54); W.append(e)
    rs2 = random.Random(9); D = puffset((0, -4, 1.4), [(rs2.choice((-1, 1)) * rs2.uniform(.75, 1.5), rs2.uniform(-1.3, .3), rs2.uniform(.05, .35), rs2.uniform(.25, .5)) for _ in range(16)], (.86, .62, .38), .40)
    def f(t):
        v_ = 1.55; y = 2.2 + v_ * t; j = .010 * nz(t * 6, 3) + .012 * abs(math.sin(t * 7)); cr.location = (0, y, j + .02); cr.rotation_euler = (0, .012 * math.sin(t * 5), 0); [setattr(w, "rotation_euler", (-v_ * t / .55, 0, 0)) for w in W]
        hp = Vector((.24, y - 1.10, Z + j + .02)); s = fx.root.scale.x; th = ss(.35, .7, t); wv = math.sin(t * 4.2)
        fx.pose(loc=hp + Vector((0, 0, .178 - fx.hipz * s)), rz=-.08, lean=(-.05 + .02 * wv, .03 * math.sin(t * 5), 0), head=(-.04, .10 * math.sin(t * 2.1), .08 + .12 * math.sin(t * 1.3)), look=(.12 * math.sin(t * 1.7), .04), lid=blink(t, 1.8), brow=.55, brang=-.05, mouth="grin", mo=.9, fL=(.13, -.36 - .06 * math.sin(t * 4), .27, -.15), fR=(-.13, -.36 + .06 * math.sin(t * 4), .27, -.15), R=(-.36, -.02, .10), pR=(-1, .3, 0))
        w = Vector((.66, y - 1.34, Z + .52 + .02 * wv + j)); thumb_up(fx, "L", w, (.75, -.65, .05), (.22 * wv - .10, -.05, 1), pole=(.6, .3, -.8))
        cs.location = (-.42, y - .88, Z + j + .3725); cs.rotation_euler = (0, 0, pi / 2 - .1); 
        for i, (o, h, r) in enumerate(D): p = (t * .9 + i * .37) % 1; o.location = (h.x * (1 + .3 * p), y + h.y - 1.5 * p, h.z + .25 * p); q = r * math.sin(p * pi) * 1.2 + 1e-3; o.scale = (q * 1.35, q, 1)
        wl.location = (-1.8, y - 4.2, 2.6); wl.rotation_euler = (1.15, 0, -.4); k = ss(0, 3.6, t); cam.at(vl((-.95, y - 4.0, 1.35), (.30, y - 3.35, 1.42), k), vl((0, y - .8, 1.18), (.10, y - .9, 1.25), k), (.24, y - 1.1, 1.4), t=t, shake=.004)
    return f

def shears(m):
    """Giant shears. Local frame: +X from the handles to the tips, blades open along Y. Returns (empty, [two halves])."""
    e = anim(empty()); H = []; st = mat("blade", (.62, .64, .67), .22, 1)
    for s in (-1, 1):
        h = anim(empty(e, (0, 0, s * .006))); y0, y1 = 0, s * .052; pr_ = [(-.04, -s * .02), (.44, 0), (.40, s * .026), (.10, y1), (-.04, s * .035)]; n = 5; V = [(x, y, z) for z in (-.005, .005) for x, y in pr_]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        mesh("blade", V, F, st, False, h); tube(m["red"], [(-.02, -s * .005, 0), (-.20, -s * .012, 0), (-.40, -s * .040, 0), (-.68, -s * .058, 0)], .021, h, n=12); H.append(h)
    cyl(m["brass"], .022, .034, e, (0, 0, -.017)); return e, H
def s504():
    m = M(); set_stadium(m, people=False, sign="START"); light_warm((.3, 0, 1.), 1.1); cam = Cam(42, 3.6); fx = Char(**FELIX); T = trousers(fx); own("felix", fx.root); of = Char(**OFFI); own("official", of.root); sh, H = shears(m); own("shears", sh)
    r1 = Char(**RUN5); r2 = Char(**RUNA); own("r1", r1.root); own("r2", r2.root); C1, C2, GX = 1.02, 1.62, .60
    def f(t):
        snip = ss(C1 - .16, C1, t) - ss(C1 + .10, C1 + .32, t); back = ss(C1 + .28, C1 + .75, t); shock = ss(C1, C1 + .15, t); lk = ss(.10, .45, t); br = math.sin(t * 3)
        fx.pose(loc=(0, 0, .0), rz=.20, lean=(.02 - .06 * shock, .015 * br, 0), head=(.14 * lk + .10 * ss(C2, C2 + .2, t), .05 * br, .30 * lk - .30 * ss(C2, C2 + .15, t)), look=(.25 * lk - .35 * ss(C2, C2 + .15, t), -.42 * lk), lid=max(0, blink(t, 2.2, .3)), brow=.35 + .6 * shock, brang=-.25 - .2 * shock, mouth="flat" if t < C1 - .3 else ("o" if t < 2.1 else "smile"), mo=1.2, fL=(.15, 0, 0), fR=(-.15, .0, 0), L=vl((.34, -.10, .05), (.42, -.10, .36), shock), R=vl((-.34, -.10, .05), (-.42, -.10, .36), shock), hz=-.010 + .018 * math.sin(clamp((t - C1) / .25) * pi))
        for k, c in (("L", C1), ("R", C2)):
            u, l = T[k]; q = clamp((t - c) / .26) ** 2; bn = .06 * math.sin(clamp((t - c - .26) / .18) * pi) if t > c + .26 else 0; u.scale = (1,) * 3 if t < c else (0,) * 3; l.location = (0, 0, -.135 * q); l.scale = (1 + .16 * q, 1 + .16 * q, 1 - (.58 - bn) * q)
        a = Vector((-.88, 0, -.475)).normalized(); Y = Vector((0, 1, 0)); leg = Vector((.135, -.02, .36)); pv = leg - a * .365 + Vector((.20, 0, .0)) * back - a * .05 * (1 - ss(.0, .4, t)); matq(sh, a, Y, a.cross(Y)); sh.location = pv; ang = lerp(.44, .315, snip) if t < C1 + .4 else lerp(.44, .36, ss(C1 + .7, C1 + .95, t)); [setattr(h, "rotation_euler", (0, 0, s * ang)) for h, s in zip(H, (-1, 1))]
        of.pose(loc=(1.30 + .20 * back, 0, 0), rz=-pi / 2, lean=(.34 - .03 * back, .02 * br, 0), head=(.20 - .15 * back, .0, -.10 - .25 * back), look=(-.10, -.35 * (1 - back)), lid=max(.25, blink(t, 1.9)), brow=-.2 + .8 * back, brang=.25 * (1 - back), mouth="flat" if t < C1 + .2 else "grin", mo=.8, fL=(.17, .02, 0), fR=(-.17, .04, 0), hz=-.02)
        P = wmat(sh)
        for i, (sd, S) in enumerate(((1, "R"), (-1, "L"))):  # half with s=-1 has its handle at +Y
            h = H[i]; Mh = P @ Matrix.LocRotScale(h.location, h.rotation_euler, (1, 1, 1)); c = Mh @ Vector((-GX, (-.050 if i else .050), 0)); ax = Mh.to_3x3() @ Vector((1, 0, 0)); grasp(of, S, c, ax, (0, -sd, -.55), .027, pole=(-sd, .1, .0))
        r1.pose(loc=(-1.5, 2.1, .0), rz=.35, lean=(.02, .03 * math.sin(t * 2), 0), head=(.10, 0, .30), look=(.35, -.15), brow=.5, mouth="smile" if t < C1 else "open", mo=.8, lid=blink(t, 2.4), L=(.37, -.05, .03), R=(-.37, -.05, .03)); r2.pose(loc=(-2.6, 2.4, .0), rz=.4, lean=(.02, .03 * math.sin(t * 2 + 1), 0), head=(.10, 0, .35), look=(.35, -.15), brow=.6, mouth="flat" if t < C1 else "grin", lid=blink(t, 2.0, 1), L=(.33, -.05, .03), R=(-.33, -.05, .03))
        k = ss(.1, 2.5, t); cam.at(vl((-.55, -2.75, .72), (-.30, -2.85, .92), k), vl((.42, 0, .74), (.36, 0, .88), k), (0, -.1, .8), t=t)
    return f

def s505():
    m = M(); CUT = 5.05; orchard(m, lambda x, y: (abs(x) < .34 and -.85 < y < .35)); light("AREA", (-2.6, -4.0, 2.4), 95, (1, .80, .56), 2.6, target=(0, .5, 1.)); cam = Cam(44, 2.8); fx = Char(**FELIX); own("felix", fx.root); ar = MATS["appler"]
    for i, (x, y, h) in enumerate(((-1.55, 1.75, 4.4), (1.75, 1.95, 4.6))): own("tree%d" % i, tree(m, (x, y, 0), h, 20 + i, n=2200)); orch_a(m, x, y, h, ar, i)
    fg = own("treeF", tree(m, (-1.05, -2.35, 0), 5.0, 31, n=1500)); ap = apple(m, .062); own("apple", ap); ap.location = (.03, -.74, .055); ap.rotation_euler = (.3, .2, 0); fa = light("AREA", (2.4, -1.5, 1.9), 50, (1, .82, .60), 1.4, target=(.2, .75, 1.)); glo = light("POINT", (.03, -.80, .20), 0, (1, .55, .16), .05); bl2 = blades(m["grass"], 520, (-.55, .60, -1.32, -.88), (.10, .24), 17, .011); wl = light("AREA", (.5, -2.4, .9), 0, (1, .78, .52), 1.0, target=(0, -.2, .6)); rim = light("AREA", (1.6, 1.4, 1.6), 0, (1, .60, .25), .8, target=(0, 0, .6))
    def f(t):
        if t < CUT:
            glo.data.energy = wl.data.energy = rim.data.energy = 0; fa.data.energy = 50; fg.location = (-.30, -1.45, 0); bl2.location = (0, -40, 0); k, v = gait(fx, t, f=.80, st=.19, lift=.17, run=False, arms=False, lean=.20); x = -1.75 + v * t; tw = .5 + .5 * math.sin(t * 5); lk = kf(t, (0, -.15), (1.1, -.15), (1.45, .50), (2.2, .50), (2.6, -.70), (3.3, -.70), (3.8, -.15), (5, -.30)); k["hz"] = -.075 + .02 * math.sin(4 * pi * .8 * t)
            fx.pose(loc=(x, .75, 0), rz=pi / 2 - .22, head=(-.10, .04 * math.sin(t * 3), lk), look=(lk * .35, .0), lid=max(.05, blink(t, 1.7)), brow=.45, brow2=.75, brang=.05, mouth="flat" if t < 3.4 else "o", mo=.7, L=(.24, -.33, .34 + .025 * tw), R=(-.24, -.35, .36 - .025 * tw), pL=(1, .1, -.6), pR=(-1, .1, -.6), **k); palm(fx, "L", wmat(fx.tor) @ Vector((.22, -.33, .33 + .03 * tw)), wmat(fx.root).to_3x3() @ Vector((.1, -.5, .75)), wmat(fx.root).to_3x3() @ Vector((0, -1, -.3)), pole=(.2, -.6, -1)); palm(fx, "R", wmat(fx.tor) @ Vector((-.22, -.35, .36 - .03 * tw)), wmat(fx.root).to_3x3() @ Vector((-.1, -.5, .75)), wmat(fx.root).to_3x3() @ Vector((0, -1, -.3)), pole=(-.2, .6, -1))
            q = ss(0, CUT, t); cam.at(vl((1.50, -2.25, .98), (1.75, -1.55, .98), q), vl((-1.25, .75, .92), (.55, .75, .98), q), (x, .7, 1.1), t=t); return
        s = t - CUT; fg.location = (-1.05, -30, 0); bl2.location = (0, 0, 0); r = ss(.4, 3.4, s); wg = math.sin(s * 7) * (1 - r * .6); glo.data.energy = 3.2 + 1.0 * math.sin(s * 3); wl.data.energy = 12; rim.data.energy = 30; fa.data.energy = 0
        fx.pose(loc=(0, .16, 0), rz=.0, lean=(.86 + .10 * r, .02 * math.sin(s), 0), hz=-.27 - .04 * r, hy=.10, head=(-.66 - .08 * r, .05 * math.sin(s * 1.3), .04 * math.sin(s * .9)), look=(0, -.30), lid=max(.0, blink(s, 1.9, 0)), brow=.8, brang=-.08, mouth="o", mo=.6 + .6 * r, fL=(.24, .10, 0), fR=(-.24, .16, 0), L=(.40, .02, .20), pL=(1, .3, 0))
        w = Vector(vl((-.17, -.50, .50), (-.075, -.635, .275), r)) + Vector((.008 * wg, 0, .012 * wg)); palm(fx, "R", w, vl((.1, -.9, .25), (.22, -.62, -.72), r), (.1, -.35, -1), pole=(-1, .2, .3))
        cam.at(vl((.42, -2.25, .42), (.22, -1.92, .36), ss(0, 3.85, s)), vl((0, -.3, .60), (.0, -.42, .50), ss(0, 3.85, s)), (0, -.45, .7) if s < 1.6 else (0, -.6, .35), t=t)
    return f
def orch_a(m, x, y, h, ar, i): rs = random.Random(70 + i); th = h * .34; join([ball(ar, .060, None, (x + h * q * math.cos(a), y + h * q * math.sin(a), th * 1.35 + h * z), n=10) for q, a, z in ((rs.uniform(.20, .30), rs.uniform(0, 6.3), rs.uniform(.0, .28)) for _ in range(18))])

def s506():
    m = M(); S = Vector((-.55, .75, .55)); sky(S, hor=(1.0, .70, .34), mid=(.50, .52, .30), top=(.16, .26, .16), glow=(1, .58, .18), cloud=(1, .85, .5), amt=.6, strength=.8); sun(S, 7, (1, .70, .36)); cam = Cam(62, 5.6); cam.c.dof.use_dof = True
    ground(m["grass"], 16, 14, (0, 4, -.47), .10, 60); ex = lambda x, y: math.hypot(x, y) < .50 or (y < 0 and abs(x) < .62); blades(m["grass"], 700, (-3, 3, -1.2, 4.5), (.45, 1.25), 4, .042, ex).location = (0, 0, -.47); blades(m["straw"], 120, (-2.4, 2.4, -.9, 3), (.5, 1.2), 8, .022, ex).location = (0, 0, -.47); light("AREA", (1.8, -2.6, 1.6), 95, (1, .85, .66), 1.6, target=(0, 0, 0)); light("AREA", (-2.4, -1.6, .8), 24, (.70, .85, 1), 1.2, target=(0, 0, 0))
    for i, (x, y, r) in enumerate(((-1.9, 2.6, .42), (1.7, 3.2, .45), (2.6, 1.9, .40))): a = apple(m, r, n=24, bad=.3); a.location = (x, y, -.12); a.rotation_euler = (.5 * i, .7, i)
    HD = Vector((.30, -.86, .22)).normalized(); ap = apple(m, .5, HD, n=110, bad=.30); own("apple", ap); R = .5 * 1.0; wm = own("worm", empty()); wc = mat("wormc", (.46, .58, .16), .4, coat=.4, sss=.1); wd = mat("wormd", (.30, .42, .09), .5); N = 11; B = [anim(ball((wc, wd)[i % 2], 1, wm, n=20)) for i in range(N)]; hd = anim(empty(wm)); ball(wc, .054, hd, n=28); E = []
    for s in (-1, 1): e = anim(empty(hd, (s * .024, -.036, .030))); ball(mat("bulbw", (.9, .88, .8), .2, coat=1), .022, e, n=20); p = anim(empty(e)); ball(m["black"], .0115, p, (0, -.0135, 0), n=14); lid = anim(ball(wc, .0236, e, (0, .001, .0), n=18)); E.append((e, p, lid))
    hat = empty(hd, (0, .004, .050)); join([lathe([(.042, 0), (.044, .004), (.026, .006), (.026, .034), (.001, .035)], m["black"], 24), lathe([(.0265, .007), (.0268, .014)], m["red"], 24, cap=False)]).parent = hat; hat.rotation_euler = (-.1, .16, 0); anim(hat); mo = anim(empty(hd, (0, -.050, -.012))); tube(m["ink"], [(-.014, .003, .003), (0, 0, -.003), (.014, .003, .003)], .0025, mo, n=6)
    def f(t):
        out = kf(t, (0, -.17), (.55, -.17), (.95, .015), (1.25, .015), (1.65, .20), (2.9, .21)) ; ln = .46; no = ss(1.80, 1.95, t); sh = no * math.sin((t - 1.85) * 15) * .42 * (1 - ss(2.55, 2.75, t)); O = HD * .455
        def P(s):   # s = distance along the worm from the mouth of the tunnel
            if s <= .04: return O + HD * s
            k = s - .04; a = min(k / .13, 1.1); up = Vector((0, -.15, 1)).normalized(); return O + HD * (.04 + .13 * math.sin(a)) + up * (.13 * (1 - math.cos(a)) + max(0, k - .143) * .9) + HD * max(0, k - .143) * .45
        for i, b in enumerate(B): s = out - .036 * (i + 1); b.location = P(max(s, -.17)); q = .041 * (1 + .06 * math.sin(t * 9 - i)); b.scale = (q,) * 3 if s > -.17 else (.03,) * 3
        hd.location = P(out); hd.rotation_euler = (.10 * math.sin(t * 2.2) + .05, .08 * math.sin(t * 3), .22 + (kf(t, (.9, 0), (1.05, -.5), (1.25, .5), (1.6, 0)) if t < 1.8 else 0) + sh)
        hat.scale = (max(1e-5, spring(t - 1.48, 2.6, 7)),) * 3   # the hat pops on once it is out of the hole
        for e, p, lid in E: q = blink(t, 1.15, .25); lid.rotation_euler = (0, 0, 0); lid.scale = (1, 1, 1) if q > .5 else (1e-5,) * 3; p.rotation_euler = (.0, 0, (kf(t, (.9, 0), (1.0, -.5), (1.2, .5), (1.5, 0))))
        k = ss(0, 1.6, t); cam.at(vl((-.60, -3.55, .42), (.10, -2.35, .30), k), vl((0, 0, .04), (.13, -.25, .13), k), (.10, -.46, .10), t=t)
    return f

def s507():
    m = M(); orchard(m); light("AREA", (-1.7, -2.9, 2.1), 85, (1, .82, .60), 1.8, target=(0, 0, 1.2)); light("AREA", (2.2, -1.8, 1.4), 16, (.66, .80, 1), 1.4, target=(0, 0, 1.2)); cam = Cam(56, 2.6); fx = Char(**FELIX); own("felix", fx.root); g = tint(fx); h = Char(**HICKS); own("hicks", h.root); tr = own("tree", tree(m, (1.35, 1.5, 0), 4.6, 41, n=2200)); orch_a(m, 1.35, 1.5, 4.6, MATS["appler"], 5)
    A = [apple(m, .052, bite=b) for b in (None, [(0, .8, .45)], [(0, .8, .45), (-.42, .85, .1)])]; [own("apple", a) for a in A]
    def f(t):
        up = ss(1.45, 1.86, t) - ss(2.12, 2.36, t); glance = ss(.10, .35, t) - ss(1.25, 1.55, t); chew = (2.05 < t < 2.85); gr = ss(2.62, 3.25, t); st = 0 if t < 1.95 else 2; br = math.sin(t * 3); g(.92 * gr)
        fx.pose(loc=(0, 0, 0), rz=-.12, lean=(.02 + .02 * up + .04 * gr, .015 * br + .04 * math.sin(t * 9) * gr, 0), head=(-.02 + .10 * up - .05 * gr + .025 * math.sin(t * 24) * chew, .05 * br + .06 * gr, .12 - .62 * glance), look=(-.38 * glance + .10 * (1 - glance) * (1 - gr), -.16 * (1 - glance) * (1 - gr)), lid=max(.10 + .62 * (1 if 1.98 < t < 2.55 else 0), blink(t, 2.6, .9), .30 * glance), brow=.35 + .55 * gr, brang=.12 * glance - .60 * gr, mouth=("flat" if t < 1.45 else "open" if t < 1.98 else ("smile" if int(t * 9) % 2 else "flat") if t < 2.62 else "wavy"), mo=.85, R=(-.37, -.06, .04 + .20 * gr) if gr < .01 else vl((-.37, -.06, .04), (-.30, -.20, .10), gr), hz=-.008 + .004 * br, fL=(.13, 0, 0), fR=(-.13, .04, 0))
        HM = wmat(fx.head); mth = HM @ Vector((.035, -.40, -.165)); hold = Vector((.27, -.42, 1.02 + .008 * br)); c = hold.lerp(mth + Vector((.02, -.075, -.012)), up); ax = Vector(vl((.10, .15, 1), (-.1, .30, 1), up)).normalized(); grasp(fx, "L", c, ax, vl((-.9, -.5, 0), (-.80, .35, .35), up), .046, pole=(.9, .2, -.6), plate=True)
        fw = (mth - c); fw = (Vector((-.45, .9, 0)) if fw.length < .08 else Vector((-.45, .9, 0))); fw = (fw - ax * fw.dot(ax)).normalized()
        if t > 2.16: fw = Vector((-.55, -.85, 0)); fw = (fw - ax * fw.dot(ax)).normalized()   # show the bite
        for i, a in enumerate(A): matq(a, fw.cross(ax), fw, ax); a.location = c; a.scale = (1,) * 3 if i == st else (0,) * 3
        run_by(h, t, 2.5, 5.3, f=1.7, st=.27, d=-1, head=(-.10, .12 * math.sin(t * 5), .35), look=(.3, .1), lid=.35, brow=.5, brang=-.4, mouth="wavy")
        k = ss(1.2, 3.5, t); cam.at(vl((-.42, -2.75, 1.32), (-.10, -1.95, 1.33), k), vl((-.12, 0, 1.22), (.04, 0, 1.24), k), (0, -.25, 1.3), t=t)
    return f

def s508():
    m = M(); orchard(m, lambda x, y: (-.25 < x < 1.75 and -.36 < y < .36) or (-2.2 < x < 2.2 and -.74 < y < -.42)); light("AREA", (.2, -3.4, 2.0), 80, (1, .82, .58), 2.2, target=(.8, 0, .4)); light("AREA", (2.6, -1.8, 1.2), 14, (.66, .80, 1), 1.4, target=(.8, 0, .4)); cam = Cam(44, 4.0); fx = Char(**{**FELIX, "hat": None}); own("felix", fx.root); pv = pivot(fx); g = tint(fx); bt = beret(m); own("beret", bt); tr = own("tree", tree(m, (2.15, .75, 0), 4.8, 41, n=2400)); orch_a(m, 2.15, .75, 4.8, MATS["appler"], 5); sn, SH = snail(m); own("snail", sn)
    R = [Char(**c) for c in (RUNA, RUNB, RUNC)]; [own("run%d" % i, c.root) for i, c in enumerate(R)]; AP = [apple(m, .050, bite=[(0, -.8, .3)]) for _ in range(2)]; [own("eaten%d" % i, a) for i, a in enumerate(AP)]; AP[0].location = (.55, -.95, .045); AP[0].rotation_euler = (.5, .2, .4); AP[1].location = (-.35, -.98, .045); AP[1].rotation_euler = (1.1, 0, -.8)
    FL = -math.radians(76.3); bt.location = (1.30, 0, .006)
    def f(t):
        k = clamp((t - .05) / .85); k = k * k * (3 - 2 * k); bn = math.radians(3.0) * math.sin(clamp((t - .88) / .30) * pi) if t > .88 else 0; pv.location = (0, 0, .012); pv.rotation_euler = (lerp(-math.radians(48), FL, k) + bn, 0, -pi / 2); sl = ss(2.6, 3.7, t); br = math.sin(2 * pi * .36 * t); g(.55 * (1 - .75 * ss(2.5, 6, t))); hs = ss(.7, 1.3, t); X = ss(1.2, 1.7, t)
        fx.pose(loc=(0, -.055, 0), lean=(0, 0, 0), hz=-.008, head=(.03 * br * sl - .02, -.04, lerp(.25, .52, k) + .05 * math.sin(t * .9)), look=(.10 * (1 - sl), -.1), lid=max(lerp(.25, 1.0, sl), blink(t, 1.3)), brow=lerp(.6, .25, sl), brang=lerp(-.55, -.12, sl), mouth="wavy" if t < 1.7 else ("smile" if t < 3.7 else "o"), mo=.55 + .35 * br, squash=1 - .014 * br * sl, L=vl((.36, -.04, .05), (.20, -.315, .10), hs), R=vl((-.36, -.04, .05), (-.20, -.315, .06), hs), pL=(1, -.1, -.3), pR=(-1, -.1, -.3), fL=(.11, .0, 0), fR=(-.11, .0, 0))
        TW = wmat(fx.tor); Q = TW.to_3x3()
        for S_, sd, z in (("L", 1, .125), ("R", -1, .05)): palm(fx, S_, TW @ Vector(vl((sd * .34, -.12, .10), (sd * (.195 if sd > 0 else .235), -.312, z), hs)), Q @ Vector(vl((sd * .1, -.2, -1), (-sd, .06, -.12), hs)), Q @ Vector((0, 1, 0)), pole=tuple(Q @ Vector((sd, -.95, .1))))
        x = -.72 + .37 * t; cr = .5 + .5 * math.sin(t * 9); sn.location = (x, -.58, .004); sn.scale = (1 + .05 * cr, 1, 1 - .03 * cr); [setattr(q, "rotation_euler", (.10 * math.sin(t * 4 + i), .16 * math.sin(t * 3 + i * 2), 0)) for i, q in enumerate(SH)]
        for i, (c, t0, y, ph) in enumerate(((R[0], .9, 4.85, 0), (R[1], 1.5, 5.75, .4), (R[2], 2.5, 5.0, .7))): run_by(c, t - t0, -3.6, y, f=2.05 - .1 * i, st=.29, ph=ph, head=(-.06, .06 * math.sin(t * 6 + i), -.50 * ss(1.0, 1.6, t - t0) + .3 * ss(2.6, 3, t - t0)), look=(-.3, -.1), lid=.2, brow=.7, brang=-.3, mouth="open", mo=.8)
        q = ss(3.9, 6.6, t); c0 = vl((.25, -3.55, .88), (.55, -3.15, .78), ss(0, 3.9, t)); cam.at(vl(c0, (1.05, -2.35, .55), q), vl((.68, 0, .60), (1.28, -.15, .34), q), vl((1.1, -.1, .4), (1.3, -.45, .25), ss(5.0, 5.8, t)), t=t)
    return f

def s509():
    m = M(); set_desk(m, 1.05); cam = Cam(45, 4); b = dossier(m, "felix", "FELIX\nCARVAJAL", 3); own("file", b); st = stamp("VICTIM", parent=b, loc=(.06, -.13, .026), size=.17); lt = letter(m); own("letter", lt); pc = anim(empty()); box(m["cream"], .50, .345, .006, pc, (0, 0, .003), bev=.001); picture(ASSET + "cuba-postcard.jpg", .49, .335, pc, (0, 0, .0072)); own("postcard", pc); r = .105; co = core(m, r); own("core", co); matte(); q_ = m["dark"].node_tree.nodes["Principled BSDF"].inputs; q_["Coat Weight"].default_value = 0; q_["Roughness"].default_value = .62
    def f(t):
        sh = .012 * max(0, 1 - abs(t - 1.32) / .10); b.location = (-.12, .02 - sh * .5, 0); b.rotation_euler = (0, 0, -.04); pc.location = (.74, .16, .003); pc.rotation_euler = (0, 0, .10); lt.location = (.92, -.24, .010); lt.rotation_euler = (0, 0, -.16); st.scale = (hit(t, 1.27),) * 3
        k = clamp((t - 2.28) / 1.35); s = 1 - (1 - k) ** 2.2; wob = .20 * math.exp(-3.5 * max(0, t - 3.3)) * math.sin((t - 3.3) * 13) if t > 3.3 else 0; x = lerp(-1.75, .06, s); rr = r * .86; z = rr * 1.005 + .0005; co.location = (x, -.60 + .05 * math.sin(s * 3), z); co.rotation_euler = (0, (x - .06) / rr + wob, .10 - .25 * (1 - s))
        q = ss(1.6, 3.6, t); p = ss(0, 1.2, t); cam.at(vl(vl((.12, -.95, 1.62), (.06, -.80, 1.40), p), (.02, -1.30, .74), q), vl((.06, .02, 0), (.03, -.36, .04), q), t=t, shake=.02 * max(0, 1 - abs(t - 1.32) / .12))
    return f
G_ = ((1.0, .74, .38), 5, 40, .42)
SHOTS = {501: (164.13, 169.4, s501, {}), 502: (169.4, 172.2, s502, dict(expo=.25)), 503: (172.2, 175.8, s503, dict(expo=.25, haze=H_)), 504: (175.8, 178.4, s504, dict(expo=.3, haze=HAZE["finish"])), 505: (178.4, 187.3, s505, dict(expo=.45, haze=G_)), 506: (187.3, 190.2, s506, dict(expo=.2)), 507: (190.2, 193.8, s507, dict(expo=.5, haze=G_)), 508: (193.8, 200.8, s508, dict(expo=.45, haze=G_)), 509: (200.8, 205.22, s509, {})}
