// Generates index.html and compositions/*.html for "It Rained Meat" (1080x1920).
// Art is drawn as SVG with a painterly displacement + grain so it reads as a painted storybook.
// Run: node scripts/build.mjs
import fs from "node:fs";
import path from "node:path";

const W = 1080, H = 1920;
const OUT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const VO_OFFSET = 0.3;

// ---------- seeded random ----------
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const f1 = (n) => Math.round(n * 10) / 10;

// ---------- palette ----------
const C = {
  skyTop: "#2f6fb8", skyMid: "#6aa6d8", skyLow: "#d8ecf2",
  hillFar: "#8fb3b8", hillMid: "#6f9c6a", hillNear: "#4f8a45",
  grass: "#5c9a43", grassDark: "#3f7434", grassLight: "#8cc05a",
  wood: "#8a4b2e", woodDark: "#5e301c", roof: "#4a3a36",
  meat: "#b8323a", meatDark: "#7a1c24", meatLight: "#e8737a", fat: "#f3e3d3",
  skin: "#f0c39a", skinShade: "#d9a077", cheek: "#e88a7a",
  calico: "#b5523b", apron: "#f3ecdc", bonnet: "#efe2c4",
  ink: "#2a1a14", cream: "#fff3dc",
};

// ---------- shared defs (prefixed per scene so ids stay unique) ----------
function defs(p) {
  return `
  <defs>
    <filter id="${p}-paint" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="2" seed="7" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="14" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <filter id="${p}-soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="14"/></filter>
    <filter id="${p}-grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="3"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.27  0 0 0 0 0.18  0 0 0 0.55 0"/>
    </filter>
    <filter id="${p}-canvas" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.012 0.06" numOctaves="3" seed="11"/>
      <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 0.95  0 0 0 0 0.85  0 0 0 0.35 0"/>
    </filter>
    <linearGradient id="${p}-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="${C.skyTop}"/><stop offset="0.55" stop-color="${C.skyMid}"/><stop offset="1" stop-color="${C.skyLow}"/>
    </linearGradient>
    <radialGradient id="${p}-sun" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#fff8d8" stop-opacity="0.95"/><stop offset="0.35" stop-color="#ffeaa8" stop-opacity="0.45"/><stop offset="1" stop-color="#ffeaa8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="${p}-vig" cx="0.5" cy="0.48" r="0.75">
      <stop offset="0.6" stop-color="#1a0d08" stop-opacity="0"/><stop offset="1" stop-color="#1a0d08" stop-opacity="0.45"/>
    </radialGradient>
    <pattern id="${p}-calico" width="26" height="26" patternUnits="userSpaceOnUse">
      <rect width="26" height="26" fill="${C.calico}"/>
      <circle cx="6" cy="6" r="3" fill="#f2d7a8" opacity="0.85"/><circle cx="19" cy="18" r="2.4" fill="#f2d7a8" opacity="0.7"/>
      <circle cx="18" cy="5" r="1.4" fill="#7a2c1f"/><circle cx="6" cy="19" r="1.4" fill="#7a2c1f"/>
    </pattern>
    <pattern id="${p}-plaid" width="40" height="40" patternUnits="userSpaceOnUse">
      <rect width="40" height="40" fill="#a33b2f"/>
      <rect x="0" y="14" width="40" height="8" fill="#7d2a22" opacity="0.8"/><rect x="14" y="0" width="8" height="40" fill="#7d2a22" opacity="0.8"/>
      <rect x="0" y="30" width="40" height="2" fill="#e8c98f" opacity="0.6"/><rect x="30" y="0" width="2" height="40" fill="#e8c98f" opacity="0.6"/>
    </pattern>
  </defs>`;
}

// Painterly overlay: canvas texture + grain + vignette. Sits above the art.
function overlay(p) {
  return `
  <rect width="${W}" height="${H}" filter="url(#${p}-canvas)" style="mix-blend-mode:multiply" opacity="0.85"/>
  <rect width="${W}" height="${H}" filter="url(#${p}-grain)" style="mix-blend-mode:multiply" opacity="0.75"/>
  <rect width="${W}" height="${H}" fill="url(#${p}-vig)"/>`;
}

// ---------- landscape ----------
function ridge(seed, y, amp, x0 = -100, x1 = W + 100, step = 60) {
  const r = rng(seed);
  let d = `M${x0},${H + 50} L${x0},${y}`;
  let px = x0, py = y;
  for (let x = x0 + step; x <= x1; x += step) {
    const ny = y + Math.sin(x / 260 + seed) * amp + (r() - 0.5) * amp * 0.6;
    d += ` Q${f1(px + step / 2)},${f1((py + ny) / 2 - amp * 0.25)} ${f1(x)},${f1(ny)}`;
    px = x; py = ny;
  }
  return d + ` L${x1},${H + 50} Z`;
}
// soft painted brush strokes over an area
function strokes(seed, n, x0, y0, x1, y1, colors, wMin, wMax, hMin, hMax, op = 0.35) {
  const r = rng(seed);
  let s = "";
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0);
    const w = wMin + r() * (wMax - wMin), h = hMin + r() * (hMax - hMin);
    const c = colors[Math.floor(r() * colors.length)];
    s += `<ellipse cx="${f1(x)}" cy="${f1(y)}" rx="${f1(w / 2)}" ry="${f1(h / 2)}" fill="${c}" opacity="${f1(op * (0.5 + r() * 0.5) * 100) / 100}" transform="rotate(${f1((r() - 0.5) * 14)} ${f1(x)} ${f1(y)})"/>`;
  }
  return s;
}
function grassBlades(seed, n, x0, y0, x1, y1) {
  const r = rng(seed);
  let d = "";
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0);
    const h = 10 + r() * 22 * (0.5 + (y - y0) / (y1 - y0 + 1));
    d += `M${f1(x)},${f1(y)} q${f1((r() - 0.5) * 8)},${f1(-h / 2)} ${f1((r() - 0.5) * 12)},${f1(-h)} `;
  }
  return `<path d="${d}" stroke="${C.grassDark}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity="0.55"/>` +
    `<path d="${d}" stroke="${C.grassLight}" stroke-width="1.4" fill="none" stroke-linecap="round" opacity="0.45" transform="translate(3,-2)"/>`;
}
function sky(p, sunX = 820, sunY = 420) {
  return `<rect width="${W}" height="${H}" fill="url(#${p}-sky)"/>
  <circle cx="${sunX}" cy="${sunY}" r="330" fill="url(#${p}-sun)"/>
  <g filter="url(#${p}-soft)">${strokes(91, 22, -50, 80, W + 50, 1000, ["#8dbfe6", "#4d8bcb", "#b7d9ef"], 260, 520, 40, 90, 0.35)}</g>`;
}
function hills(p, base, seed = 1) {
  return `<g filter="url(#${p}-paint)">
    <path d="${ridge(seed + 10, base - 170, 40)}" fill="${C.hillFar}"/>
    <g filter="url(#${p}-soft)" opacity="0.6">${strokes(seed + 11, 14, 0, base - 160, W, base - 40, ["#a9c6c4", "#7da4a6"], 180, 340, 30, 60, 0.5)}</g>
    <path d="${ridge(seed + 20, base - 70, 48)}" fill="${C.hillMid}"/>
    ${strokes(seed + 21, 26, 0, base - 60, W, base + 60, ["#7fae6c", "#5d8c55", "#93bd76"], 90, 220, 18, 40, 0.45)}
    <path d="${ridge(seed + 30, base + 40, 30)}" fill="${C.hillNear}"/>
  </g>`;
}
function tree(x, y, s, seed) {
  const r = rng(seed);
  let blobs = "";
  const cols = ["#2f6b33", "#3d7f3a", "#4f9444", "#6aa851"];
  for (let i = 0; i < 18; i++) {
    const a = r() * Math.PI * 2, d = r() * 120;
    blobs += `<circle cx="${f1(Math.cos(a) * d * 1.2)}" cy="${f1(-260 + Math.sin(a) * d * 0.8)}" r="${f1(60 + r() * 50)}" fill="${cols[Math.floor(i / 5) % 4]}"/>`;
  }
  return `<g transform="translate(${x},${y}) scale(${s})">
    <path d="M-22,0 C-18,-80 -30,-150 -10,-230 L14,-230 C24,-150 18,-80 26,0 Z" fill="#4a3426"/>
    <path d="M-6,-170 L-70,-240 M8,-190 L80,-250" stroke="#4a3426" stroke-width="14" stroke-linecap="round"/>
    ${blobs}
  </g>`;
}
function house(x, y, s) {
  let planks = "";
  for (let i = 0; i < 9; i++) planks += `<line x1="-160" y1="${-20 - i * 22}" x2="160" y2="${-20 - i * 22}" stroke="${C.woodDark}" stroke-width="3" opacity="0.6"/>`;
  return `<g transform="translate(${x},${y}) scale(${s})">
    <rect x="-170" y="-210" width="340" height="210" fill="${C.wood}"/>
    ${planks}
    <path d="M-200,-200 L0,-330 L200,-200 Z" fill="${C.roof}"/>
    <path d="M-200,-200 L0,-330 L200,-200" fill="none" stroke="#2b201d" stroke-width="10" stroke-linejoin="round"/>
    <rect x="90" y="-360" width="40" height="90" fill="#6b4a3d"/><rect x="84" y="-368" width="52" height="14" fill="#4a332a"/>
    <rect x="-120" y="-150" width="70" height="70" fill="#f6d27a"/><path d="M-85,-150 V-80 M-120,-115 H-50" stroke="${C.woodDark}" stroke-width="6"/>
    <rect x="-125" y="-155" width="80" height="80" fill="none" stroke="#efe2c4" stroke-width="6"/>
    <rect x="30" y="-140" width="70" height="140" fill="#5e301c"/><circle cx="88" cy="-70" r="5" fill="#d8b56a"/>
    <rect x="-180" y="-8" width="360" height="12" fill="#4a2a1a"/>
  </g>`;
}
function fence(y, x0, x1, s = 1) {
  let g = "";
  for (let x = x0; x < x1; x += 150 * s) {
    g += `<path d="M${x},${y} l${75 * s},${-26 * s} l${75 * s},${26 * s}" stroke="#7a5a3e" stroke-width="${12 * s}" fill="none" stroke-linecap="round"/>`;
    g += `<path d="M${x},${y - 34 * s} l${75 * s},${-26 * s} l${75 * s},${26 * s}" stroke="#94704f" stroke-width="${10 * s}" fill="none" stroke-linecap="round"/>`;
    g += `<rect x="${x - 6 * s}" y="${y - 70 * s}" width="${12 * s}" height="${78 * s}" fill="#5e4430"/>`;
  }
  return g;
}

