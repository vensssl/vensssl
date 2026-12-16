// Painted-storybook art for "It Rained Meat": landscape, props and characters as SVG strings.
export const W = 1080, H = 1920;

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const f1 = (n) => Math.round(n * 10) / 10;
const pick = (r, a) => a[Math.floor(r() * a.length)];

export const C = {
  skyTop: "#2f6fb8", skyMid: "#6aa6d8", skyLow: "#d8ecf2",
  hillFar: "#8fb3b8", hillMid: "#6f9c6a", hillNear: "#4f8a45",
  grass: "#5c9a43", grassDark: "#3f7434", grassLight: "#8cc05a",
  wood: "#a8774f", woodDark: "#6e4a30", woodLight: "#c99a6c", roof: "#5b4a44",
  meat: "#b8323a", meatDark: "#7a1c24", meatLight: "#e8737a", fat: "#f3e3d3",
  skin: "#f0c39a", skinShade: "#d9a077", cheek: "#e88a7a",
  calico: "#b5523b", apron: "#f3ecdc", bonnet: "#efe2c4",
  ink: "#2a1a14", cream: "#fff3dc",
};

// ---------- shared gradients/filters that art below refers to (prefixed per scene) ----------
export function artDefs(p) {
  return `
    <linearGradient id="${p}-grassg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#86bf5e"/><stop offset="0.45" stop-color="#5c9a43"/><stop offset="1" stop-color="#3d7432"/>
    </linearGradient>
    <radialGradient id="${p}-sundisc" cx="0.42" cy="0.4" r="0.6">
      <stop offset="0" stop-color="#fffdf2"/><stop offset="0.55" stop-color="#fff1b8"/><stop offset="1" stop-color="#ffd86a"/>
    </radialGradient>
    <radialGradient id="${p}-halo" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#fff6cf" stop-opacity="0.9"/><stop offset="0.3" stop-color="#ffeaa0" stop-opacity="0.5"/><stop offset="0.65" stop-color="#ffe7a0" stop-opacity="0.16"/><stop offset="1" stop-color="#ffe7a0" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="${p}-wallshade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2a140a" stop-opacity="0.35"/>
    </linearGradient>
    <linearGradient id="${p}-glass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fbe7a6"/><stop offset="0.5" stop-color="#f1c35c"/><stop offset="1" stop-color="#c98a35"/>
    </linearGradient>
    <linearGradient id="${p}-trunk" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#7a5840"/><stop offset="0.45" stop-color="#5a3d2b"/><stop offset="1" stop-color="#332217"/>
    </linearGradient>
    <radialGradient id="${p}-meatg" cx="0.38" cy="0.35" r="0.7">
      <stop offset="0" stop-color="#d9555a"/><stop offset="0.6" stop-color="#b8323a"/><stop offset="1" stop-color="#8c2129"/>
    </radialGradient>
    <linearGradient id="${p}-skirtshade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#2a0c06" stop-opacity="0.18"/><stop offset="0.35" stop-color="#2a0c06" stop-opacity="0"/><stop offset="0.7" stop-color="#2a0c06" stop-opacity="0"/><stop offset="1" stop-color="#2a0c06" stop-opacity="0.32"/>
    </linearGradient>`;
}

// ---------- landscape ----------
export function ridge(seed, y, amp, x0 = -100, x1 = W + 100, step = 60) {
  const r = rng(seed);
  let d = `M${x0},${H + 50} L${x0},${y}`;
  let px = x0, py = y;
  const pts = [];
  for (let x = x0 + step; x <= x1; x += step) {
    const ny = y + Math.sin(x / 260 + seed) * amp + (r() - 0.5) * amp * 0.6;
    d += ` Q${f1(px + step / 2)},${f1((py + ny) / 2 - amp * 0.25)} ${f1(x)},${f1(ny)}`;
    pts.push([x, ny]);
    px = x; py = ny;
  }
  return { d: d + ` L${x1},${H + 50} Z`, pts };
}
export function strokes(seed, n, x0, y0, x1, y1, colors, wMin, wMax, hMin, hMax, op = 0.35) {
  const r = rng(seed);
  let s = "";
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0);
    const w = wMin + r() * (wMax - wMin), h = hMin + r() * (hMax - hMin);
    s += `<ellipse cx="${f1(x)}" cy="${f1(y)}" rx="${f1(w / 2)}" ry="${f1(h / 2)}" fill="${pick(r, colors)}" opacity="${Math.round(op * (0.5 + r() * 0.5) * 100) / 100}" transform="rotate(${f1((r() - 0.5) * 14)} ${f1(x)} ${f1(y)})"/>`;
  }
  return s;
}

// Sun: halo, slow-turning rays (id p-rays), a painted disc.
export function sun(p, x, y, s = 1) {
  let rays = "";
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * 360, long = i % 2 === 0;
    const r0 = 118, r1 = long ? 330 : 230, w = long ? 16 : 10;
    rays += `<path d="M${r0},${-w} L${r1},0 L${r0},${w} Z" fill="${long ? "#fff4c6" : "#ffe9a0"}" opacity="${long ? 0.42 : 0.3}" transform="rotate(${a})"/>`;
  }
  let dabs = "";
  const r = rng(77);
  for (let i = 0; i < 14; i++) {
    const a = r() * Math.PI * 2, d = r() * 70;
    dabs += `<ellipse cx="${f1(Math.cos(a) * d)}" cy="${f1(Math.sin(a) * d)}" rx="${f1(10 + r() * 16)}" ry="${f1(5 + r() * 8)}" fill="${pick(r, ["#fffaf0", "#ffe58a", "#fff3c0"])}" opacity="0.55" transform="rotate(${Math.round(r() * 180)})"/>`;
  }
  return `<g transform="translate(${x},${y}) scale(${s})">
    <circle r="460" fill="url(#${p}-halo)"/>
    <g id="${p}-rays">${rays}</g>
    <circle r="112" fill="#fff8dc" opacity="0.55"/>
    <circle r="96" fill="url(#${p}-sundisc)" stroke="#ffd25e" stroke-width="5"/>
    ${dabs}
    <path d="M-52,-40 a70,70 0 0 1 60,-34" stroke="#fffef8" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.8"/>
  </g>`;
}
export const sunJs = (p, dur) => `tl.fromTo("#${p}-rays", { rotation: 0, svgOrigin: "0 0" }, { rotation: ${Math.round(dur * 4)}, svgOrigin: "0 0", duration: ${dur}, ease: "none" }, 0);`;

export function sky(p, sunX = 820, sunY = 420) {
  return `<rect width="${W}" height="${H}" fill="url(#${p}-sky)"/>
  <g filter="url(#${p}-soft)">${strokes(91, 26, -50, 60, W + 50, 1050, ["#8dbfe6", "#4d8bcb", "#b7d9ef", "#a3cdec"], 240, 520, 34, 90, 0.38)}</g>
  ${strokes(92, 18, -50, 120, W + 50, 900, ["#e9f4fb", "#cfe6f5"], 120, 300, 6, 14, 0.35)}
  ${sun(p, sunX, sunY)}`;
}

