"""Section 4: Suspect Two, the man with the notebook (119.54-164.13). Also holds the props section 5 reuses."""
from shared import *
from kit import _sethand
# ---------- extra men ----------
GARC = dict(tone=(.62, .345, .22), hair=(.030, .018, .012), eye=(.11, .065, .035), style="crop", stache="walrus", coat="run", cols=((.10, .20, .13), (.62, .58, .50)), num="12", seed=41, drunk=.22, tall=1.0,
            face=dict(w=.95, l=.12, jaw=.24, chin=.10, ridge=.08, cheek=.06), nshape="hook", nose=1.05, stub=.55, ear=1.05, hs=.82, leg=1.24, sh=1.12, es=.84, browt=1.2)
MED1 = dict(tone=(.72, .44, .31), hair=(.40, .29, .13), eye=(.12, .26, .38), style="side", stache="handlebar", coat="suit", cols=((.66, .64, .58), (.60, .58, .52)), tie=(.03, .05, .14), seed=42, drunk=.25,
            face=dict(w=1.08, l=.04, jaw=.36, chin=.08, ridge=.09, jowl=.06), nshape="broad", nose=1.05, stub=.2, hs=.84, leg=1.22, sh=1.24, es=.76, browt=1.3)
MED2 = dict(tone=(.36, .19, .105), hair=(.014, .010, .009), eye=(.10, .05, .025), style="crop", beard="goatee", stache="pencil", coat="suit", cols=((.66, .64, .58), (.60, .58, .52)), tie=(.30, .03, .03), seed=43, drunk=.05, tall=1.05,
            face=dict(w=.90, l=.16, jaw=.12, chin=.12, ridge=.07, cheek=.08), nshape="bulb", nose=.95, stub=0, hs=.80, leg=1.34, sh=1.10, es=.80, browt=1.0)
RUNA = dict(tone=(.75, .48, .36), hair=(.50, .36, .17), eye=(.10, .28, .42), style="side", stache="brush", coat="run", cols=((.12, .20, .40), (.66, .62, .54)), num="9", seed=44, drunk=.55, tall=1.02,
            face=dict(w=.92, l=.18, jaw=.12, chin=.14, ridge=.07, cheek=.12), nshape="long", nose=1.0, stub=.2, hs=.80, leg=1.36, sh=1.04, es=.80)
RUNB = dict(tone=(.34, .18, .10), hair=(.012, .010, .009), eye=(.09, .045, .02), style="crop", coat="run", cols=((.62, .44, .12), (.10, .09, .10)), num="35", seed=45, drunk=.10, tall=.97,
            face=dict(w=.98, l=.08, jaw=.22, chin=.10, ridge=.08, cheek=.05), nshape="broad", nose=.95, stub=.25, hs=.82, leg=1.28, sh=1.14, es=.86, browt=1.1)
RUNC = dict(tone=(.72, .43, .31), hair=(.42, .40, .37), eye=(.16, .20, .22), style="bald", beard="chops", stache="walrus", coat="run", cols=((.62, .58, .50), (.30, .05, .05)), num="24", seed=46, drunk=.6, blush=(.74, .17, .11), tall=.96, fat=1.15,
            face=dict(w=1.10, l=.0, jaw=.28, chin=.06, ridge=.10, jowl=.12), nshape="bulb", nose=1.1, stub=0, hs=.88, leg=1.08, sh=1.2, es=.76, browt=1.5)
# ---------- helpers ----------
def matq(o, X, Y, Z): o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((Vector(X).normalized(), Vector(Y).normalized(), Vector(Z).normalized())).transposed().to_quaternion()
def thumb_hand(ch, side):
    """Extra hand kind 'thumb': fist with the thumb sticking up."""
    hd = ch.arms[side][2]; sd = 1 if side == "L" else -1; m = ch.skin; L = [ball(m, 1, hd, (0, 0, -.035), None, (.036, .048, .05), n=16)]
    for i in range(4): y = -.036 + i * .024; pts = [(sd * .008, y, -.062), (-sd * .008, y, -.094), (-sd * .042, y, -.088), (-sd * .048, y, -.056)]; L += [tube(m, pts, .0145, hd, n=8), ball(m, .0145, hd, pts[-1], n=8)]
    pts = [(-sd * .004, -.028, -.030), (-sd * .004, -.070, -.040), (-sd * .002, -.118, -.036)]; L += [tube(m, pts, .0180, hd, n=10), ball(m, .0180, hd, pts[-1], n=10)]; ch.hands[side]["thumb"] = anim(join(L))
def thumb_up(ch, side, wrist, fwd, up=(0, 0, 1), pole=None):
    y = -Vector(up).normalized(); z = -Vector(fwd); z = (z - y * z.dot(y)).normalized(); return _sethand(ch, side, wrist, Matrix((y.cross(z), y, z)).transposed(), "thumb", pole)
def tint(ch, col=(.30, .43, .09)):
    """Returns set(k): fades the skin of this man towards a sick green."""
    S = []
    for m in {ch.skin, ch.limb}:
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; l = b.inputs["Base Color"].links
        if l: nt.links.new(l[0].from_socket, x.inputs[6])
        else: x.inputs[6].default_value = b.inputs["Base Color"].default_value
        x.inputs[7].default_value = (*col, 1); nt.links.new(x.outputs[2], b.inputs["Base Color"]); S.append(x.inputs[0])
    def f(k):
        for s in S: s.default_value = clamp(k)
    return f
def pivot(ch):
    """Parent a man to a pivot at his heels, so that he can fall and lie."""
    p = anim(empty()); ch.root.parent = p; return p
LIE = -math.radians(81.3)   # lying on the back: heels, seat and head touch the ground
def puffset(cam, pts, col=(.80, .55, .32), a=.45):
    """Dust cards that can be animated: returns [(object, home, radius)]."""
    n0 = set(bpy.data.objects); puffs(pts, cam, puff_mat(col, a)); return [(anim(o), Vector(o.location), o.scale.y) for o in bpy.data.objects if o not in n0]
def burst(P, t, life=1.6, up=.35, out=1.):
    """Puffs shoot out and settle; t from the moment of impact."""
    for i, (o, h, r) in enumerate(P):
        k = clamp(t / life); g = 0 if t <= 0 else (1 - math.exp(-6 * k)) * (1 - ss(.55, 1.0, k)); c = Vector((h.x * (.35 + .65 * out * (1 - math.exp(-4 * k))), h.y * (.35 + .65 * out * (1 - math.exp(-4 * k))), h.z + up * k)); o.location = P[0][3] + c if len(P[0]) > 3 else c; q = max(1e-3, r * g); o.scale = (q * 1.35, q, 1)
# ---------- props ----------
def notebook(m, w=.20, h=.27):
    e = anim(empty()); le = mat("nbleather", (.13, .035, .018), .5, coat=.2, bump=(60, .3)); L = [box(le, w, h, .016, bev=.005), box(m["paper"], w * .93, h * .94, .010, loc=(.002, 0, .010), bev=.002), box(mat("ribbon", (.45, .02, .03), .6), .012, h * .42, .002, loc=(w * .3, -h * .26, .0155), bev=0)]
    for i in range(6): L += [box(m["ink"], w * .52, .003, .001, loc=(w * .10, h * (.36 - i * .135), .0156), bev=0)] + [box(m["ink"], .018, .018, .0008, loc=(-w * .30, h * (.36 - i * .135), .0154), bev=0), box(m["paper"], .013, .013, .0012, loc=(-w * .30, h * (.36 - i * .135), .0155), bev=0)]
    join(L).parent = e; e["w"] = w; T = []
    for i in range(6): p = Vector((-w * .30, h * (.36 - i * .135), .0175)); o = tube(mat("tickc", (.45, .02, .02), .6), [p + Vector(q) for q in ((-.012, .002, 0), (-.003, -.010, 0), (.018, .022, 0))], .0028, e, n=6); T.append(anim(o))
    e_t[e.name] = T; return e
