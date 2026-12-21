// 3D toolkit: maths, sculpting (signed-distance shapes -> smooth meshes), fur, one shared material.
import * as THREE from "./lib/three-path-tracer.min.js";
export { THREE };

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (x) => ((x = clamp(x)), x * x * (3 - 2 * x));
export const outBack = (x, s = 1.7) => ((x = clamp(x) - 1), 1 + (s + 1) * x * x * x + s * x * x);
export const outCubic = (x) => 1 - Math.pow(1 - clamp(x), 3);
export const inQuad = (x) => clamp(x) ** 2;
export const seg = (t, a, b, e = smooth) => e(clamp((t - a) / (b - a)));
export const pulse = (t, a, b, c, d) => seg(t, a, b) * (1 - seg(t, c, d));
export const damped = (t, t0, f = 3, d = 5) => (t < t0 ? 0 : Math.exp(-(t - t0) * d) * Math.sin((t - t0) * f * 6.283));

export function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const h3 = (x, y, z) => {
  let n = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
};
export function noise(x, y, z = 0) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z);
  const u = smooth(x - i), v = smooth(y - j), w = smooth(z - k);
  const l = (a, b, c) => h3(i + a, j + b, k + c);
  return lerp(
    lerp(lerp(l(0, 0, 0), l(1, 0, 0), u), lerp(l(0, 1, 0), l(1, 1, 0), u), v),
    lerp(lerp(l(0, 0, 1), l(1, 0, 1), u), lerp(l(0, 1, 1), l(1, 1, 1), u), v), w);
}
export const fbm = (x, y, z = 0, o = 4) => {
  let s = 0, a = 0.5;
  for (let i = 0; i < o; i++) { s += a * noise(x, y, z); x = x * 2.03 + 17; y = y * 2.03 + 5; z = z * 2.03; a *= 0.5; }
  return s;
};
const cc = new Map();
export const rgb = (hex) => { if (Array.isArray(hex)) return hex; if (!cc.has(hex)) { const c = new THREE.Color(hex); cc.set(hex, [c.r, c.g, c.b]); } return cc.get(hex); };
export const mix3 = (a, b, k) => { a = rgb(a); b = rgb(b); return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; };

// ---- signed distance shapes
export const ell = (cx, cy, cz, rx, ry, rz) => (x, y, z) => {
  x -= cx; y -= cy; z -= cz;
  const a = Math.hypot(x / rx, y / ry, z / rz), b = Math.hypot(x / (rx * rx), y / (ry * ry), z / (rz * rz));
  return b < 1e-9 ? -Math.min(rx, ry, rz) : (a * (a - 1)) / b;
};
export const cap = (a, b, r0, r1 = r0) => {
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = d[0] ** 2 + d[1] ** 2 + d[2] ** 2;
  return (x, y, z) => {
    const h = clamp(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / L);
    return Math.hypot(x - a[0] - d[0] * h, y - a[1] - d[1] * h, z - a[2] - d[2] * h) - lerp(r0, r1, h);
  };
};
export const blend = (k, ...fs) => (x, y, z) => {
  let d = fs[0](x, y, z);
  for (let i = 1; i < fs.length; i++) { const e = fs[i](x, y, z), h = Math.max(k - Math.abs(d - e), 0) / k; d = Math.min(d, e) - h * h * k * 0.25; }
  return d;
};
export const carve = (k, f, g) => (x, y, z) => { const a = f(x, y, z), b = -g(x, y, z), h = Math.max(k - Math.abs(a - b), 0) / k; return Math.max(a, b) + h * h * k * 0.25; };