// little trees lining a ridge
function treeLine(seed, pts, yOff, colors, rMin, rMax, density = 0.55) {
  const r = rng(seed);
  let s = "";
  pts.forEach(([x, y], i) => {
    if (r() > density) return;
    const n = 2 + Math.floor(r() * 4);
    for (let k = 0; k < n; k++) {
      const cx = x + (r() - 0.5) * 60, rad = rMin + r() * (rMax - rMin);
      s += `<ellipse cx="${f1(cx)}" cy="${f1(y + yOff - rad * 0.6)}" rx="${f1(rad)}" ry="${f1(rad * 1.15)}" fill="${pick(r, colors)}"/>`;
    }
  });
  return s;
}
export function hills(p, base, seed = 1) {
  const far = ridge(seed + 10, base - 170, 40), mid = ridge(seed + 20, base - 70, 48), near = ridge(seed + 30, base + 40, 30);
  // patchwork fields on the middle hill
  const r = rng(seed + 40);
  let patches = "";
  for (let i = 0; i < 9; i++) {
    const x = r() * W, y = base - 50 + r() * 80;
    patches += `<ellipse cx="${f1(x)}" cy="${f1(y)}" rx="${f1(90 + r() * 140)}" ry="${f1(14 + r() * 16)}" fill="${pick(r, ["#a9b65e", "#c7b56a", "#7fae5c", "#93a85a", "#6c9a50"])}" opacity="0.75" transform="rotate(${f1((r() - 0.5) * 8)} ${f1(x)} ${f1(y)})"/>`;
  }
  return `<g filter="url(#${p}-paint)">
    <path d="${far.d}" fill="${C.hillFar}"/>
    ${treeLine(seed + 12, far.pts, 6, ["#6f9597", "#7ea3a3", "#5f8789"], 10, 18, 0.7)}
    <g filter="url(#${p}-soft)" opacity="0.6">${strokes(seed + 11, 14, 0, base - 160, W, base - 40, ["#a9c6c4", "#7da4a6"], 180, 340, 30, 60, 0.5)}</g>
    <path d="${mid.d}" fill="${C.hillMid}"/>
    ${patches}
    ${strokes(seed + 21, 26, 0, base - 60, W, base + 60, ["#7fae6c", "#5d8c55", "#93bd76"], 90, 220, 18, 40, 0.45)}
    ${treeLine(seed + 22, mid.pts, 8, ["#3e6e3a", "#4c7f43", "#35603a"], 14, 26, 0.6)}
    <path d="${near.d}" fill="${C.hillNear}"/>
    ${treeLine(seed + 32, near.pts, 10, ["#2f5f2e", "#3d7438", "#4a8540"], 18, 32, 0.35)}
  </g>`;
}

// Grass field with gradient, painted strokes, tufts and wildflowers.
export function field(p, y0, seed, { flowers = 110, tufts = 600, y1 = H } = {}) {
  return `<g filter="url(#${p}-paint)"><rect x="-60" y="${y0}" width="${W + 120}" height="${y1 - y0 + 60}" fill="url(#${p}-grassg)"/>
    ${strokes(seed, 60, 0, y0 + 10, W, y1, ["#6aa84d", "#4b8a3c", "#7cb85a", "#8fbf5f", "#4a7f36"], 120, 320, 16, 52, 0.5)}
    ${strokes(seed + 1, 24, 0, y0 + 40, W, y1, ["#a8b860", "#8a9a4a"], 80, 200, 10, 26, 0.3)}</g>
    ${grassBlades(seed + 2, tufts, 0, y0 + 20, W, y1)}
    ${wildflowers(seed + 3, flowers, 0, y0 + 30, W, y1)}`;
}
export function grassBlades(seed, n, x0, y0, x1, y1) {
  const r = rng(seed);
  let dk = "", md = "", lt = "";
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0);
    const depth = (y - y0) / (y1 - y0 + 1);
    const blades = 3 + Math.floor(r() * 3);
    for (let b = 0; b < blades; b++) {
      const h = (10 + r() * 20) * (0.6 + depth * 1.4), lean = (b - blades / 2) * 4 + (r() - 0.5) * 6;
      const seg = `M${f1(x + b * 3)},${f1(y)} q${f1(lean * 0.3)},${f1(-h * 0.6)} ${f1(lean)},${f1(-h)} `;
      const k = r();
      if (k < 0.4) dk += seg; else if (k < 0.8) md += seg; else lt += seg;
    }
  }
  return `<path d="${dk}" stroke="#2f5f28" stroke-width="2.6" fill="none" stroke-linecap="round" opacity="0.7"/>
    <path d="${md}" stroke="#4f8a3c" stroke-width="2.2" fill="none" stroke-linecap="round" opacity="0.8"/>
    <path d="${lt}" stroke="#a3d06c" stroke-width="1.8" fill="none" stroke-linecap="round" opacity="0.75"/>`;
}
export function wildflowers(seed, n, x0, y0, x1, y1) {
  const r = rng(seed);
  let s = "";
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0);
    const sc = f1((0.45 + ((y - y0) / (y1 - y0 + 1)) * 1.1) * 100) / 100;
    const kind = r();
    let art = `<path d="M0,0 q2,-10 0,-18" stroke="#3f7434" stroke-width="2.4" fill="none"/>`;
    if (kind < 0.32) { // daisy
      for (let k = 0; k < 9; k++) art += `<ellipse cx="0" cy="-25" rx="2.6" ry="7" fill="#fffdf6" stroke="#d9d2c2" stroke-width="0.6" transform="rotate(${k * 40} 0 -18)"/>`;
      art += `<circle cx="0" cy="-18" r="3.6" fill="#f2b51e"/>`;
    } else if (kind < 0.6) { // black-eyed susan
      for (let k = 0; k < 10; k++) art += `<ellipse cx="0" cy="-26" rx="2.6" ry="7.5" fill="#f6b81c" transform="rotate(${k * 36} 0 -18)"/>`;
      art += `<circle cx="0" cy="-18" r="3.8" fill="#4a2a14"/>`;
    } else if (kind < 0.8) { // purple clover
      art += `<circle cx="-3" cy="-20" r="4" fill="#9b6bc4"/><circle cx="3" cy="-21" r="4" fill="#b487d8"/><circle cx="0" cy="-25" r="4" fill="#c49be0"/><circle cx="0" cy="-19" r="3" fill="#7d4fa6"/>`;
    } else if (kind < 0.92) { // red clover
      art += `<circle cx="-3" cy="-19" r="3.6" fill="#d9475a"/><circle cx="3" cy="-20" r="3.6" fill="#e8667a"/><circle cx="0" cy="-24" r="3.6" fill="#f08a9a"/>`;
    } else { // buttercups
      art += `<circle cx="-5" cy="-16" r="3.2" fill="#ffd93a"/><circle cx="4" cy="-20" r="3.2" fill="#ffe25a"/><circle cx="0" cy="-12" r="2.8" fill="#f6c21c"/>`;
    }
    s += `<g transform="translate(${f1(x)},${f1(y)}) scale(${sc})">${art}</g>`;
  }
  return s;
}