// ---------- props ----------
function meatArt(seed = 1) {
  const r = rng(seed);
  const pts = [];
  const n = 9;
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
    <path d="M-20,-8 C-6,-18 10,-4 24,-12" stroke="${C.fat}" stroke-width="6" fill="none" stroke-linecap="round"/>
    <path d="M-14,10 C0,4 8,14 18,8" stroke="${C.meatLight}" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.8"/>
    <ellipse cx="-12" cy="-14" rx="9" ry="4" fill="#ffd5cf" opacity="0.6"/>`;
}
function splatArt() {
  return `<ellipse cx="0" cy="6" rx="62" ry="14" fill="${C.meatDark}" opacity="0.55"/>
    <circle cx="-58" cy="0" r="6" fill="${C.meat}"/><circle cx="64" cy="4" r="5" fill="${C.meat}"/><circle cx="-38" cy="-14" r="4" fill="${C.meat}"/><circle cx="44" cy="-12" r="3.5" fill="${C.meat}"/>`;
}

// ---------- characters ----------
// Farmer's wife: feet at (0,0), ~560 tall. Animated parts carry ids.
function wife(p, { paddle = true } = {}) {
  return `
  <g id="${p}-wife-body">
    <ellipse cx="0" cy="4" rx="150" ry="18" fill="#1d120c" opacity="0.25"/>
    <ellipse cx="-48" cy="-8" rx="34" ry="14" fill="#3b2418"/><ellipse cx="48" cy="-8" rx="34" ry="14" fill="#3b2418"/>
    <path d="M-72,-252 C-110,-170 -140,-90 -158,-14 Q0,10 158,-14 C140,-90 110,-170 72,-252 Z" fill="url(#${p}-calico)" stroke="#6e2a1c" stroke-width="5"/>
    <path d="M-56,-246 C-76,-170 -90,-100 -96,-44 Q0,-26 96,-44 C90,-100 76,-170 56,-246 Z" fill="${C.apron}" stroke="#cbbfa6" stroke-width="4"/>
    <path d="M-60,-130 Q0,-118 60,-130" stroke="#d8ccb2" stroke-width="4" fill="none"/>
    <path d="M-64,-392 Q0,-404 64,-392 L72,-250 Q0,-236 -72,-250 Z" fill="url(#${p}-calico)" stroke="#6e2a1c" stroke-width="5"/>
    <path d="M-40,-388 Q0,-362 40,-388" fill="#f3ecdc" stroke="#cbbfa6" stroke-width="3"/>
    <path d="M-60,-380 C-100,-330 -100,-280 -70,-246" stroke="url(#${p}-calico)" stroke-width="40" fill="none" stroke-linecap="round"/>
    <circle cx="-68" cy="-242" r="18" fill="${C.skin}"/>
  </g>
  <g id="${p}-wife-arm">
    <path d="M58,-380 C100,-350 110,-310 104,-276" stroke="#6e2a1c" stroke-width="46" fill="none" stroke-linecap="round"/>
    <path d="M58,-380 C100,-350 110,-310 104,-276" stroke="url(#${p}-calico)" stroke-width="38" fill="none" stroke-linecap="round"/>
    ${paddle ? `<path d="M96,-300 L250,-100" stroke="#a07a4e" stroke-width="16" stroke-linecap="round"/><path d="M236,-120 l28,36 l-30,22 l-24,-34 z" fill="#8a6640"/>` : ""}
    <circle cx="104" cy="-282" r="20" fill="${C.skin}"/>
  </g>
  <g id="${p}-wife-head">
    <rect x="-16" y="-420" width="32" height="34" fill="${C.skinShade}"/>
    <path d="M-92,-452 C-96,-560 96,-560 92,-452 L80,-430 L-80,-430 Z" fill="${C.bonnet}" stroke="#b8a780" stroke-width="5"/>
    <circle cx="0" cy="-462" r="60" fill="${C.skin}"/>
    <path d="M-58,-480 C-40,-512 40,-512 58,-480 C40,-494 -40,-494 -58,-480 Z" fill="#6b3f22"/>
    <path d="M-104,-458 C-110,-560 110,-560 104,-458 C80,-520 -80,-520 -104,-458 Z" fill="#f6ecd2" stroke="#b8a780" stroke-width="5"/>
    <path d="M-40,-410 L-58,-370 M40,-410 L58,-370" stroke="#f6ecd2" stroke-width="9" stroke-linecap="round"/>
    <ellipse cx="-34" cy="-444" rx="13" ry="8" fill="${C.cheek}" opacity="0.7"/><ellipse cx="34" cy="-444" rx="13" ry="8" fill="${C.cheek}" opacity="0.7"/>
    <path d="M-4,-466 q6,16 -2,20" stroke="${C.skinShade}" stroke-width="4" fill="none" stroke-linecap="round"/>
    <g id="${p}-wife-calm">
      <path d="M-34,-470 q12,-10 24,0 M10,-470 q12,-10 24,0" stroke="${C.ink}" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M-16,-432 q16,12 32,0" stroke="#8a3a2a" stroke-width="5" fill="none" stroke-linecap="round"/>
    </g>
    <g id="${p}-wife-flat" opacity="0">
      <path d="M-38,-474 h26 M12,-474 h26" stroke="${C.ink}" stroke-width="5" stroke-linecap="round"/>
      <path d="M-36,-470 q12,8 24,0 M12,-470 q12,8 24,0" fill="#fff" stroke="${C.ink}" stroke-width="3"/>
      <circle cx="-24" cy="-467" r="3.5" fill="${C.ink}"/><circle cx="24" cy="-467" r="3.5" fill="${C.ink}"/>
      <path d="M-14,-432 h28" stroke="#8a3a2a" stroke-width="5" stroke-linecap="round"/>
    </g>
    <g id="${p}-wife-shock" opacity="0">
      <path d="M-42,-500 q14,-12 28,-2 M14,-502 q14,-10 28,2" stroke="#6b3f22" stroke-width="6" fill="none" stroke-linecap="round"/>
      <circle cx="-24" cy="-472" r="15" fill="#fff" stroke="${C.ink}" stroke-width="4"/><circle cx="24" cy="-472" r="15" fill="#fff" stroke="${C.ink}" stroke-width="4"/>
      <circle cx="-24" cy="-478" r="5" fill="${C.ink}"/><circle cx="24" cy="-478" r="5" fill="${C.ink}"/>
      <ellipse cx="0" cy="-428" rx="14" ry="19" fill="#4a1810" stroke="${C.ink}" stroke-width="3"/>
    </g>
  </g>`;
}

function kettle(p) {
  let flames = "";
  const fl = [["#f6a11a", 1], ["#ffd23f", 0.7], ["#fff1a8", 0.4]];
  fl.forEach(([c, s], i) => {
    flames += `<path id="${p}-flame${i}" d="M${-70 * s},0 C${-60 * s},${-60 * s} ${-20 * s},${-80 * s} ${-10 * s},${-150 * s} C${20 * s},${-90 * s} ${50 * s},${-110 * s} ${40 * s},${-170 * s} C${80 * s},${-100 * s} ${80 * s},${-40 * s} ${70 * s},0 Z" fill="${c}"/>`;
  });
  return `
    <path d="M-150,40 L-60,-320 M150,40 L60,-320 M0,40 L0,-320" stroke="#3a2a20" stroke-width="12" stroke-linecap="round"/>
    <rect x="-100" y="0" width="200" height="22" rx="10" fill="#5e3a24" transform="rotate(8)"/><rect x="-100" y="6" width="200" height="22" rx="10" fill="#6e4630" transform="rotate(-10)"/>
    <g id="${p}-fire">${flames}</g>
    <path d="M-120,-200 C-130,-80 -60,-50 0,-50 C60,-50 130,-80 120,-200 Z" fill="#26201d" stroke="#120e0c" stroke-width="6"/>
    <path d="M-80,-120 C-70,-80 -30,-70 0,-70" stroke="#4a403a" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.7"/>
    <ellipse cx="0" cy="-200" rx="128" ry="30" fill="#1a1512"/>
    <ellipse cx="0" cy="-200" rx="112" ry="22" fill="#d9cfae"/>
    <g id="${p}-bubbles"><circle cx="-40" cy="-202" r="9" fill="#efe8cf"/><circle cx="30" cy="-198" r="6" fill="#efe8cf"/><circle cx="60" cy="-206" r="7" fill="#efe8cf"/></g>
    <path d="M-120,-200 C-150,-280 150,-280 120,-200" stroke="#3a2a20" stroke-width="7" fill="none"/>`;
}

// Men. Feet at (0,0).
function jeb(p) {
  return `
  <ellipse cx="0" cy="4" rx="120" ry="16" fill="#1d120c" opacity="0.25"/>
  <path d="M-60,-10 L-50,-230 L50,-230 L60,-10 Z" fill="#3b5b8a" stroke="#22344f" stroke-width="5"/>
  <path d="M0,-200 L0,-10" stroke="#22344f" stroke-width="4"/>
  <ellipse cx="-38" cy="-8" rx="34" ry="13" fill="#3b2418"/><ellipse cx="38" cy="-8" rx="34" ry="13" fill="#3b2418"/>
  <path d="M-78,-400 Q0,-420 78,-400 L66,-220 L-66,-220 Z" fill="url(#${p}-plaid)" stroke="#5a1f18" stroke-width="5"/>
  <path d="M-50,-330 L-50,-220 L50,-220 L50,-330 Z" fill="#3b5b8a" stroke="#22344f" stroke-width="5"/>
  <path d="M-50,-330 L-40,-400 M50,-330 L40,-400" stroke="#3b5b8a" stroke-width="12"/>
  <circle cx="-44" cy="-322" r="6" fill="#d8b56a"/><circle cx="44" cy="-322" r="6" fill="#d8b56a"/>
  <path d="M-74,-390 C-110,-330 -104,-280 -96,-250" stroke="url(#${p}-plaid)" stroke-width="40" fill="none" stroke-linecap="round"/>
  <circle cx="-96" cy="-246" r="20" fill="${C.skin}"/>
  <g id="${p}-jeb-head">
    <circle cx="0" cy="-470" r="62" fill="${C.skin}"/>
    <g id="${p}-jeb-jaw"><path d="M-60,-470 C-70,-380 -20,-350 0,-346 C20,-350 70,-380 60,-470 C40,-430 -40,-430 -60,-470 Z" fill="#7a4b2a"/>
    <path d="M-16,-430 q16,8 32,0" stroke="#3a2012" stroke-width="6" fill="none" stroke-linecap="round"/></g>
    <path d="M-30,-452 q30,-10 60,0" stroke="#7a4b2a" stroke-width="10" fill="none" stroke-linecap="round"/>
    <circle cx="-22" cy="-480" r="6" fill="${C.ink}"/><circle cx="22" cy="-480" r="6" fill="${C.ink}"/>
    <path d="M-34,-496 l20,-4 M14,-500 l20,4" stroke="#5a3018" stroke-width="6" stroke-linecap="round"/>
    <ellipse cx="0" cy="-462" rx="12" ry="10" fill="${C.skinShade}"/>
    <ellipse cx="0" cy="-526" rx="130" ry="22" fill="#d8b56a" stroke="#a8843e" stroke-width="5"/>
    <path d="M-66,-528 C-60,-600 60,-600 66,-528 Z" fill="#e3c27a" stroke="#a8843e" stroke-width="5"/>
    <path d="M-64,-540 Q0,-530 64,-540" stroke="#8a3a2a" stroke-width="9" fill="none"/>
  </g>
  <g id="${p}-jeb-arm">
    <path d="M70,-390 C110,-350 120,-300 110,-270" stroke="#5a1f18" stroke-width="46" fill="none" stroke-linecap="round"/>
    <path d="M70,-390 C110,-350 120,-300 110,-270" stroke="url(#${p}-plaid)" stroke-width="38" fill="none" stroke-linecap="round"/>
    <circle cx="110" cy="-266" r="20" fill="${C.skin}"/>
    <g transform="translate(118,-282) scale(0.55)">${meatArt(31)}</g>
  </g>`;
}
function silas(p) {
  return `
  <ellipse cx="0" cy="4" rx="110" ry="16" fill="#1d120c" opacity="0.25"/>
  <path d="M-44,-10 L-36,-270 L36,-270 L44,-10 Z" fill="#6d6a66" stroke="#3e3c3a" stroke-width="5"/>
  <path d="M0,-250 L0,-10" stroke="#3e3c3a" stroke-width="4"/>
  <ellipse cx="-30" cy="-8" rx="30" ry="12" fill="#1f1712"/><ellipse cx="30" cy="-8" rx="30" ry="12" fill="#1f1712"/>
  <path d="M-62,-450 Q0,-466 62,-450 L52,-262 L-52,-262 Z" fill="#f2ead8" stroke="#b9ad92" stroke-width="5"/>
  <path d="M-52,-440 L-44,-262 L44,-262 L52,-440 L18,-450 L0,-380 L-18,-450 Z" fill="#2f4a3a" stroke="#1b2c22" stroke-width="5"/>
  <circle cx="0" cy="-350" r="5" fill="#d8b56a"/><circle cx="0" cy="-310" r="5" fill="#d8b56a"/>
  <path d="M-10,-440 l10,26 l10,-26 z" fill="#1b1b1b"/>
  <path d="M-58,-440 C-90,-380 -88,-320 -80,-290" stroke="#f2ead8" stroke-width="32" fill="none" stroke-linecap="round"/>
  <circle cx="-80" cy="-286" r="17" fill="${C.skin}"/>
  <g id="${p}-silas-head">
    <rect x="-14" y="-480" width="28" height="34" fill="${C.skinShade}"/>
    <ellipse cx="0" cy="-520" rx="50" ry="60" fill="${C.skin}"/>
    <circle cx="-18" cy="-532" r="5.5" fill="${C.ink}"/><circle cx="18" cy="-532" r="5.5" fill="${C.ink}"/>
    <path d="M-30,-548 l20,-2 M10,-550 l20,2" stroke="#3a2a20" stroke-width="5" stroke-linecap="round"/>
    <path d="M-4,-528 q10,18 0,22" stroke="${C.skinShade}" stroke-width="5" fill="none" stroke-linecap="round"/>
    <g id="${p}-silas-jaw"><path d="M-14,-484 q14,8 28,0" stroke="#7a2a20" stroke-width="5" fill="none" stroke-linecap="round"/></g>
    <path d="M0,-498 C-20,-508 -44,-500 -56,-484 C-40,-494 -20,-492 0,-490 C20,-492 40,-494 56,-484 C44,-500 20,-508 0,-498 Z" fill="#3a2414"/>
    <ellipse cx="0" cy="-574" rx="78" ry="14" fill="#1d1a18"/>
    <path d="M-48,-576 C-50,-650 50,-650 48,-576 Z" fill="#26221f"/>
    <path d="M-48,-588 Q0,-580 48,-588" stroke="#4a3a2a" stroke-width="7" fill="none"/>
  </g>
  <g id="${p}-silas-arm">
    <path d="M56,-440 C86,-400 92,-340 86,-300" stroke="#b9ad92" stroke-width="38" fill="none" stroke-linecap="round"/>
    <path d="M56,-440 C86,-400 92,-340 86,-300" stroke="#f2ead8" stroke-width="30" fill="none" stroke-linecap="round"/>
    <circle cx="86" cy="-296" r="17" fill="${C.skin}"/>
    <g transform="translate(92,-310) scale(0.45)">${meatArt(57)}</g>
  </g>`;
}

// Turkey vulture: centred on body, wingspan ~420. Parts: wings, head, queasy tint, mouth.
function vulture(p, id) {
  const wing = (side) => {
    const sx = side === "L" ? -1 : 1;
    let fingers = "";
    for (let i = 0; i < 5; i++) {
      const bx = sx * (150 + i * 14), by = -10 + i * 12;
      fingers += `<path d="M${bx},${by} l${sx * 52},${-8 + i * 6} l${-sx * 10},${14}" fill="#2b2320" stroke="#1a1412" stroke-width="3"/>`;
    }
    return `<g id="${p}-${id}-wing${side}">
      <path d="M${sx * 20},-10 C${sx * 80},-60 ${sx * 170},-50 ${sx * 210},-20 L${sx * 200},40 C${sx * 140},50 ${sx * 70},40 ${sx * 20},20 Z" fill="#2b2320" stroke="#1a1412" stroke-width="5"/>
      <path d="M${sx * 60},16 C${sx * 110},30 ${sx * 160},32 ${sx * 200},30" stroke="#8b8077" stroke-width="16" fill="none" opacity="0.75" stroke-linecap="round"/>
      ${fingers}
    </g>`;
  };
  return `
  ${wing("L")}${wing("R")}
  <path d="M-30,30 L0,90 L30,30 Z" fill="#2b2320" stroke="#1a1412" stroke-width="4"/>
  <ellipse cx="0" cy="10" rx="44" ry="56" fill="#3a2f2a" stroke="#1a1412" stroke-width="5"/>
  <g id="${p}-${id}-head">
    <path d="M-16,-30 Q0,-60 16,-30" fill="#3a2f2a"/>
    <ellipse cx="0" cy="-66" rx="24" ry="22" fill="#c2463d" stroke="#7a2a24" stroke-width="4"/>
    <ellipse id="${p}-${id}-green" cx="0" cy="-66" rx="24" ry="22" fill="#7dbb52" opacity="0"/>
    <path d="M-10,-52 Q0,-24 8,-40 Q4,-50 10,-54 Z" fill="#efe2c4" stroke="#9a8a6a" stroke-width="3"/>
    <circle cx="-9" cy="-72" r="5" fill="#fff"/><circle cx="9" cy="-72" r="5" fill="#fff"/>
    <circle cx="-9" cy="-71" r="2.4" fill="${C.ink}"/><circle cx="9" cy="-71" r="2.4" fill="${C.ink}"/>
    <path id="${p}-${id}-brow" d="M-17,-80 l12,4 M17,-80 l-12,4" stroke="#5a1a14" stroke-width="3" stroke-linecap="round" opacity="0"/>
  </g>`;
}

// ---------- scene file wrapper ----------
function scene(id, dur, svgBody, extraHtml, script, css = "") {
  return `<template>
  <style>
    #root { position: absolute; inset: 0; overflow: hidden; background: #6aa6d8; }
    #${id}-cam { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; }
    #${id}-cam svg { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; }
    ${css}
  </style>
  <div id="root" data-composition-id="${id}" data-start="0" data-duration="${dur}" data-width="${W}" data-height="${H}">
    <div id="${id}-cam" data-layout-allow-overflow>
      <svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">
        ${defs(id)}
        ${svgBody}
        ${overlay(id)}
      </svg>
    </div>
    ${extraHtml}
  </div>
  <script>
    (function () {
      const tl = gsap.timeline({ paused: true });
      ${script}
      window.__timelines["${id}"] = tl;
    })();
  </script>
</template>
`;
}

// Falling meat chunks: returns { svg, js }. Each chunk falls at constant speed and splats at land time.
function meatRain(p, list, { fallH = 1500 } = {}) {
  let svg = "";
  const data = [];
  list.forEach((m, i) => {
    const cid = `${p}-m${i}`;
    svg += `<g transform="translate(${f1(m.x)},${f1(m.y)}) scale(${m.s})">
      <g id="${cid}-sp" opacity="0">${splatArt()}</g>
      <g id="${cid}">${meatArt(i * 7 + 3)}</g></g>`;
    data.push([cid, f1(m.land * 100) / 100, f1((m.fall ?? 1.1) * 100) / 100, Math.round(fallH / m.s), m.splat === false ? 0 : 1, Math.round(m.rot ?? 400)]);
  });
  const js = `
      ${JSON.stringify(data)}.forEach(function (m) {
        var id = "#" + m[0], land = m[1], fall = m[2], h = m[3], rot = m[5];
        var t0 = Math.max(0, land - fall), frac = (land - t0) / fall;
        tl.fromTo(id, { y: -h * frac, rotation: -rot * frac, opacity: 1 }, { y: 0, rotation: 0, duration: land - t0, ease: "none" }, t0);
        if (m[4]) {
          tl.to(id, { scaleY: 0.55, scaleX: 1.35, y: 10, duration: 0.08, ease: "power2.out", svgOrigin: "0 30" }, land);
          tl.to(id, { scaleY: 0.75, scaleX: 1.18, duration: 0.18, ease: "power2.inOut", svgOrigin: "0 30" }, land + 0.08);
          tl.fromTo(id + "-sp", { opacity: 0, scale: 0.4, svgOrigin: "0 6" }, { opacity: 1, scale: 1, duration: 0.14, ease: "back.out(2)", svgOrigin: "0 6" }, land);
        }
      });`;
  return { svg, js };
}

// ---------- word timings (ElevenLabs alignment, take 1) ----------
const words = JSON.parse(fs.readFileSync(path.join(OUT, "assets/words.json"), "utf8")).map((w) => ({ ...w, start: w.start + VO_OFFSET, end: w.end + VO_OFFSET }));

// Scene cuts on anchor words
const CUTS = [0, 4.5, 9.8, 14.68, 18.6, 22.45, 27.3, 32.0];
const DUR = CUTS[CUTS.length - 1];
const sceneDur = (i) => f1((CUTS[i + 1] - CUTS[i]) * 100) / 100;

const files = {};

// ===== S1: hook — wide farm, meat raining, title =====
{
  const p = "s1", r = rng(101);
  const list = [];
  for (let i = 0; i < 22; i++) {
    const depth = r();
    list.push({ x: 60 + r() * 960, y: 1180 + depth * 520, s: 0.5 + depth * 0.9, land: 0.15 + r() * 4.2, fall: 1.3 });
  }
  list.sort((a, b) => a.y - b.y);
  const rain = meatRain(p, list);
  const body = `
    ${sky(p, 860, 360)}
    ${hills(p, 1150, 3)}
    ${tree(150, 1170, 0.9, 5)}
    ${house(720, 1190, 0.9)}
    <g filter="url(#${p}-paint)"><rect x="-50" y="1150" width="${W + 100}" height="800" fill="${C.grass}"/>
    ${strokes(102, 40, 0, 1160, W, 1900, ["#6aa84d", "#4b8a3c", "#7cb85a"], 120, 300, 20, 50, 0.45)}</g>
    ${fence(1250, -40, 1200, 0.8)}
    ${grassBlades(103, 500, 0, 1200, W, 1920)}
    <g transform="translate(470,1300) scale(0.42)"><g id="${p}-wifebox">${wife(p, { paddle: false })}</g></g>
    ${rain.svg}`;
  const html = `
    <div id="s1-title" class="clip" data-start="0" data-duration="${sceneDur(0)}">
      <div id="s1-t1">IT RAINED</div>
      <div id="s1-t2">MEAT</div>
      <div id="s1-t3">KENTUCKY &middot; 1876</div>
    </div>`;
  const css = `
    #s1-title { position: absolute; left: 120px; top: 330px; width: 768px; text-align: center; z-index: 5; }
    #s1-t1, #s1-t2, #s1-t3 { font-family: "Archivo Black", sans-serif; color: ${C.cream}; -webkit-text-stroke: 10px ${C.ink}; paint-order: stroke fill; text-shadow: 0 10px 0 rgba(42,26,20,0.55); line-height: 0.95; }
    #s1-t1 { font-size: 100px; }
    #s1-t2 { font-size: 206px; color: #e0473f; }
    #s1-t3 { font-size: 54px; margin-top: 26px; letter-spacing: 0.08em; -webkit-text-stroke: 7px ${C.ink}; }`;
  const js = `
      tl.fromTo("#s1-cam", { scale: 1.0, transformOrigin: "50% 60%" }, { scale: 1.09, duration: ${sceneDur(0)}, ease: "none" }, 0);
      tl.set("#s1-wife-calm", { opacity: 0 }, 0); tl.set("#s1-wife-shock", { opacity: 1 }, 0);
      tl.fromTo("#s1-t1", { scale: 1, transformOrigin: "50% 50%" }, { scale: 1.04, duration: 2.3, ease: "sine.inOut" }, 0);
      tl.fromTo("#s1-t2", { scale: 1, rotation: -3, transformOrigin: "50% 60%" }, { scale: 1.16, rotation: 2, duration: 0.16, ease: "back.out(3)" }, 2.66);
      tl.to("#s1-t2", { scale: 1.06, rotation: 0, duration: 0.5, ease: "power2.out" }, 2.82);
      tl.fromTo("#s1-t3", { opacity: 0.0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 3.2);
      ${rain.js}`;
  files.s1 = scene(p, sceneDur(0), body, html, js, css);
}

