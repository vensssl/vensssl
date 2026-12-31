"""Taken unchanged from the earlier films: the pilot and his plane, the two zookeepers, the staging helpers."""
from crew import *
from kit import _patch
def keeperA(dis=False):
    kh = cloth("ka_k", (.43, .35, .19), "cotton", (.33, .26, .13)); tr = cloth("ka_t", (.17, .15, .085), "cotton"); ha = hawaii((.035, .19, .36), (.92, .30, .22), (.12, .42, .22), 8.); top = ha if dis else kh; sh = cloth("ka_sh", (.62, .52, .36), "cotton")
    def dress(s):
        s.fat_ = 0; collar(s, top, None, h=.050, spread=.055, tip=.055); placket(s, top, -.10, .50, 6, mat("wbtn", (.75, .72, .65), .3, coat=.5)); band(s, -.15, -.125, top, .002, .006)
        if dis: camera_(s, z=.16); bucket(s, cloth("ka_bh", (.80, .74, .58), "cotton"), cloth("ka_bb", (.62, .12, .08), "cotton"), .20, .095, .03, True)
        else:
            [pocket(s, kh, sd * .092, .36, .075, .08, True, (.25, .19, .09)) for sd in (-1, 1)]; b = mat("badge", (.80, .60, .22), .25, 1); belt(s, -.07); add(s, ball(b, 1, s.tor, s.out(.092, .455, .012), None, (.022, .007, .026), n=16)); cap_(s, cloth("ka_cap", (.10, .16, .075), "cotton"), cloth("ka_vis", (.06, .10, .045), "cotton"), .21, .0, .02, .15, .12, True); printed(s, ("ZOO",), (.12, .20, .08), .335, .030, -.092)
        glasses(s, .072, m=mat("specA", (.10, .055, .03), .25, coat=.8)); moustache(s, .098, .060, 620, .75, (.42, .41, .40), .017)
    return Toon("keeperA", head=(.185, .230, .350), jaw=.10, crown=.06, cheek=.02, chin=.22, eyes=(.076, .070, .056), eye=(.16, .30, .40), lids=.16, nose=("hook", 1.15), mouth=(-.58, .72), tone=(.76, .50, .38), blush=.35, hair=(.38, .37, .36), style="under", hatz=.20 if dis else .21, hairn=1500, brow=(1.25, (.36, .35, .34)), ears=1.15,
        body=((-.15, .155, .125), (.05, .148, .118), (.28, .172, .128), (.46, .190, .130), (.55, .150, .112), (.62, .070, .070)), leg=.98, hip=(.072, .14), th=(.074, .058), sh=(.172, .515), arm=(.305, .285), ar=(.060, .046), hand=1.05, neck=.056, top=top, sleeve=top, trous=sh if dis else tr, shorts=dis, sock=(.80, .78, .72) if dis else None, fore=True, shoe=(.36, .18, .07) if dis else (.05, .028, .015), foot=1.12, extra=(dress,), seed=212, hc=.62 + .20 + .31)
def keeperB(dis=False):
    kh = cloth("kb_k", (.40, .33, .19), "cotton", (.27, .20, .10)); tr = cloth("kb_t", (.16, .14, .08), "cotton"); ha = hawaii((.80, .16, .10), (.98, .78, .22), (.05, .30, .16), 7.); top = ha if dis else kh; sh = cloth("kb_sh", (.22, .34, .44), "cotton")
    def dress(s):
        s.fat_ = 1.6; collar(s, top, None, h=.045, spread=.055, tip=.05); placket(s, top, .0, .36, 5, mat("wbtn", (.75, .72, .65), .3, coat=.5)); band(s, -.16, -.03, s.trous, .004, .006)
        if dis: bucket(s, cloth("kb_bh", (.24, .42, .24), "cotton"), cloth("kb_bb", (.85, .72, .30), "cotton"), .135, .080, -.06); fanny(s, (.62, .05, .30), .02)
        else: [pocket(s, kh, sd * .13, .235, .085, .08, True, (.25, .19, .09)) for sd in (-1, 1)]; belt(s, -.05); printed(s, ("ZOO",), (.12, .20, .08), .222, .032, -.13); add(s, tube(s.brass, [s.out(-.20 + .022 * math.cos(a), -.085 + .022 * math.sin(a), .03) for a in np.linspace(0, 6.28, 17)[:-1]], .003, s.tor, closed=True, n=6), *[box(s.brass, .010, .004, .055, s.tor, s.out(-.20 + (i - 1) * .016, -.135, .032), (0, (i - 1) * .3, 0), .001) for i in range(3)])
        drops(s, 34, 5, .0085, (-.3, .75) if not dis else (-.5, .30))
    return Toon("keeperB", head=(.330, .310, .285), jaw=-.10, crown=.16, cheek=.18, eyes=(.106, .030, .066), eye=(.24, .13, .05), lids=.10, nose=("button", 1.75), mouth=(-.52, 1.0), tone=(.86, .50, .39), blush=.95, hair=(.30, .15, .07), style=None, hatz=.135 if dis else 9, brow=(1.0, (.26, .13, .06)), ears=1.0,
        body=((-.16, .235, .205), (-.02, .325, .290), (.10, .352, .325), (.22, .315, .270), (.33, .220, .185), (.39, .125, .118)), belly=.05, leg=.40, hip=(.125, .2), th=(.125, .095), sh=(.262, .285), arm=(.180, .160), ar=(.088, .062), hand=.98, neck=.125, top=top, sleeve=top, trous=sh if dis else tr, shorts=dis, sock=(.82, .80, .76) if dis else None, fore=True, shoe=(.65, .62, .56) if dis else (.045, .025, .014), extra=(dress,), seed=227, hc=.39 + .225)

