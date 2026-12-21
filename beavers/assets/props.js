// Parachute, crate, plane, truck, houses, trees, clouds, sky, wilderness.
import { THREE, sculpt, furOn, ell, cap, blend, rgb, mix3, clamp, smooth, lerp, noise, fbm, rng, Kit, M, box, ball, rod, lathe, MAT, mesh, group, crowd, material } from "./kit.js";
import { ell2 } from "./beaver.js";
const cache = {}, once = (k, f) => (cache[k] ??= f());
const CLOTH = material({ rim: 0.25, side: THREE.DoubleSide, glow: 0.1 });

export function chuteGeo(n = 18, seg = 6, lines = true) {
  return once(`chute${n}${seg}${lines}`, () => {
    const k = new Kit(), P = [], N = [], C = [], R = [], I = [], cols = n * seg, rows = 14;
    const pt = (i, j) => { const a = (i / cols) * Math.PI * 2, v = j / rows, g = Math.abs(Math.sin((a * n) / 2)), th = v * 1.62, r = 1.5 * Math.sin(th) * (1 + 0.055 * g * v), y = 1.12 * Math.cos(th) + 0.1 * g * smooth((v - 0.75) * 4) * v + 0.04 * g * v; return new THREE.Vector3(Math.cos(a) * r, y + 1.72, Math.sin(a) * r); };
    for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) {
      const p = pt(i, j), a = pt(i + 0.01, j).sub(p), b = pt(i, Math.min(j + 0.01, rows)).sub(pt(i, Math.min(j, rows - 0.01))), nn = a.cross(b).normalize(); if (j === 0) nn.set(0, 1, 0); if (nn.dot(new THREE.Vector3(p.x, 0.3, p.z)) < 0) nn.negate();
      const s = i % seg === 0, ring = j === 13 || j === 5; const c = mix3(s || ring ? "#c9b58c" : (Math.floor(i / seg) % 2 ? "#f7ecd2" : "#efe0be"), "#d8c49a", noise(p.x * 3, p.y * 3, p.z * 3) * 0.3);
      P.push(p.x, p.y, p.z); N.push(nn.x, nn.y, nn.z); C.push(...c); R.push(0.8);
    }
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const a = j * (cols + 1) + i, b = a + cols + 1; I.push(a, a + 1, b, a + 1, b + 1, b); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(C), 3)); g.setAttribute("rough", new THREE.BufferAttribute(new Float32Array(R), 1)); g.setIndex(I); k.add(g);
    if (lines) for (let i = 0; i < n; i++) { const p = pt(i * seg, rows), sx = Math.sign(p.x || 1), sz = Math.sign(p.z || 1); k.add(rod([p.x, p.y, p.z], [sx * 0.5, 0, sz * 0.42], 0.011, 0.011, 5), "#d9c7a0", 0.8); }
    return k.geometry();
  });
}
export const makeChute = () => mesh(chuteGeo(), CLOTH);
export { CLOTH };