export function tree(p, x, y, s, seed) {
  const r = rng(seed);
  const clusters = [];
  for (let i = 0; i < 16; i++) {
    const a = -Math.PI * (0.05 + r() * 0.9), d = 40 + r() * 120;
    clusters.push([f1(Math.cos(a) * d * 1.3), f1(-250 + Math.sin(a) * d * 0.9 + 40), f1(55 + r() * 40)]);
  }
  clusters.push([0, -250, 90], [-80, -210, 70], [85, -215, 72]);
  const dark = clusters.map(([cx, cy, rr]) => `<circle cx="${cx + 10}" cy="${cy + 14}" r="${rr}" fill="#25502a"/>`).join("");
  const mid = clusters.map(([cx, cy, rr]) => `<circle cx="${cx}" cy="${cy}" r="${f1(rr * 0.92)}" fill="#3f7f3a"/>`).join("");
  const light = clusters.map(([cx, cy, rr]) => `<circle cx="${f1(cx - rr * 0.25)}" cy="${f1(cy - rr * 0.3)}" r="${f1(rr * 0.55)}" fill="#5f9e4c" opacity="0.9"/>`).join("");
  const hi = clusters.filter((c) => c[1] < -260).map(([cx, cy, rr]) => `<circle cx="${f1(cx - rr * 0.35)}" cy="${f1(cy - rr * 0.42)}" r="${f1(rr * 0.25)}" fill="#9ccf6e" opacity="0.85"/>`).join("");
  let leaves = "";
  for (let i = 0; i < 70; i++) {
    const a = r() * Math.PI * 2, d = 100 + r() * 90;
    leaves += `<ellipse cx="${f1(Math.cos(a) * d * 1.25)}" cy="${f1(-260 + Math.sin(a) * d * 0.85)}" rx="${f1(6 + r() * 6)}" ry="${f1(3 + r() * 3)}" fill="${pick(r, ["#3f7f3a", "#5f9e4c", "#2f6b33", "#7ab85e"])}" transform="rotate(${Math.round(r() * 180)})"/>`;
  }
  let bark = "";
  for (let i = 0; i < 6; i++) {
    const bx = -14 + i * 6 + (r() - 0.5) * 4;
    bark += `<path d="M${f1(bx)},-10 q${f1((r() - 0.5) * 8)},-60 ${f1((r() - 0.5) * 6)},-${Math.round(90 + r() * 110)}" stroke="#2e1f15" stroke-width="2.4" fill="none" opacity="0.6"/>`;
  }
  return `<g transform="translate(${x},${y}) scale(${s})">
    <ellipse cx="10" cy="4" rx="150" ry="22" fill="#1d3a18" opacity="0.35"/>
    <path d="M-44,4 C-26,-6 -22,-30 -24,-80 C-26,-140 -30,-180 -14,-240 L16,-240 C28,-180 22,-130 24,-80 C26,-30 30,-6 48,4 Z" fill="url(#${p}-trunk)" stroke="#2e1f15" stroke-width="3"/>
    ${bark}
    <path d="M-10,-170 C-40,-200 -70,-215 -96,-250 M10,-190 C40,-215 70,-225 96,-262 M0,-210 C4,-240 -4,-270 0,-300" stroke="#4a3426" stroke-width="14" fill="none" stroke-linecap="round"/>
    ${dark}${mid}${light}${hi}${leaves}
  </g>`;
}

