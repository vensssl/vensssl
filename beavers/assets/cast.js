// Officer, townsman, horse.
import { THREE, sculpt, furOn, ell, cap, blend, carve, rgb, mix3, clamp, smooth, lerp, noise, Kit, M, box, ball, rod, lathe, MAT, mesh, group } from "./kit.js";
import { eye, ell2 } from "./beaver.js";

export function makeMan({ shirt = "#5d6b3c", pants = "#6b5a3c", hat = "ranger", hair = "#4a2f1c", stache = true, belly = 0, tie = "#3a2a1a", badge = true, skin = "#e0a27c", suspenders = null } = {}) {
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const torso = blend(0.16, ell(0, 1.42, 0, 0.42, 0.36, 0.27), ell(0, 1.12, 0.03 + belly * 0.05, 0.37 + belly * 0.08, 0.32, 0.29 + belly * 0.09), ell(0, 0.9, 0, 0.34, 0.18, 0.26), cap([-0.34, 1.62, 0], [0.34, 1.62, 0], 0.12));
  const seam = (x, y, z) => (z > 0.05 && Math.abs(x) < 0.014 ? 0.6 : 1) * (0.93 + 0.14 * noise(x * 7, y * 5, z * 7));
  const k = new Kit();
  k.add(sculpt(torso, [-0.65, 0.65, -0.5], [0.65, 1.85, 0.6], 0.045, (x, y, z) => { const c = y < 0.98 ? mix3(pants, "#000000", 0.05) : rgb(shirt), s = seam(x, y, z); return [c[0] * s, c[1] * s, c[2] * s]; }, 0.85));
  const r = 0.36 + belly * 0.07; k.add(new THREE.TorusGeometry(r, 0.035, 8, 40), "#3b2414", 0.5, M(0, 0.98, 0.02, Math.PI / 2, 0, 0, 1, 0.8, 1.6)); k.add(box(0.13, 0.1, 0.03, 0.015), "#d9b155", 0.25, M(0, 0.98, r * 0.8 + 0.055));
  if (badge) { for (const s of [-1, 1]) k.add(box(0.17, 0.17, 0.04, 0.02), mix3(shirt, "#000000", 0.18), 0.85, M(s * 0.2, 1.43, 0.235, -0.12, s * 0.35, 0)).add(box(0.18, 0.06, 0.05, 0.02), mix3(shirt, "#000000", 0.1), 0.85, M(s * 0.2, 1.51, 0.235, -0.12, s * 0.35, 0)); k.add(new THREE.CylinderGeometry(0.055, 0.055, 0.02, 6), "#f0c552", 0.2, M(0.21, 1.6, 0.22, Math.PI / 2 - 0.4, 0, 0)); }
  if (tie) k.add(ell2(0.045, 0.04, 0.03), tie, 0.6, M(0, 1.69, 0.215)).add(ell2(0.05, 0.22, 0.02), tie, 0.6, M(0, 1.47, 0.272, -0.06));
  if (suspenders) for (const s of [-1, 1]) { const q = [[0.15, 0.98, 0.41], [0.18, 1.2, 0.445], [0.2, 1.42, 0.37], [0.2, 1.6, 0.25], [0.19, 1.73, 0.1]]; for (let i = 0; i < 4; i++) k.add(rod([s * q[i][0], q[i][1], q[i][2]], [s * q[i + 1][0], q[i + 1][1], q[i + 1][2]], 0.035), suspenders, 0.7).add(ball(0.035, 12, 8), suspenders, 0.7, M(s * q[i][0], q[i][1], q[i][2])); }
  k.add(ell2(0.2, 0.06, 0.17), mix3(shirt, "#ffffff", 0.08), 0.85, M(0, 1.73, 0.01)); body.add(mesh(k.geometry()));
  const legs = [-1, 1].map((s) => { const q = new Kit(); q.add(sculpt(blend(0.05, cap([0, 0, 0], [0, -0.42, 0.015], 0.16, 0.12), cap([0, -0.42, 0.015], [0, -0.68, 0], 0.12, 0.125)), [-0.22, -0.86, -0.2], [0.22, 0.2, 0.22], 0.045, () => rgb(pants), 0.9)); q.add(sculpt(blend(0.05, cap([0, -0.6, 0], [0, -0.78, 0], 0.115, 0.1), ell(0, -0.8, 0.09, 0.105, 0.075, 0.19)), [-0.18, -0.92, -0.2], [0.18, -0.48, 0.34], 0.035, () => rgb("#3a2212"), 0.35)); const g = group(mesh(q.geometry())); g.position.set(s * 0.19, 0.87, 0); root.add(g); return g; });
  const arms = [-1, 1].map((s) => {
    const up = mesh(sculpt(cap([0, 0, 0], [0, -0.34, 0], 0.125, 0.1), [-0.18, -0.5, -0.18], [0.18, 0.18, 0.18], 0.035, () => rgb(shirt)));
    const lo = new Kit().add(sculpt(cap([0, 0, 0], [0, -0.26, 0], 0.1, 0.085), [-0.16, -0.4, -0.16], [0.16, 0.14, 0.16], 0.032, () => rgb(shirt))).add(new THREE.CylinderGeometry(0.1, 0.1, 0.07, 20), mix3(shirt, "#000000", 0.2), 0.8, M(0, -0.29, 0));
    lo.add(sculpt(blend(0.03, ell(0, -0.41, 0, 0.055, 0.09, 0.08), cap([0, -0.36, 0.05], [0, -0.43, 0.125], 0.033, 0.027), ...[-1.5, -0.5, 0.5, 1.5].map((i) => cap([0, -0.46, i * 0.037], [0.012, -0.565, i * 0.043], 0.026, 0.021))), [-0.12, -0.64, -0.14], [0.12, -0.26, 0.2], 0.018, () => rgb(skin), 0.6));
    const fore = group(mesh(lo.geometry(), MAT.skin)); fore.position.y = -0.34; const a = group(up, fore); a.position.set(s * 0.43, 1.6, 0); a.scale.x = s; const w = group(a); body.add(w); return { sh: a, fore };
  });
  const head = new THREE.Group(); head.position.set(0, 1.74, 0.02); body.add(head);
  const E = [0.105, 0.33, 0.222], er = 0.078;
  const hf = carve(0.02, blend(0.07, ell(0, 0.31, 0, 0.27, 0.31, 0.27), ell(0, 0.14, 0.05, 0.215, 0.17, 0.22), ell(0, 0.25, 0.31, 0.072, 0.066, 0.085), ell(0.13, 0.19, 0.17, 0.09, 0.08, 0.09), ell(-0.13, 0.19, 0.17, 0.09, 0.08, 0.09), cap([0, -0.1, -0.02], [0, 0.1, -0.02], 0.13), ell(0.275, 0.26, -0.01, 0.045, 0.075, 0.05), ell(-0.275, 0.26, -0.01, 0.045, 0.075, 0.05)), blend(0.001, ell(E[0], E[1], E[2], er, er, er), ell(-E[0], E[1], E[2], er, er, er)));
  const mouth = blend(0.04, cap([-0.075, 0.075, 0.26], [0, 0.05, 0.28], 0.02), cap([0.075, 0.075, 0.26], [0, 0.05, 0.28], 0.02));
  const hk = new Kit().add(sculpt(carve(0.02, hf, mouth), [-0.4, -0.26, -0.34], [0.4, 0.7, 0.46], 0.02, (x, y, z) => {
    if (mouth(x, y, z) < 0.012) return rgb("#5a1a14"); const red = Math.max(smooth((0.1 - Math.hypot(x, y - 0.25, z - 0.36)) * 12), 0.75 * smooth((0.1 - Math.hypot(Math.abs(x) - 0.16, y - 0.17, z - 0.21)) * 12)); return mix3(skin, "#d9654c", red * 0.55); }, 0.55));
  head.add(mesh(hk.geometry(), MAT.skin));
  const strands = (f, lo, hi, n, len, flow, c = hair) => { const g = sculpt(f, lo, hi, 0.02, () => mix3(c, "#000000", 0.4)); return group(mesh(g), mesh(furOn(g, n, (x, y, z) => ({ len, flow: flow(x, y, z), color: rgb(c) }), { width: 0.006, lift: 0.3 }), MAT.fur, false)); };
  if (stache) head.add(strands(blend(0.03, cap([0.015, 0.155, 0.325], [0.15, 0.115, 0.25], 0.036, 0.016), cap([-0.015, 0.155, 0.325], [-0.15, 0.115, 0.25], 0.036, 0.016)), [-0.22, 0.05, 0.15], [0.22, 0.24, 0.4], 3000, 0.055, (x) => [Math.sign(x) * 1.5, -0.6, 0]));
  const hg = (x, y, z) => Math.max(hf(x, y, z) - 0.02, Math.max(0.24 - y, z * 0.9 + (y - 0.5) * 0.3 - 0.02)); head.add(strands(hg, [-0.36, 0.18, -0.36], [0.36, 0.7, 0.2], 5000, 0.05, () => [0, -1, -0.5]));
  const brows = [-1, 1].map((s) => { const b = strands(cap([-0.055, 0, 0], [0.055, 0.0, -0.015], 0.017), [-0.1, -0.05, -0.05], [0.1, 0.05, 0.05], 700, 0.03, () => [s, 0.2, 0]); b.position.set(s * 0.11, 0.45, 0.272); b.rotation.y = s * 0.3; head.add(b); return b; });
  const eyes = [-1, 1].map((s) => { const e = eye(er, "#3f6f8f", mix3(skin, "#a65a3c", 0.25)); e.position.set(s * E[0], E[1], E[2]); e.rotation.y = s * 0.14; head.add(e); return e; });
  if (hat === "ranger") { const h = new Kit(), c = "#b9935c"; h.add(lathe([[0, 0.27], [0.1, 0.27], [0.2, 0.22], [0.255, 0.1], [0.275, 0], [0.3, -0.005], [0.52, 0.012], [0.53, 0.0], [0.52, -0.012], [0.27, -0.025], [0, -0.02]].reverse().map((p) => p), 56), (x, y, z) => mix3(c, "#8d6a3c", noise(x * 9, y * 9, z * 9) * 0.5), 0.9); h.add(new THREE.CylinderGeometry(0.272, 0.285, 0.055, 48, 1, true), "#4a2d18", 0.5, M(0, 0.025, 0)); h.add(ball(0.025), "#f0c552", 0.2, M(0, 0.03, 0.285)); const m = mesh(h.geometry(), MAT.two); m.position.set(0, 0.5, -0.02); m.rotation.x = -0.1; head.add(m); }
  const o = { root, body, head, arms, legs, eyes, brows };
  o.pose = ({ yaw = 0, pitch = 0, roll = 0, open = 0.75, gx = 0, gy = 0, brow = 0, aL = [0, 0, 0.12], aR = [0, 0, 0.12], eL = 0.15, eR = 0.15, lean = 0, tw = 0, y = 0, lL = 0, lR = 0 } = {}) => {
    head.rotation.set(pitch, yaw, roll); eyes.forEach((e) => e.set(open, gx, gy)); brows.forEach((b, i) => { b.position.y = 0.45 + brow * 0.05; b.rotation.z = (i ? -1 : 1) * brow * 0.12; });
    [[arms[0], aL, eL], [arms[1], aR, eR]].forEach(([a, r, e]) => { a.sh.rotation.set(r[0], r[1], r[2]); a.fore.rotation.set(-e, 0, 0); }); // x: swing forward (-), z: out from the body (+)
    arms[0].sh.rotation.z = -aL[2]; body.rotation.set(lean, tw, 0); root.position.y = y; legs[0].rotation.x = lL; legs[1].rotation.x = lR; };
  o.pose(); return o;
}