e_t = {}
def pencil(m):
    """Tip at the origin, runs along +Z."""
    e = anim(empty()); join([lathe([(.0008, 0), (.0030, .008)], m["ink"], 10), lathe([(.0030, .008), (.0085, .030)], mat("pwood", (.70, .48, .26), .7), 10), lathe([(.0085, .030), (.0085, .19)], mat("ppaint", (.62, .36, .03), .3, coat=.5), 10), lathe([(.009, .19), (.009, .205), (.007, .212)], m["red"], 10)]).parent = e; return e
def stopwatch(m, r=.10):
    """Lies in XY, dial towards +Z, crown at +Y. Returns (empty, hand)."""
    e = anim(empty()); f = mat("dial", (.86, .84, .78), .35, coat=.6); L = [lathe(smoothprof([(r * .55, -.020), (r * .95, -.014), (r * 1.03, 0), (r * .98, .012), (r * .90, .014)], 4), m["brass"], 40), lathe([(r * .90, .0145), (.001, .0148)], f, 40, cap=False), cyl(m["brass"], r * .13, r * .26, loc=(0, r * 1.0, 0), rot=(-pi / 2, 0, 0)), tube(m["brass"], [(r * .22 * math.cos(a), r * 1.42 + r * .22 * math.sin(a), 0) for a in np.linspace(0, 2 * pi, 21)[:-1]], r * .035, closed=True, n=8)]
    for i in range(12): a = i * pi / 6; L.append(box(m["ink"], r * (.05 if i % 3 else .08), r * (.10 if i % 3 else .18), .0015, loc=(r * .76 * math.sin(a), r * .76 * math.cos(a), .0152), rot=(0, 0, -a), bev=0))
    join(L).parent = e; h = anim(empty(e, (0, 0, .0168))); join([box(mat("wred", (.55, .02, .02), .4), r * .045, r * .82, .0015, loc=(0, r * .28, 0), bev=0), cyl(m["brass"], r * .07, .003, n=14)]).parent = h; return e, h
def lemonade(m, k=1.7, straw=None):
    """Tall iced lemonade standing on its foot. straw = end point of a long straw in local space. Returns (empty, level(q))."""
    e = anim(empty()); lem = mat("lemon", (.80, .60, .16), .08, coat=1, spec=.8); ic = mat("ice", (.82, .92, .98), .05, spec=1, alpha=.55, coat=1); r, h = .036 * k, .155 * k; sr = straw or (.028 * k, 0, .24 * k)
    L = [lathe([(r * .80, 0), (r * .84, .004), (r * 1.10, h), (r * 1.14, h + .002), (r * 1.0, h - .002), (r * .72, .014)], m["glass"], 32), ball(lem, 1, None, (-r * 1.12, 0, h), None, (.008, .032 * k, .032 * k), n=16), rod(m["red"], (-r * .3, 0, .03), sr, .0048 * k, 10)]
    join(L).parent = e; q = anim(empty(e, (0, 0, .015))); join([lathe([(r * .71, 0), (r * .98, h * .82), (.001, h * .83)], lem, 28)]).parent = q; c = anim(empty(e)); join([box(ic, .026 * k, .026 * k, .026 * k, loc=(x * k, y * k, z * k), rot=(a, a * 2, a), bev=.005) for x, y, z, a in ((.012, -.010, .0, .3), (-.012, .008, .004, .8), (.005, .014, -.022, 1.4))]).parent = c
    def level(v): q.scale = (1 - .10 * (1 - v), 1 - .10 * (1 - v), max(.03, v)); c.location = (0, 0, .015 + h * .80 * max(.18, v))
    level(1); return e, level
def matte():
    """Photos without a hot lamp reflection."""
    for k, q in MATS.items():
        if k.startswith("img"): I = q.node_tree.nodes["Principled BSDF"].inputs; I["Coat Weight"].default_value = 0; I["Roughness"].default_value = .9; I["Specular IOR Level"].default_value = .15
def deskdrop(e, t, t0, x, y, rz, z=.01, d=.28):
    """Thrown on the desk: falls, lands with a small slap and slides to rest."""
    k = clamp((t - t0) / d); s = 1 - ss(0, .35, t - t0 - d * .8) if t > t0 else 1; e.location = (x + .10 * s, y - .06 * s, z + drop(t, t0, d=d)); e.rotation_euler = (.10 * (1 - k), 0, rz - .12 * s)
def slide(e, t, t0, a, b, rz0, rz1, d=.45): k = 1 - (1 - clamp((t - t0) / d)) ** 3; e.location = Vector(a).lerp(Vector(b), k); e.rotation_euler = (0, 0, lerp(rz0, rz1, k))
# ---------- Sullivan's office ----------
def office(m, day=False):
    """Room: man sits at the origin facing -Y, desk top z=.72 (y -.98..-.40), back wall y=1.5 with a window x .42..1.42, z .92..1.92."""
    gw = mat("wallp", (.085, .125, .095), .85, vary=.35, vscale=2.5, bump=(30, .1)); wd = m["dark"]; W = [(-3.2, .42, 0, 3.2), (1.42, 3.2, 0, 3.2), (.42, 1.42, 0, .92), (.42, 1.42, 1.92, 3.2)]
    for x0, x1, z0, z1 in W: box(gw, x1 - x0, .12, z1 - z0, loc=((x0 + x1) / 2, 1.56, (z0 + z1) / 2), bev=0)
    for x0, x1 in ((-3.2, 3.2),): box(wd, x1 - x0, .05, .82, loc=((x0 + x1) / 2, 1.485, .41), bev=.01); box(wd, x1 - x0, .09, .05, loc=((x0 + x1) / 2, 1.47, .84), bev=.01)
    for i in range(12): box(wd, .40, .03, .56, loc=(-3 + i * .545, 1.455, .42), bev=.012)
    fr = m["wood"]; L = [box(fr, .07, .16, 1.14, loc=(x, 1.50, 1.42)) for x in (.40, 1.44)] + [box(fr, 1.11, .16, .07, loc=(.92, 1.50, z)) for z in (.90, 1.94)] + [box(fr, .035, .05, 1.0, loc=(.92, 1.53, 1.42)), box(fr, 1.0, .05, .035, loc=(.92, 1.53, 1.62)), box(fr, 1.22, .24, .04, loc=(.92, 1.44, .86))]; join(L)
    for x in (-3.2, 3.2): box(gw, .12, 6, 3.2, loc=(x, -1.4, 1.6), bev=0)
    box(gw, 6.6, 6, .1, loc=(0, -1.4, 3.2), bev=0); L = [box(wd, .30, 6, .05, loc=(-3.1 + i * .305, -1.4, -.025), bev=.004) for i in range(21)]; join(L); patch(mat("rug", (.22, .035, .03), .95, vary=.6, vscale=7, sheen=.5, bump=(80, .4)), lambda u, v: Vector(((u - .5) * 3.4, -.4 + (v - .5) * 2.6, .006)), 3, 3)
    # desk
    D = [box(m["woodx"], 2.1, .62, .05, loc=(0, -.70, .695), bev=.012), box(mat("blot", (.03, .09, .06), .8), 1.1, .42, .006, loc=(0, -.70, .7225), bev=.002), box(wd, 1.98, .04, .60, loc=(0, -.95, .36), bev=.01)] + [box(m["woodx"], .52, .52, .66, loc=(x, -.68, .33), bev=.01) for x in (-.76, .76)] + [box(wd, .56, .02, .44, loc=(x, -.976, .38), bev=.01) for x in (-.62, 0, .62)]; dk = join(D)
    # chair
    ch = join([box(m["leather"], .62, .60, .10, loc=(0, .0, .285), bev=.04, seg=4), box(m["leather"], .66, .10, .82, loc=(0, .43, .76), rot=(-.06, 0, 0), bev=.045, seg=4), box(wd, .72, .06, .90, loc=(0, .50, .78), rot=(-.06, 0, 0), bev=.02)] + [box(wd, .06, .06, .26, loc=(x, y, .13)) for x in (-.27, .27) for y in (-.22, .40)] + [ball(m["brass"], .014, None, (x, .372 + .06 * (z - .8), z), n=8) for x in (-.2, 0, .2) for z in (.6, .8, 1.0)])
    # cabinet, clock, frames, books
    cb = [box(m["wood"], .62, .50, 1.36, loc=(-1.75, 1.18, .68), bev=.012)] + [box(m["woodx"], .54, .03, .28, loc=(-1.75, .92, .22 + i * .32), bev=.012) for i in range(4)] + [box(m["brass"], .12, .03, .03, loc=(-1.75, .895, .22 + i * .32), bev=.006) for i in range(4)]; join(cb)
    bk = [(.30, .04, .04), (.05, .12, .22), (.10, .20, .10), (.36, .24, .08), (.12, .05, .10)]; [box(mat("bk%d" % (i % 5), bk[i % 5], .6), .05 + .012 * (i % 3), .20, .26 + .03 * (i * 7 % 4), loc=(-1.98 + i * .066, 1.16, 1.49 + .015 * (i * 7 % 4)), rot=(0, .02 * (i % 3), 0), bev=.005) for i in range(7)]
    c = Vector((-.95, 1.44, 2.12)); join([lathe([(.21, 0), (.24, .02), (.24, .05), (.20, .07)], m["wood"], 40, loc=c, rot=(pi / 2, 0, 0)), lathe([(.20, .0705), (.001, .071)], mat("dial", (.86, .84, .78), .35, coat=.6), 40, loc=c, rot=(pi / 2, 0, 0), cap=False)] + [box(m["ink"], .012, .004, .04, loc=c + Vector((.165 * math.sin(a), -.073, .165 * math.cos(a))), rot=(0, a, 0), bev=0) for a in np.arange(12) * pi / 6]); hh = []
    for l, w in ((.10, .014), (.155, .009)): h = anim(empty(None, c + Vector((0, -.079, 0)))); box(m["ink"], w, .004, l, h, (0, 0, l * .45), bev=0); hh.append(h)
    for x, z, w, h, s in ((-.30, 2.05, .36, .46, "sullivan"),): box(m["gold"], w + .09, .04, h + .09, loc=(x, 1.475, z), bev=.015); picture(ASSET + "portraits/%s.jpg" % s, w, h, None, (x, 1.45, z), (pi / 2, 0, 0))
    # banker lamp and papers
    lx, ly = .74, -.66; gl = mat("lampgreen", (.02, .20, .09), .2, coat=1, emit=.25); join([cyl(m["brass"], .085, .025, loc=(lx, ly, .72)), tube(m["brass"], [(lx, ly, .74), (lx, ly, 1.04)], .010), patch(gl, lambda u, v: Vector((lx + (u - .5) * .34, ly - .085 * math.cos(v * pi), 1.02 + .075 * math.sin(v * pi))), 10, 14, None, .006)])
    for i in range(7): box(m["paper"], .24, .30, .006, loc=(-.72 + .012 * math.sin(i * 3), -.70 + .01 * math.cos(i * 2), .724 + i * .0065), rot=(0, 0, .1 * math.sin(i * 1.7)), bev=.001)
    own("desk", dk); own("chair", ch); return hh