// ===== S2: wife making soap, calm =====
{
  const p = "s2";
  const body = `
    ${sky(p, 900, 300)}
    ${hills(p, 980, 5)}
    ${house(190, 1060, 1.15)}
    ${tree(950, 1040, 1.1, 9)}
    <g filter="url(#${p}-paint)"><rect x="-50" y="1010" width="${W + 100}" height="950" fill="${C.grass}"/>
    ${strokes(202, 46, 0, 1020, W, 1900, ["#6aa84d", "#4b8a3c", "#7cb85a", "#8a7a4a"], 140, 320, 20, 56, 0.45)}</g>
    ${fence(1090, 380, 1200, 0.9)}
    ${grassBlades(203, 520, 0, 1060, W, 1920)}
    <g id="${p}-steamgrp" filter="url(#${p}-soft)" opacity="0.75">
      <ellipse id="${p}-st0" cx="700" cy="760" rx="60" ry="40" fill="#f5f2ea"/>
      <ellipse id="${p}-st1" cx="740" cy="700" rx="50" ry="34" fill="#f5f2ea"/>
      <ellipse id="${p}-st2" cx="680" cy="650" rx="44" ry="30" fill="#f5f2ea"/>
    </g>
    <g transform="translate(700,1110) scale(1.15)"><g id="${p}-kettle">${kettle(p)}</g></g>
    <g transform="translate(420,1150) scale(1.15)"><g id="${p}-wife">${wife(p)}</g></g>
    <g transform="translate(640,210)"><g id="${p}-note" opacity="0"><path d="M0,0 v-46 l26,-8 v46" stroke="${C.ink}" stroke-width="6" fill="none"/><ellipse cx="-8" cy="2" rx="12" ry="9" fill="${C.ink}"/><ellipse cx="18" cy="-6" rx="12" ry="9" fill="${C.ink}"/></g></g>`;
  const js = `
      tl.fromTo("#s2-cam", { scale: 1.12, x: 40, transformOrigin: "45% 55%" }, { scale: 1.0, x: 0, duration: ${sceneDur(1)}, ease: "sine.inOut" }, 0);
      tl.fromTo("#s2-wife-arm", { rotation: -7, svgOrigin: "58 -380" }, { rotation: 7, svgOrigin: "58 -380", duration: 0.65, ease: "sine.inOut", repeat: 7, yoyo: true }, 0);
      tl.fromTo("#s2-wife-head", { rotation: -3, svgOrigin: "0 -400" }, { rotation: 3, svgOrigin: "0 -400", duration: 1.3, ease: "sine.inOut", repeat: 3, yoyo: true }, 0);
      tl.fromTo("#s2-wife-body", { scaleY: 1, svgOrigin: "0 0" }, { scaleY: 1.012, svgOrigin: "0 0", duration: 1.0, ease: "sine.inOut", repeat: 4, yoyo: true }, 0);
      ["#s2-flame0", "#s2-flame1", "#s2-flame2"].forEach(function (f, i) {
        tl.fromTo(f, { scaleY: 0.85, scaleX: 1.05, svgOrigin: "0 0" }, { scaleY: 1.15, scaleX: 0.95, svgOrigin: "0 0", duration: 0.17 + i * 0.04, ease: "sine.inOut", repeat: 30, yoyo: true }, 0);
      });
      tl.fromTo("#s2-bubbles", { scaleY: 0.6, svgOrigin: "0 -200" }, { scaleY: 1.2, svgOrigin: "0 -200", duration: 0.4, ease: "sine.inOut", repeat: 12, yoyo: true }, 0);
      ["#s2-st0", "#s2-st1", "#s2-st2"].forEach(function (s, i) {
        tl.fromTo(s, { y: 60, opacity: 0 }, { y: -220, opacity: 0.9, duration: 2.6, ease: "none" }, i * 0.8);
        tl.to(s, { opacity: 0, duration: 0.6 }, i * 0.8 + 2.0);
        tl.fromTo(s, { y: 60, opacity: 0 }, { y: -220, opacity: 0.9, duration: 2.6, ease: "none", immediateRender: false }, i * 0.8 + 2.6);
      });
      tl.fromTo("#s2-note", { opacity: 0, y: 20, rotation: -10 }, { opacity: 1, y: -30, rotation: 10, duration: 1.2, ease: "sine.out" }, 1.0);
      tl.to("#s2-note", { opacity: 0, y: -70, duration: 0.6 }, 2.2);
      tl.fromTo("#s2-note", { opacity: 0, y: 20, rotation: 10, x: 40 }, { opacity: 1, y: -30, rotation: -8, x: 60, duration: 1.2, ease: "sine.out", immediateRender: false }, 3.0);
      tl.to("#s2-note", { opacity: 0, y: -70, duration: 0.6 }, 4.2);`;
  files.s2 = scene(p, sceneDur(1), body, "", js);
}