export const plankG = (w, h, d, tone = 0, sd = 0) => { const g = new THREE.BoxGeometry(w, h, d, Math.max(2, Math.round(w * 26)), 5, 1), p = g.attributes.position, c = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); const n = fbm(x * 2.2 + sd, y * 34 + sd, sd), e = Math.abs(Math.abs(y) - h / 2) < 0.002 ? 0.72 : 1; const q = mix3("#6a4a30", "#b48a5c", clamp(n * 1.5 - 0.15 + tone)); c.push(q[0] * e, q[1] * e, q[2] * e); } g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(c), 3)); return g; };
export function crateGeo(lid = false) {
  return once("crate" + lid, () => {
    const k = new Kit(), W = 1.2, D = 1.0, H = 0.56; let s = 0;
    for (const z of [-1, 1]) for (let i = 0; i < 3; i++) k.add(plankG(W, 0.15, 0.035, (i % 2) * 0.12, ++s * 7), null, 0.85, M(0, 0.09 + i * 0.19, z * D / 2));
    for (const x of [-1, 1]) for (let i = 0; i < 3; i++) k.add(plankG(D, 0.15, 0.035, (i % 2) * 0.12, ++s * 7), null, 0.85, M(x * W / 2, 0.09 + i * 0.19, 0, 0, Math.PI / 2));
    for (const x of [-1, 1]) for (const z of [-1, 1]) { k.add(plankG(H + 0.03, 0.11, 0.05, -0.1, ++s * 7), null, 0.85, M(x * (W / 2 - 0.045), 0.28, z * (D / 2 + 0.032), 0, 0, Math.PI / 2)); for (const y of [0.09, 0.28, 0.47]) k.add(ball(0.013, 8, 6), "#4b4b50", 0.35, M(x * (W / 2 - 0.045), y, z * (D / 2 + 0.06))); k.add(new THREE.TorusGeometry(0.045, 0.013, 8, 18), "#d9c7a0", 0.8, M(x * 0.5, 0.58, z * 0.42)); }
    k.add(plankG(W, D, 0.04, 0, 99), null, 0.9, M(0, 0.02, 0, Math.PI / 2)); return k.geometry();
  });
}
export const makeCrate = () => mesh(crateGeo());

export function label(text, { w = 512, h = 128, font = 84, bg = null, fg = "#2a1a10", border = null } = {}) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d"); if (bg) { x.fillStyle = bg; x.fillRect(0, 0, w, h); } if (border) { x.strokeStyle = border; x.lineWidth = 14; x.strokeRect(12, 12, w - 24, h - 24); }
  x.fillStyle = fg; x.textAlign = "center"; x.textBaseline = "middle"; const L = text.split("\n"); L.forEach((t, i) => { x.font = `${font}px "Archivo Black"`; x.fillText(t, w / 2, h / 2 + (i - (L.length - 1) / 2) * font * 1.08 + font * 0.04, w * 0.92); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export const decal = (tex, w, h, side = THREE.FrontSide) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h, 24, 1), new THREE.MeshStandardMaterial({ map: tex, transparent: true, alphaTest: 0.3, roughness: 0.7, side })); m.receiveShadow = true; return m; };