def seated(ch, t, **k):
    a = dict(loc=(0, 0, -.20), fL=(.13, -.36, .205), fR=(-.13, -.38, .205), hz=bob(t, .003)); a.update(k); ch.pose(**a)
def write(ch, m, nb, pc, C, t, k=1., tip=None, bk=.0):
    """Left hand holds the open notebook by its edge, right hand writes in it. C = grip point."""
    ax = Vector((0, -.62, .78)); N = Vector((-1, 0, 0)); Z = Vector((0, .78, .62)); C = Vector(C); grasp(ch, "L", C, ax, N, .022, pole=(.8, .4, -.7), plate=True); matq(nb, -N, ax, Z) if 0 else matq(nb, (1, 0, 0) if 0 else (-1, 0, 0), ax, Vector((-1, 0, 0)).cross(ax.normalized())); nb.location = C + N * .088
    p = nb.location + ax.normalized() * (.03 + .010 * math.sin(t * 23) * k) + Vector((-.02 + .035 * math.sin(t * 5.1) * k, 0, 0)) + Z.normalized() * .0185 if tip is None else tip
    d = (Z.normalized() * .55 + Vector((-.75, .0, .0))).normalized(); pc.rotation_mode = "QUATERNION"; pc.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); pc.location = p + d * .002; grasp(ch, "R", p + d * .105, d, (.5, -.75, -.1), .012, pole=(-.9, .3, -.6))

def s401():
    m = M(); set_desk(m, 1.05); cam = Cam(45, 4); a = dossier(m, "lorz", "FRED\nLORZ", 1); st = stamp("BANNED", parent=a, loc=(.05, -.12, .026), size=.15); b = dossier(m, "sullivan", "JAMES\nSULLIVAN", 2); own("fileA", a); own("fileB", b); sw, hd = stopwatch(m, .11); own("watch", sw); matte()
    def f(t):
        slide(a, t, .30, (-.42, -.02, .0), (-1.16, .06, .0), .05, .14, .5) if t > .28 else slide(a, t, 9, (-.42, -.02, 0), (0, 0, 0), .05, 0)
        deskdrop(b, t, .10 if t < 99 else 0, .10, .0, -.04, .0, .34); b.location.x += 0
        slide(sw, t, 3.0, (1.55, -1.25, .021), (.80, .02, .021), 2.4, .35, .7); hd.rotation_euler = (0, 0, -t * 2 * pi / 3)
        k = ss(.7, 4.76, t); cam.at(vl((.0, -1.05, 2.55), (.10, -.52, 1.18), k), vl((.05, -.02, 0), (.12, .03, 0), k), t=t)
    return f

def s402():
    m = M(); world((.035, .055, .10), .5); hh = office(m); cam = Cam(50, 2.4); s = Char(**{**SULL, "sit": True}); own("sull", s.root); nb = notebook(m); own("notebook", nb); pc = pencil(m); own("pencil", pc); g, lev = lemonade(m, 1.35); own("lemonade", g); g.location = (-.44, -.70, .727)
    for i in range(24): box(m["cream"], 1.0, .006, .046, loc=(.92, 1.585, .94 + i * .041), rot=(.5, 0, 0), bev=0)   # blind of the back window, shut
    light("AREA", (.92, 3.2, 1.9), 160, (.50, .66, 1), 1.4, target=(.92, 1.6, 1.4))
    light("SPOT", (.70, -.70, 1.03), 26, (1, .62, .28), .05, target=(.35, -.35, .4), spread=2.7); light("AREA", (.95, -1.25, .95), 9, (1, .66, .34), .4, target=(0, -.1, 1.25))
    LP = Vector((-2.9, -3.7, 2.7)); light("SPOT", LP, 900, (.60, .76, 1), .012, target=(-.1, .5, 1.35), spread=.75); D = (Vector((-.1, .5, 1.35)) - LP).normalized(); c = LP + D * 1.5; light("AREA", (.4, -3.2, 2.6), 20, (.40, .56, 1), 2.5, target=(0, .6, 1.2)); X = D.cross(Vector((0, 0, 1))).normalized(); U = X.cross(D)
    for i in range(15): o = box(m["black"], 1.6, .066, .004, bev=0); o.location = c + U * (i - 7) * .105; matq(o, X, U, -D); o.visible_camera = False
    def f(t):
        up = ss(2.35, 2.75, t); gl = ss(3.55, 3.75, t); hh[0].rotation_euler = (0, 2.4, 0); hh[1].rotation_euler = (0, 5.2 + math.floor(t) * .105, 0)
        seated(s, t, lean=(.10 - .06 * up, .01 * math.sin(t), 0), head=(lerp(.30, -.02, up), .03 * math.sin(t * .9) - .05 * up, lerp(-.03, .10, up) - .30 * gl), look=(lerp(.02, .06, up) - .30 * gl + .05 * math.sin(t * 5) * (1 - up), lerp(-.38, .04, up) - .22 * gl), lid=max(lerp(.42, .16, up), blink(t, 2.3, 0)), brow=lerp(-.55, .25, up), brow2=lerp(-.55, .95, up), brang=lerp(.30, .16, up), mouth="flat")
        write(s, m, nb, pc, (.14, -.475, .930), t, 1 - ss(2.2, 2.4, t)); e = e_t[nb.name]
        for i, o in enumerate(e): o.scale = (1,) * 3 if i < 3 else (0,) * 3
        k = ss(0, 4.3, t); cam.at(vl((-.62, -3.15, 1.52), (-.30, -2.30, 1.40), k), vl((.10, 0, 1.18), (.03, 0, 1.22), k), (0, -.28, 1.3), t=t)
    return f