// ===== S3: meat falls, splash into kettle, shock =====
{
  const p = "s3", r = rng(303);
  const d = sceneDur(2);
  const list = [];
  // first chunk into kettle, then a few, then a downpour
  const firstKettle = { x: 700, y: 870, s: 0.9, land: 0.55, fall: 1.0, splat: false };
  for (let i = 0; i < 26; i++) {
    const depth = r();
    const land = 1.6 + Math.pow(r(), 0.7) * (d - 1.8);
    list.push({ x: 40 + r() * 1000, y: 1150 + depth * 600, s: 0.6 + depth * 0.8, land, fall: 1.0 });
  }
  list.sort((a, b) => a.y - b.y);
  const rain = meatRain(p, list);
  const kettleChunk = meatRain(p + "k", [firstKettle], { fallH: 1100 });
  const hat = meatRain(p + "h", [{ x: 0, y: -540, s: 0.75, land: 3.55, fall: 0.9, splat: false, rot: 200 }], { fallH: 900 });
  const body = `
    ${sky(p, 880, 320)}
    ${hills(p, 980, 5)}
    ${house(190, 1060, 1.15)}
    ${tree(950, 1040, 1.1, 9)}
    <g filter="url(#${p}-paint)"><rect x="-50" y="1010" width="${W + 100}" height="950" fill="${C.grass}"/>
    ${strokes(202, 46, 0, 1020, W, 1900, ["#6aa84d", "#4b8a3c", "#7cb85a", "#8a7a4a"], 140, 320, 20, 56, 0.45)}</g>
    ${fence(1090, 380, 1200, 0.9)}
    ${grassBlades(203, 520, 0, 1060, W, 1920)}
    <g transform="translate(700,1110) scale(1.15)"><g id="${p}-kettle">${kettle(p)}</g></g>
    ${kettleChunk.svg}
    <g transform="translate(700,880)"><g id="${p}-splash" opacity="0">
      <path d="M-60,0 q-20,-60 -50,-80 M-20,-10 q-4,-70 -10,-110 M20,-10 q6,-70 16,-110 M60,0 q20,-60 50,-80" stroke="#efe8cf" stroke-width="16" fill="none" stroke-linecap="round"/>
      <circle cx="-110" cy="-96" r="12" fill="#efe8cf"/><circle cx="-34" cy="-132" r="10" fill="#efe8cf"/><circle cx="40" cy="-132" r="11" fill="#efe8cf"/><circle cx="114" cy="-94" r="12" fill="#efe8cf"/>
    </g></g>
    <g transform="translate(420,1150) scale(1.15)"><g id="${p}-wife">${wife(p)}${hat.svg}</g></g>
    ${rain.svg}`;
  const js = `
      tl.fromTo("#s3-cam", { scale: 1.0, y: 0, transformOrigin: "45% 55%" }, { scale: 1.04, duration: 1.6, ease: "sine.inOut" }, 0);
      tl.fromTo("#s3-wife-arm", { rotation: -7, svgOrigin: "58 -380" }, { rotation: 7, svgOrigin: "58 -380", duration: 0.5, ease: "sine.inOut" }, 0);
      ${kettleChunk.js}
      tl.fromTo("#s3-splash", { opacity: 0, scale: 0.3, svgOrigin: "0 0" }, { opacity: 1, scale: 1, svgOrigin: "0 0", duration: 0.18, ease: "power3.out" }, 0.55);
      tl.to("#s3-splash", { opacity: 0, y: 20, duration: 0.35, ease: "power2.in" }, 0.85);
      tl.to("#s3k-m0", { opacity: 0, duration: 0.05 }, 0.6);
      // she stops, looks at kettle, then looks up — mood change through a take
      tl.to("#s3-wife-arm", { rotation: 14, svgOrigin: "58 -380", duration: 0.25, ease: "power2.out" }, 0.6);
      tl.to("#s3-wife-head", { rotation: 10, svgOrigin: "0 -400", duration: 0.35, ease: "power2.out" }, 0.75);
      tl.to("#s3-wife-head", { rotation: 0, y: 6, svgOrigin: "0 -400", duration: 0.18, ease: "power2.in" }, 1.6);
      tl.to("#s3-wife-head", { rotation: -14, y: -14, svgOrigin: "0 -400", duration: 0.3, ease: "back.out(2.5)" }, 1.78);
      tl.set("#s3-wife-calm", { opacity: 0 }, 1.86); tl.set("#s3-wife-shock", { opacity: 1 }, 1.86);
      tl.fromTo("#s3-wife-body", { scaleY: 1, svgOrigin: "0 0" }, { scaleY: 1.05, svgOrigin: "0 0", duration: 0.2, ease: "back.out(3)" }, 1.8);
      tl.to("#s3-wife-body", { scaleY: 1.0, svgOrigin: "0 0", duration: 0.3, ease: "power2.out" }, 2.0);
      tl.to("#s3-cam", { scale: 1.12, y: 120, duration: 1.4, ease: "power2.inOut" }, 1.8);
      ${rain.js}
      ${hat.js}
      tl.to("#s3h-m0", { scaleY: 0.7, scaleX: 1.2, svgOrigin: "0 30", duration: 0.1, ease: "power2.out" }, 3.55);
      tl.to("#s3-wife-head", { y: 4, duration: 0.1, ease: "power2.out" }, 3.55);
      // camera jolts on the hat hit
      tl.fromTo("#s3-cam", { x: 0 }, { x: 10, duration: 0.05, ease: "none", repeat: 5, yoyo: true }, 3.55);
      // fire keeps going
      ["#s3-flame0", "#s3-flame1", "#s3-flame2"].forEach(function (f, i) {
        tl.fromTo(f, { scaleY: 0.85, svgOrigin: "0 0" }, { scaleY: 1.15, svgOrigin: "0 0", duration: 0.17 + i * 0.04, ease: "sine.inOut", repeat: 26, yoyo: true }, 0);
      });`;
  files.s3 = scene(p, d, body, "", js);
}