// Surface nets: sdf -> smooth indexed mesh with colour and roughness per vertex.
export function sculpt(f, lo, hi, h, paint = () => [1, 1, 1], rough = 0.85) {
  const n = [0, 1, 2].map((i) => Math.ceil((hi[i] - lo[i]) / h) + 2);
  const [nx, ny, nz] = n, V = new Float32Array(nx * ny * nz), id = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) V[id(i, j, k)] = f(lo[0] + i * h, lo[1] + j * h, lo[2] + k * h);
  const vi = new Int32Array(nx * ny * nz).fill(-1), P = [], I = [];
  const E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const c = []; let m = 0;
    for (let q = 0; q < 8; q++) { c[q] = V[id(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))]; if (c[q] < 0) m |= 1 << q; }
    if (m === 0 || m === 255) continue;
    let s = [0, 0, 0], w = 0;
    for (const [a, b] of E) if ((c[a] < 0) !== (c[b] < 0)) {
      const u = c[a] / (c[a] - c[b]);
      s[0] += lerp(a & 1, b & 1, u); s[1] += lerp((a >> 1) & 1, (b >> 1) & 1, u); s[2] += lerp(a >> 2, b >> 2, u); w++;
    }
    vi[id(i, j, k)] = P.length / 3;
    P.push(lo[0] + (i + s[0] / w) * h, lo[1] + (j + s[1] / w) * h, lo[2] + (k + s[2] / w) * h);
  }
  const quad = (a, b, c, d, flip) => flip ? I.push(a, c, b, a, d, c) : I.push(a, b, c, a, c, d);
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const s = V[id(i, j, k)] < 0;
    if (s !== V[id(i + 1, j, k)] < 0) quad(vi[id(i, j - 1, k - 1)], vi[id(i, j, k - 1)], vi[id(i, j, k)], vi[id(i, j - 1, k)], !s);
    if (s !== V[id(i, j + 1, k)] < 0) quad(vi[id(i - 1, j, k - 1)], vi[id(i - 1, j, k)], vi[id(i, j, k)], vi[id(i, j, k - 1)], !s);
    if (s !== V[id(i, j, k + 1)] < 0) quad(vi[id(i - 1, j - 1, k)], vi[id(i, j - 1, k)], vi[id(i, j, k)], vi[id(i - 1, j, k)], !s);
  }
  const N = new Float32Array(P.length), C = new Float32Array(P.length), R = new Float32Array(P.length / 3).fill(rough), e = h * 0.35;
  for (let v = 0; v < P.length; v += 3) {
    let x = P[v], y = P[v + 1], z = P[v + 2], g;
    for (let it = 0; it < 2; it++) {
      g = [f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)];
      const l = Math.hypot(...g) || 1; g = g.map((q) => q / l);
      const d = clamp(f(x, y, z), -h, h); x -= g[0] * d; y -= g[1] * d; z -= g[2] * d;
    }
    P[v] = x; P[v + 1] = y; P[v + 2] = z; N.set(g, v);
    const c = paint(x, y, z, g); C.set(c, v); if (c[3] !== undefined) R[v / 3] = c[3];
  }
  return geo(new Float32Array(P), N, C, R, I);
}
export function geo(P, N, C, R, I) {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.BufferAttribute(N, 3));
  g.setAttribute("color", new THREE.BufferAttribute(C, 3)); g.setAttribute("rough", new THREE.BufferAttribute(R, 1));
  if (I) g.setIndex(I.length ? Array.from(I) : I);
  return g;
}