def pilot():
    lea = cloth("bomber", (.105, .040, .016), "leather"); shirt = cloth("p_shirt", (.66, .60, .47), "cotton"); fur = cloth("shear", (.62, .47, .28), "wool", (.44, .31, .17)); knit = cloth("p_knit", (.050, .022, .012), "knit"); s_ = (.42, .24, .10)
    def dress(s):
        s.fat_ = 0; band(s, -.115, -.045, knit, .004, .010); T = s.tor
        add(s, patch(shirt, lambda u, v: s.out((u - .5) * 2 * lerp(.012, .072, v), lerp(.30, .50, v), .004), 8, 12, T)); z = mat("zip", (.72, .66, .52), .3, 1)
        for i in range(34): p = s.out(0, -.04 + i * .0098, .008); add(s, box(z, .013, .006, .005, T, p, None, 0))
        for sd in (-1, 1):
            stitch(s, [s.out(sd * .022, q, .003) for q in np.linspace(-.04, .28, 14)], s_); pocket(s, lea, sd * .108, .045, .080, .085, True, s_); stitch(s, [s.out(sd * lerp(.03, .17, k), .335 - .012 * math.sin(k * pi), .003) for k in np.linspace(0, 1, 12)], s_)
            add(s, patch(fur, lambda u, v: s.out(sd * (lerp(.008, .070, v ** .9) + u * lerp(.035, .072, math.sin(clamp(v * 1.05) * pi) ** .6 if v < .95 else .4)), lerp(.255, .515, v), .012 + .016 * math.sin(u * pi)), 12, 22, T, .012)); rs = np.random.RandomState(3 + sd); R = []
            for _ in range(620): u, v = rs.uniform(0, 1), rs.uniform(.02, 1); p = s.out(sd * (lerp(.008, .070, v ** .9) + u * lerp(.035, .072, math.sin(clamp(v * 1.05) * pi) ** .6 if v < .95 else .4)), lerp(.255, .515, v), .024 + .012 * math.sin(u * pi)); R.append((p, (rs.normal(0, .6), -1, rs.normal(0, .6))))
            s.tuft(R, .017, .0030, .004, 20 + sd, T, hair_mat((.60, .44, .25)))
        rx, ry = float(s.fx(s.z1)), float(s.fy(s.z1)); add(s, tube(fur, [(math.cos(a) * (rx + .030), math.sin(a) * (ry + .030) + .004, s.z1 + .014 + .014 * math.sin(a)) for a in np.linspace(-.35, pi + .35, 26)], .034, T, n=14)); collar(s, shirt, None, h=.045, spread=.030, tip=.02)
        for k in ("L", "R"): fo = s.arms[k][1]; L = s.al[1]; add_cuff(s, fo, L, knit)
    return Toon("pilot", head=(.265, .285, .365), jaw=.30, crown=.02, cheek=.05, chin=.10, eyes=(.104, .055, .083), eye=(.13, .27, .22), lids=.40, nose=("big", 1.38), mouth=(-.52, .95), tone=(.75, .46, .32), blush=.62, hair=(.135, .060, .024), style="messy", hairn=5200, brow=(.9, None),
                body=((-.115, .158, .125), (.02, .160, .128), (.20, .185, .142), (.36, .205, .150), (.45, .175, .128), (.52, .095, .088)), leg=.76, hip=(.080, .15), th=(.086, .062), sh=(.180, .425), arm=(.255, .235), ar=(.068, .054), top=lea, trous=cloth("p_trous", (.23, .175, .10), "cotton"), shoe=(.055, .024, .010), extra=(dress,), seed=3)