// 1940s high-wing monoplane, nose towards +x
export function makePlane() {
  const RED = "#b5301f", CR = "#f1e3c2", g = new THREE.Group();
  const geoP = once("plane", () => {
    const k = new Kit(), fus = blend(0.35, ell(1.0, 0, 0, 2.0, 0.72, 0.62), cap([0, 0.02, 0], [-3.4, 0.32, 0], 0.62, 0.14), ell(1.9, -0.05, 0, 0.85, 0.66, 0.66));
    k.add(sculpt(fus, [-3.8, -0.95, -0.95], [3.0, 1.0, 0.95], 0.05, (x, y, z) => { const s = y - 0.05 - (x < 0 ? -x * 0.09 : 0); return Math.abs(s) < 0.13 ? rgb(RED) : s < 0 ? mix3(CR, "#cdbb92", 0.3) : rgb(CR); }, 0.32));
    k.add(sculpt((x, y, z) => { const e = clamp((Math.abs(z) - 3.7) / 0.9, 0, 0.93), c = 0.82 * Math.sqrt(1 - e * e); const q = ell(0.55, 0.78, 0, c, 0.13, 50)(x, y, 0); return Math.max(q, Math.abs(z) - 4.5); }, [-0.5, 0.55, -4.7], [1.6, 1.0, 4.7], 0.085, (x, y, z) => (Math.abs(z) > 3.4 || Math.abs(Math.abs(z) - 2.9) < 0.12 ? rgb(CR) : rgb(RED)), 0.35));
    for (const s of [-1, 1]) { k.add(rod([0.3, -0.45, s * 0.5], [0.45, 0.72, s * 2.5], 0.045), CR, 0.4).add(rod([0.95, -0.45, s * 0.5], [0.8, 0.72, s * 2.5], 0.045), CR, 0.4); k.add(rod([0.8, -0.5, s * 0.4], [1.0, -1.05, s * 0.85], 0.06), CR, 0.4).add(new THREE.TorusGeometry(0.2, 0.11, 12, 28), "#1b1a1c", 0.85, M(1.0, -1.1, s * 0.92)).add(ell2(0.16, 0.16, 0.09), RED, 0.35, M(1.0, -1.1, s * 0.94)); }
    k.add(ell2(0.62, 0.045, 1.35), RED, 0.35, M(-3.15, 0.4, 0)).add(ell2(0.52, 0.8, 0.05), RED, 0.35, M(-3.3, 0.95, 0, 0, 0, 0.18)).add(ell2(0.3, 0.32, 0.055), CR, 0.35, M(-3.42, 1.2, 0));
    k.add(new THREE.TorusGeometry(0.58, 0.13, 16, 48), "#d8d3c8", 0.22, M(2.62, -0.05, 0, 0, Math.PI / 2)); k.add(new THREE.CylinderGeometry(0.55, 0.55, 0.1, 32), "#241f1d", 0.6, M(2.55, -0.05, 0, 0, 0, Math.PI / 2));
    for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.283; k.add(ell2(0.09, 0.17, 0.09), "#77716a", 0.35, M(2.66, -0.05 + Math.cos(a) * 0.34, Math.sin(a) * 0.34, a)); } k.add(ell2(0.24, 0.16, 0.16), RED, 0.2, M(2.86, -0.05, 0));
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) if (!(s > 0 && i === 0)) k.add(box(0.4, 0.34, 0.06, 0.05), "#24435c", 0.08, M(-0.25 + i * 0.5 + (i === 3 ? 0.06 : 0), 0.33, s * (0.6 - (i === 0 ? 0.03 : 0) - (i === 3 ? 0.03 : 0)), s * -0.28)); k.add(box(0.1, 0.36, 0.8, 0.04), "#24435c", 0.08, M(2.0, 0.5, 0, 0, 0, 0.75));
    k.add(box(0.62, 0.9, 0.06, 0.05), "#1a1210", 0.9, M(-0.3, 0.02, 0.585, -0.05)); return k.geometry();
  });
  g.add(mesh(geoP)); const pr = new THREE.Group(); pr.position.set(2.98, -0.05, 0); const pb = new Kit(); for (const s of [-1, 1]) pb.add(ell2(0.03, 0.5, 0.09), "#3a332e", 0.4, M(0, s * 0.52, 0, 0, s * 0.35)); pr.add(mesh(pb.geometry()));
  const disc = new THREE.Mesh(new THREE.CircleGeometry(1.03, 48), new THREE.MeshBasicMaterial({ color: "#cfc6b5", transparent: true, opacity: 0.2, side: THREE.DoubleSide, depthWrite: false })); disc.rotation.y = Math.PI / 2; pr.add(disc); g.add(pr);
  const d = decal(label("IDAHO 1948", { w: 640, h: 128, font: 92, fg: "#fff1d0" }), 1.5, 0.3); d.position.set(-1.55, 0.2, 0.52); d.rotation.set(-0.08, -0.13, 0.05); 
  g.prop = pr; return g;
}