// ===== S4: aerial — area 90 x 45 metres =====
{
  const p = "s4", r = rng(404);
  const d = sceneDur(3);
  // field rectangle in perspective-free top-down painting
  const fx = 150, fy = 620, fw = 780, fh = 420;
  let chunks = "";
  for (let i = 0; i < 70; i++) {
    const x = fx + 30 + r() * (fw - 60), y = fy + 30 + r() * (fh - 60);
    chunks += `<g transform="translate(${f1(x)},${f1(y)}) scale(${f1(0.28 + r() * 0.18)}) rotate(${Math.round(r() * 360)})"><g class="${p}-chunk">${meatArt(i + 400)}</g></g>`;
  }
  let trees = "";
  for (let i = 0; i < 14; i++) {
    const x = r() * W, y = r() < 0.5 ? 380 + r() * 180 : 1120 + r() * 260;
    trees += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(30 + r() * 30)}" fill="${["#2f6b33", "#3d7f3a", "#4f9444"][i % 3]}"/>`;
  }
  const body = `
    <rect width="${W}" height="${H}" fill="#5c9a43"/>
    <g filter="url(#${p}-paint)">
      ${strokes(405, 80, -50, 0, W + 50, H, ["#6aa84d", "#4b8a3c", "#7cb85a", "#8fae5a", "#a39a5a"], 160, 380, 40, 110, 0.5)}
      <path d="M-50,1220 C300,1180 600,1300 1130,1240" stroke="#b39a6a" stroke-width="46" fill="none"/>
      <rect x="${fx}" y="${fy}" width="${fw}" height="${fh}" fill="#7cb85a" stroke="#5e4430" stroke-width="10"/>
      ${strokes(406, 30, fx, fy, fx + fw, fy + fh, ["#8cc05a", "#6aa84d", "#9cc96a"], 100, 220, 20, 40, 0.5)}
      ${trees}
      <g transform="translate(260,1300)"><rect x="-70" y="-50" width="140" height="100" fill="${C.roof}"/><path d="M-70,0 H70" stroke="#2b201d" stroke-width="8"/><rect x="30" y="-70" width="20" height="30" fill="#6b4a3d"/></g>
    </g>
    <g id="${p}-chunks">${chunks}</g>
    <g transform="translate(300,1180)"><circle r="12" fill="${C.bonnet}"/><circle cy="18" r="10" fill="${C.calico}"/></g>
    <g id="${p}-lineH" opacity="0">
      <path id="${p}-lineHp" d="M${fx},${fy - 50} H${fx + fw}" stroke="${C.cream}" stroke-width="10" stroke-dasharray="${fw}" stroke-dashoffset="${fw}" fill="none"/>
      <path d="M${fx},${fy - 76} v52 M${fx + fw},${fy - 76} v52" stroke="${C.cream}" stroke-width="10"/>
    </g>
    <g id="${p}-lineV" opacity="0">
      <path id="${p}-lineVp" d="M${fx + fw + 50},${fy} V${fy + fh}" stroke="${C.cream}" stroke-width="10" stroke-dasharray="${fh}" stroke-dashoffset="${fh}" fill="none"/>
      <path d="M${fx + fw + 24},${fy} h52 M${fx + fw + 24},${fy + fh} h52" stroke="${C.cream}" stroke-width="10"/>
    </g>`;
  const html = `
    <div id="s4-l90" class="clip" data-start="0" data-duration="${d}">90 m</div>
    <div id="s4-l45" class="clip" data-start="0" data-duration="${d}">45 m</div>`;
  const css = `
    #s4-l90, #s4-l45 { position: absolute; z-index: 5; font-family: "Archivo Black", sans-serif; font-size: 76px; color: ${C.cream}; -webkit-text-stroke: 8px ${C.ink}; paint-order: stroke fill; opacity: 0; }
    #s4-l90 { left: 0; width: ${W}px; text-align: center; top: ${fy - 170}px; }
    #s4-l45 { left: ${fx + fw - 300}px; width: 260px; text-align: right; top: ${fy + fh / 2 - 50}px; }`;
  const t90 = f1((15.84 + VO_OFFSET - CUTS[3]) * 100) / 100, t45 = f1((16.64 + VO_OFFSET - CUTS[3]) * 100) / 100;
  const js = `
      tl.fromTo("#s4-cam", { scale: 1.25, rotation: -4, transformOrigin: "50% 45%" }, { scale: 1.0, rotation: 0, duration: 1.2, ease: "power3.out" }, 0);
      tl.to("#s4-cam", { scale: 1.04, duration: ${f1(d - 1.2)}, ease: "none" }, 1.2);
      tl.fromTo(".s4-chunk", { scale: 0 }, { scale: 1, duration: 0.25, ease: "back.out(2.5)", stagger: { each: 0.012, from: "random" } }, 0.1);
      tl.set("#s4-lineH", { opacity: 1 }, ${t90 - 0.15});
      tl.to("#s4-lineHp", { attr: { "stroke-dashoffset": 0 }, duration: 0.45, ease: "power2.out" }, ${t90 - 0.15});
      tl.fromTo("#s4-l90", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2.5)" }, ${t90});
      tl.set("#s4-lineV", { opacity: 1 }, ${t45 - 0.15});
      tl.to("#s4-lineVp", { attr: { "stroke-dashoffset": 0 }, duration: 0.4, ease: "power2.out" }, ${t45 - 0.15});
      tl.fromTo("#s4-l45", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2.5)" }, ${t45});`;
  files.s4 = scene(p, d, body, html, js, css);
}