class Plane:
    SILL, WZ = 1.32, 2.42
    def __init__(s, stripe=(.52, .015, .018), seat=True, rivets=True, simple=False):
        M_ = S(); s.root = anim(empty()); s.root["who"] = "plane"; s.att = P = anim(empty(s.root, (0, 0, .0095))); W_ = paint((.74, .71, .64)); B_ = paint((.74, .71, .64), stripe=stripe); R_ = paint(stripe, .5, .6); al = metal((.50, .50, .49), .38); dk = M_["black"]; L = []; YS = lambda *a: PchipInterpolator(*zip(*a)); s.M = M_
        hw = YS((-1.62, .30), (-1.50, .42), (-1.1, .50), (-.62, .58), (.2, .63), (1.1, .60), (1.9, .42), (3.0, .20), (3.75, .06)); zb = YS((-1.62, .92), (-1.5, .80), (-1.1, .70), (-.62, .64), (.4, .60), (1.1, .66), (2.4, .98), (3.75, 1.28)); zt = YS((-1.62, 1.48), (-1.5, 1.60), (-1.1, 1.66), (-.62, 1.68), (.4, 1.9), (1.10, 2.36), (1.6, 2.18), (2.4, 1.86), (3.75, 1.58)); s.hw, s.zb, s.zt = hw, zb, zt
        def fm(c): t = lerp(1.02, 1.36, clamp((c.y + 1.6) / 5.2)); w = .085 + .045 * clamp((c.y + 1.6) / 5); return 1 if abs(c.z - t) < w or (abs(c.z - t + w + .055) < .017) else 0
        cowl = loft([ring_(y, float(hw(y)), float(zb(y)), float(zt(y)), 56) for y in [-1.62, -1.60, -1.56] + list(np.linspace(-1.5, -.70, 10))], B_, parent=P); tail = loft([ring_(y, float(hw(y)), float(zb(y)), float(zt(y)), 56, lerp(2.9, 2.1, clamp((y - 1.1) / 2))) for y in np.linspace(1.12, 3.75, 24)], B_, parent=P)
        # cabin tub: outer and inner shell below the window sill
        def U(y, off, n=30): h, b = float(hw(y)) - off, float(zb(y)) + off; A_ = np.linspace(0, pi, n); return [(h * math.copysign(abs(math.cos(a)) ** (2 / 3.2), math.cos(a)), y, s.SILL - (s.SILL - b) * abs(math.sin(a)) ** (2 / 3.2)) for a in A_]
        ys = np.linspace(-.70, 1.12, 16); v = []
        for y in ys: a, b = U(y, 0), U(y, .035)[::-1]; v += [Vector(p) for p in a + b]
        tub = mesh("tub", v, grid_faces(60, 16), B_, True, P); tub.data.materials.append(R_); tub.data.materials.append(mat("cabin", (.16, .10, .065), .8, bump=(90, .4), vary=.5))
        for p in tub.data.polygons: p.material_index = 2 if (p.index % 60) >= 29 else 0
        # window frames, windscreen, side panes, roof
        F = []; wz, sl = s.WZ - .02, s.SILL; fr = lambda pts, r=.026: F.append(tube(W_, pts, r, P, n=8))
        for q in (-1, 1): fr([(q * .52, -.72, 1.62), (q * .56, -.46, 2.0), (q * .57, -.26, wz)]); fr([(q * .615, .42, sl - .02), (q * .60, .42, wz)]); fr([(q * .60, 1.10, sl - .02), (q * .57, 1.06, wz)]); fr([(q * float(hw(y)) * 1.0, y, sl) for y in np.linspace(-.70, 1.12, 12)], .024); fr([(q * .57, -.26, wz), (q * .585, .4, wz), (q * .57, 1.08, wz)], .03); fr([(q * .545, -.70, sl), (q * .52, -.72, 1.62)])
        fr([(x, -.72 - .03 * (1 - (x / .52) ** 2), 1.62 + .055 * (1 - (x / .52) ** 2)) for x in np.linspace(-.52, .52, 11)], .024); fr([(-.57, -.26, wz), (0, -.30, wz + .01), (.57, -.26, wz)], .028); fr([(0, -.752, 1.675), (0, -.50, 2.04), (0, -.30, wz)], .014); join(F)
        gl = glassm((.80, .88, .90), .03); s.screen = patch(gl, lambda u, v: Vector((lerp(-.52, .52, u) * (1 + .09 * v), lerp(-.72, -.27, v) - .03 * (1 - (2 * u - 1) ** 2) * (1 - v), lerp(1.63, wz, v) + .055 * (1 - (2 * u - 1) ** 2) * (1 - v))), 14, 10, P); s.panes = [patch(gl, lambda u, v, q=q: Vector((q * lerp(.60, .575, v), lerp(.44, 1.07, u), lerp(sl, wz, v))), 5, 5, P) for q in (-1, 1)]
        # wing: one airfoil section swept along the span
        cw, hs = 1.42, 3.72; s.span = hs; prof = [(-.5, .0), (-.485, .035), (-.42, .075), (-.25, .112), (0, .115), (.25, .075), (.5, .008), (.5, -.004), (.2, -.022), (-.2, -.040), (-.42, -.034), (-.485, -.018)]; pr = np.array(prof); sec = []; xs = [-hs, -hs + .02, -hs + .09, -hs + .22] + list(np.linspace(-hs + .5, hs - .5, 21)) + [hs - .22, hs - .09, hs - .02, hs]
        for x in xs: e = max(0, 1 - (hs - abs(x)) / .24); k = math.sqrt(max(.02, 1 - e * e)); c_ = cw * (1 - .10 * abs(x) / hs) * lerp(.72, 1, k); sec.append([(x, .40 + p[0] * c_, s.WZ + .05 + .028 * abs(x) + p[1] * lerp(.18, 1.15, k)) for p in pr])
        s.wing = loft(sec, W_, parent=P, fmat=lambda c: 1 if hs - .95 < abs(c.x) < hs - .45 else 0, mats=[R_]); s.wing["part"] = "wing"
        G = []; groove = mat("groove", (.03, .028, .026), .8)
        for q in (-1, 1):
            G += [tube(groove, [(q * x, .40 + p[0] * cw * (1 - .10 * x / hs), s.WZ + .0515 + .028 * x + p[1] * 1.15) for p in pr[1:7]], .0035, P, n=4) for x in (.75, 1.45, 2.15, 2.85)]; G.append(tube(groove, [(q * x, .84, s.WZ + .058 + .028 * x + .075) for x in (1.3, 2.4, 3.4)], .0045, P, n=4)); G.append(tube(al, [(q * .56, -.02, .86), (q * 1.95, .16, s.WZ + .08)], .034, P, n=10, flat=.55)); G.append(tube(al, [(q * .56, .62, .86), (q * 1.95, .52, s.WZ + .08)], .028, P, n=10, flat=.55))
            G += [tube(al, [(q * .46, .0, .72), (q * .74, .0, .54), (q * .93, .0, .335)], .040, P, n=10, flat=.6), tube(al, [(q * .46, .36, .72), (q * .93, .0, .335)], .022, P, n=8)]
        # tail feathers
        def fin(pts, th, axis, col):
            q = np.array(smoothprof(pts, 4)); c = q.mean(0); rings = []
            for k, w in ((.93, -1), (.985, -.8), (1, -.3), (1, .3), (.985, .8), (.93, 1)): rings.append([((w * th, *(c + (p - c) * k)) if axis == 0 else (*(c + (p - c) * k)[::1], w * th)) for p in q])
            return loft(rings, col, parent=P)
        fin([(2.75, 1.70), (3.05, 2.02), (3.42, 2.52), (3.80, 2.56), (3.98, 2.30), (3.98, 1.62), (3.80, 1.30), (3.45, 1.45)], .026, 0, R_)
        for q in (-1, 1): h = fin([(q * .03, 3.05), (q * .55, 3.10), (q * 1.18, 3.26), (q * 1.36, 3.50), (q * 1.22, 3.76), (q * .5, 3.86), (q * .03, 3.86)], .024, 2, W_); h.location.z = 1.56
        # cowling face, engine cylinders, exhaust, spinner
        for q in (-1, 1): G.append(ball(dk, 1, P, (q * .19, -1.605, 1.24), None, (.095, .05, .12), n=20)); G.append(tube(al, [(q * .19 + .105 * math.cos(a), -1.628, 1.24 + .13 * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]], .013, P, closed=True, n=6)); G.append(tube(M_["rust"], [(q * .26, -1.05, .74), (q * .30, -1.12, .64), (q * .31, -1.02, .55)], .038, P, n=12)); G += [ball(M_["steel"], 1, P, (q * .485, -1.30 + j * .22, 1.35), None, (.05, .07, .07), n=14) for j in range(3)]
        lampg = glow((1, .86, .62), 0.); s.lampm = mat("planelamp", (1, .84, .58), .2, emit=1.); G.append(ball(s.lampm, 1, P, (0, -1.632, 1.02), None, (.085, .035, .085), n=20)); G.append(tube(M_["chrome"], [(.095 * math.cos(a), -1.63, 1.02 + .095 * math.sin(a)) for a in np.linspace(0, 2 * pi, 25)[:-1]], .012, P, closed=True, n=6)); join(G)
        s.prop = anim(empty(P, (0, -1.70, 1.24))); s.prop.rotation_mode = "XYZ"; ball(R_, 1, s.prop, (0, -.02, 0), None, (.125, .19, .125), n=28); wd = woodm((.17, .075, .032), 2, .3); Bl = []
        for q in (-1, 1): Bl.append(loft([[(math.cos(a) * w * math.cos(tw) , math.sin(a) * t + math.cos(a) * w * math.sin(tw), q * z) for a in np.linspace(0, 2 * pi, 17)[:-1]][::int(q)] for z, w, t, tw in ((.05, .05, .035, .9), (.18, .065, .030, .75), (.40, .092, .022, .5), (.62, .088, .015, .35), (.76, .062, .010, .3), (.81, .028, .006, .28))], wd, parent=s.prop)); Bl.append(loft([[(math.cos(a) * w * math.cos(tw) * 1.03, math.sin(a) * (t + .003) + math.cos(a) * w * math.sin(tw), q * z) for a in np.linspace(0, 2 * pi, 17)[:-1]][::int(q)] for z, w, t, tw in ((.665, .083, .014, .34), (.76, .064, .011, .3), (.815, .030, .008, .28))], mat("tipy", (.62, .42, .05), .4, bump=(50, .2)), parent=s.prop))
        s.blades = anim(join(Bl)); s.disc = anim(ghost(lathe([(.10, 0), (.82, 0)], s._disc(), 64, parent=s.prop, cap=False, rot=(pi / 2, 0, 0))))
        s.wheels = []
        for q in (-1, 1): w = anim(empty(P, (q * 1.0, 0, .30))); w["fixed"] = 1; s.wheel(w, .30, .085); s.wheels.append(w)
        tw = anim(empty(P, (0, 3.42, 1.02))); s.wheel(tw, .11, .04); s.wheels.append(tw); tube(al, [(0, 3.30, 1.30), (0, 3.42, 1.14), (0, 3.42, 1.02)], .024, P, n=8); s.tp = math.atan2(1.02 - .11, 3.42)
        if rivets:
            pts = []
            for y in (-1.44, -1.08, -.72, 1.2, 1.62, 2.04, 2.46, 2.9, 3.3): r_ = ring_(y, float(hw(y)) + .001, float(zb(y)) - .001, float(zt(y)) + .001, 44, 2.6 if y < 1 else lerp(2.9, 2.1, clamp((y - 1.1) / 2))); pts += r_
            for q in (-1, 1): pts += [(q * (float(hw(y)) + .001), y, s.SILL - .05) for y in np.linspace(-.66, 1.08, 34)]
            for x in (.72, .78, 1.42, 1.48, 2.12, 2.18, 2.82, 2.88):
                for q in (-1, 1):
                    for sf in (0, 1):
                        for t in np.linspace(.03, .97, 24): i = (np.linspace(1, 6, 200), np.linspace(11, 7, 200))[sf]; a = i[int(t * 199)]; j = int(a) if a < 11 else 10; p = pr[j] + (pr[min(j + 1, 11)] - pr[j]) * (a - j); pts.append((q * x, .40 + p[0] * cw * (1 - .10 * x / hs), s.WZ + .05 + .028 * x + p[1] * 1.15))
            dots(metal((.40, .39, .37), .4), pts, .0085, P, 6)
        if seat: s._cockpit(P, dk, al)
    def _disc(s):
        k = "propdisc"
        if k in MATS: return MATS[k]
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (.34, .30, .26, 1); e.inputs[1].default_value = .55; x = N("ShaderNodeMixShader"); c = N("ShaderNodeTexCoord"); s_ = N("ShaderNodeSeparateXYZ"); L(c.outputs["Object"], s_.inputs[0]); a = N("ShaderNodeMath"); a.operation = "ARCTAN2"; L(s_.outputs[0], a.inputs[0]); L(s_.outputs[1], a.inputs[1]); w = N("ShaderNodeMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = 1; L(a.outputs[0], w.inputs[0]); c2 = N("ShaderNodeMath"); c2.operation = "COSINE"; L(w.outputs[0], c2.inputs[0]); ab = N("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L(c2.outputs[0], ab.inputs[0]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .55; r.inputs[2].default_value = 1; r.inputs[3].default_value = .07; r.inputs[4].default_value = .34; L(ab.outputs[0], r.inputs[0]); L(r.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); MATS[k] = m; return m
    def wheel(s, p, r, w):
        ru, al = s.M["rubber"], s.M["steel"]; k = r / .30; pr = [(r * .62, -w * .7), (r * .80, -w), (r * .94, -w * .82), (r, -w * .35), (r, w * .35), (r * .94, w * .82), (r * .80, w), (r * .62, w * .7)]; L = [lathe(smoothprof(pr, 4), ru, 48, rot=(0, pi / 2, 0)), lathe([(.001, -w * .55), (r * .30, -w * .62), (r * .58, -w * .45), (r * .66, -w * .74), (r * .66, w * .74), (r * .58, w * .45), (r * .30, w * .62), (.001, w * .55)], al, 32, rot=(0, pi / 2, 0))]
        L += [box(ru, w * 1.1, .014 * k, .030 * k, None, (0, (r + .001) * math.cos(a), (r + .001) * math.sin(a)), (a + pi / 2, 0, 0), .003) for a in np.linspace(0, 2 * pi, 29)[:-1]]; j = join(L); j.parent = p
    def _cockpit(s, P, dk, al):
        """Panel with glowing dials, worn stick, padded seat."""
        L = []; pn = mat("panel", (.045, .040, .038), .55, bump=(130, .35), vary=.6, vscale=8, col2=(.11, .095, .08)); L.append(box(pn, 1.0, .05, .46, P, (0, -.68, 1.40), None, .03, 3)); s.needles = []; face = mat("dialface", (.90, .74, .42), .5, emit=.55); mk = mat("dialmk", (.015, .012, .010), .6); ndl = mat("needle", (.62, .05, .02), .4)
        for x, z, r in ((-.36, 1.48, .070), (-.19, 1.50, .080), (0, 1.505, .085), (.19, 1.50, .080), (.36, 1.48, .070), (-.28, 1.315, .058), (-.12, 1.315, .058), (.12, 1.315, .058), (.28, 1.315, .058)):
            L += [cyl(face, r * .88, .010, P, (x, -.652, z), (-pi / 2, 0, 0), n=32), tube(s.M["chrome"], [(x + r * math.cos(a), -.645, z + r * math.sin(a)) for a in np.linspace(0, 2 * pi, 33)[:-1]], .0085, P, closed=True, n=8)]
            L += [box(mk, .004, .004, r * (.20 if i % 3 else .32), P, (x + r * .70 * math.sin(a), -.640, z + r * .70 * math.cos(a)), (0, a, 0), 0) for i, a in enumerate(np.linspace(-2.3, 2.3, 13))]; nd = anim(empty(P, (x, -.637, z))); box(ndl, .007, .004, r * .72, nd, (0, 0, r * .26), None, 0); ball(mk, .010, nd, n=8); s.needles.append(nd)
        for i in range(6): L += [cyl(s.M["chrome"], .010, .035, P, (-.42 + i * .168, -.652, 1.215), (-pi / 2, 0, 0), n=10), ball(mat("knob%d" % (i % 3), ((.4, .02, .02), (.03, .03, .03), (.6, .5, .3))[i % 3], .3, coat=.6), .016, P, (-.42 + i * .168, -.612, 1.215), n=10)]
        le = cloth("seatle", (.20, .070, .030), "leather"); L += [box(le, .60, .52, .13, P, (0, .22, .80), None, .05, 4), box(le, .60, .13, .66, P, (0, .56, 1.12), (-.14, 0, 0), .05, 4), box(dk, .54, .46, .10, P, (0, .22, .69))]; L += [tube(le, [(x, -.03, .872), (x, .22, .878), (x, .46, .870)], .014, P, n=6) for x in (-.18, 0, .18)]; join(L)
        s.stick = anim(empty(P, (0, -.24, .70))); sk = [tube(metal((.30, .28, .26), .4), [(0, 0, 0), (0, .02, .18), (0, .04, .36)], .014, s.stick, n=10), tube(cloth("gripl", (.10, .042, .020), "leather"), [(0, .04, .32), (0, .045, .38), (0, .052, .46)], .0165, s.stick, n=12), ball(s.M["chrome"], .019, s.stick, (0, .053, .474), n=12)]; join(sk)
    def pose(s, loc, rz=0, pitch=0., roll=0., spin=0., rpm=1., lamp=0., stick=(0, 0), t=0.):
        """pitch>0 lifts the nose; ground attitude is s.tp.  rpm 0..1 fades between real blades and the blurred disc."""
        s.root.location = loc; s.root.rotation_euler = (0, 0, rz); s.att.rotation_euler = (-pitch, roll, 0); s.prop.rotation_euler = (0, spin, 0); f = ss(.25, .5, rpm); s.disc.scale = (1, 1, 1) if f > .5 else (0, 0, 0); s.blades.scale = (1, 1, 1) if f <= .5 else (0, 0, 0)
        if hasattr(s, "stick"): s.stick.rotation_euler = (stick[0], stick[1], 0)
        for i, n in enumerate(getattr(s, "needles", ())): n.rotation_euler = (0, 1.2 * math.sin(i * 2.1) + .25 * nz(t * 2.5, i) * (rpm > .2), 0)
        for w in s.wheels: w.rotation_euler = (getattr(s, "roll_", 0) * (1 if w.get("fixed") else 2.7), 0, 0)
    def grab(s, c):
        """Swing the stick so that its handle runs through the closed right hand."""
        h = c.arms["R"][2]; m = Matrix.Identity(4); q = h
        while q and q is not s.att: m = Matrix.LocRotScale(q.location, q.rotation_quaternion if q.rotation_mode == "QUATERNION" else q.rotation_euler, q.scale) @ m; q = q.parent
        p = m @ (Vector((.046, 0, -.064)) * 1.15 * c.hs); d = p - Vector((0, -.24, .70)); L = math.hypot(.40, .046); a0 = math.atan2(.046, .40); s.stick.rotation_euler = (-(math.atan2(d.y, d.z) - a0) , math.atan2(d.x, math.hypot(d.y, d.z)), 0); k = d.length / L; s.stick.scale = (1, 1, k)
    def sit(s, c, **k):
        """Pilot in the seat, right hand on the stick."""
        c.root.parent = s.att; d = dict(loc=(0, .24, .885 - c.hipz + .20), fL=(.17, -.62, c.hipz - .38, -.25), fR=(-.17, -.62, c.hipz - .38, -.25)); return {**d, **k}

FPS = 24
MISS = {}
def wm(o):
    m = Matrix.LocRotScale(o.location, o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler, o.scale); return wm(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m
def lerp3(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def blink(t, *ts): return max([0] + [1 - abs(t - x) / .10 for x in ts if abs(t - x) < .10])
def snap(o, c, q, g, want, local=None):
    """If the arm could not quite reach, the prop stays in the hand, not in the air."""
    sd = 1 if q == "L" else -1; o.location = Vector(o.location) + wm(c.arms[q][2]) @ ((local or gc(c, sd, g)) * 1.15 * c.hs) - Vector(want)
def fdir(rz): return Vector((math.sin(rz), -math.cos(rz), 0))
def towards(p, q): d = Vector(q) - Vector(p); return math.atan2(d.x, -d.y)
def gc(c, sd, g="bar"): q = c.G.get(g, c.G["bar"]); return Vector((-sd * q[0], q[2] if len(q) > 2 else 0, q[1]))      # middle of what the hand holds, hand units
def hold(c, H, **k):
    """Pose c so that chosen points of its hands land exactly on world points.  H[side] = (world point, finger direction, palm direction, hand pose[, local point])."""
    for q, h in H.items(): k["g" + q.lower()] = h[3]; k["a" + q] = (h[1], h[2])
    c.pose(**k); T = {}
    for it in range(5):
        M = c._tm(); Mi = M.inverted()
        for q, h in H.items():
            sd = 1 if q == "L" else -1; g = (h[4] if len(h) > 4 else gc(c, sd, h[3])) * 1.15 * c.hs; X = wm(c.arms[q][2]); cur = X @ g; w0 = T.get(q) or M @ (c.arms[q][1].location + c.arms[q][1].rotation_quaternion @ Vector((0, 0, -c.al[1]))); T[q] = w0 + (Vector(h[0]) - cur); k[q] = tuple(Mi @ T[q])
        c.pose(**k)
    e = max((wm(c.arms[q][2]) @ ((h[4] if len(h) > 4 else gc(c, 1 if q == "L" else -1, h[3])) * 1.15 * c.hs) - Vector(h[0])).length for q, h in H.items()); MISS[c.name] = max(MISS.get(c.name, 0), e); return e
def carry(o, c, q, at, X, Y, Z):
    """Prop follows the hand rigidly.  at: hand-local point (hand units); X, Y, Z: the prop's axes in hand space (for the left hand x is mirrored)."""
    sd = 1 if q == "L" else -1; M = wm(c.arms[q][2]); R = M.to_3x3().normalized(); fx = lambda v: Vector((-sd * v[0], v[1], v[2])); x, z = R @ fx(X), R @ fx(Z); y = z.cross(x); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); o.location = M @ (fx(at) * 1.15 * c.hs)
def walkp(c, d, st=.24, lift=.075, w=None, bob=.022):
    """Feet stay planted while they carry weight; d = distance walked."""
    ph = d / (4 * st); w = w or abs(c.legs["L"][3].x) + .015
    def foot(p):
        p %= 1.
        if p < .5: return st * (1 - 4 * p), 0., 0.
        q = (p - .5) * 2; return st * (-1 + 2 * (q * q * (3 - 2 * q))), math.sin(q * pi) * lift, .45 * math.sin(q * pi)
    a, b = foot(ph), foot(ph + .5); return dict(fL=(w, -a[0], a[1], -a[2]), fR=(-w, -b[0], b[1], -b[2]), hz=-.045 + bob * abs(math.sin(2 * pi * ph)), lean=(.05, .035 * math.sin(2 * pi * ph), 0)), math.sin(2 * pi * ph)
def swing(c, sw, a=.14): x = c.wide - .01; return dict(L=(x, -.05 - a * sw, c.shz - sum(c.al) * .93), R=(-x, -.05 + a * sw, c.shz - sum(c.al) * .93))
def settle(w, c, k):
    """Blend a walk into standing still (k=1 stands)."""
    x = abs(c.legs["L"][3].x) + .015; w = dict(w); w["fL"] = tuple(lerp(a, b, k) for a, b in zip(w["fL"], (x, 0, 0, 0))); w["fR"] = tuple(lerp(a, b, k) for a, b in zip(w["fR"], (-x, 0, 0, 0))); w["hz"] = lerp(w["hz"], -.012, k); w["lean"] = tuple(v * (1 - k) for v in w["lean"]); return w
def swing(c, sw, a=.14): x = c.wide - .01; return dict(L=(x, -.05 - a * sw, c.shz - sum(c.al) * .93), R=(-x, -.05 + a * sw, c.shz - sum(c.al) * .93))
def walkie(ant=.13):
    bk, gr = mat("wt_b", (.022, .023, .026), .5, bump=(150, .3)), mat("wt_g", (.10, .10, .11), .6); L = [box(bk, .035, .032, .150, None, None, None, .012, 4), cyl(bk, .0062, ant, None, (.010, 0, .074), n=10), ball(bk, .009, None, (.010, 0, .074 + ant), n=10), cyl(gr, .008, .012, None, (-.009, 0, .074), n=12)] + [box(gr, .026, .003, .0035, None, (0, -.0175, .030 + i * .008), None, 0) for i in range(5)] + [box(mat("wt_l", (.95, .12, .05), .3, emit=3.), .005, .003, .005, None, (-.010, -.0178, .070), None, 0)]; o = anim(join(L)); return o
def stick(o, c, q, rot=None):
    """Prop follows the hand: its middle in the grip, long axis across the palm."""
    sd = 1 if q == "L" else -1; X = wm(c.arms[q][2]); o.location = X @ (gc(c, sd) * 1.15 * c.hs); M3 = X.to_3x3().normalized(); a = M3 @ Vector((0, 1, 0)); a = a if a.z > 0 else -a; b = M3 @ Vector((-sd, 0, 0)); b = (b - a * a.dot(b)).normalized(); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix((a.cross(b) * -1, b * -1, a)).transposed().to_quaternion() if (a.cross(b) * -1).cross(b * -1).dot(a) > 0 else Matrix((a.cross(b), b * -1, a)).transposed().to_quaternion()