export function pineGeo(n = 1500, sd = 1) {
  return once("pine" + n + "_" + sd, () => {
    const k = new Kit(), tiers = 7; k.add(new THREE.CylinderGeometry(0.08, 0.16, 1.4, 9), "#5a3a24", 0.95, M(0, 0.5, 0));
    for (let i = 0; i < tiers; i++) { const u = i / (tiers - 1), r = lerp(1.15, 0.24, u), y = lerp(0.75, 3.35, Math.pow(u, 0.9)), c = new THREE.ConeGeometry(r, lerp(1.0, 0.7, u), 13, 3); const p = c.attributes.position; for (let q = 0; q < p.count; q++) { const a = Math.atan2(p.getZ(q), p.getX(q)), s = 1 + 0.13 * Math.sin(a * 6 + i * 2 + sd); p.setX(q, p.getX(q) * s); p.setZ(q, p.getZ(q) * s); } c.computeVertexNormals(); k.add(c, (x, yy) => mix3("#16301f", "#2c5a34", clamp(Math.hypot(x) * 0.6 + u * 0.4)), 0.95, M(0, y, 0)); }
    const base = k.geometry(); if (n) k.add(furOn(base, n, (x, y, z, nn) => (Math.hypot(x, z) < 0.15 || nn[1] < -0.2 ? null : { len: 0.3, flow: [x * 1.4, -0.75, z * 1.4], color: mix3("#234c2b", "#5c8b41", noise(x * 3, y * 3, z * 3)), lift: 0.35 }), { width: n > 900 ? 0.034 : 0.075, seed: 3 + sd }));
    return k.geometry();
  });
}
export const cloudGeo = (sd = 1) => once("cloud" + sd, () => { const r = rng(sd * 77), fs = []; for (let i = 0; i < 13; i++) { const x = (r() - 0.5) * 3.4, s = 0.42 + r() * 0.5 * (1 - Math.abs(x) / 2.2); fs.push(ell(x, s * 0.55 + r() * 0.35 * (1 - Math.abs(x) / 1.8), (r() - 0.5) * 1.1, s, s * 0.85, s)); } const f0 = blend(0.16, ...fs), f = (x, y, z) => f0(x, y, z) - 0.13 * (fbm(x * 2.6, y * 2.6, z * 2.6, 3) - 0.4); return sculpt(f, [-2.9, -0.7, -1.6], [2.9, 2.0, 1.6], 0.1, () => [1, 1, 1], 1); });
const CLOUD = material({ rim: 0.35, rimColor: "#fff2dc", glow: 0.36 }); CLOUD.fog = false;
export const clouds = (list) => { const g = new THREE.Group(); for (const s of [1, 2, 3]) { const l = list.filter((_, i) => i % 3 === s - 1); if (l.length) { const c = crowd(cloudGeo(s), l, CLOUD, false); c.receiveShadow = false; g.add(c); } } return g; };