def road_model(m):
    """Table-top model of the course. P(u) = point of the road, u 0..1."""
    P = lambda u: Vector((-1.35 + 2.7 * u + .10 * math.sin(u * 17), -.42 + .95 * u + .20 * math.sin(u * 11 + .5), .0))
    H = lambda x, y: .035 * noise.noise(Vector((x * 2.2, y * 2.2, 3))) + .10 * max(0, noise.noise(Vector((x * 1.1 + 4, y * 1.1, 8)))); near = [P(i / 80) for i in range(81)]
    hz = lambda x, y: lerp(.012, H(x, y) + .012, ss(.05, .22, min(math.hypot(x - q.x, y - q.y) for q in near)))
    sand = mat("sand", (.60, .40, .20), .95, vary=.5, vscale=5, bump=(60, .5), col2=(.48, .29, .13)); N = 90; v = [(x, y, hz(x, y)) for y in np.linspace(-.92, .92, 60) for x in np.linspace(-1.62, 1.62, N)]; mesh("sandbox", v, grid_faces(N, 60, False), sand, True)
    fr = m["woodx"]; [box(fr, 3.40, .08, .13, loc=(0, y, .01), bev=.012) for y in (-.96, .96)]; [box(fr, .08, 2.0, .13, loc=(x, 0, .01), bev=.012) for x in (-1.66, 1.66)]
    def rd(u, v): a = P(u); d = (P(min(1, u + .01)) - P(max(0, u - .01))).normalized(); q = Vector((-d.y, d.x, 0)); return a + q * (v - .5) * .085 + Vector((0, 0, .017))
    patch(mat("roadm", (.30, .175, .09), .95, vary=.4, vscale=20), rd, 220, 3, None, .004); return P, hz
def s403():
    m = M(); world((.05, .07, .12), .45); cam = Cam(50, 5.6); P, hz = road_model(m); box(m["dark"], 7, 5, .06, loc=(0, 0, -.10)); light("SPOT", (-1.2, 1.3, 2.3), 330, (1, .72, .40), .10, target=(.1, 0, 0), spread=1.5); light("AREA", (1.8, -2.2, 1.6), 22, (.48, .64, 1), 1.5, target=(0, 0, 0)); light("AREA", (-2.4, -1.6, 1.2), 14, (1, .72, .45), 1., target=(0, 0, 0))
    UW = .60; W = P(UW); W = Vector((W.x + .03, W.y + .15, 0)); W.z = hz(W.x, W.y)
    F = []
    for i in range(25):   # little mile flags
        u = .02 + i * .04
        if abs(u - UW) < .05: continue
        a = P(u); d = (P(u + .01) - P(u - .01)).normalized(); q = a + Vector((-d.y, d.x, 0)) * (.072 if i % 2 else -.072); q.z = hz(q.x, q.y); e = anim(empty(None, q)); join([rod(m["cream"], (0, 0, -.01), (0, 0, .115), .0032, 8), mesh("fl", [(0, 0, .112), (.062, 0, .092), (0, 0, .070)], [(0, 1, 2)], m[("red", "blue")[i % 2]], False)]).parent = e; F.append(e)
    for q, tx in ((P(.0), "START"), (P(1.), "FINISH")): z = .017; [rod(m["white"], (q.x, q.y + s * .085, z), (q.x, q.y + s * .085, .20), .007) for s in (-1, 1)]; b = box(m["cream"], .012, .20, .055, loc=(q.x, q.y, .19), bev=.003); text(tx, m["ink"], .040, None, (q.x - .0075, q.y, .19), (pi / 2, 0, -pi / 2), "rye.ttf", .0005)
    cg = mat("cactus", (.10, .22, .07), .7, bump=(60, .6), vary=.4)   # desert: cactus, bones, stones
    def cactus(x, y, s, r): return join([tube(cg, [(0, 0, -.01), (0, 0, .15)], .020, n=12, taper=lambda k: 1.05 - .1 * k), ball(cg, .019, None, (0, 0, .15), n=12)] + [q for sd, z in ((-1, .06), (1, .08)) for q in (tube(cg, [(0, 0, z), (sd * .045, 0, z + .005), (sd * .050, 0, z + .055)], .012, n=10), ball(cg, .012, None, (sd * .050, 0, z + .055), n=10))])
    for i, (x, y, s) in enumerate(((-.95, .18, 1.2), (-.42, -.62, 1.4), (.05, .52, 1.1), (.72, -.52, 1.5), (1.15, -.18, 1.2), (-1.3, .62, 1.6), (.45, .74, 1.3), (-.55, .45, .9))): o = cactus(x, y, s, i); o.location = (x, y, hz(x, y)); o.scale = (s,) * 3; o.rotation_euler = (0, 0, i * 1.3)
    bn = mat("bone", (.80, .75, .62), .6); sk = join([ball(bn, 1, None, (0, 0, .025), None, (.032, .042, .026), n=16), ball(bn, 1, None, (0, -.045, .016), None, (.017, .032, .015), n=14)] + [ball(m["black"], .009, None, (s * .017, -.022, .040), n=10) for s in (-1, 1)] + [tube(bn, [(s * .025, .01, .035), (s * .06, .0, .045), (s * .075, -.015, .075)], .007, taper=lambda k: 1.1 - .9 * k) for s in (-1, 1)]); sk.location = (.22, -.30, hz(.22, -.30)); sk.scale = (1.5,) * 3; sk.rotation_euler = (0, 0, -.5)
    pebbles(m["dirt"], 160, -1.5, 1.5, -.85, .85, 5, (.004, .012)).location = (0, 0, .03)
    # vulture on a dry tree
    vb = empty(None, (W.x - .23, W.y + .16, hz(W.x - .23, W.y + .16))); join([tube(m["dark"], [(0, 0, -.02), (.01, 0, .12), (-.015, 0, .24)], .012, taper=lambda k: 1.2 - .6 * k), tube(m["dark"], [(.005, 0, .13), (.06, 0, .19), (.10, .01, .20)], .007), tube(m["dark"], [(-.005, 0, .17), (-.06, 0, .21)], .006)]).parent = vb; vt = anim(empty(vb, (.085, 0, .205)))
    join([ball(m["black"], 1, None, (0, 0, .035), (.4, 0, 0), (.026, .032, .038), n=16), ball(m["cream"], 1, None, (0, -.014, .068), None, (.020, .018, .010), n=12)]).parent = vt; vh = anim(empty(vt, (0, -.024, .078))); pk = mat("vhead", (.62, .24, .18), .5); join([ball(pk, .015, None, (0, 0, .012), n=14), lathe([(.007, 0), (.0015, .020)], mat("beak", (.75, .52, .15), .4), 10, loc=(0, -.012, .010), rot=(pi / 2 + .4, 0, 0))] + [ball(mat("bulbw", (.9, .88, .8), .2, coat=1), .0055, None, (s * .008, -.010, .018), n=10) for s in (-1, 1)] + [ball(m["black"], .003, None, (s * .008, -.0150, .018), n=8) for s in (-1, 1)]).parent = vh
    # the well
    w = anim(empty(None, W)); stn = mat("stone", (.42, .39, .35), .9, vary=.6, vscale=14, bump=(40, .6)); L = []
    for r_ in range(3):
        for i in range(11): a = 2 * pi * (i + .5 * (r_ % 2)) / 11; L.append(box(stn, .034, .020, .022, loc=(.058 * math.cos(a), .058 * math.sin(a), .010 + r_ * .023), rot=(0, 0, a + pi / 2), bev=.005))
    L += [lathe([(.048, .045), (.001, .046)], mat("wwater", (.03, .16, .30), .04, spec=1, coat=1), 24, cap=False)] + [box(m["wood"], .010, .010, .15, loc=(s * .066, 0, .075), bev=.002) for s in (-1, 1)] + [box(m["red"], .17, .066, .006, loc=(0, s * .028, .160), rot=(s * -.62, 0, 0), bev=.001) for s in (-1, 1)] + [rod(m["wood"], (-.066, 0, .112), (.066, 0, .112), .006), rod(m["cream"], (.0, 0, .112), (0, 0, .075), .0015, 6), lathe([(.010, 0), (.013, .020)], m["iron"], 14, loc=(0, 0, .055))]; join(L).parent = w; own("well", w); own("vulture", vb)
    dr = anim(empty()); bl = mat("dropc", (.02, .20, .62), .04, coat=1, spec=1, emit=.35); lathe(smoothprof([(.001, 0), (.024, .008), (.036, .034), (.026, .066), (.009, .094), (.001, .112)], 5), bl, 32, 1, 1, dr); own("drop", dr)
    def f(t):
        for i, e in enumerate(F): e.rotation_euler = (0, 0, .5 + .25 * math.sin(t * 3 + i * .9))
        q = clamp(spring(t - 1.75, 2.2, 5), 0, 1.5) if t > 1.75 else 0; dr.scale = (max(1e-3, q * 1.05),) * 3; dr.location = W + Vector((0, 0, lerp(.10, .235, ss(3.8, 4.1, t)) + .012 * math.sin(t * 4))); dr.rotation_euler = (0, 0, t)
        w.scale = (max(1e-3, spring(t - 3.95, 2.4, 6)),) * 3
        vh.rotation_euler = (0, 0, kf(t, (0, -.6), (2, -.6), (2.3, .9), (4.2, .9), (4.4, .3), (5.2, .3), (5.4, -.5))); vt.location.z = .205 + .010 * abs(math.sin(4 * t)) * ss(4.1, 4.3, t)
        k = ss(.2, 4.6, t); cam.at(vl((-1.55, -1.45, 1.10), (W.x - .10, W.y - .78, .36), k), vl((-.25, .05, .0), (W.x, W.y + .02, .115), ss(.2, 3.6, t)), (W if t > 1.5 else P(.3)), t=t)
    return f