// ===== S5: two men taste it =====
{
  const p = "s5", r = rng(505);
  const d = sceneDur(4);
  let ground = "";
  for (let i = 0; i < 14; i++) ground += `<g transform="translate(${f1(r() * W)},${f1(1180 + r() * 600)}) scale(${f1(0.5 + r() * 0.6)}) rotate(${Math.round(r() * 360)})">${splatArt()}${meatArt(i + 600)}</g>`;
  const tMutton = f1((20.52 + VO_OFFSET - CUTS[4]) * 100) / 100, tVen = f1((21.12 + VO_OFFSET - CUTS[4]) * 100) / 100;
  const tTaste = f1((19.04 + VO_OFFSET - CUTS[4]) * 100) / 100;
  const sheep = `<g transform="translate(0,-10)"><ellipse cx="0" cy="0" rx="70" ry="44" fill="#fbf6ea"/>${[[-50, -20], [-20, -38], [20, -38], [50, -20], [-56, 16], [56, 16], [0, 34]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="26" fill="#fbf6ea"/>`).join("")}<ellipse cx="70" cy="-10" rx="26" ry="20" fill="#3a2f2a"/><circle cx="76" cy="-14" r="4" fill="#fff"/><path d="M-30,40 v30 M30,40 v30" stroke="#3a2f2a" stroke-width="10"/></g>`;
  const deer = `<g><ellipse cx="0" cy="0" rx="66" ry="36" fill="#a8683a"/><path d="M50,-14 L80,-60 L104,-58 L92,-30 Z" fill="#a8683a"/><circle cx="96" cy="-56" r="4" fill="${C.ink}"/><path d="M80,-60 l-6,-40 m4,20 l-16,-10 M92,-62 l10,-38 m-4,18 l16,-10" stroke="#5e3a1e" stroke-width="6" stroke-linecap="round" fill="none"/><path d="M-40,30 v40 M-14,30 v40 M20,30 v40 M44,30 v40" stroke="#7a4a28" stroke-width="9"/><circle cx="-22" cy="-6" r="6" fill="#f3e3d3"/><circle cx="6" cy="-14" r="5" fill="#f3e3d3"/></g>`;
  const bubble = (id, x, y, art) => `<g transform="translate(${x},${y})"><g id="${id}" opacity="0">
      <circle cx="-120" cy="150" r="14" fill="#fff" stroke="${C.ink}" stroke-width="5"/><circle cx="-90" cy="110" r="22" fill="#fff" stroke="${C.ink}" stroke-width="5"/>
      <ellipse cx="0" cy="0" rx="150" ry="110" fill="#fff" stroke="${C.ink}" stroke-width="7"/><g transform="translate(0,-22) scale(0.85)">${art}</g></g></g>`;
  const body = `
    ${sky(p, 160, 380)}
    ${hills(p, 1000, 7)}
    ${tree(80, 1060, 1.0, 13)}
    <g filter="url(#${p}-paint)"><rect x="-50" y="1020" width="${W + 100}" height="950" fill="${C.grass}"/>
    ${strokes(502, 46, 0, 1030, W, 1900, ["#6aa84d", "#4b8a3c", "#7cb85a"], 140, 320, 20, 56, 0.45)}</g>
    ${fence(1070, -40, 1200, 0.85)}
    ${grassBlades(503, 520, 0, 1060, W, 1920)}
    ${ground}
    <g transform="translate(330,1220) scale(1.15)"><g id="${p}-jeb">${jeb(p)}</g></g>
    <g transform="translate(760,1220) scale(1.15)"><g id="${p}-silas">${silas(p)}</g></g>
    ${bubble(p + "-b1", 300, 430, sheep)}
    ${bubble(p + "-b2", 770, 360, deer)}`;
  const html = `
    <div id="s5-w1" class="clip" data-start="0" data-duration="${d}">MUTTON?</div>
    <div id="s5-w2" class="clip" data-start="0" data-duration="${d}">VENISON?</div>`;
  const css = `
    #s5-w1, #s5-w2 { position: absolute; z-index: 5; font-family: "Archivo Black", sans-serif; font-size: 38px; color: ${C.ink}; opacity: 0; width: 300px; text-align: center; }
    #s5-w1 { left: 150px; top: 478px; }
    #s5-w2 { left: 620px; top: 408px; }`;
  const js = `
      tl.fromTo("#s5-cam", { scale: 1.1, transformOrigin: "50% 60%" }, { scale: 1.0, duration: ${d}, ease: "sine.out" }, 0);
      // lift meat to mouth: anticipation (dip) then raise
      tl.to("#s5-jeb-arm", { rotation: 8, svgOrigin: "70 -390", duration: 0.25, ease: "power2.out" }, ${f1(tTaste - 0.55)});
      tl.to("#s5-jeb-arm", { rotation: -98, svgOrigin: "70 -390", duration: 0.35, ease: "back.out(1.6)" }, ${f1(tTaste - 0.28)});
      tl.to("#s5-silas-arm", { rotation: 6, svgOrigin: "56 -440", duration: 0.25, ease: "power2.out" }, ${f1(tTaste - 0.4)});
      tl.to("#s5-silas-arm", { rotation: -104, svgOrigin: "56 -440", duration: 0.4, ease: "back.out(1.4)" }, ${f1(tTaste - 0.15)});
      // chew: jaws bob, heads tilt, offset so they never move in unison
      tl.fromTo("#s5-jeb-jaw", { y: 0 }, { y: 10, duration: 0.16, ease: "sine.inOut", repeat: 11, yoyo: true }, ${f1(tTaste + 0.15)});
      tl.fromTo("#s5-silas-jaw", { y: 0, scaleX: 1 }, { y: 7, scaleX: 0.8, svgOrigin: "0 -484", duration: 0.2, ease: "sine.inOut", repeat: 9, yoyo: true }, ${f1(tTaste + 0.3)});
      tl.to("#s5-jeb-arm", { rotation: -20, svgOrigin: "70 -390", duration: 0.4, ease: "power2.inOut" }, ${f1(tTaste + 0.6)});
      tl.to("#s5-silas-arm", { rotation: -30, svgOrigin: "56 -440", duration: 0.4, ease: "power2.inOut" }, ${f1(tTaste + 0.75)});
      tl.fromTo("#s5-jeb-head", { rotation: 0, svgOrigin: "0 -420" }, { rotation: 9, svgOrigin: "0 -420", duration: 0.5, ease: "sine.inOut" }, ${f1(tMutton - 0.5)});
      tl.fromTo("#s5-silas-head", { rotation: 0, svgOrigin: "0 -470" }, { rotation: -10, svgOrigin: "0 -470", duration: 0.55, ease: "sine.inOut" }, ${f1(tVen - 0.45)});
      tl.fromTo("#s5-b1", { opacity: 0, scale: 0.2, svgOrigin: "-120 150" }, { opacity: 1, scale: 1, svgOrigin: "-120 150", duration: 0.3, ease: "back.out(2.2)" }, ${tMutton});
      tl.fromTo("#s5-w1", { opacity: 0 }, { opacity: 1, duration: 0.15 }, ${f1(tMutton + 0.1)});
      tl.fromTo("#s5-b2", { opacity: 0, scale: 0.2, svgOrigin: "-120 150" }, { opacity: 1, scale: 1, svgOrigin: "-120 150", duration: 0.3, ease: "back.out(2.2)" }, ${tVen});
      tl.fromTo("#s5-w2", { opacity: 0 }, { opacity: 1, duration: 0.15 }, ${f1(tVen + 0.1)});
      // satisfied nods
      tl.to("#s5-jeb-head", { rotation: 0, y: 8, svgOrigin: "0 -420", duration: 0.15, ease: "sine.inOut", repeat: 3, yoyo: true }, ${f1(tVen + 0.2)});`;
  files.s5 = scene(p, d, body, html, js, css);
}