// Detailed 1870s farmhouse: clapboard, shingled gable roof, porch, shuttered windows, stone chimney.
export function house(p, x, y, s) {
  let clap = "";
  for (let yy = -40; yy > -300; yy -= 17) clap += `<path d="M-230,${yy} H230" stroke="${C.woodDark}" stroke-width="2.6" opacity="0.55"/><path d="M-230,${yy + 3} H230" stroke="${C.woodLight}" stroke-width="1.6" opacity="0.5"/>`;
  let shingles = "";
  for (let row = 0; row < 8; row++) {
    const yy = -300 - row * 20, half = 262 - row * 32;
    for (let xx = -half; xx < half; xx += 26) shingles += `<path d="M${xx + (row % 2) * 13},${yy} q13,10 26,0" stroke="#3b2e2a" stroke-width="2.4" fill="none"/>`;
  }
  let stones = "";
  const r = rng(900);
  for (let i = 0; i < 18; i++) stones += `<ellipse cx="${-226 + i * 26.5}" cy="${-12 + (i % 2) * 3}" rx="${13 + r() * 2}" ry="9" fill="${pick(r, ["#9a948a", "#b3ada2", "#857f76"])}" stroke="#5e5952" stroke-width="2"/>`;
  let chim = "";
  for (let row = 0; row < 8; row++) for (let k = 0; k < 2; k++) chim += `<rect x="${126 + k * 22 + (row % 2) * 10}" y="${-500 + row * 20}" width="20" height="18" rx="4" fill="${pick(r, ["#8d8277", "#a59a8d", "#7a6f64"])}" stroke="#4e4740" stroke-width="2"/>`;
  const win = (wx, wy, ww, wh) => `
    <rect x="${wx - 26}" y="${wy}" width="22" height="${wh}" fill="#2f5a45" stroke="#1d3a2c" stroke-width="2"/>
    <rect x="${wx + ww + 4}" y="${wy}" width="22" height="${wh}" fill="#2f5a45" stroke="#1d3a2c" stroke-width="2"/>
    <path d="M${wx - 22},${wy + 8} h14 M${wx - 22},${wy + wh / 2} h14 M${wx - 22},${wy + wh - 8} h14 M${wx + ww + 8},${wy + 8} h14 M${wx + ww + 8},${wy + wh / 2} h14 M${wx + ww + 8},${wy + wh - 8} h14" stroke="#1d3a2c" stroke-width="2"/>
    <rect x="${wx}" y="${wy}" width="${ww}" height="${wh}" fill="url(#${p}-glass)"/>
    <path d="M${wx + ww / 2},${wy} v${wh} M${wx},${wy + wh / 2} h${ww}" stroke="#efe6d0" stroke-width="5"/>
    <path d="M${wx + 6},${wy + 6} l${ww * 0.3},${wh * 0.3}" stroke="#fffbe8" stroke-width="4" opacity="0.6"/>
    <rect x="${wx - 4}" y="${wy - 4}" width="${ww + 8}" height="${wh + 8}" fill="none" stroke="#efe6d0" stroke-width="7"/>
    <rect x="${wx - 8}" y="${wy + wh + 2}" width="${ww + 16}" height="9" fill="#e2d7bd"/>`;
  let posts = "", balusters = "";
  [-236, -120, 120, 236].forEach((px) => { posts += `<rect x="${px - 7}" y="-158" width="14" height="138" fill="#efe6d0" stroke="#b9ad92" stroke-width="2"/>`; });
  for (let bx = -228; bx <= 228; bx += 14) if (Math.abs(bx) > 70) balusters += `<path d="M${bx},-66 v40" stroke="#e2d7bd" stroke-width="5"/>`;
  return `<g transform="translate(${x},${y}) scale(${s})">
    <ellipse cx="0" cy="2" rx="300" ry="24" fill="#1d3a18" opacity="0.35"/>
    <rect x="-230" y="-300" width="460" height="290" fill="${C.wood}"/>
    ${clap}
    <rect x="-230" y="-300" width="460" height="290" fill="url(#${p}-wallshade)"/>
    ${chim}
    <rect x="122" y="-512" width="60" height="16" rx="3" fill="#5e564e"/>
    <path d="M-268,-292 L0,-460 L268,-292 Z" fill="${C.roof}"/>
    ${shingles}
    <path d="M-270,-290 L0,-462 L270,-290" fill="none" stroke="#efe6d0" stroke-width="12" stroke-linejoin="round"/>
    <path d="M0,-462 L0,-300" stroke="#000" stroke-width="0" />
    <circle cx="0" cy="-360" r="22" fill="url(#${p}-glass)" stroke="#efe6d0" stroke-width="6"/>
    ${win(-170, -278, 70, 74)}${win(100, -278, 70, 74)}
    <path d="M-176,-200 h82" stroke="#c0392b" stroke-width="0"/>
    <g>${[-160, -144, -128, -112, 110, 126, 142, 158].map((fx, i) => `<circle cx="${fx}" cy="-200" r="6" fill="${i % 2 ? "#e8667a" : "#f6b81c"}"/>`).join("")}</g>
    <rect x="-178" y="-196" width="94" height="12" fill="#7a4a2e"/><rect x="92" y="-196" width="94" height="12" fill="#7a4a2e"/>
    ${win(-190, -132, 66, 84)}${win(124, -132, 66, 84)}
    <rect x="-34" y="-142" width="68" height="122" fill="#6b3a22" stroke="#efe6d0" stroke-width="7"/>
    <rect x="-24" y="-130" width="22" height="44" fill="#5a2e1a"/><rect x="4" y="-130" width="22" height="44" fill="#5a2e1a"/><rect x="-24" y="-78" width="22" height="48" fill="#5a2e1a"/><rect x="4" y="-78" width="22" height="48" fill="#5a2e1a"/>
    <circle cx="22" cy="-82" r="4" fill="#d8b56a"/>
    <path d="M-262,-172 L262,-172 L276,-150 L-276,-150 Z" fill="#6a5650" stroke="#3b2e2a" stroke-width="3"/>
    <path d="M-276,-150 H276" stroke="#efe6d0" stroke-width="6"/>
    ${posts}
    <path d="M-236,-66 H-70 M70,-66 H236" stroke="#efe6d0" stroke-width="7"/>
    ${balusters}
    <rect x="-262" y="-26" width="524" height="14" fill="#8a6a4a" stroke="#5e4430" stroke-width="2"/>
    <rect x="-56" y="-14" width="112" height="10" fill="#9a7a5a"/><rect x="-64" y="-6" width="128" height="10" fill="#8a6a4a"/>
    ${stones}
    <g>${[[-280, -6], [266, -4]].map(([bx, by]) => `<circle cx="${bx}" cy="${by - 22}" r="30" fill="#2f6b33"/><circle cx="${bx + 18}" cy="${by - 30}" r="24" fill="#3f7f3a"/><circle cx="${bx - 12}" cy="${by - 34}" r="14" fill="#5f9e4c"/><circle cx="${bx + 6}" cy="${by - 44}" r="5" fill="#e8667a"/><circle cx="${bx - 16}" cy="${by - 22}" r="5" fill="#fffdf6"/><circle cx="${bx + 24}" cy="${by - 16}" r="5" fill="#f6b81c"/>`).join("")}</g>
  </g>`;
}

export function fence(y, x0, x1, s = 1) {
  let g = "";
  for (let x = x0; x < x1; x += 150 * s) {
    const rail = (yy, c, w) => `<path d="M${x},${yy} l${75 * s},${-26 * s} l${75 * s},${26 * s}" stroke="${c}" stroke-width="${w * s}" fill="none" stroke-linecap="round"/>`;
    g += rail(y, "#5e4430", 14) + rail(y - 2 * s, "#8a6a4a", 9) + rail(y - 4 * s, "#a8865f", 3);
    g += rail(y - 34 * s, "#5e4430", 12) + rail(y - 36 * s, "#94704f", 8) + rail(y - 38 * s, "#b8946a", 2.5);
    g += `<rect x="${x - 7 * s}" y="${y - 72 * s}" width="${14 * s}" height="${80 * s}" fill="#6a4c34"/><rect x="${x - 7 * s}" y="${y - 72 * s}" width="${5 * s}" height="${80 * s}" fill="#8a6a4a"/><path d="M${x - 8 * s},${y - 72 * s} l${8 * s},${-6 * s} l${8 * s},${6 * s}" fill="#5e4430"/>`;
  }
  return g;
}

// ---------- props ----------
export function meatArt(seed = 1) {
  const r = rng(seed);
  const pts = [], n = 9;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2, rad = 26 + r() * 14;
    pts.push([Math.cos(a) * rad * 1.25, Math.sin(a) * rad * 0.85]);
  }
  let d = `M${f1(pts[0][0])},${f1(pts[0][1])}`;
  for (let i = 1; i <= n; i++) {
    const a = pts[(i - 1) % n], b = pts[i % n];
    d += ` Q${f1(a[0] * 1.12)},${f1(a[1] * 1.12)} ${f1((a[0] + b[0]) / 2)},${f1((a[1] + b[1]) / 2)}`;
  }
  d += " Z";
  return `<path d="${d}" fill="${C.meat}" stroke="${C.meatDark}" stroke-width="5"/>
    <path d="${d}" fill="#8c2129" opacity="0.45" transform="translate(5,6) scale(0.82)"/>
    <path d="M-24,-6 C-10,-18 8,-2 26,-12" stroke="${C.fat}" stroke-width="6" fill="none" stroke-linecap="round"/>
    <path d="M-18,4 C-8,-2 2,8 12,2" stroke="${C.fat}" stroke-width="2.6" fill="none" stroke-linecap="round" opacity="0.8"/>
    <path d="M-14,12 C0,6 8,16 20,10" stroke="${C.meatLight}" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.8"/>
    <path d="M6,-20 c6,2 10,8 8,14" stroke="${C.fat}" stroke-width="2.4" fill="none" opacity="0.7"/>
    <ellipse cx="-14" cy="-15" rx="10" ry="4" fill="#ffe0da" opacity="0.7"/>`;
}
export function splatArt() {
  return `<ellipse cx="0" cy="6" rx="62" ry="14" fill="${C.meatDark}" opacity="0.55"/>
    <circle cx="-58" cy="0" r="6" fill="${C.meat}"/><circle cx="64" cy="4" r="5" fill="${C.meat}"/><circle cx="-38" cy="-14" r="4" fill="${C.meat}"/><circle cx="44" cy="-12" r="3.5" fill="${C.meat}"/>`;
}

// ---------- characters ----------
// Farmer's wife: feet at (0,0), ~560 tall. Animated parts carry ids.
export function wife(p, { paddle = true } = {}) {
  const scallop = (x0, x1, y, r, c, sw = 0) => {
    let d = `M${x0},${y}`;
    for (let x = x0; x < x1; x += r * 2) d += ` a${r},${r} 0 0 0 ${r * 2},0`;
    return `<path d="${d}" fill="${c}" ${sw ? `stroke="#b8a780" stroke-width="${sw}"` : ""}/>`;
  };
  return `
  <g id="${p}-wife-body">
    <ellipse cx="0" cy="4" rx="150" ry="18" fill="#1d120c" opacity="0.28"/>
    <ellipse cx="-48" cy="-8" rx="34" ry="14" fill="#3b2418"/><ellipse cx="48" cy="-8" rx="34" ry="14" fill="#3b2418"/>
    <ellipse cx="-56" cy="-14" rx="12" ry="4" fill="#7a5038" opacity="0.7"/><ellipse cx="40" cy="-14" rx="12" ry="4" fill="#7a5038" opacity="0.7"/>
    <path d="M-72,-252 C-110,-170 -140,-90 -158,-14 Q0,10 158,-14 C140,-90 110,-170 72,-252 Z" fill="url(#${p}-calico)" stroke="#6e2a1c" stroke-width="5"/>
    <path d="M-72,-252 C-110,-170 -140,-90 -158,-14 Q0,10 158,-14 C140,-90 110,-170 72,-252 Z" fill="url(#${p}-skirtshade)"/>
    <path d="M-110,-150 C-118,-100 -126,-60 -132,-18 M110,-150 C118,-100 126,-60 132,-18 M-30,-60 C-34,-40 -36,-20 -38,-4 M30,-60 C34,-40 36,-20 38,-4" stroke="#6e2a1c" stroke-width="3.5" fill="none" opacity="0.55"/>
    ${scallop(-156, 156, -12, 6, "#efe2c4")}
    <path d="M-56,-246 C-76,-170 -90,-100 -96,-44 Q0,-26 96,-44 C90,-100 76,-170 56,-246 Z" fill="${C.apron}" stroke="#cbbfa6" stroke-width="4"/>
    <path d="M-40,-200 C-50,-150 -58,-100 -62,-50 M10,-210 C8,-150 6,-100 4,-36 M50,-200 C60,-150 66,-100 70,-46" stroke="#d6cab0" stroke-width="3" fill="none"/>
    <path d="M-60,-130 Q0,-118 60,-130" stroke="#d8ccb2" stroke-width="4" fill="none"/>
    <path d="M-36,-118 h56 v40 q-28,10 -56,0 z" fill="#ebe3cf" stroke="#cbbfa6" stroke-width="3"/>
    <path d="M-62,-252 Q0,-240 62,-252 L64,-238 Q0,-226 -64,-238 Z" fill="#e8dcc2" stroke="#cbbfa6" stroke-width="3"/>
    <path d="M62,-246 l34,26 l-10,8 l-30,-22 M64,-244 l30,-8 l2,12 l-30,6" fill="#e8dcc2" stroke="#cbbfa6" stroke-width="2"/>
    <path d="M-64,-392 Q0,-404 64,-392 L72,-250 Q0,-236 -72,-250 Z" fill="url(#${p}-calico)" stroke="#6e2a1c" stroke-width="5"/>
    <path d="M30,-392 Q60,-330 66,-252 L72,-250 L64,-392 Z" fill="#2a0c06" opacity="0.18"/>
    ${[-350, -318, -286].map((by) => `<circle cx="0" cy="${by}" r="4.5" fill="#efe2c4" stroke="#8a6a4a" stroke-width="1.5"/>`).join("")}
    <path d="M-40,-388 Q0,-362 40,-388" fill="#f3ecdc" stroke="#cbbfa6" stroke-width="3"/>
    ${scallop(-44, 44, -388, 4.5, "#fbf6ea")}
    <path d="M-60,-380 C-100,-330 -100,-280 -70,-246" stroke="#6e2a1c" stroke-width="46" fill="none" stroke-linecap="round"/>
    <path d="M-60,-380 C-100,-330 -100,-280 -70,-246" stroke="url(#${p}-calico)" stroke-width="38" fill="none" stroke-linecap="round"/>
    <path d="M-88,-266 l30,16" stroke="#efe2c4" stroke-width="10" stroke-linecap="round"/>
    <circle cx="-68" cy="-242" r="18" fill="${C.skin}" stroke="${C.skinShade}" stroke-width="2"/>
    <path d="M-80,-238 q4,8 10,8 M-74,-232 q4,6 10,4" stroke="${C.skinShade}" stroke-width="2" fill="none"/>
  </g>
  <g id="${p}-wife-arm">
    <path d="M58,-380 C100,-350 110,-310 104,-276" stroke="#6e2a1c" stroke-width="46" fill="none" stroke-linecap="round"/>
    <path d="M58,-380 C100,-350 110,-310 104,-276" stroke="url(#${p}-calico)" stroke-width="38" fill="none" stroke-linecap="round"/>
    <path d="M88,-296 l30,-4" stroke="#efe2c4" stroke-width="10" stroke-linecap="round"/>
    ${paddle ? `<path d="M96,-300 L250,-100" stroke="#8a6640" stroke-width="17" stroke-linecap="round"/><path d="M96,-304 L248,-106" stroke="#b8925e" stroke-width="5" stroke-linecap="round"/><path d="M236,-120 l28,36 l-30,22 l-24,-34 z" fill="#8a6640" stroke="#5e4430" stroke-width="3"/>` : ""}
    <circle cx="104" cy="-282" r="20" fill="${C.skin}" stroke="${C.skinShade}" stroke-width="2"/>
    <path d="M90,-280 q10,10 24,6 M92,-272 q10,8 22,4" stroke="${C.skinShade}" stroke-width="2.4" fill="none"/>
  </g>
  <g id="${p}-wife-head">
    <rect x="-16" y="-420" width="32" height="34" fill="${C.skinShade}"/>
    <path d="M-92,-452 C-96,-560 96,-560 92,-452 L80,-430 L-80,-430 Z" fill="${C.bonnet}" stroke="#b8a780" stroke-width="5"/>
    <circle cx="0" cy="-462" r="60" fill="${C.skin}"/>
    <path d="M28,-508 C60,-490 64,-440 40,-410 C56,-440 54,-480 28,-508 Z" fill="${C.skinShade}" opacity="0.45"/>
    <path d="M-58,-480 C-40,-514 40,-514 58,-480 C40,-494 -40,-494 -58,-480 Z" fill="#6b3f22"/>
    <path d="M-50,-490 q14,-10 30,-6 M8,-498 q18,-4 34,8" stroke="#8a5a34" stroke-width="3" fill="none"/>
    <path d="M-60,-470 q-10,12 -2,26 q-10,6 -2,18 M60,-470 q10,12 2,26 q10,6 2,18" stroke="#6b3f22" stroke-width="7" fill="none" stroke-linecap="round"/>
    <path d="M-104,-458 C-110,-560 110,-560 104,-458 C80,-520 -80,-520 -104,-458 Z" fill="#f6ecd2" stroke="#b8a780" stroke-width="5"/>
    <path d="M-80,-500 Q-40,-540 0,-544 M80,-500 Q40,-540 0,-544 M-50,-522 Q0,-538 50,-522" stroke="#d6c7a2" stroke-width="3" fill="none"/>
    ${(() => { let d = ""; for (let i = 0; i <= 12; i++) { const a = Math.PI * (1 + i / 12), cx = Math.cos(a) * 104, cy = -470 + Math.sin(a) * 82; d += `<circle cx="${f1(cx)}" cy="${f1(cy)}" r="9" fill="#fbf4e2" stroke="#c9b892" stroke-width="2"/>`; } return d; })()}
    <path d="M-40,-410 L-58,-370 M40,-410 L58,-370" stroke="#f6ecd2" stroke-width="9" stroke-linecap="round"/>
    <path d="M-12,-402 q-18,-10 -20,4 q14,8 20,-4 q18,-10 20,4 q-14,8 -20,-4 z" fill="#f6ecd2" stroke="#b8a780" stroke-width="2.5"/>
    <ellipse cx="-34" cy="-444" rx="13" ry="8" fill="${C.cheek}" opacity="0.7"/><ellipse cx="34" cy="-444" rx="13" ry="8" fill="${C.cheek}" opacity="0.7"/>
    ${[[-40, -450], [-30, -446], [-36, -440], [32, -450], [40, -444], [30, -441]].map(([fx, fy]) => `<circle cx="${fx}" cy="${fy}" r="1.6" fill="#b5703f" opacity="0.7"/>`).join("")}
    <path d="M-2,-470 q8,18 -4,22 q-4,2 -8,-1" stroke="${C.skinShade}" stroke-width="4" fill="none" stroke-linecap="round"/>
    <g id="${p}-wife-calm">
      <path d="M-36,-488 q12,-6 24,-2 M12,-490 q12,-4 24,2" stroke="#6b3f22" stroke-width="4" fill="none" stroke-linecap="round"/>
      <path d="M-34,-470 q12,-10 24,0 M10,-470 q12,-10 24,0" stroke="${C.ink}" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M-34,-470 l-5,-4 M34,-470 l5,-4" stroke="${C.ink}" stroke-width="3" stroke-linecap="round"/>
      <path d="M-16,-432 q16,12 32,0" stroke="#8a3a2a" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M-10,-428 q10,6 20,0" stroke="#c65a4a" stroke-width="3" fill="none" stroke-linecap="round"/>
    </g>
    <g id="${p}-wife-flat" opacity="0">
      <path d="M-38,-488 h24 M14,-488 h24" stroke="#6b3f22" stroke-width="4" stroke-linecap="round"/>
      <path d="M-38,-474 h26 M12,-474 h26" stroke="${C.ink}" stroke-width="5" stroke-linecap="round"/>
      <path d="M-36,-470 q12,8 24,0 M12,-470 q12,8 24,0" fill="#fff" stroke="${C.ink}" stroke-width="3"/>
      <circle cx="-24" cy="-467" r="3.5" fill="${C.ink}"/><circle cx="24" cy="-467" r="3.5" fill="${C.ink}"/>
      <path d="M-14,-432 h28" stroke="#8a3a2a" stroke-width="5" stroke-linecap="round"/>
    </g>
    <g id="${p}-wife-shock" opacity="0">
      <path d="M-42,-500 q14,-12 28,-2 M14,-502 q14,-10 28,2" stroke="#6b3f22" stroke-width="6" fill="none" stroke-linecap="round"/>
      <circle cx="-24" cy="-472" r="15" fill="#fff" stroke="${C.ink}" stroke-width="4"/><circle cx="24" cy="-472" r="15" fill="#fff" stroke="${C.ink}" stroke-width="4"/>
      <circle cx="-24" cy="-478" r="5" fill="${C.ink}"/><circle cx="24" cy="-478" r="5" fill="${C.ink}"/>
      <circle cx="-22" cy="-480" r="1.6" fill="#fff"/><circle cx="26" cy="-480" r="1.6" fill="#fff"/>
      <path d="M-38,-484 l-6,-6 M-34,-488 l-3,-8 M38,-484 l6,-6 M34,-488 l3,-8" stroke="${C.ink}" stroke-width="2.6" stroke-linecap="round"/>
      <ellipse cx="0" cy="-428" rx="14" ry="19" fill="#4a1810" stroke="${C.ink}" stroke-width="3"/>
      <ellipse cx="0" cy="-420" rx="8" ry="6" fill="#c65a4a"/>
    </g>
  </g>`;
}

export function kettle(p) {
  let flames = "";
  const fl = [["#e8780f", 1.05], ["#f6a11a", 0.9], ["#ffd23f", 0.65], ["#fff1a8", 0.38]];
  fl.forEach(([c, s], i) => {
    flames += `<path id="${p}-flame${i}" d="M${-70 * s},0 C${-60 * s},${-60 * s} ${-20 * s},${-80 * s} ${-10 * s},${-150 * s} C${20 * s},${-90 * s} ${50 * s},${-110 * s} ${40 * s},${-170 * s} C${80 * s},${-100 * s} ${80 * s},${-40 * s} ${70 * s},0 Z" fill="${c}"/>`;
  });
  let rocks = "";
  const r = rng(55);
  for (let i = 0; i < 9; i++) rocks += `<ellipse cx="${-130 + i * 32}" cy="${16 + (i % 2) * 4}" rx="${18 + r() * 6}" ry="12" fill="${pick(r, ["#8d877d", "#a39d92", "#77716a"])}" stroke="#4e4a44" stroke-width="2"/>`;
  return `
    <ellipse cx="0" cy="22" rx="190" ry="26" fill="#3a2a1a" opacity="0.4"/>
    <path d="M-150,40 L-60,-320 M150,40 L60,-320 M0,40 L0,-320" stroke="#3a2a20" stroke-width="12" stroke-linecap="round"/>
    <path d="M-146,36 L-58,-316 M146,36 L58,-316" stroke="#6a5240" stroke-width="3" stroke-linecap="round"/>
    <rect x="-100" y="0" width="200" height="22" rx="10" fill="#5e3a24" transform="rotate(8)"/><rect x="-100" y="6" width="200" height="22" rx="10" fill="#6e4630" transform="rotate(-10)"/>
    <circle cx="-98" cy="8" r="9" fill="#c9a070"/><circle cx="98" cy="-8" r="9" fill="#c9a070"/>
    ${rocks}
    <g id="${p}-fire">${flames}</g>
    <circle cx="-30" cy="-160" r="4" fill="#ffd23f"/><circle cx="34" cy="-190" r="3" fill="#ffb02e"/><circle cx="6" cy="-210" r="2.5" fill="#ffd23f"/>
    <path d="M-120,-200 C-130,-80 -60,-50 0,-50 C60,-50 130,-80 120,-200 Z" fill="#26201d" stroke="#120e0c" stroke-width="6"/>
    <path d="M-80,-120 C-70,-80 -30,-70 0,-70" stroke="#4a403a" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.7"/>
    <path d="M-96,-170 C-100,-140 -90,-110 -70,-96" stroke="#5e544c" stroke-width="5" fill="none" opacity="0.6"/>
    <path d="M60,-90 C90,-100 108,-130 112,-170" stroke="#e8780f" stroke-width="5" fill="none" opacity="0.35"/>
    <path d="M-132,-196 q-16,0 -16,16 q0,14 16,14 M132,-196 q16,0 16,16 q0,14 -16,14" stroke="#1a1512" stroke-width="7" fill="none"/>
    <ellipse cx="0" cy="-200" rx="128" ry="30" fill="#1a1512"/>
    <ellipse cx="0" cy="-200" rx="112" ry="22" fill="#d9cfae"/>
    <ellipse cx="-20" cy="-204" rx="60" ry="8" fill="#eae2c6" opacity="0.8"/>
    <g id="${p}-bubbles"><circle cx="-40" cy="-202" r="9" fill="#efe8cf" stroke="#c9bf9e" stroke-width="2"/><circle cx="30" cy="-198" r="6" fill="#efe8cf" stroke="#c9bf9e" stroke-width="2"/><circle cx="60" cy="-206" r="7" fill="#efe8cf" stroke="#c9bf9e" stroke-width="2"/><circle cx="-70" cy="-196" r="4" fill="#efe8cf"/></g>
    <path d="M-120,-200 C-150,-280 150,-280 120,-200" stroke="#3a2a20" stroke-width="7" fill="none"/>`;
}