def s404():
    m = M(); world((.22, .24, .28), .5); hh = office(m, True); cam = Cam(50, 3.4); s = Char(**{**SULL, "sit": True}); own("sull", s.root); nb = notebook(m); own("notebook", nb); pc = pencil(m); own("pencil", pc)
    r = Char(**RUN5); own("runner7", r.root); sweat(r, [(-.12, .23, .017), (.16, .20, .014), (.03, .26, .013), (-.24, .08, .014), (.25, .05, .015)])
    # hot day outside
    mesh("back", [(-6, 9, -1), (8, 9, -1), (8, 9, 6), (-6, 9, 6)], [(0, 1, 2, 3)], mat("haz", (1.0, .78, .48), 1, emit=.75), False); mesh("yard", [(-6, 1.7, 0), (8, 1.7, 0), (8, 9, 0), (-6, 9, 0)], [(0, 1, 2, 3)], m["dirt"], False); tree(m, (4.4, 7.8, 0), 3.6, 3, n=1200); light("AREA", (2.6, 2.2, 3.2), 130, (1, .80, .52), 1.2, target=(.95, 2.1, 1.4)); light("AREA", (-.4, 2.3, 2.4), 40, (1, .84, .62), .8, target=(.95, 2.1, 1.5))
    gp = box(mat("pane", (.8, .9, .95), .02, alpha=.10, spec=1, coat=1), 1.0, .006, 1.0, loc=(.92, 1.60, 1.42), bev=0); own("pane", gp)
    light("AREA", (-1.8, -2.4, 2.3), 62, (1, .82, .62), 1.2, target=(0, 0, 1.1)); light("SPOT", (.70, -.70, 1.03), 12, (1, .62, .28), .05, target=(.35, -.35, .4), spread=2.7); light("AREA", (2.2, -1.2, 1.9), 16, (.6, .74, 1), 1, target=(0, 0, 1.1))
    G = Vector((-.33, -.72, .727)); mouth = Vector((-.035, -.335, 1.175)); g, lev = lemonade(m, 1.75, tuple(mouth - G)); own("lemonade", g); g.location = G
    def f(t):
        sip = ss(.2, .5, t) - ss(4.05, 4.3, t); tk = ss(4.4, 4.7, t); br = math.sin(t * 2 * pi * .45); hh[0].rotation_euler = (0, .4, 0); hh[1].rotation_euler = (0, 1.2 + math.floor(t) * .105, 0)
        lev(1 - .62 * ss(.5, 4.1, t)); sm = ss(5.6, 5.9, t)
        seated(s, t, lean=(.04 + .06 * sip - .04 * tk, .0, 0), head=(lerp(.02, .06, sip) + .22 * tk * (1 - sm), .02 * br, -.02 * sip - .04 * tk + .02 * sm), look=(-.10 * sip + .02 * tk, -.22 * sip - .34 * tk * (1 - sm) + .02), lid=max(.40 * sip + .15, .35 * tk * (1 - sm), blink(t, 2.9, .9)), brow=.15 * sip - .3 * tk + .6 * sm, brang=.16 * (1 - sip) * (1 - sm), mouth="o" if sip > .5 else ("smile" if sm > .5 else "flat"), mo=.62)
        write(s, m, nb, pc, (.15, -.475, .935), t, 0 if t > 4.6 else .0, None)
        q = nb.location.copy(); ax = Vector((0, -.62, .78)).normalized(); Z = Vector((-1, 0, 0)).cross(ax); y = .27 * (.36 - 3 * .135); a = ss(4.75, 4.95, t); b = ss(5.0, 5.2, t); loc = Vector((.06, 0, 0)); o = lerp(-.012, -.003, a) + .021 * b; u = lerp(.002, -.010, a) + .032 * b
        lift = .03 * (1 - ss(4.5, 4.75, t)) + .02 * ss(5.3, 5.5, t); p = q + Vector((-1, 0, 0)) * (-.06 + o) + ax * (y + u) + Z * (.0195 + lift); write(s, m, nb, pc, (.15, -.475, .935), t, 0, p)
        for i, o_ in enumerate(e_t[nb.name]): o_.scale = (1,) * 3 if i < 3 or (i == 3 and t > 5.1) else (0,) * 3
        lk = -.30; dn = ss(5.9, 6.7, t); r.pose(loc=(.93, 2.10 + .02 * dn, bob(t, .006, .9) - .10 * dn), lean=(.03, .02 * math.sin(t * 1.3), 0), head=(.10 + .05 * dn, .10 * math.sin(t * .8), -.26 + .03 * math.sin(t * 1.7)), look=(-.34, -.22 - .05 * math.sin(t * 1.2)), lid=max(.12 + .35 * dn, blink(t, 1.9)), brow=1.0, brang=-.5, mouth="open", mo=.75 + .18 * math.sin(t * 7), fL=(.12, 0, 0), fR=(-.12, 0, 0))
        for sd, S, x in ((1, "L", 1.24), (-1, "R", .62)): palm(r, S, (x + .0, 1.66, 1.20 - .10 * dn - .012 * math.sin(t * 2 + sd)), (.12 * sd, -.16, 1), (0, -1, 0), pole=(sd, .4, -.8))
        k = ss(0, 6.8, t); cam.at(vl((.30, -2.95, 1.36), (.12, -2.40, 1.40), k), vl((.38, 0, 1.16), (.40, 0, 1.20), k), (0, -.30, 1.2) if t < 2.2 or t > 4.3 else (0, .15, 1.2), t=t)
    return f