export function sky(top, hor, sun, sunDir) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { a: { value: new THREE.Color(top) }, b: { value: new THREE.Color(hor) }, s: { value: new THREE.Color(sun) }, d: { value: sunDir.clone().normalize() } },
    vertexShader: "varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
    fragmentShader: "varying vec3 p; uniform vec3 a,b,s,d; void main(){ vec3 q=normalize(p); float h=max(q.y,0.); vec3 c=mix(b,a,1.-pow(1.-h,2.6)); float k=max(dot(q,d),0.); c+=s*(pow(k,7.)*.28+pow(k,60.)*.5+pow(k,1200.)*9.); gl_FragColor=vec4(c,1.); }" }));
  m.scale.setScalar(900); m.renderOrder = -1; m.frustumCulled = false; return m;
}
let envs = {};
// One place that sets light, sky, fog and shadow for a shot
export function stage(renderer, { sun = [-4, 6, 5], top = "#2f7cc9", hor = "#bfe0f2", glow = "#ffd9a0", key = "#ffe2b6", ki = 4.2, fill = 0.75, target = [0, 0, 0], ext = 5, fog = null, ground = "#7d8a4e", fov = 30, rimI = 1.6, near = 0.2, far = 1200, shadow = 2048 } = {}) {
  const scene = new THREE.Scene(), sd = new THREE.Vector3(...sun), dome = sky(top, hor, glow, sd); scene.add(dome);
  const key2 = [top, hor, ground].join(); if (!envs[key2]) { const es = new THREE.Scene(), a = sky(top, hor, "#ffe9c4", sd); a.scale.setScalar(50); es.add(a); const f = new THREE.Mesh(new THREE.CircleGeometry(49, 32), new THREE.MeshBasicMaterial({ color: ground })); f.rotation.x = -Math.PI / 2; f.position.y = -3; es.add(f); const pm = new THREE.PMREMGenerator(renderer); envs[key2] = pm.fromScene(es, 0.03).texture; }
  scene.environment = envs[key2]; scene.environmentIntensity = fill;
  const L = new THREE.DirectionalLight(key, ki); L.castShadow = true; L.shadow.mapSize.set(shadow, shadow); L.shadow.normalBias = ext * 0.004; L.shadow.radius = 3; const c = L.shadow.camera; c.left = c.bottom = -ext; c.right = c.top = ext; c.near = 0.5; c.far = ext * 8; scene.add(L, L.target);
  const R = new THREE.DirectionalLight("#bfe2ff", rimI); scene.add(R, R.target);
  const aim = (x, y, z) => { L.target.position.set(x, y, z); L.position.copy(sd).normalize().multiplyScalar(ext * 4).add(L.target.position); R.target.position.set(x, y, z); R.position.set(x - sd.x, y + 3, z - Math.abs(sd.z) - 3); }; aim(...target);
  if (fog) scene.fog = new THREE.Fog(fog[0], fog[1], fog[2]);
  const camera = new THREE.PerspectiveCamera(fov, 0.5625, near, far), v = new THREE.Vector3();
  const s = { scene, camera, key: L, aim, dome, look(px, py, pz, tx, ty, tz, roll = 0) { camera.position.set(px, py, pz); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.lookAt(tx, ty, tz); dome.position.copy(camera.position); s.focus = v.set(tx, ty, tz).distanceTo(camera.position); } };
  return s;
}
// meadow with real grass blades near the action
export function meadow(scene, { size = 60, h = () => 0, grass = 26000, R = 7, col = (x, z) => mix3("#5d7f35", "#86a548", noise(x * 0.5, z * 0.5)), bare = () => false, cz = 0, len = 0.15 } = {}) {
  const N = 90, g = new THREE.PlaneGeometry(size, size, N, N); g.rotateX(-Math.PI / 2); const p = g.attributes.position, c = [], ro = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i) + cz; p.setZ(i, z); p.setY(i, h(x, z)); c.push(...col(x, z)); ro.push(1); } g.computeVertexNormals(); g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(c), 3)); g.setAttribute("rough", new THREE.BufferAttribute(new Float32Array(ro), 1));
  const m = mesh(g, MAT.solid, false); scene.add(m);
  const q = new THREE.PlaneGeometry(2 * R, 2 * R, 30, 30); q.rotateX(-Math.PI / 2); const w = q.attributes.position; for (let i = 0; i < w.count; i++) { w.setZ(i, w.getZ(i) + cz); w.setY(i, h(w.getX(i), w.getZ(i)) - 0.01); }
  const f = mesh(furOn(q, grass, (x, y, z) => { const d = Math.hypot(x, z - cz) / R; return d > 1 || bare(x, z) ? null : { len: len * (0.6 + noise(x * 2, z * 2)) * (1 - d * d * 0.5), flow: [noise(x, z) - 0.5, 0, 0.35], color: mix3("#55812f", "#a9bf56", noise(x * 1.3 + 9, z * 1.3)), lift: 1.6 }; }, { width: 0.011, seed: 21 }), MAT.leaf, false); scene.add(f); return m;
}
export function pines(scene, list, n = 1500, cast = true) { for (const s of [1, 2]) { const l = list.filter((_, i) => i % 2 === s - 1); if (l.length) scene.add(crowd(pineGeo(n, s), l, MAT.leaf, cast)); } }