export function makeHorse() {
  const C = "#8b4e2a", D = "#2a1710", root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const coat = (g, n, len = 0.03, flow = [0, -0.6, -1]) => mesh(furOn(g, n, (x, y, z) => ({ len, flow, color: rgb(C), flat: true }), { width: 0.006, lift: 0.25 }), MAT.coat, false);
  const bg = sculpt(blend(0.25, ell(0, 1.45, -0.2, 0.42, 0.44, 0.75), ell(0, 1.5, -0.8, 0.4, 0.42, 0.42), ell(0, 1.5, 0.42, 0.37, 0.45, 0.38)), [-0.6, 0.85, -1.4], [0.6, 2.15, 1.0], 0.06, () => rgb(C)); body.add(mesh(bg), coat(bg, 26000));
  const legs = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([s, f]) => { const g = sculpt(blend(0.08, cap([0, 0, 0], [0, -0.5, 0.02], 0.17, 0.1), cap([0, -0.5, 0.02], [0, -1.0, 0], 0.085, 0.065), ell(0, -1.12, 0.04, 0.1, 0.09, 0.12)), [-0.28, -1.28, -0.28], [0.28, 0.25, 0.3], 0.045, (x, y) => (y < -1.05 ? rgb("#241a16") : y < -0.72 ? rgb("#ece2d4") : rgb(C)), 0.8); const l = group(mesh(g)); l.position.set(s * 0.23, 1.22, f > 0 ? 0.48 : -0.85); body.add(l); return l; });
  const neck = new THREE.Group(); neck.position.set(0, 1.72, 0.62); body.add(neck);
  const ng = sculpt(blend(0.15, cap([0, -0.18, -0.12], [0, 0.72, 0.32], 0.32, 0.18)), [-0.42, -0.6, -0.55], [0.42, 1.0, 0.6], 0.045, () => rgb(C)); neck.add(mesh(ng), coat(ng, 12000));
  const head = new THREE.Group(); head.position.set(0, 0.8, 0.36); neck.add(head);
  const E = [0.165, 0.09, 0.2], er = 0.1, eyeH = blend(0.001, ell(E[0], E[1], E[2], er, er, er), ell(-E[0], E[1], E[2], er, er, er));
  const nos = (x, y, z) => Math.hypot((Math.abs(x) - 0.075) / 0.032, (y + 0.26) / 0.04, (z - 0.79) / 0.05) - 1;
  const hf = carve(0.02, blend(0.12, ell(0, 0.04, 0.08, 0.21, 0.225, 0.25), cap([0, 0.0, 0.15], [0, -0.26, 0.64], 0.17, 0.135), ell(0, -0.29, 0.68, 0.15, 0.125, 0.135)), eyeH);
  const paint = (x, y, z) => nos(x, y, z) < 0.35 ? rgb("#1c0f0c") : mix3(Math.abs(x) < 0.055 + 0.03 * noise(z * 9, y * 9) && y > -0.2 + (0.6 - z) * 0.35 && z > 0.05 ? "#f2e8da" : C, "#5b4138", smooth((z - 0.6) * 9));
  const hg = sculpt(hf, [-0.36, -0.55, -0.28], [0.36, 0.38, 0.95], 0.026, paint); head.add(mesh(hg), mesh(furOn(hg, 12000, (x, y, z) => Math.min(Math.hypot(Math.abs(x) - E[0], y - E[1], z - E[2])) < er * 1.15 || nos(x, y, z) < 0.6 ? null : { len: 0.02, flow: [0, -0.3, 1], color: paint(x, y, z), flat: true }, { width: 0.005, lift: 0.2 }), MAT.coat, false));
  const jaw = new THREE.Group(); jaw.position.set(0, -0.2, 0.2); head.add(jaw); const jk = new Kit().add(sculpt(cap([0, 0, 0], [0, -0.2, 0.42], 0.1, 0.085), [-0.2, -0.4, -0.2], [0.2, 0.2, 0.6], 0.03, () => rgb("#5b3527"))); jk.add(box(0.15, 0.06, 0.05, 0.02), "#fff3dc", 0.25, M(0, -0.115, 0.47, 0.4)).add(ell2(0.06, 0.02, 0.17), "#d4686a", 0.4, M(0, -0.07, 0.33, 0.45)); jaw.add(mesh(jk.geometry()));
  head.add(mesh(new Kit().add(box(0.17, 0.07, 0.05, 0.02), "#fff3dc", 0.25, M(0, -0.385, 0.735, 0.4)).geometry()));
  const eyes = [-1, 1].map((s) => { const e = eye(er * 0.99, "#4a2814", "#6e3d22"); e.position.set(s * E[0], E[1], E[2]); e.rotation.y = s * 0.75; head.add(e); return e; });
  const ears = [-1, 1].map((s) => { const g = mesh(new Kit().add(sculpt(blend(0.02, ell(0, 0.12, 0, 0.055, 0.15, 0.03)), [-0.1, -0.06, -0.07], [0.1, 0.3, 0.07], 0.02, (x, y, z) => (z > 0.01 ? rgb("#c98f78") : rgb(C)))).geometry()); g.position.set(s * 0.12, 0.2, 0.0); g.rotation.z = -s * 0.25; head.add(g); return g; });
  const mg = sculpt(blend(0.05, cap([0, 0.0, -0.32], [0, 0.95, 0.2], 0.07), cap([0, 0.95, 0.2], [0, 1.03, 0.42], 0.06)), [-0.16, -0.16, -0.5], [0.16, 1.16, 0.6], 0.04, () => rgb(D)); neck.add(mesh(mg), mesh(furOn(mg, 5000, (x, y) => ({ len: 0.3, flow: [x > -0.02 ? 1.2 : -0.6, -0.8, -0.35], color: rgb("#33201a"), lift: 0.45 }), { width: 0.012 }), MAT.fur));
  const tg = sculpt(cap([0, 0, 0], [0, -0.5, -0.25], 0.09, 0.06), [-0.16, -0.65, -0.4], [0.16, 0.15, 0.16], 0.04, () => rgb(D)), tail = group(mesh(tg), mesh(furOn(tg, 2600, () => ({ len: 0.4, flow: [0, -1, -0.2], color: rgb("#33201a") }), { width: 0.012 }), MAT.fur)); tail.position.set(0, 1.65, -1.15); body.add(tail);
  const h = { root, body, neck, head, jaw, eyes, ears, legs, tail };
  h.pose = ({ rear = 0, nx = 0, ny = 0, hx = 0, hy = 0, hz = 0, jawO = 0, open = 0.8, gx = 0, gy = 0, ear = 0, l = [0, 0, 0, 0] } = {}) => { body.position.set(0, rear * 0.42, -rear * 0.25); body.rotation.x = -rear * 0.62; neck.rotation.set(nx, ny, 0); head.rotation.set(hx, hy, hz); jaw.rotation.x = jawO; eyes[0].set(open, gx, gy); eyes[1].set(open, gx, gy); ears.forEach((e, i) => (e.rotation.x = ear)); legs.forEach((q, i) => (q.rotation.x = l[i] + (i > 1 ? rear * 0.62 : 0))); };
  h.pose(); return h;
}