// Real hair strands: tapered blades that follow a flow field. opt(x,y,z,n) -> {len, flow, color} or null for bare skin.
export function furOn(g, count, opt, { width = 0.006, seed = 7, lift = 0.45 } = {}) {
  const p = g.attributes.position.array, nn = g.attributes.normal.array, ix = g.index.array, r = rng(seed), T = ix.length / 3, cum = new Float32Array(T);
  let A = 0;
  for (let t = 0; t < T; t++) {
    const a = ix[t * 3] * 3, b = ix[t * 3 + 1] * 3, c = ix[t * 3 + 2] * 3;
    const u = [p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]], v = [p[c] - p[a], p[c + 1] - p[a + 1], p[c + 2] - p[a + 2]];
    A += Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); cum[t] = A;
  }
  const P = [], N = [], C = [], I = [];
  for (let q = 0; q < count; q++) {
    const x = r() * A; let lo = 0, hi = T - 1;
    while (lo < hi) { const m = (lo + hi) >> 1; if (cum[m] < x) lo = m + 1; else hi = m; }
    let u = r(), v = r(); if (u + v > 1) { u = 1 - u; v = 1 - v; }
    const a = ix[lo * 3] * 3, b = ix[lo * 3 + 1] * 3, c = ix[lo * 3 + 2] * 3, w = 1 - u - v;
    const o = [0, 1, 2].map((i) => p[a + i] * w + p[b + i] * u + p[c + i] * v);
    let n = [0, 1, 2].map((i) => nn[a + i] * w + nn[b + i] * u + nn[c + i] * v); const nl = Math.hypot(...n) || 1; n = n.map((z) => z / nl);
    const s = opt(o[0], o[1], o[2], n); const j1 = r(), j2 = r(), j3 = r(), j4 = r();
    if (!s) continue;
    // clumping: neighbours share a lean, which reads as brushed fur
    const cl = [noise(o[0] * 16, o[1] * 16, o[2] * 16) - 0.5, noise(o[0] * 16 + 40, o[1] * 16, o[2] * 16) - 0.5, noise(o[0] * 16, o[1] * 16 + 40, o[2] * 16) - 0.5];
    let f = [0, 1, 2].map((i) => s.flow[i] + cl[i] * 1.1 + ([j1, j2, j3][i] - 0.5) * 0.5);
    const d = f[0] * n[0] + f[1] * n[1] + f[2] * n[2]; f = f.map((z, i) => z - n[i] * d); const fl = Math.hypot(...f) || 1; f = f.map((z) => z / fl);
    const an = (j4 - 0.5) * 2.2, sd = [n[1] * f[2] - n[2] * f[1], n[2] * f[0] - n[0] * f[2], n[0] * f[1] - n[1] * f[0]].map((z, i) => z * Math.cos(an) + n[i] * Math.sin(an));
    const L = s.len * (0.65 + 0.7 * j1), W = (s.w ?? width) * (0.7 + 0.6 * j2), li = s.lift ?? lift, k = P.length / 3;
    const m = o.map((z, i) => z + (n[i] * li * 0.75 + f[i] * 0.42) * L), e = o.map((z, i) => z + (n[i] * li + f[i]) * L);
    for (let i = 0; i < 3; i++) P[k * 3 + i] = o[i] - sd[i] * W; for (let i = 0; i < 3; i++) P.push(o[i] + sd[i] * W);
    for (let i = 0; i < 3; i++) P.push(m[i] - sd[i] * W * 0.75); for (let i = 0; i < 3; i++) P.push(m[i] + sd[i] * W * 0.75); P.push(...e);
    const nj = n.map((z, i) => z + f[i] * 0.25 + ([j2, j3, j1][i] - 0.5) * 0.5), l2 = Math.hypot(...nj);
    for (let z = 0; z < 5; z++) N.push(nj[0] / l2, nj[1] / l2, nj[2] / l2);
    const cv = 0.8 + 0.4 * j3 + cl[0] * 0.35, col = s.color;
    for (const m2 of s.flat ? [0.85, 0.85, 1, 1, 1.12] : [0.45, 0.45, 0.95, 0.95, 1.35]) C.push(col[0] * cv * m2, col[1] * cv * m2, col[2] * cv * m2);
    I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2, k + 2, k + 3, k + 4);
  }
  return geo(new Float32Array(P), new Float32Array(N), new Float32Array(C), new Float32Array(P.length / 3).fill(0.75), I);
}