// The Idaho backcountry: ridges, a lake, snow peaks, hundreds of pines. lake level y=0
export function wilderness(scene, { trees = 1500, n = 200, S = 420, needles = 260 } = {}) {
  const lake = (x, z) => Math.hypot((x - 6 - 14 * Math.sin(z * 0.03)) / 30, (z + 20) / 62) + 0.22 * (noise(x * 0.06, z * 0.06) - 0.5);
  const H = (x, z) => { const l = lake(x, z), v = smooth((l - 0.82) * 1.6), d = Math.hypot(x, z + 20), big = smooth((d - 90) / 110); return -1.6 + v * (3.2 + 15 * Math.pow(fbm(x * 0.018, z * 0.018, 3), 1.5)) + big * 85 * Math.pow(1 - Math.abs(fbm(x * 0.013 + 7, z * 0.013, 9, 5) * 2 - 1), 1.7) * smooth(v * 2); };
  const g = new THREE.PlaneGeometry(S, S, n, n); g.rotateX(-Math.PI / 2); const p = g.attributes.position, c = [], ro = []; for (let i = 0; i < p.count; i++) p.setY(i, H(p.getX(i), p.getZ(i))); g.computeVertexNormals(); const nn = g.attributes.normal;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i), s = nn.getY(i), x = p.getX(i), z = p.getZ(i); let q = mix3("#46692f", "#7d9648", noise(x * 0.09, z * 0.09)); q = mix3(q, "#cbb78a", smooth((1.2 - y) * 1.2)); q = mix3(q, "#7f756c", smooth((0.83 - s) * 6) * smooth(y / 12)); q = mix3(q, "#6f6a69", smooth((y - 24) / 14)); q = mix3(q, "#f4f7fb", smooth((y - 38 + 10 * noise(x * 0.1, z * 0.1)) / 9) * smooth((s - 0.42) * 4)); c.push(...q); ro.push(1); }
  g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(c), 3)); g.setAttribute("rough", new THREE.BufferAttribute(new Float32Array(ro), 1)); scene.add(mesh(g, MAT.solid, false));
  scene.add(water(S, 0)); const r = rng(5), l = []; let i = 0; while (l.length < trees && i++ < trees * 12) { const x = (r() - 0.5) * 230, z = (r() - 0.5) * 230 - 20, y = H(x, z); if (y < 1.0 || y > 26 || noise(x * 0.05 + 3, z * 0.05) < 0.36) continue; const s = 0.9 + r() * 0.9; l.push(M(x, y - 0.1, z, 0, r() * 6, 0, s, s * (0.9 + r() * 0.4), s)); }
  pines(scene, l, needles, false); return { H };
}
export function water(S, y, color = "#1d6f96") {
  const g = new THREE.PlaneGeometry(S, S); g.rotateX(-Math.PI / 2); const m = new THREE.MeshStandardMaterial({ color, roughness: 0.12, metalness: 0.25, envMapIntensity: 1.6 }); const u = { value: 0 };
  m.onBeforeCompile = (s) => { s.uniforms.uT = u; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vW;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vW; uniform float uT;").replace("#include <normal_fragment_maps>", "vec2 w=vW.xz; vec2 a1=vec2(.8,.6)*0.+vec2(w.x*.8-w.y*.6,w.x*.6+w.y*.8), a2=vec2(w.x*.28+w.y*.96,-w.x*.96+w.y*.28); vec3 rp=vec3(sin(a1.x*1.9+uT*1.3+2.2*sin(a2.x*.63))+.7*sin(a2.y*3.7-uT*2.+1.7*sin(a1.y*1.1)),0.,cos(a1.y*2.3+uT*1.1+2.4*sin(a2.y*.51))+.7*sin(a2.x*4.3+uT*1.7+1.9*sin(a1.x*.9)))*.04/(1.+.0016*dot(vViewPosition,vViewPosition)); normal=normalize(normal+(viewMatrix*vec4(rp,0.)).xyz);"); };
  const o = new THREE.Mesh(g, m); o.position.y = y; o.receiveShadow = true; o.time = u; return o;
}

export function house(wall = "#e9dfc6", roof = "#7c3a2c", trim = "#ffffff") {
  const k = new Kit(), W = 3.6, D = 3, H = 2.2; let s = 0;
  for (let i = 0; i < 11; i++) { k.add(box(W, 0.215, D, 0.02), (x, y, z) => mix3(wall, "#8d8268", 0.12 * noise(x * 4, i * 3, z * 4)), 0.85, M(0, 0.12 + i * 0.2, 0)); }
  const sh = new THREE.Shape(); sh.moveTo(-W / 2, 0); sh.lineTo(W / 2, 0); sh.lineTo(0, 1.45); const ge = new THREE.ExtrudeGeometry(sh, { depth: D - 0.05, bevelEnabled: false }); k.add(ge, wall, 0.85, M(0, H, -D / 2 + 0.02));
  for (const q of [-1, 1]) for (let i = 0; i < 8; i++) for (let j = 0; j < 9; j++) k.add(box(0.36, 0.05, 0.4, 0.015), mix3(roof, "#3a1c16", noise(i * 5 + q, j * 7) * 0.8), 0.9, M(q * (2.0 - i * 0.255), H - 0.1 + i * 0.205, -D / 2 - 0.12 + j * 0.4 + (i % 2) * 0.1, 0, 0, -q * 0.62));
  const win = (x, y, w, h, z = D / 2) => { k.add(box(w + 0.16, h + 0.16, 0.1, 0.02), trim, 0.6, M(x, y, z)).add(box(w, h, 0.08, 0.01), "#4f7f9c", 0.08, M(x, y, z + 0.03)).add(box(0.04, h, 0.1, 0.01), trim, 0.6, M(x, y, z + 0.04)).add(box(w, 0.04, 0.1, 0.01), trim, 0.6, M(x, y, z + 0.04)).add(box(w + 0.3, 0.07, 0.2, 0.02), trim, 0.6, M(x, y - h / 2 - 0.1, z + 0.05)); };
  win(-1.05, 1.3, 0.75, 0.85); win(1.05, 1.3, 0.75, 0.85); win(0, 2.75, 0.5, 0.5, D / 2 - 0.02); k.add(box(0.85, 1.65, 0.1, 0.02), trim, 0.6, M(0, 0.83, D / 2)).add(box(0.7, 1.55, 0.1, 0.02), "#3d6b52", 0.5, M(0, 0.79, D / 2 + 0.03)).add(ball(0.04), "#e6bd5a", 0.2, M(0.26, 0.8, D / 2 + 0.11)); k.add(box(0.5, 1.3, 0.5, 0.03), "#9b4a38", 0.9, M(0.95, 3.35, -0.5)).add(box(0.62, 0.12, 0.62, 0.03), "#7a3527", 0.9, M(0.95, 4.02, -0.5));
  return mesh(k.geometry());
}
export function fence(n = 10, color = "#fbf5e6", skip = []) { const k = new Kit(); for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * 0.24; if (!skip.includes(i)) { k.add(box(0.14, 0.72, 0.04, 0.015), color, 0.7, M(x, 0.38, 0)); k.add(new THREE.CylinderGeometry(0.0, 0.099, 0.12, 4), color, 0.7, M(x, 0.8, 0, 0, Math.PI / 4, 0, 1, 1, 0.3)); } } for (const y of [0.22, 0.56]) k.add(box(n * 0.24, 0.07, 0.03, 0.01), color, 0.7, M(0, y, -0.03)); return mesh(k.geometry()); }