def s405():
    m = M(); set_road(m); cp = (2.75, -2.15, 1.05); cam = Cam(42, 3.2); light_warm((0, .3, 1.), 1.); light("AREA", (3.6, -.8, 2.4), 110, (1, .86, .70), 2, target=(0, .6, .9)); r = Char(**RUN5); own("runner7", r.root); pv = pivot(r); sweat(r, [(-.12, .23, .017), (.16, .20, .014), (.03, .26, .013)])
    rs = random.Random(3); B = puffset(cp, [(rs.uniform(-1.0, 1.0), rs.uniform(-.5, 2.4), rs.uniform(.05, .30), rs.uniform(.35, .75)) for _ in range(26)], (.86, .62, .38), .5)
    def f(t):
        T0 = .95; k_, v = gait(r, t, f=1.35); y = 1.05 - v * min(t, T0); st = ss(T0 - .1, T0 + .25, t); fall = clamp((t - 1.92) / .46); A = fall ** 2.2; over = .055 * math.sin(clamp((t - 2.38) / .22) * pi) if t > 2.38 else 0; pv.rotation_euler = (LIE * A + over, 0, 0); pv.location = (0, y + .06, .012); 
        sw = math.sin((t - T0) * 5.2) * st * (1 - fall); a = dict(loc=(0, -.06, .0), mouth="open" if t < 1.9 else "o", mo=.7, lid=max(.30 + .35 * st, blink(t)) if fall < 1 else 1., brow=.9, brang=-.5, look=(.1 * sw, .1 + .3 * fall))
        if t < T0: r.pose(**{**a, **k_, "head": (-.10, .10 * math.sin(t * 9), .38)})
        else:
            q = ss(0, .22, t - T0); p0, _ = gait(r, T0, f=1.35); fL, fR = p0["fL"], p0["fR"]; mv = lambda f0, x: (lerp(f0[0], x, q), lerp(f0[1], 0, q), f0[2] * (1 - q) + .05 * math.sin(q * pi) * (abs(f0[1]) > .02), lerp(f0[3], 0, q))
            r.pose(**{**a, "fL": mv(fL, .13), "fR": mv(fR, -.13), "hz": lerp(p0["hz"], -.012, q), "lean": (lerp(p0["lean"][0], .02 - .05 * fall, q), .11 * sw, .06 * sw), "head": (-.05 - .06 * fall, -.10 * sw, .38 + .10 * sw), "L": vl(p0["L"], (.37, -.02 - .10 * abs(sw), .03 + .12 * abs(sw)), q), "R": vl(p0["R"], (-.37, -.02 - .10 * abs(sw), .03 + .12 * abs(sw)), q)})
        burst(B, t - 2.34, 2.2, .3)
        for o, h, rr in B: o.location.y += y + .3
        k = ss(1.95, 2.6, t); cam.at(vl(cp, (2.60, -1.75, .80), k), vl((0, lerp(1.0, y, .5) + .05, .98), (0, y + .75, .42), k), t=t, shake=.05 * max(0, 1 - abs(t - 2.44) / .16))
    return f

def stretcher(m):
    e = anim(empty()); cv = mat("canvas", (.52, .46, .33), .9, bump=(120, .4), vary=.25); L = [rod(m["wood"], (x, -1.50, 0), (x, 1.90, 0), .022, 12) for x in (-.345, .345)] + [patch(cv, lambda u, v: Vector(((u - .5) * .69, lerp(-1.0, 1.05, v), -.022 - .035 * math.sin(u * pi))), 14, 10, None, .012)] + [tube(cv, [(x, -1.0, 0), (x, 1.05, 0)], .031, n=12) for x in (-.345, .345)]; join(L).parent = e; return e
def s406():
    m = M(); set_road(m); cam = Cam(44, 3.2); light_warm((0, 0, 1.2), 1.1); g = Char(**GARC); own("garcia", g.root); pv = pivot(g); a = Char(**MED1); b = Char(**MED2); own("medicA", a.root); own("medicB", b.root); st = stretcher(m); own("stretcher", st); thumb_hand(g, "L"); wl = light("AREA", (0, 0, 0), 80, (1, .86, .70), 1.6)
    rs = random.Random(7); D1 = puffset((0, -4, 1.2), [(rs.uniform(-2.6, 2.6), rs.uniform(1.2, 7), rs.uniform(.1, 1.9), rs.uniform(.7, 1.5)) for _ in range(46)], (.86, .62, .38), .55) ; D2 = puffset((0, -4, 1.2), [(rs.choice((-1, 1)) * rs.uniform(.55, 1.6), rs.uniform(-1.6, .4), rs.uniform(.1, 1.3), rs.uniform(.35, .7)) for _ in range(12)], (.90, .68, .44), .34)
    P0, lying = 3.90, 5.75
    def f(t):
        A = t < P0; hide = lambda *o: [setattr(x, "location", (0, 300 + 5 * i, 0)) for i, x in enumerate(o)]
        for i, (o, h, r) in enumerate(D1): q = 1 if A else 0; k = .5 + .5 * ss(0, 1.6, t); o.location = h + Vector((.5 * math.sin(t * .7 + i), -v_(t) * .96 + (1 - ss(0, 2.2, t)) * 2.6, .1 * math.sin(t + i))); o.scale = (r * 1.35 * q * k + 1e-3, r * q * k + 1e-3, 1)
        for i, (o, h, r) in enumerate(D2): q = ss(.5, 1.8, t) if A else 0; o.location = h + Vector((.35 * math.sin(t * .9 + i * 2), -v_(t) + .2 * math.sin(t * .6 + i), .08 * math.sin(t * 1.1 + i))); o.scale = (r * 1.35 * q + 1e-3, r * q + 1e-3, 1)
        cg = lambda c: math.exp(-((t - c) / .10) ** 2); cough = max(cg(1.75), cg(2.10), cg(2.95), cg(3.30))
        if A:
            pv.rotation_euler = (0, 0, 0); pv.location = (0, 0, 0); k, v = gait(g, t, f=1.4); y = 1.2 - v * t; h = ss(1.2, 1.5, t); k["lean"] = (.12 + .10 * h + .14 * cough, k["lean"][1], k["lean"][2]); k["R"] = vl(k["R"], (-.175, -.41, .485), h)
            g.pose(loc=(0, y, .0), head=(.02 + .22 * cough, .05 * math.sin(t * 7), .04 * math.sin(t * 3)), look=(.05, .0), lid=max(.25, .95 * cough, blink(t, 1.6), .55 * h), brow=.6 - .5 * cough, brang=-.45, mouth="open" if h < .5 or cough > .3 else "wavy", mo=.6 + .5 * cough, gr="grip" if h > .5 else "open", **k); a.root.location = (40, 200, 0); b.root.location = (42, 200, 0); st.location = (0, 200, 5); wl.location = (2, y - 3, 2.2); wl.rotation_euler = (1.2, 0, .6); cam.at((-.75, y - 3.0, 1.35), (.05, y, 1.22), (0, y - .3, 1.4), t=t, shake=.006, lens=44); return
        if t < lying:  # found lying by the road
            s = t - P0; C = Vector((2.75, 3.0, .06)); pv.location = C; pv.rotation_euler = (LIE, 0, 0); g.pose(loc=(0, -.06, 0), head=(-.02, .10, -.35 + .05 * math.sin(s * 2)), lid=.97 if s < 1.05 else .5, look=(-.3, .2), brow=.7, brang=-.5, mouth="open", mo=.45 + .12 * math.sin(s * 5), L=(.36, -.03, .02), R=(-.36, -.03, .02), hz=-.012, squash=1 + .012 * math.sin(s * 6))
            pose_ = lambda c, x, y, rz, q: c.pose(loc=(x, y, .045 if x < 2.6 else .10), rz=rz, lean=(.34 + .02 * math.sin(s * 2 + q), .02 * math.sin(s * 1.6 + q), 0), head=(.32, .06 * math.sin(s * 1.5 + q), .12 * math.sin(s * 1.1 + q)), look=(0, -.35), lid=max(.15, blink(s + q, 1.5)), brow=.8, brang=-.4, mouth="o" if q else "frown", mo=.8, fL=(.14, .05, .0), fR=(-.14, -.05, .0), L=(.33, -.20, .02), R=(-.33, -.20, .02), hz=-.02)
            pose_(a, 1.92, 4.35, .62, 0.); pose_(b, 3.62, 4.45, -.50, 1.7); st.location = (0, 200, 5); wl.location = (4.5, 1.7, 1.8); wl.rotation_euler = (1.35, 0, .75)
            k = ss(0, 1.85, s); cam.at(vl((4.55, 1.35, .95), (4.35, 1.75, 1.02), k), vl((2.78, 4.05, .98), (2.78, 4.10, .94), k), (2.8, 4.3, .7), t=t, lens=34); return
        s = t - lying; _, v = gait(a, s, f=1.15, st=.17, lift=.06, run=False, arms=False, lean=.03); y0 = 2.6 - v * s; Z = .735 + .008 * math.sin(s * 14.4)
        vb_ = gait(b, s, f=1.15, run=False, arms=False)[1]; stb = .17 * a.root.scale.x / b.root.scale.x
        for c, dy, ph, s_ in ((a, -1.28, 0, .17), (b, 1.62, .5, stb)):
            k, _ = gait(c, s, f=1.15, st=s_, lift=.06, run=False, arms=False, lean=.03, ph=ph); c.pose(loc=(0, y0 + dy, .02), head=(.02, 0, .10 * math.sin(s * 1.3 + ph * 5) + (.0 if c is b else .12)), look=(.15 if c is a else 0, -.25 if c is b else 0), lid=max(.1, blink(s + ph, 1.8)), brow=.2 if c is a else .5, brang=.1 if c is a else -.3, mouth="flat" if c is a else ("smile" if s > 1.2 else "flat"), **k)
        st.location = (0, y0, Z)
        for c, dy in ((a, -1.28), (b, 1.62)):
            for S, x in (("L", .345), ("R", -.345)): grasp(c, S, (x, y0 + dy - .02, Z), (0, 1, 0), (-1 if x > 0 else 1, 0, -.35), .022, pole=(x * 2, .8, 0))
        pv.location = (0, y0 - .86, Z + .02); pv.rotation_euler = (LIE + math.radians(1.5), 0, 0); g.pose(loc=(0, -.06, 0), head=(-.10, .06, .22 + .04 * math.sin(s * 2)), lid=max(.45, blink(s, 1.4)), look=(.25, .10), brow=.6, brang=-.5, mouth="wavy" if s < .75 else "smile", L=(.25, -.05, .02), R=(-.25, -.05, .02), pL=(.3, -.1, -.2), hz=-.012, squash=1 + .012 * math.sin(s * 6))
        u = ss(.30, .62, s); w0 = Vector((.22, y0 + .32, Z + .17)); w1 = Vector((.36, y0 + .06, Z + .60 + .012 * math.sin(s * 9))); w = w0.lerp(w1, u); thumb_up(g, "L", w, (.95, -.35, .1), (0, 0, 1), pole=(.8, -.2, .0)) if u > .02 else None
        k = ss(.1, 1.9, s); wl.location = (2.6, y0 - .8, 2.3); wl.rotation_euler = (.95, 0, 1.2); cam.at(vl((2.75, y0 - 2.55, 1.35), (1.85, y0 - .75, 1.42), k), vl((0, y0 + .05, 1.02), (.05, y0 + .45, 1.14), k), (.2, y0 + .5, 1.0), t=t, lens=44)
    v_ = lambda t: 4 * .24 * 1.4 * t - 1.2
    return f

