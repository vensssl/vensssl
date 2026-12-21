import { THREE, sculpt, furOn, ell, cap, blend, carve, rgb, mix3, clamp, smooth, lerp, noise, Kit, M, box, ball, rod, lathe, MAT, mesh, group, bake, material } from "./kit.js";

const BR = "#6b4129", DK = "#3f2415", LT = "#b08256", MZ = "#cda274", SKIN = "#3a2a26";
const cache = {};
const once = (k, f) => (cache[k] ??= f());

// ---- eyes shared by every character: white, iris, pupil, catchlight, lids
export function eye(r, iris = "#5b2f12", lid = BR, wide = 1) {
  const k = new Kit(), capG = (rr, a) => { const g = new THREE.SphereGeometry(rr, 28, 10, 0, Math.PI * 2, 0, a); g.rotateX(Math.PI / 2); return g; };
  k.add(ball(r, 32, 24), "#f6efe4", 0.18).add(capG(r * 1.012, 0.78), iris, 0.12).add(capG(r * 1.016, 0.8), "#1c0d06", 0.2, null);
  const e = new Kit(); e.add(ball(r, 32, 24), "#f6efe4", 0.2).add(capG(r * 1.01, 0.82), "#23110a", 0.12).add(capG(r * 1.018, 0.74), iris, 0.12).add(capG(r * 1.026, 0.46), "#0a0504", 0.08);
  e.add(ball(r * 0.13, 10, 8), "#ffffff", 0.05, M(-r * 0.24, r * 0.28, r * 0.96)).add(ball(r * 0.06, 8, 6), "#ffffff", 0.05, M(r * 0.28, -r * 0.24, r * 0.97));
  const ballM = mesh(e.geometry(), MAT.eye ??= material({ rim: 0, glow: 0.22 }), false);
  const half = (s) => { const g = new THREE.SphereGeometry(r * 1.09, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2 + 0.06); if (s < 0) g.rotateX(Math.PI); return mesh(new Kit().add(g, lid, 0.8).geometry(), MAT.two, false); };
  const up = half(1), lo = half(-1), g = group(ballM, up, lo);
  g.set = (open, gx = 0, gy = 0) => { open = open < 0.35 ? open * 1.31 : 0.46 + (open - 0.35) * 0.86; up.rotation.x = lerp(0.75, -1.25, open); lo.rotation.x = lerp(-0.6, 0.95, clamp(open * 1.75)); ballM.rotation.set(-gy * 0.5, gx * 0.55, 0); };
  g.set(0.6); return g;
}