// truck facing -z (away from camera), bed at the back
export function makeTruck() {
  const B = "#2f6f73", k = new Kit(); k.add(box(1.7, 0.16, 1.9, 0.04), "#3a2b20", 0.8, M(0, 0.78, 0.75));
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) k.add(plankG(1.9, 0.15, 0.05, 0, i * 9 + s), null, 0.85, M(s * 0.86, 0.95 + i * 0.18, 0.75, 0, Math.PI / 2)); k.add(plankG(1.7, 0.18, 0.05, 0, 5), null, 0.85, M(0, 0.93, 1.7));
  k.add(sculpt(blend(0.18, (x, y, z) => { const q = [Math.abs(x) - 0.62, Math.abs(y - 1.35) - 0.42, Math.abs(z + 0.75) - 0.4]; return Math.hypot(...q.map((v) => Math.max(v, 0))) + Math.min(Math.max(...q), 0) - 0.18; }, ell(0, 1.0, -1.75, 0.58, 0.42, 0.85)), [-1, 0.4, -2.8], [1, 2.15, 0], 0.07, () => rgb(B), 0.3));
  k.add(box(1.05, 0.42, 0.06, 0.08), "#24333c", 0.08, M(0, 1.62, -0.17)); for (const s of [-1, 1]) { k.add(ell2(0.24, 0.34, 0.55), mix3(B, "#000000", 0.25), 0.3, M(s * 0.78, 0.68, -1.85)).add(ell2(0.2, 0.32, 0.5), mix3(B, "#000000", 0.25), 0.3, M(s * 0.92, 0.66, 0.95)); k.add(ell2(0.07, 0.07, 0.04), "#d92a1c", 0.2, M(s * 0.74, 0.76, 1.76)); }
  k.add(box(1.8, 0.12, 0.1, 0.04), "#cfcac0", 0.2, M(0, 0.58, 1.78)); k.add(box(0.5, 0.17, 0.03, 0.02), "#f3dc8a", 0.5, M(0, 0.76, 1.77));
  const g = group(mesh(k.geometry())), W = []; const wk = new Kit().add(new THREE.TorusGeometry(0.3, 0.12, 12, 30), "#1c1a1b", 0.9, M(0, 0, 0, 0, Math.PI / 2)).add(new THREE.CylinderGeometry(0.2, 0.2, 0.12, 20), "#c9bfa6", 0.3, M(0, 0, 0, 0, 0, Math.PI / 2)); for (let i = 0; i < 5; i++) wk.add(ball(0.035), "#555", 0.3, M(0.07, Math.cos(i * 1.257) * 0.12, Math.sin(i * 1.257) * 0.12)); const wg = wk.geometry(); for (const s of [-1, 1]) for (const z of [-1.8, 0.95]) { const w = mesh(wg); w.position.set(s * 0.86, 0.42, z); g.add(w); W.push(w); } g.wheels = W; return g;
}
let puffT; const puffTex = () => { if (puffT) return puffT; const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"); for (const [px, py, r] of [[64, 64, 60], [44, 54, 36], [84, 58, 34], [62, 84, 34]]) { const g = x.createRadialGradient(px, py, 0, px, py, r); g.addColorStop(0, "rgba(255,255,255,.55)"); g.addColorStop(0.5, "rgba(255,255,255,.25)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); } return (puffT = new THREE.CanvasTexture(c)); };
export const puffs = (n = 14, sd = 4, color = "#eadcbd") => { const g = new THREE.Group(), r = rng(sd); n = Math.round(n * 1.6); for (let i = 0; i < n; i++) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex(), color, transparent: true, depthWrite: false, rotation: r() * 6 })); const a = (i / n) * 6.283 + r(), s = 0.7 + r() * 0.6; m.u = [Math.cos(a) * s, r() * 0.5, Math.sin(a) * s, 0.45 + r() * 0.4]; g.add(m); } g.at = (dt, dur = 0.8, R = 1.1) => { const u = clamp(dt / dur); g.visible = dt > 0 && u < 1; g.children.forEach((m) => { const e = 1 - (1 - u) ** 3; m.position.set(m.u[0] * (0.5 + e * R), 0.12 + m.u[1] * e, m.u[2] * (0.4 + e * R)); m.scale.setScalar(m.u[3] * (0.6 + e * 1.3)); m.material.opacity = 0.8 * (1 - u); }); }; return g; };