// Men. Feet at (0,0).
export function jeb(p) {
  let beard = "";
  const r = rng(321);
  for (let i = 0; i < 26; i++) {
    const x = -50 + r() * 100, y = -440 + r() * 80;
    beard += `<path d="M${f1(x)},${f1(y)} q${f1((r() - 0.5) * 6)},10 ${f1((r() - 0.5) * 8)},${f1(14 + r() * 10)}" stroke="${r() < 0.5 ? "#5a3418" : "#9a6a3e"}" stroke-width="2.6" fill="none" stroke-linecap="round"/>`;
  }
  let weave = "";
  for (let i = -120; i <= 120; i += 14) weave += `<path d="M${i},-534 l6,14" stroke="#b8944e" stroke-width="2"/>`;
  return `
  <ellipse cx="0" cy="4" rx="120" ry="16" fill="#1d120c" opacity="0.28"/>
  <path d="M-60,-10 L-50,-230 L50,-230 L60,-10 Z" fill="#3b5b8a" stroke="#22344f" stroke-width="5"/>
  <path d="M20,-230 L26,-10 L60,-10 L50,-230 Z" fill="#1a2a40" opacity="0.3"/>
  <path d="M0,-200 L0,-10" stroke="#22344f" stroke-width="4"/>
  <path d="M-52,-220 L-56,-16 M52,-220 L56,-16" stroke="#c9a86a" stroke-width="2" stroke-dasharray="6 5"/>
  <rect x="-44" y="-110" width="30" height="34" fill="#5a7aa8" stroke="#22344f" stroke-width="2" transform="rotate(-4 -30 -94)"/>
  <path d="M-40,-106 l22,26 M-18,-106 l-22,26" stroke="#22344f" stroke-width="1.5" opacity="0.6"/>
  <path d="M-62,-26 h50 M12,-26 h50" stroke="#2a3f60" stroke-width="5"/>
  <ellipse cx="-38" cy="-8" rx="36" ry="14" fill="#3b2418"/><ellipse cx="38" cy="-8" rx="36" ry="14" fill="#3b2418"/>
  <ellipse cx="-46" cy="-14" rx="12" ry="4" fill="#7a5038" opacity="0.7"/><ellipse cx="30" cy="-14" rx="12" ry="4" fill="#7a5038" opacity="0.7"/>
  <path d="M-78,-400 Q0,-420 78,-400 L66,-220 L-66,-220 Z" fill="url(#${p}-plaid)" stroke="#5a1f18" stroke-width="5"/>
  <path d="M-24,-410 l24,26 l24,-26" fill="#8a2a20" stroke="#5a1f18" stroke-width="3"/>
  <path d="M-50,-330 L-50,-220 L50,-220 L50,-330 Z" fill="#3b5b8a" stroke="#22344f" stroke-width="5"/>
  <rect x="-24" y="-318" width="48" height="36" fill="#4a6a98" stroke="#22344f" stroke-width="3"/>
  <path d="M-46,-326 H46 M-46,-224 V-326 M46,-224 V-326" stroke="#c9a86a" stroke-width="2" stroke-dasharray="6 5"/>
  <path d="M-50,-330 L-40,-400 M50,-330 L40,-400" stroke="#3b5b8a" stroke-width="12"/>
  <circle cx="-44" cy="-322" r="7" fill="#d8b56a" stroke="#8a6a2a" stroke-width="2"/><circle cx="44" cy="-322" r="7" fill="#d8b56a" stroke="#8a6a2a" stroke-width="2"/>
  <path d="M-74,-390 C-110,-330 -104,-280 -96,-250" stroke="#5a1f18" stroke-width="46" fill="none" stroke-linecap="round"/>
  <path d="M-74,-390 C-110,-330 -104,-280 -96,-250" stroke="url(#${p}-plaid)" stroke-width="38" fill="none" stroke-linecap="round"/>
  <path d="M-112,-272 l30,10" stroke="#7d2a22" stroke-width="12" stroke-linecap="round"/>
  <circle cx="-96" cy="-246" r="20" fill="${C.skin}" stroke="${C.skinShade}" stroke-width="2"/>
  <g id="${p}-jeb-head">
    <circle cx="-62" cy="-470" r="13" fill="${C.skinShade}"/><circle cx="62" cy="-470" r="13" fill="${C.skinShade}"/>
    <circle cx="0" cy="-470" r="62" fill="${C.skin}"/>
    <path d="M30,-520 C60,-500 64,-450 44,-420 C58,-454 56,-490 30,-520 Z" fill="${C.skinShade}" opacity="0.45"/>
    <g id="${p}-jeb-jaw"><path d="M-60,-470 C-70,-380 -20,-350 0,-346 C20,-350 70,-380 60,-470 C40,-430 -40,-430 -60,-470 Z" fill="#7a4b2a"/>
    ${beard}
    <path d="M-16,-430 q16,8 32,0" stroke="#3a2012" stroke-width="6" fill="none" stroke-linecap="round"/></g>
    <path d="M-34,-452 q16,-10 34,-2 q18,-8 34,2 q-16,8 -34,2 q-18,6 -34,-2 z" fill="#6a3e20"/>
    <ellipse cx="-22" cy="-482" rx="9" ry="8" fill="#fff"/><ellipse cx="22" cy="-482" rx="9" ry="8" fill="#fff"/>
    <circle cx="-21" cy="-481" r="5.5" fill="${C.ink}"/><circle cx="23" cy="-481" r="5.5" fill="${C.ink}"/>
    <circle cx="-19" cy="-483" r="1.6" fill="#fff"/><circle cx="25" cy="-483" r="1.6" fill="#fff"/>
    <path d="M-36,-496 q12,-10 26,-4 M10,-500 q14,-6 26,4" stroke="#5a3018" stroke-width="8" fill="none" stroke-linecap="round"/>
    <path d="M-6,-472 q-6,14 2,20 q12,4 14,-4" fill="#e3a57e" stroke="${C.skinShade}" stroke-width="3"/>
    <ellipse cx="-38" cy="-462" rx="10" ry="6" fill="${C.cheek}" opacity="0.5"/><ellipse cx="38" cy="-462" rx="10" ry="6" fill="${C.cheek}" opacity="0.5"/>
    <ellipse cx="0" cy="-526" rx="130" ry="22" fill="#d8b56a" stroke="#a8843e" stroke-width="5"/>
    ${weave}
    <path d="M-130,-524 l-6,8 M128,-522 l8,6 M-100,-512 l-2,8 M96,-510 l4,8" stroke="#a8843e" stroke-width="2.4"/>
    <path d="M-66,-528 C-60,-600 60,-600 66,-528 Z" fill="#e3c27a" stroke="#a8843e" stroke-width="5"/>
    <path d="M-40,-560 q40,-14 80,0 M-50,-576 q50,-14 100,0" stroke="#c9a65e" stroke-width="2.4" fill="none"/>
    <path d="M-64,-540 Q0,-530 64,-540" stroke="#8a3a2a" stroke-width="9" fill="none"/>
  </g>
  <g id="${p}-jeb-arm">
    <path d="M70,-390 C110,-350 120,-300 110,-270" stroke="#5a1f18" stroke-width="46" fill="none" stroke-linecap="round"/>
    <path d="M70,-390 C110,-350 120,-300 110,-270" stroke="url(#${p}-plaid)" stroke-width="38" fill="none" stroke-linecap="round"/>
    <path d="M92,-290 l32,-2" stroke="#7d2a22" stroke-width="12" stroke-linecap="round"/>
    <circle cx="110" cy="-266" r="20" fill="${C.skin}" stroke="${C.skinShade}" stroke-width="2"/>
    <g transform="translate(118,-282) scale(0.55)">${meatArt(31)}</g>
  </g>`;
}
export function silas(p) {
  return `
  <ellipse cx="0" cy="4" rx="110" ry="16" fill="#1d120c" opacity="0.28"/>
  <path d="M-44,-10 L-36,-270 L36,-270 L44,-10 Z" fill="#6d6a66" stroke="#3e3c3a" stroke-width="5"/>
  <path d="M10,-270 L14,-10 L44,-10 L36,-270 Z" fill="#2a2826" opacity="0.25"/>
  <path d="M0,-250 L0,-10 M-24,-240 L-26,-14 M24,-240 L26,-14" stroke="#3e3c3a" stroke-width="2.4" opacity="0.7"/>
  <ellipse cx="-30" cy="-8" rx="32" ry="12" fill="#1f1712"/><ellipse cx="30" cy="-8" rx="32" ry="12" fill="#1f1712"/>
  <ellipse cx="-38" cy="-13" rx="12" ry="3.5" fill="#8a8580"/><ellipse cx="22" cy="-13" rx="12" ry="3.5" fill="#8a8580"/>
  <path d="M-62,-450 Q0,-466 62,-450 L52,-262 L-52,-262 Z" fill="#f2ead8" stroke="#b9ad92" stroke-width="5"/>
  <path d="M-52,-440 L-44,-262 L44,-262 L52,-440 L18,-450 L0,-380 L-18,-450 Z" fill="#2f4a3a" stroke="#1b2c22" stroke-width="5"/>
  <path d="M-18,-450 L-34,-400 L-8,-392 L0,-380 M18,-450 L34,-400 L8,-392 L0,-380" fill="#3b5a48" stroke="#1b2c22" stroke-width="3"/>
  <path d="M-44,-300 h28 M16,-300 h28" stroke="#1b2c22" stroke-width="3"/>
  <path d="M4,-340 C20,-326 30,-310 32,-298" stroke="#e8c45a" stroke-width="3" fill="none"/><circle cx="32" cy="-294" r="5" fill="#d8b56a" stroke="#8a6a2a" stroke-width="1.5"/>
  <path d="M-44,-262 L44,-262" stroke="#1b2c22" stroke-width="6"/>
  ${[-360, -330, -300].map((by) => `<circle cx="0" cy="${by}" r="5" fill="#d8b56a" stroke="#8a6a2a" stroke-width="1.5"/>`).join("")}
  <path d="M-10,-450 l10,30 l10,-30 z" fill="#1b1b1b"/>
  <path d="M-20,-456 l14,12 l-18,4 z M20,-456 l-14,12 l18,4 z" fill="#fffdf6" stroke="#b9ad92" stroke-width="2"/>
  <path d="M-58,-440 C-90,-380 -88,-320 -80,-290" stroke="#b9ad92" stroke-width="38" fill="none" stroke-linecap="round"/>
  <path d="M-58,-440 C-90,-380 -88,-320 -80,-290" stroke="#f2ead8" stroke-width="30" fill="none" stroke-linecap="round"/>
  <path d="M-92,-370 l26,6" stroke="#2f4a3a" stroke-width="6" stroke-linecap="round"/>
  <circle cx="-80" cy="-286" r="17" fill="${C.skin}" stroke="${C.skinShade}" stroke-width="2"/>
  <g id="${p}-silas-head">
    <rect x="-14" y="-480" width="28" height="34" fill="${C.skinShade}"/>
    <ellipse cx="-50" cy="-520" rx="10" ry="15" fill="${C.skinShade}"/><ellipse cx="50" cy="-520" rx="10" ry="15" fill="${C.skinShade}"/>
    <ellipse cx="0" cy="-520" rx="50" ry="60" fill="${C.skin}"/>
    <path d="M24,-570 C52,-550 54,-500 34,-468 C48,-500 46,-540 24,-570 Z" fill="${C.skinShade}" opacity="0.45"/>
    <path d="M-50,-546 q-4,-24 16,-36 M50,-546 q4,-24 -16,-36" stroke="#3a2414" stroke-width="7" fill="none"/>
    <ellipse cx="-18" cy="-532" rx="8" ry="7" fill="#fff"/><ellipse cx="18" cy="-532" rx="8" ry="7" fill="#fff"/>
    <circle cx="-17" cy="-531" r="4.6" fill="${C.ink}"/><circle cx="19" cy="-531" r="4.6" fill="${C.ink}"/>
    <circle cx="-15" cy="-533" r="1.4" fill="#fff"/><circle cx="21" cy="-533" r="1.4" fill="#fff"/>
    <path d="M-30,-548 l20,-3 M10,-551 l20,3" stroke="#3a2a20" stroke-width="5" stroke-linecap="round"/>
    <path d="M-4,-530 q12,20 0,24 q-6,2 -10,-2" fill="#e3a57e" stroke="${C.skinShade}" stroke-width="3"/>
    <path d="M-26,-480 q6,6 14,4 M12,-476 q8,2 14,-4" stroke="${C.skinShade}" stroke-width="2" fill="none"/>
    <g id="${p}-silas-jaw"><path d="M-14,-484 q14,8 28,0" stroke="#7a2a20" stroke-width="5" fill="none" stroke-linecap="round"/></g>
    <path d="M0,-498 C-20,-508 -44,-500 -58,-480 C-60,-476 -64,-478 -62,-484 C-40,-494 -20,-492 0,-490 C20,-492 40,-494 62,-484 C64,-478 60,-476 58,-480 C44,-500 20,-508 0,-498 Z" fill="#3a2414"/>
    <ellipse cx="0" cy="-574" rx="78" ry="14" fill="#1d1a18"/>
    <path d="M-48,-576 C-50,-650 50,-650 48,-576 Z" fill="#26221f"/>
    <path d="M-30,-630 q20,-12 40,-6" stroke="#5a5450" stroke-width="5" fill="none" stroke-linecap="round"/>
    <path d="M-48,-588 Q0,-580 48,-588" stroke="#4a3a2a" stroke-width="7" fill="none"/>
  </g>
  <g id="${p}-silas-arm">
    <path d="M56,-440 C86,-400 92,-340 86,-300" stroke="#b9ad92" stroke-width="38" fill="none" stroke-linecap="round"/>
    <path d="M56,-440 C86,-400 92,-340 86,-300" stroke="#f2ead8" stroke-width="30" fill="none" stroke-linecap="round"/>
    <path d="M70,-380 l24,-8" stroke="#2f4a3a" stroke-width="6" stroke-linecap="round"/>
    <circle cx="86" cy="-296" r="17" fill="${C.skin}" stroke="${C.skinShade}" stroke-width="2"/>
    <g transform="translate(92,-310) scale(0.45)">${meatArt(57)}</g>
  </g>`;
}