const bodyG = (n) => once("body" + n, () => {
  const f = blend(0.13, ell(0, 0.42, 0, 0.36, 0.42, 0.33), ell(0, 0.76, 0, 0.27, 0.27, 0.24), ell(0.25, 0.2, 0.08, 0.19, 0.2, 0.25), ell(-0.25, 0.2, 0.08, 0.19, 0.2, 0.25), ell(0, 0.14, -0.2, 0.2, 0.13, 0.2));
  const col = (x, y, z, nn) => mix3(BR, LT, smooth((nn[2] - 0.45) * 2.2) * smooth((0.24 - Math.abs(x)) * 7) * 0.8);
  const g = sculpt(f, [-0.6, -0.1, -0.55], [0.6, 1.15, 0.5], 0.03, col);
  return [g, furOn(g, n, (x, y, z, nn) => ({ len: 0.085, flow: [x * 0.8, -1.2, -0.25 * Math.sign(z)], color: col(x, y, z, nn) }), { width: n < 9000 ? 0.016 : 0.0055, seed: 11 })];
});
const headF = blend(0.09, ell(0, 0.2, 0, 0.3, 0.265, 0.27), ell(0.16, 0.1, 0.13, 0.15, 0.13, 0.14), ell(-0.16, 0.1, 0.13, 0.15, 0.13, 0.14), ell(0, 0.13, 0.25, 0.15, 0.11, 0.12), ell(0.13, 0.335, 0.15, 0.1, 0.05, 0.09), ell(-0.13, 0.335, 0.15, 0.1, 0.05, 0.09), ell(0, 0.0, 0.17, 0.12, 0.07, 0.12));
const EY = [0.128, 0.25, 0.222], ER = 0.096;
const headG = (n) => once("head" + n, () => {
  const mouth = blend(0.03, cap([-0.09, 0.02, 0.33], [0, 0.045, 0.37], 0.018), cap([0.09, 0.02, 0.33], [0, 0.045, 0.37], 0.018));
  const f = carve(0.03, carve(0.02, headF, blend(0.001, ell(EY[0], EY[1], EY[2], ER, ER, ER), ell(-EY[0], EY[1], EY[2], ER, ER, ER))), mouth);
  const muz = (x, y, z) => smooth((0.155 - Math.hypot(x * 0.9, (y - 0.1) * 1.15, (z - 0.32) * 0.9)) * 14);
  const col = (x, y, z) => { const c = mix3(mix3(BR, DK, smooth((y - 0.34) * 6) * 0.5), MZ, muz(x, y, z)); return mouth(x, y, z) < 0.012 ? [0.02, 0.006, 0.005] : c; };
  const g = sculpt(f, [-0.42, -0.14, -0.36], [0.42, 0.56, 0.46], 0.017, col);
  const fur = furOn(g, n, (x, y, z, nn) => {
    const de = Math.min(Math.hypot(x - EY[0], y - EY[1], z - EY[2]), Math.hypot(x + EY[0], y - EY[1], z - EY[2]));
    if (de < ER * 1.3 || Math.hypot(x / 0.085, (y - 0.185) / 0.06, (z - 0.37) / 0.06) < 1 || mouth(x, y, z) < 0.02) return null;
    const m = muz(x, y, z), side = smooth((Math.abs(x) - 0.17) * 8);
    return { len: lerp(lerp(0.05, 0.028, m), 0.085, side), flow: [x * 2.4, (y - 0.17) * 1.3 - side * 0.5, -1], color: col(x, y, z), lift: 0.4 };
  }, { width: n < 9000 ? 0.013 : 0.0042, seed: 5 });
  return [g, fur];
});
const armG = (n) => once("arm" + n, () => {
  const f = blend(0.06, cap([0, 0, 0], [0.03, -0.17, 0.05], 0.09, 0.07), cap([0.03, -0.17, 0.05], [0.0, -0.27, 0.15], 0.07, 0.05));
  const g = sculpt(f, [-0.15, -0.36, -0.15], [0.16, 0.14, 0.26], 0.022, () => rgb(BR));
  const fur = furOn(g, n, (x, y, z) => ({ len: 0.055, flow: [0, -1, 0.5], color: mix3(BR, DK, smooth(-y * 3)) }), { width: n < 5000 ? 0.013 : 0.005, seed: 3 });
  const h = blend(0.025, ell(0, -0.29, 0.18, 0.05, 0.035, 0.055), ...[-1, 0, 1, 2].map((i) => cap([i * 0.022 - 0.01, -0.295, 0.21], [i * 0.034 - 0.015, -0.315, 0.275], 0.016, 0.011)));
  return [g, fur, sculpt(h, [-0.1, -0.38, 0.08], [0.1, -0.22, 0.32], 0.011, () => rgb(SKIN), 0.5)];
});
const footG = () => once("foot", () => sculpt(blend(0.04, ell(0, 0.045, 0.02, 0.085, 0.05, 0.13), ...[-2, -1, 0, 1, 2].map((i) => cap([i * 0.03, 0.04, 0.08], [i * 0.062, 0.03, 0.24 - Math.abs(i) * 0.02], 0.026, 0.02)), ell(0, 0.022, 0.15, 0.11, 0.014, 0.08)), [-0.2, -0.05, -0.16], [0.2, 0.14, 0.32], 0.016, () => rgb(SKIN), 0.5));
const tailG = () => once("tail", () => {
  const f0 = blend(0.1, ell(0, 0, -0.42, 0.19, 0.045, 0.33), cap([0, 0.02, 0.05], [0, 0, -0.2], 0.09, 0.07));
  const f = (x, y, z) => f0(x, y, z) + (z < -0.13 ? 0.006 * Math.abs(Math.sin(x * 42 + Math.floor(z * 14) * 1.57)) * Math.abs(Math.sin(z * 44)) : 0);
  return sculpt(f, [-0.28, -0.14, -0.82], [0.28, 0.18, 0.18], 0.0145, (x, y, z) => mix3("#2f2320", "#4b3a34", noise(x * 20, z * 20)), 0.55);
});