def bottle_card(m):
    """White card with the outline of a missing bottle and a question mark."""
    e = anim(empty()); W, H = .40, .54; box(mat("cardw", (.74, .70, .60), .8, bump=(60, .15)), W, H, .008, e, (0, 0, .004), bev=.002); pr_ = [(.0, -.20), (.095, -.20), (.10, -.19), (.10, .03), (.085, .07), (.038, .11), (.034, .19), (.042, .195), (.042, .215), (0, .215)]; pts = [(x, y, .010) for x, y in pr_] + [(-x, y, .010) for x, y in pr_[::-1]][1:-1]; n = len(pts); q = mat("chalkr", (.45, .02, .02), .7)
    P = [Vector(p) for p in pts]; L = 0; seg = []
    for i in range(n):   # dashed outline
        a, b = P[i], P[(i + 1) % n]; l = (b - a).length; k = 0.
        while k < l: seg.append((a.lerp(b, k / l), a.lerp(b, min(1, (k + .016) / l)))); k += .027
    join([tube(q, [a, b], .0034, n=6) for a, b in seg]).parent = e; text("?", q, .22, e, (0, -.075, .0095), None, "rye.ttf", .0008); return e
def s407():
    m = M(); set_desk(m, 1.05); cam = Cam(45, 4); b = dossier(m, "sullivan", "JAMES\nSULLIVAN", 2); own("file", b); nb = notebook(m, .36, .48); own("notebook", nb); sw, hd = stopwatch(m, .11); own("watch", sw); c = bottle_card(m); own("card", c); pc = pencil(m); own("pencil", pc)
    def f(t):
        b.location = (-.52, .03, 0); b.rotation_euler = (0, 0, .05); slide(sw, t, .75, (-.2, -1.5, .021), (.22, -.42, .021), 2.4, .35, .6) if t > .7 else setattr(sw, "location", (0, -1.7, .021)); hd.rotation_euler = (0, 0, -t * 2 * pi / 3)
        deskdrop(nb, t, 1.45, .32, .13, -.10, .009); deskdrop(c, t, 3.45, .86, .02, .10, .0, .30); pc.location = (.42, -.29, .010); pc.rotation_euler = (pi / 2, 0, 1.9); pc.location.z = .010 + (0 if t > 1.9 else 0)
        for i, o in enumerate(e_t[nb.name]): o.scale = (1,) * 3
        x = kf(t, (0, -.45), (1.2, -.35), (2.2, .05), (3.1, .10), (4.0, .50), (4.5, .56)); cam.at((x * .9, lerp(-.92, -.62, ss(0, 4.5, t)), lerp(1.75, 1.42, ss(0, 4.5, t))), (x, .02, 0), t=t)
    return f

def bigmousewheel(m, R=1.42, w=.62):
    """Hamster wheel for a runner: axle along Y. Returns (stand, wheel empty). Inner floor radius R."""
    e = own("wheel", empty()); A = np.linspace(0, 2 * pi, 73)[:-1]; wh = anim(empty(e, (0, 0, R + .16))); L = [tube(m["red"], [(( R + .045) * math.cos(a), y, (R + .045) * math.sin(a)) for a in A], .042, closed=True, n=10) for y in (-w / 2 - .05, w / 2 + .05)]
    for i in range(48): a = 2 * pi * i / 48; L.append(box(m["wood"], .16, w, .035, loc=((R + .020) * math.cos(a), 0, (R + .020) * math.sin(a)), rot=(0, pi / 2 - a, 0), bev=.006))
    for i in range(6): a = pi * i / 3; L.append(rod(m["red"], (.05 * math.cos(a), w / 2 + .05, .05 * math.sin(a)), (R * math.cos(a), w / 2 + .05, R * math.sin(a)), .024))
    L.append(cyl(m["brass"], .09, .10, loc=(0, w / 2 + .12, 0), rot=(pi / 2, 0, 0))); join(L).parent = wh; z = R + .16; y = w / 2 + .20; join([rod(m["white"], (sx * 1.05, y, 0), (0, y, z), .06) for sx in (-1, 1)] + [rod(m["iron"], (0, y - .12, z), (0, y + .08, z), .05), rod(m["white"], (-.75, y, .46), (.75, y, .46), .04)]).parent = e; return e, wh