// ===== S6: tilt up to the flock of vultures circling =====
{
  const p = "s6";
  const d = sceneDur(5);
  const birds = [[540, 520, 0.9], [260, 760, 0.7], [820, 700, 0.75], [400, 1000, 0.6], [760, 1040, 0.62], [600, 300, 0.55]];
  let svgB = "";
  birds.forEach(([x, y, s], i) => {
    svgB += `<g transform="translate(${x},${y}) scale(${s})"><g id="${p}-v${i}">${vulture(p, "v" + i)}</g></g>`;
  });
  const tThrow = f1((24.72 + VO_OFFSET - CUTS[5]) * 100) / 100;
  const body = `
    <g id="${p}-world">
      <rect width="${W}" height="${H * 2}" y="0" fill="url(#${p}-sky)"/>
      <circle cx="840" cy="330" r="330" fill="url(#${p}-sun)"/>
      <g filter="url(#${p}-soft)">${strokes(611, 26, -50, 80, W + 50, 1500, ["#8dbfe6", "#4d8bcb", "#b7d9ef"], 260, 520, 40, 90, 0.35)}</g>
      <g transform="translate(0,1500)">
        ${hills(p, 300, 9)}
        <g filter="url(#${p}-paint)"><rect x="-50" y="330" width="${W + 100}" height="700" fill="${C.grass}"/></g>
        ${house(560, 420, 0.5)}
      </g>
      ${svgB}
    </g>`;
  const js = `
      // tilt up from the farm to the sky
      tl.fromTo("#s6-world", { y: -1100 }, { y: 0, duration: 1.6, ease: "power2.inOut" }, 0);
      ${JSON.stringify(birds)}.forEach(function (b, i) {
        var id = "#s6-v" + i;
        // circling drift, each on its own phase
        tl.fromTo(id, { x: -40 - i * 6, y: 0, rotation: -6 }, { x: 40 + i * 6, y: 14 * (i % 2 ? 1 : -1), rotation: 6, duration: 1.6 + i * 0.25, ease: "sine.inOut", repeat: 3, yoyo: true }, -0 + i * 0.05);
        tl.fromTo(id + "-wingL", { rotation: 0, svgOrigin: "20 0" }, { rotation: -14, svgOrigin: "20 0", duration: 0.45 + i * 0.05, ease: "sine.inOut", repeat: 10, yoyo: true }, i * 0.12);
        tl.fromTo(id + "-wingR", { rotation: 0, svgOrigin: "-20 0" }, { rotation: 14, svgOrigin: "-20 0", duration: 0.45 + i * 0.05, ease: "sine.inOut", repeat: 10, yoyo: true }, i * 0.12);
        // queasy: faces go green on "throwing up"
        tl.to(id + "-green", { opacity: 0.75, duration: 0.5, ease: "power1.in" }, ${tThrow} + i * 0.12);
        tl.to(id + "-brow", { opacity: 1, duration: 0.2 }, ${tThrow} + i * 0.12);
      });
      tl.fromTo("#s6-cam", { scale: 1.0, transformOrigin: "50% 40%" }, { scale: 1.12, duration: ${f1(d - 1.6)}, ease: "sine.inOut" }, 1.6);`;
  files.s6 = scene(p, d, body, "", js);
}