export function goggles() {
  const k = new Kit(), leather = "#5a3319";
  const capF = (x, y, z) => Math.max(headF(x, y, z) - 0.055, -(y - 0.2 - z * 0.62));
  k.add(once("cap", () => sculpt(capF, [-0.46, 0.0, -0.44], [0.46, 0.62, 0.42], 0.022, (x, y, z) => mix3(leather, "#7b4a26", noise(x * 9, y * 9, z * 9)), 0.55)));
  for (const s of [-1, 1]) {
    const m = M(s * 0.112, 0.458, 0.292, -0.6, s * 0.2, 0);
    k.add(new THREE.TorusGeometry(0.086, 0.021, 14, 32), "#b98f4a", 0.28, m).add(new THREE.SphereGeometry(0.08, 24, 8, 0, 6.3, 0, 1.2), "#8fd0dc", 0.06, m.clone().multiply(M(0, 0, -0.02, Math.PI / 2, 0, 0, 1, 0.75, 1)));
    k.add(ell2(0.075, 0.1, 0.045), leather, 0.6, M(s * 0.335, 0.16, -0.02, 0, s * 1.57, 0));
  }
  k.add(box(0.07, 0.025, 0.03, 0.01), "#3a2010", 0.6, M(0, 0.462, 0.315, -0.6));
  k.add(once("strap", () => sculpt((x, y, z) => Math.max(headF(x, y, z) - 0.075, Math.abs(y - 0.31 - z * 0.42) - 0.028), [-0.48, 0.0, -0.46], [0.48, 0.62, 0.32], 0.016, () => rgb("#2c1a0d"), 0.55)));
  return mesh(k.geometry());
}
const ell2 = (a, b, c) => { const g = ball(1, 20, 14); g.scale(a, b, c); return g; };
export function bow(color = "#ff5f8f") {
  const k = new Kit();
  for (const s of [-1, 1]) k.add(ell2(0.095, 0.07, 0.035), color, 0.5, M(s * 0.085, 0, 0, 0, 0, s * 0.35));
  k.add(ball(0.036, 14, 10), color, 0.45); const m = mesh(k.geometry()); m.position.set(0.17, 0.47, 0.09); m.rotation.set(-0.4, 0.2, -0.45); return m;
}
export function pilotCap() {
  const k = new Kit(), navy = "#1d2a4d";
  k.add(lathe([[0, 0.17], [0.28, 0.16], [0.35, 0.12], [0.3, 0.05], [0.275, 0], [0, 0]]), navy, 0.6).add(new THREE.CylinderGeometry(0.282, 0.282, 0.055, 40), "#d8b04a", 0.3, M(0, 0.03, 0));
  k.add(new THREE.CylinderGeometry(0.29, 0.31, 0.018, 40, 1, false, -1.15, 2.3), "#0c0f18", 0.15, M(0, -0.0, 0.085, 0.28));
  k.add(ell2(0.05, 0.05, 0.02), "#f1cf63", 0.2, M(0, 0.09, 0.325)); for (const s of [-1, 1]) k.add(ell2(0.07, 0.02, 0.012), "#f1cf63", 0.2, M(s * 0.08, 0.1, 0.318, 0, s * 0.25, s * 0.2));
  const m = mesh(k.geometry()); m.position.set(0, 0.405, -0.02); m.rotation.x = -0.1; return m;
}