def hat_of(ch): return next(j for c in ch.head.children if c.type == "EMPTY" and abs(c.rotation_euler.x + .12) < 1e-4 for j in c.children)
def s408():
    m = M(); set_stadium(m, people=False, sign="OLYMPICS"); light_warm((-.3, 0, 1.5), 1.15); cam = Cam(44, 3.4); s = Char(**SULL); own("sull", s.root); hat = anim(hat_of(s)); hh = hat.location.copy(); sw, hd = stopwatch(m, .085); own("watch", sw)
    pf = join([box(m["woodx"], 1.25, 1.0, .06, loc=(-.40, 0, .43), bev=.012), box(m["white"], 1.15, .90, .40, loc=(-.40, 0, .20), bev=.012)] + [box(m["red"], 1.17, .92, .07, loc=(-.40, 0, .30), bev=.01)]); own("platform", pf); W, wh = bigmousewheel(m); WX, WY = 2.15, 2.55; W.location = (WX, WY, .0)
    R = [Char(**c) for c in (RUN5, RUNA, RUNC, GARC, RUNB)]; [own(n, c.root) for n, c in zip(("r7", "rA", "rC", "garcia", "rB"), R)]; r5, rA, rC, gc, rB = R; pg = pivot(gc); pc_ = pivot(rA)
    for i, x in enumerate((-3.05, -2.15, -1.30, .30)): e = own("sign%d" % i, empty(None, (x, 4.05, .02), (0, 0, -.05 * i + .08))); join([box(m["wood"], .045, .03, 1.45, loc=(0, 0, .725)), box(m["cream"], .42, .03, .34, loc=(0, -.03, 1.35), bev=.01)]).parent = e; text(str(i + 1), m["ink"], .30, e, (0, -.048, 1.35), (pi / 2, 0, 0), "rye.ttf", .001)
    def f(t):
        tip = ss(5.35, 5.75, t); lift = ss(5.85, 6.15, t) - ss(6.75, 7.05, t); dn = ss(1.0, 1.4, t) - ss(3.2, 3.6, t); lk = kf(t, (0, 0.), (.9, 0.), (1.3, 1.), (3.4, 1.), (3.8, 0.)); br = math.sin(2 * pi * .4 * t)
        s.pose(loc=(-.40, 0, .46), rz=.10, lean=(.02 + .05 * tip, -.06 * tip + .01 * br, 0), head=(.06 * lk + .06 * tip, -.50 * tip, .05 + .16 * lk - .1 * tip), look=(.22 * lk, -.26 * lk + .02), lid=max(.12, .35 * lk, blink(t, 2.6), .55 * lift), brow=lerp(-.2, .7, tip), brow2=lerp(.4, .7, tip), brang=.22 * (1 - tip), mouth="smile" if tip > .4 or (2.6 < t < 3.6) else "flat", fL=(.14, -.05, 0), fR=(-.14, .03, 0), hz=-.012 + .004 * br, R=(-.42, -.04, .06), pR=(-1, .2, -.2))
        hat.location = hh + Vector((-.02, 0, .13)) * lift; hat.rotation_euler = (0, -.10 * lift, 0)
        w = Vector((-.09, -.42, 1.50 + .02 * br)); ax = Vector((-.15, .0, 1)).normalized(); Zd = (Vector((.05, .85, .30))); Zd = (Zd - ax * Zd.dot(ax)).normalized(); X = ax.cross(Zd); matq(sw, X, ax, Zd); sw.location = w; hd.rotation_euler = (0, 0, -t * 2 * pi / 4); grasp(s, "L", w + X * .058, ax, -X, .030, pole=(.8, .4, -.7), plate=True)
        if tip > .01:
            M_ = wmat(hat); B = M_ @ Vector((-.452, .02, .235)); sh = wmat(s.tor) @ Vector((-.42, -.04, .06)); C = M_ @ Vector((-.432, .0, .220)); up = (M_.to_3x3() @ Vector((0, 1, 0))); N = M_.to_3x3() @ Vector((1, 0, -.02)); a0, b0, c0 = s.arms["R"][:3]; q0 = [o.rotation_quaternion.copy() if o.rotation_mode == "QUATERNION" else o.rotation_euler.to_quaternion() for o in (a0, b0)]; l0 = b0.location.copy(); h0 = c0.rotation_euler.to_quaternion(); grasp(s, "R", C, up, N, .024, pole=(-1, .2, -.4), plate=True)
            if tip < 1:
                e0 = l0.lerp(b0.location, tip); q1 = [o.rotation_quaternion.copy() for o in (a0, b0)]; a0.rotation_quaternion = q0[0].slerp(q1[0], tip); b0.location = a0.location + a0.rotation_quaternion @ Vector((0, 0, -.23)); b0.rotation_quaternion = q0[1].slerp(q1[1], tip); c0.rotation_euler = h0.slerp(c0.rotation_euler.to_quaternion(), tip).to_euler()
        # the test subjects
        P = lambda q, f_=.5, a=.02: a * math.sin(2 * pi * f_ * t + q)
        sit_ = lambda c, x, y, rz, q, **k: c.pose(**{**dict(loc=(x, y, -c.hipz * c.root.scale.x + .20 * c.root.scale.x + .02), rz=rz, fL=(.17, -.56, c.hipz - .185, -.35), fR=(-.17, -.54, c.hipz - .185, -.35), lean=(.12 + P(q), P(q, .3), 0), head=(.30 + P(q, .5, .04), .10 + P(q, .3, .05), P(q, .35, .1)), lid=max(.55, blink(t + q)), brow=.5, brang=-.5, mouth="open", mo=.6 + P(q, .9, .2), L=(.40, -.20, -.07), R=(-.40, -.20, -.07)), **k})
        sit_(r5, -3.05, 2.45, .30, 0.); sit_(rC, -1.30, 2.50, .10, 2.2, head=(-.25, -.14, .1 + P(2, .35, .1)), lean=(-.06 + P(2.2), 0, 0), mouth="open", mo=.85, L=(.36, .06, -.09), R=(-.36, .06, -.09))
        pc_.location = (-2.15, 1.95, .035); pc_.rotation_euler = (LIE, 0, 0); rA.pose(loc=(0, -.06, 0), lid=.98, mouth="open", mo=.5 + P(0, .5, .2), brow=.6, brang=-.3, L=(.36, -.02, .05), R=(-.36, -.02, .05), hz=-.012, squash=1 + P(1, .5, .015)); pg.location = (.30, 2.0, .035); pg.rotation_euler = (LIE, 0, .0)
        kk = max(0, math.sin(t * 5)) * .10 * (1 if 2 < t < 4.5 else 0); gc.pose(loc=(0, -.06, 0), lid=.98, mouth="wavy", brow=.5, brang=-.4, L=(.36, -.02, .05), R=(-.36, -.02, .05), hz=-.012, fL=(.12, -kk, 0), fR=(-.12, 0, 0), squash=1 + P(3, .5, .015))
        k, v = gait(rB, t, f=1.7, st=.20); rr = 1.42 / rB.root.scale.x; k["fL"], k["fR"] = [(q[0], q[1], q[2] + q[1] ** 2 / (2 * rr) + .012, q[3] + q[1] / rr * (.8 if q[1] < 0 else .3)) for q in (k["fL"], k["fR"])]
        rB.pose(loc=(WX, WY, .165), rz=-pi / 2 + .0, head=(-.05, 0, .55), look=(.35, .05), lid=max(.05, blink(t, 1.5)), brow=1., brang=-.5, mouth="open", mo=.8 + P(0, 2, .15), **k); wh.rotation_euler = (0, v * t / 1.42, 0)
        q = ss(.2, 4.6, t); z = ss(4.7, 6.2, t); c1 = vl((-1.25, -3.5, 1.35), (.25, -4.35, 1.62), q); cam.at(vl(c1, (-.15, -2.95, 1.75), z), vl(vl((-.5, 0, 1.55), (.0, .6, 1.38), q), (-.50, 0, 1.78), z), (-.5, -.3, 1.9) if t < 1.6 or t > 4.6 else (-.4, .8, 1.5), t=t)
    return f
H_ = HAZE["car"]
SHOTS = {401: (119.54, 124.3, s401, {}), 402: (124.3, 128.6, s402, dict(expo=.35)), 403: (128.6, 134.5, s403, dict(expo=.1)), 404: (134.5, 141.3, s404, dict(expo=.2)), 405: (141.3, 144.2, s405, dict(expo=.25, haze=H_)), 406: (144.2, 152.1, s406, dict(expo=.25, haze=H_)), 407: (152.1, 156.6, s407, {}), 408: (156.6, 164.13, s408, dict(expo=.3, haze=HAZE["finish"]))}