// Turkey vulture: centred on body, wingspan ~420. Parts: wings, head, queasy tint, brow.
export function vulture(p, id) {
  const wing = (side) => {
    const sx = side === "L" ? -1 : 1;
    let fingers = "", coverts = "";
    for (let i = 0; i < 6; i++) {
      const bx = sx * (146 + i * 12), by = -16 + i * 11;
      fingers += `<path d="M${bx},${by} l${sx * 58},${-10 + i * 6} l${-sx * 12},${15}" fill="#2b2320" stroke="#140f0d" stroke-width="3"/><path d="M${bx + sx * 6},${by + 4} l${sx * 44},${-6 + i * 5}" stroke="#6e625a" stroke-width="2"/>`;
    }
    for (let i = 0; i < 7; i++) coverts += `<path d="M${sx * (34 + i * 22)},${-4 + Math.abs(i - 3) * 2} q${sx * 11},12 ${sx * 22},0" stroke="#4a3d36" stroke-width="3" fill="none"/>`;
    for (let i = 0; i < 6; i++) coverts += `<path d="M${sx * (46 + i * 24)},${14} q${sx * 12},12 ${sx * 24},0" stroke="#5a4c44" stroke-width="2.6" fill="none"/>`;
    return `<g id="${p}-${id}-wing${side}">
      <path d="M${sx * 20},-10 C${sx * 80},-62 ${sx * 170},-52 ${sx * 210},-22 L${sx * 200},42 C${sx * 140},52 ${sx * 70},42 ${sx * 20},22 Z" fill="#2b2320" stroke="#140f0d" stroke-width="5"/>
      <path d="M${sx * 60},18 C${sx * 110},32 ${sx * 160},34 ${sx * 200},32" stroke="#9b9087" stroke-width="18" fill="none" opacity="0.7" stroke-linecap="round"/>
      ${[0, 1, 2, 3, 4, 5].map((i) => `<path d="M${sx * (70 + i * 22)},22 l${sx * 6},18" stroke="#5e544c" stroke-width="2.4"/>`).join("")}
      ${coverts}
      ${fingers}
    </g>`;
  };
  let body = "";
  for (let row = 0; row < 4; row++) for (let k = -1; k <= 1; k++) body += `<path d="M${k * 22 - 10},${-14 + row * 20} q10,10 20,0" stroke="#55463e" stroke-width="2.4" fill="none"/>`;
  return `
  ${wing("L")}${wing("R")}
  <path d="M-30,30 L-14,96 L0,84 L14,96 L30,30 Z" fill="#2b2320" stroke="#140f0d" stroke-width="4"/>
  <path d="M-10,50 l-2,36 M10,50 l2,36" stroke="#4a3d36" stroke-width="2.4"/>
  <ellipse cx="0" cy="10" rx="44" ry="56" fill="#3a2f2a" stroke="#140f0d" stroke-width="5"/>
  ${body}
  <g id="${p}-${id}-head">
    <path d="M-26,-28 Q0,-48 26,-28 Q14,-20 0,-22 Q-14,-20 -26,-28 Z" fill="#2b2320" stroke="#140f0d" stroke-width="3"/>
    <path d="M-12,-34 Q0,-60 12,-34" fill="#a63a32"/>
    <ellipse cx="0" cy="-66" rx="24" ry="22" fill="#c2463d" stroke="#7a2a24" stroke-width="4"/>
    <path d="M-16,-80 q6,-4 12,0 M4,-82 q6,-4 12,0 M-18,-60 q4,4 8,2 M10,-58 q4,2 8,-2" stroke="#8a2e26" stroke-width="2" fill="none"/>
    <ellipse id="${p}-${id}-green" cx="0" cy="-66" rx="24" ry="22" fill="#7dbb52" opacity="0"/>
    <path d="M-10,-52 Q0,-22 9,-40 Q4,-50 10,-54 Z" fill="#efe2c4" stroke="#9a8a6a" stroke-width="3"/>
    <ellipse cx="2" cy="-50" rx="3" ry="1.6" fill="#5a4a3a"/>
    <circle cx="-9" cy="-72" r="5.5" fill="#fff"/><circle cx="9" cy="-72" r="5.5" fill="#fff"/>
    <circle cx="-9" cy="-71" r="2.6" fill="${C.ink}"/><circle cx="9" cy="-71" r="2.6" fill="${C.ink}"/>
    <path id="${p}-${id}-brow" d="M-17,-80 l12,4 M17,-80 l-12,4" stroke="#5a1a14" stroke-width="3" stroke-linecap="round" opacity="0"/>
  </g>`;
}