// detail 1 = close-up hero, 0 = far crowd
export function makeBeaver({ detail = 1, goggles: gog = false, bow: bw = null, cap: pc = false, lashes = false, wide = 1 } = {}) {
  const q = detail >= 1 ? [46000, 34000, 6000] : detail > 0 ? [16000, 12000, 2500] : [2600, 1800, 350];
  const part = (a) => group(...a.map((g, i) => mesh(g, i === 1 ? MAT.fur : MAT.solid, i !== 1)));
  const root = new THREE.Group(), body = part(bodyG(q[0])), head = part(headG(q[1])); head.position.set(0, 0.93, 0.03);
  const face = new Kit();
  face.add(ell2(0.078, 0.052, 0.045), "#1d1210", 0.2, M(0, 0.187, 0.365)); for (const s of [-1, 1]) face.add(ell2(0.018, 0.014, 0.014), "#050303", 0.5, M(s * 0.03, 0.175, 0.405));
  for (const s of [-1, 1]) face.add(box(0.056, 0.115, 0.026, 0.012), (x, y) => mix3("#f3cf8a", "#fff0cf", smooth((0.03 - y) * 12)), 0.22, M(s * 0.03, -0.002, 0.358, 0.06, 0, s * -0.03));
  const whisk = new Kit(); for (const s of [-1, 1]) for (let i = 0; i < 5; i++) whisk.add(rod([s * 0.09, 0.11 - i * 0.012, 0.33], [s * (0.33 + i * 0.01), 0.17 - i * 0.05, 0.3], 0.0028, 0.0008, 5), "#e9dcc6", 0.5);
  head.add(mesh(face.geometry())); if (detail > 0) head.add(mesh(whisk.geometry(), MAT.solid, false));
  for (const s of [-1, 1]) { const e = mesh(new Kit().add(ell2(0.082, 0.085, 0.04), DK, 0.9).add(ell2(0.05, 0.055, 0.03), "#a56a4c", 0.8, M(0, -0.005, 0.022)).geometry()); e.position.set(s * 0.245, 0.415, -0.03); e.rotation.set(-0.1, s * 0.45, -s * 0.4); if (!gog) head.add(e); }
  const eyes = [-1, 1].map((s) => { const e = eye(ER * 0.98, "#8a4a1c", "#7a4b2e"); e.position.set(s * EY[0], EY[1], EY[2]); e.rotation.y = s * 0.16; head.add(e); return e; });
  if (lashes) { const k = new Kit(); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) k.add(rod([s * (0.125 + i * 0.022), 0.305 - i * 0.008, 0.268 - i * 0.012], [s * (0.15 + i * 0.045), 0.375 - i * 0.02, 0.285 - i * 0.02], 0.0065, 0.002, 6), "#150b07", 0.5); head.add(mesh(k.geometry(), MAT.solid, false)); }
  if (gog) head.add(goggles()); if (bw) head.add(bow(bw)); if (pc) head.add(pilotCap());
  const arms = [-1, 1].map((s) => { const g = armG(q[2]), a = group(mesh(g[0]), mesh(g[1], MAT.fur, false), mesh(g[2])), w = group(a); a.scale.x = s; w.position.set(s * 0.255, 0.77, 0.07); body.add(w); return w; });
  const feet = [-1, 1].map((s) => { const f = mesh(footG()); f.position.set(s * 0.21, 0, 0.2); f.rotation.y = s * 0.3; return f; });
  const tail = mesh(tailG()); tail.position.set(0, 0.1, -0.3); body.add(head, tail); root.add(body, ...feet);
  const b = { root, body, head, arms, tail, feet, eyes };
  b.pose = ({ yaw = 0, pitch = 0, roll = 0, open = 0.6, gx = 0, gy = 0, aL = [0, 0, 0], aR = [0, 0, 0], tail: tl = 0, sq = 0, lean = 0, tw = 0 } = {}) => {
    head.rotation.set(pitch, yaw, roll); const [oL, oR] = Array.isArray(open) ? open : [open, open]; eyes[0].set(oL, gx, gy); eyes[1].set(oR, gx, gy);
    arms[0].rotation.set(aL[0], aL[1], aL[2]); arms[1].rotation.set(aR[0], aR[1], aR[2]); tail.rotation.x = tl; body.scale.set(1 + sq * 0.5, 1 - sq, 1 + sq * 0.5); body.rotation.set(lean, tw, 0);
  };
  b.pose(); return b;
}
export const blink = (t, ...at) => { let k = 0; for (const a of at) k = Math.max(k, 1 - Math.abs(clamp((t - a) / 0.09, -1, 1))); return 1 - k; };
export const crowdBeaver = (o = {}, p = {}) => { const b = makeBeaver({ detail: 0, ...o }); if (o.noFeet) { b.feet.forEach((f) => (f.visible = false)); b.tail.visible = false; } b.pose({ open: 0.75, ...p }); return bake(b.root); };
export { ell2 };