// ===== S7: one vulture vomits, the others join in; wife below gets hit =====
{
  const p = "s7";
  const d = sceneDur(6);
  const birds = [[300, 520, 0.95], [780, 470, 0.85], [560, 800, 0.8], [230, 980, 0.7], [860, 920, 0.72]];
  const vomitT = [0.3, 1.15, 1.45, 1.75, 2.0];
  let svgB = "", spew = "";
  birds.forEach(([x, y, s], i) => {
    svgB += `<g transform="translate(${x},${y}) scale(${s})"><g id="${p}-v${i}">${vulture(p, "v" + i)}</g></g>`;
    for (let k = 0; k < 5; k++) spew += `<g transform="translate(${x + 4 * s},${y - 30 * s}) scale(${f1(s * 0.5)})"><g id="${p}-sp${i}-${k}" opacity="0">${meatArt(i * 10 + k + 700)}</g></g>`;
  });
  const body = `
    <g id="${p}-world">
      <rect width="${W}" height="${H * 2}" y="0" fill="url(#${p}-sky)"/>
      <circle cx="200" cy="300" r="300" fill="url(#${p}-sun)"/>
      <g filter="url(#${p}-soft)">${strokes(711, 26, -50, 80, W + 50, 1500, ["#8dbfe6", "#4d8bcb", "#b7d9ef"], 260, 520, 40, 90, 0.35)}</g>
      ${spew}
      ${svgB}
      <g transform="translate(0,1700)">
        ${hills(p, 200, 11)}
        <g filter="url(#${p}-paint)"><rect x="-50" y="230" width="${W + 100}" height="900" fill="${C.grass}"/>
        ${strokes(712, 30, 0, 240, W, 1000, ["#6aa84d", "#4b8a3c", "#7cb85a"], 140, 320, 20, 56, 0.45)}</g>
        ${grassBlades(713, 300, 0, 260, W, 1000)}
        <g transform="translate(540,1000) scale(1.2)"><g id="${p}-wife">${wife(p, { paddle: false })}</g></g>
        <g transform="translate(548,372)"><g id="${p}-plop" opacity="0">${meatArt(999)}</g></g>
      </g>
    </g>`;
  const t2 = 2.95; // pan down to the wife after the line ends
  const js = `
      ${JSON.stringify(birds)}.forEach(function (b, i) {
        var id = "#s7-v" + i, t = ${JSON.stringify(vomitT)}[i];
        tl.fromTo(id, { x: -20, y: 0 }, { x: 20, y: 10 * (i % 2 ? 1 : -1), duration: 1.3 + i * 0.2, ease: "sine.inOut", repeat: 3, yoyo: true }, 0);
        tl.fromTo(id + "-wingL", { rotation: 0, svgOrigin: "20 0" }, { rotation: -16, svgOrigin: "20 0", duration: 0.4 + i * 0.04, ease: "sine.inOut", repeat: 12, yoyo: true }, i * 0.1);
        tl.fromTo(id + "-wingR", { rotation: 0, svgOrigin: "-20 0" }, { rotation: 16, svgOrigin: "-20 0", duration: 0.4 + i * 0.04, ease: "sine.inOut", repeat: 12, yoyo: true }, i * 0.1);
        tl.set(id + "-green", { opacity: 0.75 }, 0); tl.set(id + "-brow", { opacity: 1 }, 0);
        // others glance at the first one before joining
        if (i > 0) tl.to(id + "-head", { rotation: i % 2 ? -18 : 18, svgOrigin: "0 -40", duration: 0.25, ease: "power2.out" }, 0.55 + i * 0.05);
        // retch: head pulls back (anticipation), then lunges down and spews
        tl.to(id + "-head", { rotation: 0, y: -14, svgOrigin: "0 -40", duration: 0.14, ease: "power2.out" }, t - 0.16);
        tl.to(id + "-head", { y: 18, scaleY: 0.88, svgOrigin: "0 -40", duration: 0.1, ease: "power3.in" }, t);
        tl.to(id + "-head", { y: 6, scaleY: 1, svgOrigin: "0 -40", duration: 0.3, ease: "power2.out" }, t + 0.25);
        for (var k = 0; k < 5; k++) {
          var sid = "#s7-sp" + i + "-" + k;
          tl.fromTo(sid, { opacity: 1, x: 0, y: 0, rotation: 0 }, { x: (k - 2) * 26, y: 1300, rotation: 300 + k * 60, duration: 1.3, ease: "power2.in" }, t + k * 0.06);
        }
      });
      tl.to("#s7-world", { y: -1700, duration: 0.7, ease: "power3.inOut" }, ${t2});
      tl.set("#s7-wife-calm", { opacity: 0 }, 0); tl.set("#s7-wife-shock", { opacity: 1 }, 0);
      tl.fromTo("#s7-plop", { opacity: 1, y: -900 }, { y: 0, duration: 0.45, ease: "power2.in" }, ${t2 + 0.55});
      tl.to("#s7-plop", { scaleY: 0.7, scaleX: 1.2, svgOrigin: "0 30", duration: 0.1 }, ${t2 + 1.0});
      tl.to("#s7-wife-head", { y: 8, duration: 0.1, ease: "power2.out" }, ${t2 + 1.0});
      // deadpan: shock face relaxes to a flat stare
      tl.set("#s7-wife-shock", { opacity: 0 }, ${t2 + 1.35}); tl.set("#s7-wife-flat", { opacity: 1 }, ${t2 + 1.35});`;
  files.s7 = scene(p, d, body, "", js);
}

// ===== captions =====
{
  // drop the hook (title carries it): first 7 words
  const ws = words.slice(7);
  const groups = [];
  let g = [];
  ws.forEach((w, i) => {
    g.push(w);
    const next = ws[i + 1];
    const endSentence = /[.!?]$/.test(w.text);
    const pause = next ? next.start - w.end >= 0.15 : true;
    if (!next || endSentence || g.length >= 4 || (pause && g.length >= 2) || /,$/.test(w.text)) { groups.push(g); g = []; }
  });
  let html = "", js = "";
  groups.forEach((grp, gi) => {
    const s = Math.max(grp[0].start - 0.05, gi === 0 ? 4.6 : 0), e = grp[grp.length - 1].end + 0.12;
    const nextS = groups[gi + 1] ? groups[gi + 1][0].start - 0.05 : e + 1;
    const end = Math.min(e + 0.25, nextS);
    html += `<div id="cap-g${gi}" class="cap-g">${grp.map((w, wi) => `<span id="cap-g${gi}-w${wi}" class="cap-w">${w.text.replace(/[,.]$/, "")}</span>`).join(" ")}</div>\n`;
    js += `tl.fromTo("#cap-g${gi}", { opacity: 0, y: 24, scale: 0.92 }, { opacity: 1, y: 0, scale: 1, duration: 0.14, ease: "back.out(2)" }, ${f1(s * 100) / 100});\n`;
    grp.forEach((w, wi) => {
      js += `tl.fromTo("#cap-g${gi}-w${wi}", { color: "${C.cream}", scale: 1 }, { color: "#ffcf4a", scale: 1.08, duration: 0.08, ease: "power2.out", immediateRender: false }, ${f1(w.start * 100) / 100});\n`;
      js += `tl.to("#cap-g${gi}-w${wi}", { color: "${C.cream}", scale: 1, duration: 0.12, ease: "power2.in" }, ${f1(Math.max(w.end, w.start + 0.12) * 100) / 100});\n`;
    });
    js += `tl.to("#cap-g${gi}", { opacity: 0, duration: 0.1, ease: "power2.in" }, ${f1((end - 0.1) * 100) / 100});\n`;
    js += `tl.set("#cap-g${gi}", { opacity: 0, visibility: "hidden" }, ${f1(end * 100) / 100});\n`;
  });
  files.captions = `<template>
  <style>
    #root { position: absolute; inset: 0; pointer-events: none; }
    .cap-g { position: absolute; left: 0; width: ${W}px; top: 1080px; text-align: center; opacity: 0; padding: 0 200px 0 130px; box-sizing: border-box;
      font-family: "Archivo Black", sans-serif; font-size: 72px; line-height: 1.05; color: ${C.cream}; -webkit-text-stroke: 9px ${C.ink}; paint-order: stroke fill; text-shadow: 0 7px 0 rgba(42,26,20,0.6); text-transform: uppercase; overflow: visible; }
    .cap-w { display: inline-block; }
  </style>
  <div id="root" data-composition-id="captions" data-start="0" data-duration="${DUR}" data-width="${W}" data-height="${H}">
${html}  </div>
  <script>
    (function () {
      const tl = gsap.timeline({ paused: true });
${js}      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
`;
}

// ---------- index ----------
const hosts = ["s1", "s2", "s3", "s4", "s5", "s6", "s7"].map((id, i) => `      <div id="${id}" data-composition-id="${id}" data-composition-src="compositions/${id}.html" data-start="${CUTS[i]}" data-duration="${sceneDur(i)}" data-track-index="1" data-track-kind="graphics" data-width="${W}" data-height="${H}" style="z-index:1"></div>`).join("\n");
const whooshes = `      <audio id="sfx-farm" class="clip" src="assets/sfx-farm.mp3" data-start="4.5" data-duration="5.3" data-track-index="5" data-volume="0.35" data-fade-in="0.3" data-fade-out="0.8"></audio>
      <audio id="sfx-farm2" class="clip" src="assets/sfx-farm.mp3" data-start="9.8" data-duration="4.9" data-track-index="5" data-volume="0.25" data-fade-out="1.0"></audio>`;
const retches = [CUTS[6] + 0.3, CUTS[6] + 1.5].map((t, i) => `      <audio id="sfx-retch${i}" class="clip" src="assets/sfx-retch.mp3" data-start="${f1(t * 100) / 100}" data-track-index="${6 + i}" data-volume="${[0.55, 0.4][i]}"></audio>`).join("\n");
files.index = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: #2a1a14; }
      #root { position: relative; width: 100%; height: 100%; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${DUR}" data-width="${W}" data-height="${H}">
${hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="${DUR}" data-track-index="2" data-track-kind="captions" data-width="${W}" data-height="${H}" style="z-index:10"></div>
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="${VO_OFFSET}" data-track-index="3" data-volume="1"></audio>
${whooshes}
${retches}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`;

fs.mkdirSync(path.join(OUT, "compositions"), { recursive: true });
for (const [k, v] of Object.entries(files)) {
  const fp = k === "index" ? path.join(OUT, "index.html") : path.join(OUT, "compositions", `${k}.html`);
  fs.writeFileSync(fp, v);
}
console.log("built", Object.keys(files).join(", "), "duration", DUR);