// ---- merge many painted primitives into one geometry
export class Kit {
  constructor() { this.P = []; this.N = []; this.C = []; this.R = []; this.I = []; }
  add(g, color = null, rough = 0.7, m = null) {
    const b = this.P.length / 3, p = g.attributes.position, n = g.attributes.normal, c = g.attributes.color, r = g.attributes.rough, v = new THREE.Vector3(), nm = m && new THREE.Matrix3().getNormalMatrix(m);
    const fn = typeof color === "function" ? color : null, col = color && !fn ? rgb(color) : null;
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i); if (m) v.applyMatrix4(m); this.P.push(v.x, v.y, v.z);
      const q = fn ? fn(v.x, v.y, v.z) : col ?? [c.getX(i), c.getY(i), c.getZ(i)]; this.C.push(q[0], q[1], q[2]);
      v.fromBufferAttribute(n, i); if (m) v.applyMatrix3(nm).normalize(); this.N.push(v.x, v.y, v.z);
      this.R.push(col || fn || !r ? rough : r.getX(i));
    }
    const flip = m && m.determinant() < 0, ix = g.index ? g.index.array : null, L = ix ? ix.length : p.count;
    for (let i = 0; i < L; i += 3) { const a = ix ? ix[i] : i, d = ix ? ix[i + 1] : i + 1, e = ix ? ix[i + 2] : i + 2; flip ? this.I.push(b + a, b + e, b + d) : this.I.push(b + a, b + d, b + e); }
    return this;
  }
  geometry() { return geo(new Float32Array(this.P), new Float32Array(this.N), new Float32Array(this.C), new Float32Array(this.R), this.I); }
}
const _o = new THREE.Object3D();
export const M = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => { _o.position.set(x, y, z); _o.rotation.set(rx, ry, rz); _o.scale.set(sx, sy, sz); _o.updateMatrix(); return _o.matrix.clone(); };
const bcache = new Map();
export function box(w, h, d, r = 0.03) {
  const key = [w, h, d, r].join(); if (bcache.has(key)) return bcache.get(key);
  r = Math.min(r, w / 2, h / 2, d / 2);
  const g = new THREE.BoxGeometry(1, 1, 1, 5, 5, 5), p = g.attributes.position, n = g.attributes.normal, s = [w / 2, h / 2, d / 2], map = [-1, -0.92, -0.75, 0.75, 0.92, 1];
  for (let i = 0; i < p.count; i++) {
    const u = [p.getX(i), p.getY(i), p.getZ(i)].map((q) => map[Math.round((q + 0.5) * 5)]), a = u.map((q, k) => { const t = Math.abs(q); return Math.sign(q) * (t < 0.8 ? s[k] - r : s[k] - r + (t > 0.95 ? r : r * 0.55)); });
    const c = a.map((q, k) => clamp(q, -(s[k] - r), s[k] - r)); let e = a.map((q, k) => q - c[k]); const l = Math.hypot(...e) || 1; e = e.map((q) => q / l);
    p.setXYZ(i, c[0] + e[0] * r, c[1] + e[1] * r, c[2] + e[2] * r); n.setXYZ(i, ...e);
  }
  bcache.set(key, g); return g;
}
export const ball = (r = 1, a = 24, b = 16) => new THREE.SphereGeometry(r, a, b);
export const rod = (a, b, r0, r1 = r0, s = 12) => {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), g = new THREE.CylinderGeometry(r1, r0, d.length(), s, 1);
  g.applyMatrix4(new THREE.Matrix4().compose(A.add(B).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1)));
  return g;
};
export const lathe = (pts, s = 48) => new THREE.LatheGeometry(pts.map((p) => new THREE.Vector2(...p)), s);

// ---- one physically based material for everything, painted per vertex
export function material({ rim = 0, rimColor = "#ffe2b8", side = THREE.FrontSide, fur = false, glow = 0, ...rest } = {}) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, side: fur ? THREE.DoubleSide : side, ...rest });
  const rc = rgb(rimColor).map((x) => (x * rim).toFixed(4)).join(",");
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute float rough; varying float vRough;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvRough = rough;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vRough;")
      .replace("#include <roughnessmap_fragment>", "float roughnessFactor = vRough;")
      .replace("#include <normal_fragment_maps>", fur ? "normal = normalize(vNormal);" : "#include <normal_fragment_maps>")
      .replace("#include <opaque_fragment>", `float rimK = pow(1.0 - clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0), 3.0);
        outgoingLight += vec3(${rc}) * rimK * (0.35 + diffuseColor.rgb) + diffuseColor.rgb * ${glow.toFixed(3)};
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => ["kit", rim, rimColor, fur, glow].join();
  return m;
}
export const MAT = { coat: material({ rim: 0.12, fur: true }), solid: material({ rim: 0.12 }), fur: material({ rim: 0.5, fur: true }), skin: material({ rim: 0.35, rimColor: "#ff9a70" }), two: material({ rim: 0.1, side: THREE.DoubleSide }), leaf: material({ rim: 0.12, fur: true, glow: 0.05 }) };
export function mesh(g, m = MAT.solid, cast = true) { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; return o; }
export function group(...c) { const g = new THREE.Group(); c.forEach((x) => g.add(x)); return g; }
// Flatten an object tree into one geometry (for big crowds)
export function bake(root) { const k = new Kit(); root.updateMatrixWorld(true); root.traverse((o) => { if (o.isMesh && o.visible) k.add(o.geometry, null, 0.8, o.matrixWorld); }); return k.geometry(); }
export function crowd(g, list, mat = MAT.fur, cast = true) {
  const im = new THREE.InstancedMesh(g, mat, list.length); list.forEach((m, i) => im.setMatrixAt(i, m)); im.castShadow = cast; im.receiveShadow = true; im.frustumCulled = false; return im;
}
