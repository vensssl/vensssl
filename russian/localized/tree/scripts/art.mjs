// Painted-storybook art kit (from "The Fake Captain"), extended for the Riga vs Tallinn Christmas tree short: fur hats, beanies, scarves.
// Same look as the meat-rain short: flat painted shapes, dabs, a displacement "paint" filter and grain on top.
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
// Everything drawn with a life of its own registers here; build.mjs animates it per scene, then resets.
export const REG = { peek: [], smoke: [], trees: [], people: [], dust: [], flicker: [], pigeons: [] };
export function resetReg() { for (const k of Object.keys(REG)) REG[k].length = 0; }
export const pick = (r, a) => a[Math.floor(r() * a.length)];

export const C = {
  skyTop: "#3a74b8", skyMid: "#7fb0d9", skyLow: "#f1dcb4",
  ink: "#24160f", cream: "#fff3dc", gold: "#d8b14e", goldDark: "#8f6a22",
  brick: "#a8432f", brickDark: "#7a2c1f", brickLight: "#c9644a", stone: "#e7d6b5",
  cobble: "#8d8070", cobbleDark: "#5f554a",
  prussian: "#2c3d6b", prussianDark: "#1a2546", red: "#b8262e", black: "#1b1a1f",
  greycoat: "#6d7480", greycoatDark: "#474d58",
  skin: "#f0c39a", skinShade: "#d39c74", cheek: "#e88a7a",
  wood: "#8a5a36", woodDark: "#5a3820", woodLight: "#b98458",
  paper: "#f3e7c9", paperDark: "#d8c49a", inkBlue: "#23305a",
};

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

// ---------- shared defs (prefixed per scene) ----------
export function artDefs(p) {
  return `
    <linearGradient id="${p}-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="${C.skyTop}"/><stop offset="0.55" stop-color="${C.skyMid}"/><stop offset="1" stop-color="${C.skyLow}"/>
    </linearGradient>
    <radialGradient id="${p}-halo" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#fff6cf" stop-opacity="0.9"/><stop offset="0.3" stop-color="#ffeaa0" stop-opacity="0.45"/><stop offset="1" stop-color="#ffe7a0" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="${p}-glass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#cfe3ef"/><stop offset="0.5" stop-color="#7d9fb8"/><stop offset="1" stop-color="#3d5570"/>
    </linearGradient>
    <linearGradient id="${p}-warmglass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fbe7a6"/><stop offset="0.5" stop-color="#f1c35c"/><stop offset="1" stop-color="#c98a35"/>
    </linearGradient>
    <pattern id="${p}-brick" width="44" height="24" patternUnits="userSpaceOnUse">
      <rect width="44" height="24" fill="${C.brick}"/>
      <rect x="1" y="1" width="20" height="10" fill="#b44e37"/><rect x="23" y="1" width="20" height="10" fill="#9c3e2c"/>
      <rect x="-10" y="13" width="20" height="10" fill="#a2442f"/><rect x="12" y="13" width="20" height="10" fill="#b95a40"/><rect x="34" y="13" width="20" height="10" fill="#963a29"/>
    </pattern>
    <pattern id="${p}-damask" width="60" height="80" patternUnits="userSpaceOnUse">
      <rect width="60" height="80" fill="#6b3a35"/>
      <path d="M30,8 q14,16 0,32 q-14,-16 0,-32 M30,48 q10,10 0,22 q-10,-12 0,-22" fill="#7d4741"/>
      <circle cx="0" cy="40" r="5" fill="#7d4741"/><circle cx="60" cy="40" r="5" fill="#7d4741"/>
    </pattern>
    <pattern id="${p}-green-damask" width="60" height="80" patternUnits="userSpaceOnUse">
      <rect width="60" height="80" fill="#3f5a48"/>
      <path d="M30,8 q14,16 0,32 q-14,-16 0,-32 M30,48 q10,10 0,22 q-10,-12 0,-22" fill="#4b6a55"/>
      <circle cx="0" cy="40" r="5" fill="#4b6a55"/><circle cx="60" cy="40" r="5" fill="#4b6a55"/>
    </pattern>
    <pattern id="${p}-planks" width="1080" height="70" patternUnits="userSpaceOnUse">
      <rect width="1080" height="70" fill="${C.wood}"/><rect y="66" width="1080" height="4" fill="${C.woodDark}"/>
      <path d="M180,0 v66 M520,0 v66 M860,0 v66" stroke="${C.woodDark}" stroke-width="3"/>
      <path d="M40,30 q60,-6 120,0 M300,20 q80,8 160,0 M640,40 q70,-6 150,2 M900,24 q60,6 140,0" stroke="#a06d45" stroke-width="3" fill="none"/>
    </pattern>
    <linearGradient id="${p}-curtain" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#6e0f18"/><stop offset="0.25" stop-color="#b0202c"/><stop offset="0.5" stop-color="#7a1019"/><stop offset="0.75" stop-color="#c22b36"/><stop offset="1" stop-color="#6e0f18"/>
    </linearGradient>
    <linearGradient id="${p}-wallLight" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff4d6" stop-opacity="0.28"/><stop offset="0.35" stop-color="#fff4d6" stop-opacity="0"/><stop offset="0.8" stop-color="#2a1a30" stop-opacity="0.08"/><stop offset="1" stop-color="#2a1a30" stop-opacity="0.32"/>
    </linearGradient>
    <linearGradient id="${p}-wallSide" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.12"/><stop offset="0.15" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.82" stop-color="#1a1030" stop-opacity="0"/><stop offset="1" stop-color="#1a1030" stop-opacity="0.26"/>
    </linearGradient>
    <linearGradient id="${p}-beam" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff2c8" stop-opacity="0.42"/><stop offset="1" stop-color="#fff2c8" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="${p}-ray" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff6d8" stop-opacity="0.35"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="${p}-ground" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1a1030" stop-opacity="0.3"/><stop offset="0.25" stop-color="#1a1030" stop-opacity="0"/><stop offset="1" stop-color="#ffe6b0" stop-opacity="0.12"/>
    </linearGradient>
    <linearGradient id="${p}-haze" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#cfe2f0" stop-opacity="0.0"/><stop offset="1" stop-color="#f6e2bc" stop-opacity="0.35"/>
    </linearGradient>
    <radialGradient id="${p}-lamp" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#ffe6a8" stop-opacity="0.75"/><stop offset="1" stop-color="#ffe6a8" stop-opacity="0"/>
    </radialGradient>`;
}

// ---------- sky ----------
export function sky(p, sunX = 860, sunY = 360) {
  let clouds = "";
  const r = rng(17);
  for (let i = 0; i < 7; i++) {
    const cx = r() * W, cy = 150 + r() * 500, s = 0.7 + r() * 0.8;
    let top = "", base = "";
    for (let k = 0; k < 6; k++) {
      const x = (k - 2.5) * 46, y = -Math.sin((k / 5) * Math.PI) * 42, rx = 58 + r() * 26, ry = 40 + r() * 14;
      base += `<ellipse cx="${f1(x)}" cy="${f1(y + 10)}" rx="${f1(rx)}" ry="${f1(ry)}" fill="#c9d6e6"/>`;
      top += `<ellipse cx="${f1(x - 6)}" cy="${f1(y)}" rx="${f1(rx - 6)}" ry="${f1(ry - 6)}" fill="#ffffff"/>`;
    }
    clouds += `<g id="${p}-cl${i}" transform="translate(${f1(cx)},${f1(cy)}) scale(${f1(s)})">${base}${top}<rect x="-170" y="18" width="340" height="40" fill="#c9d6e6"/><path d="M-170,30 Q0,60 170,30 L170,58 L-170,58 Z" fill="#b7c6da"/></g>`;
  }
  let rays = "";
  for (let i = 0; i < 9; i++) rays += `<path d="M0,0 L900,-60 L900,60 Z" fill="url(#${p}-ray)" transform="rotate(${90 + i * 22})"/>`;
  let birds = "";
  for (let i = 0; i < 6; i++) birds += `<g transform="translate(${f1((i % 3) * 70 + (i > 2 ? 35 : 0))},${f1((i > 2 ? 46 : 0) + (i % 3) * 16)})"><g id="${p}-bd${i}"><path d="M-26,0 Q-13,-14 0,0 Q13,-14 26,0" stroke="#2a2a3a" stroke-width="6" fill="none" stroke-linecap="round"/></g></g>`;
  return `<rect width="${W}" height="${H}" fill="url(#${p}-sky)"/>
  <g transform="translate(${sunX},${sunY})"><g id="${p}-rays" opacity="0.8">${rays}</g></g>
  <circle cx="${sunX}" cy="${sunY}" r="380" fill="url(#${p}-halo)"/>
  <circle cx="${sunX}" cy="${sunY}" r="80" fill="#fff8e0"/><circle cx="${sunX}" cy="${sunY}" r="66" fill="#fffdf4"/>
  ${clouds}
  <g transform="translate(1200,420)"><g id="${p}-birds">${birds}</g></g>`;
}
export const skyJs = (p, dur) => {
  let s = "";
  for (let i = 0; i < 7; i++) s += `tl.fromTo("#${p}-cl${i}", { x: 0 }, { x: ${(i % 2 ? 1 : -1) * (60 + i * 14)}, duration: ${dur}, ease: "none" }, 0);`;
  s += `tl.fromTo("#${p}-rays", { rotation: -4, svgOrigin: "0 0" }, { rotation: 4, svgOrigin: "0 0", duration: ${dur}, ease: "sine.inOut" }, 0);`;
  s += `tl.fromTo("#${p}-rays", { opacity: 0.55 }, { opacity: 0.9, duration: 1.3, ease: "sine.inOut", repeat: ${Math.ceil(dur / 1.3)}, yoyo: true }, 0);`;
  s += `tl.fromTo("#${p}-birds", { x: 0, y: 0 }, { x: -1600, y: -120, duration: ${Math.max(4, dur * 1.1)}, ease: "none" }, 0);`;
  for (let i = 0; i < 6; i++) s += `tl.fromTo("#${p}-bd${i}", { scaleY: 1, svgOrigin: "0 0" }, { scaleY: -0.6, svgOrigin: "0 0", duration: 0.16, ease: "sine.inOut", repeat: ${Math.ceil(dur / 0.16)}, yoyo: true }, ${f1(i * 0.05)});`;
  return s;
};

// ---------- cobblestones in perspective ----------
export function cobbles(seed, y0, y1, x0 = -60, x1 = W + 60) {
  const r = rng(seed);
  let s = `<rect x="${x0}" y="${y0}" width="${x1 - x0}" height="${y1 - y0}" fill="${C.cobbleDark}"/>`;
  let y = y0;
  while (y < y1) {
    const k = (y - y0) / Math.max(1, y1 - y0);
    const h = 10 + k * 34, w = 22 + k * 60;
    for (let x = x0 + (r() * w); x < x1; x += w + 4) {
      const c = pick(r, ["#9a8c7a", "#8a7d6c", "#a89a86", "#7e7262", "#b0a28c", "#948672"]);
      s += `<ellipse cx="${f1(x)}" cy="${f1(y + h / 2)}" rx="${f1(w / 2)}" ry="${f1(h / 2)}" fill="${c}"/>`;
      if (r() < 0.5) s += `<ellipse cx="${f1(x - w * 0.12)}" cy="${f1(y + h * 0.35)}" rx="${f1(w * 0.22)}" ry="${f1(h * 0.16)}" fill="#cfc2aa" opacity="0.5"/>`;
    }
    y += h + 3;
  }
  return s;
}

// ---------- autumn tree, lamp post, sentry box ----------
export function tree(x, y, s, seed, p = null) {
  const r = rng(seed);
  if (p) REG.trees.push(`${p}-tr${seed}`);
  let leaves = "";
  for (let i = 0; i < 46; i++) {
    const a = r() * Math.PI * 2, d = Math.sqrt(r()) * 150;
    leaves += `<ellipse cx="${f1(Math.cos(a) * d * 1.1)}" cy="${f1(-330 + Math.sin(a) * d * 0.9)}" rx="${f1(30 + r() * 38)}" ry="${f1(26 + r() * 30)}" fill="${pick(r, ["#d58a2c", "#e0a93a", "#b8562a", "#c97a2a", "#8a9a3a", "#e8c15a"])}"/>`;
  }
  return `<g transform="translate(${x},${y}) scale(${s})">
    <ellipse cx="0" cy="4" rx="90" ry="14" fill="#000" opacity="0.2"/>
    <path d="M-16,0 C-12,-120 -20,-200 -6,-260 L10,-260 C20,-200 14,-120 18,0 Z" fill="#5a3d2b"/>
    <path d="M-16,0 C-12,-120 -20,-200 -6,-260 L2,-260 C-4,-200 0,-120 -2,0 Z" fill="#3d2618" opacity="0.5"/>
    <g ${p ? `id="${p}-tr${seed}"` : ""}>
    <path d="M-4,-220 L-70,-300 M6,-240 L60,-320 M0,-260 L-10,-380" stroke="#5a3d2b" stroke-width="12" stroke-linecap="round"/>
    ${leaves}
    <ellipse cx="-40" cy="-400" rx="70" ry="44" fill="#fff2b0" opacity="0.25"/></g>
  </g>`;
}
export function lamp(x, y, s = 1) {
  return `<g transform="translate(${x},${y}) scale(${s})">
    <rect x="-7" y="-420" width="14" height="420" fill="#26303a"/><rect x="-18" y="-24" width="36" height="24" fill="#26303a"/>
    <path d="M-30,-470 L30,-470 L22,-420 L-22,-420 Z" fill="#f6d98a" stroke="#26303a" stroke-width="6"/>
    <path d="M-38,-470 L0,-500 L38,-470 Z" fill="#26303a"/><circle cx="0" cy="-506" r="7" fill="#26303a"/>
  </g>`;
}
export function sentryBox(x, y, s = 1) {
  let stripes = "";
  for (let i = 0; i < 9; i++) stripes += `<path d="M-60,${-40 - i * 40} L60,${-80 - i * 40} L60,${-60 - i * 40} L-60,${-20 - i * 40} Z" fill="${i % 2 ? "#f0ebe0" : "#1b1a1f"}"/>`;
  return `<g transform="translate(${x},${y}) scale(${s})">
    <rect x="-60" y="-400" width="120" height="400" fill="#f0ebe0"/>${stripes}
    <rect x="-40" y="-330" width="80" height="300" fill="#2c2a2a"/>
    <path d="M-76,-400 L0,-470 L76,-400 Z" fill="#1b1a1f"/>
  </g>`;
}

// ---------- townhouse facade (many windows, some with faces peeking) ----------
export function townhouse(p, x, base, w, h, color, seed, { roof = "gable", peek = 0.25, shop = null, trim = "#f4ead6" } = {}) {
  const r = rng(seed);
  const floors = Math.max(2, Math.round(h / 190));
  const cols = Math.max(2, Math.round(w / 150));
  const fh = (h - 40) / floors, cw = w / cols;
  let s = `<g transform="translate(${x},${base})">`;
  s += `<rect x="0" y="${-h}" width="${w}" height="${h}" fill="${color}"/>`;
  // cornices
  for (let f = 1; f < floors; f++) s += `<rect x="-6" y="${f1(-f * fh - 8)}" width="${w + 12}" height="10" fill="${trim}"/><rect x="-6" y="${f1(-f * fh + 2)}" width="${w + 12}" height="4" fill="#000" opacity="0.12"/>`;
  s += `<rect x="-14" y="${-h - 18}" width="${w + 28}" height="22" fill="${trim}"/><rect x="-14" y="${-h + 4}" width="${w + 28}" height="6" fill="#000" opacity="0.15"/>`;
  if (roof === "gable") {
    s += `<path d="M-14,${-h - 18} L${w / 2},${-h - 18 - w * 0.42} L${w + 14},${-h - 18} Z" fill="#7b3b2c"/>`;
    for (let k = 1; k < 6; k++) s += `<path d="M${f1(-14 + k * 0.08 * w)},${f1(-h - 18 - k * 0.07 * w)} L${f1(w + 14 - k * 0.08 * w)},${f1(-h - 18 - k * 0.07 * w)}" stroke="#5e2a1e" stroke-width="3"/>`;
    s += `<rect x="${w / 2 - 26}" y="${f1(-h - 18 - w * 0.22)}" width="52" height="64" fill="${trim}"/><rect x="${w / 2 - 18}" y="${f1(-h - 10 - w * 0.22)}" width="36" height="48" fill="url(#${p}-glass)"/>`;
  } else {
    s += `<rect x="-4" y="${-h - 70}" width="${w + 8}" height="52" fill="#5b4a44"/>`;
    for (let k = 0; k < cols; k++) s += `<rect x="${f1(k * cw + cw / 2 - 22)}" y="${-h - 62}" width="44" height="38" fill="${trim}"/><rect x="${f1(k * cw + cw / 2 - 15)}" y="${-h - 56}" width="30" height="28" fill="url(#${p}-glass)"/>`;
  }
  // chimney with smoke
  const chY = -h - 18 - (roof === "gable" ? w * 0.28 : 110);
  s += `<rect x="${f1(w * 0.75)}" y="${f1(chY)}" width="30" height="90" fill="#6d3326"/><rect x="${f1(w * 0.75 - 4)}" y="${f1(chY)}" width="38" height="12" fill="#4a2018"/>`;
  const sm = `${p}-sm${seed}`; REG.smoke.push(sm);
  s += `<g transform="translate(${f1(w * 0.75 + 15)},${f1(chY - 6)})">${[0, 1, 2, 3].map((k) => `<circle id="${sm}-${k}" r="${18 + k * 3}" fill="#e8e4e0" opacity="0"/>`).join("")}</g>`;
  // windows
  for (let f = 0; f < floors; f++) {
    for (let c = 0; c < cols; c++) {
      if (f === 0 && (shop || c === Math.floor(cols / 2))) continue;
      const wx = c * cw + cw / 2 - 34, wy = -f * fh - fh + 34, ww = 68, wh = fh - 70;
      s += `<rect x="${f1(wx - 8)}" y="${f1(wy - 10)}" width="${ww + 16}" height="${f1(wh + 18)}" fill="${trim}"/>`;
      const lit = r() < 0.18;
      s += `<rect x="${f1(wx)}" y="${f1(wy)}" width="${ww}" height="${f1(wh)}" fill="url(#${p}-${lit ? "warmglass" : "glass"})"/>`;
      s += `<rect x="${f1(wx)}" y="${f1(wy)}" width="${ww}" height="10" fill="#000" opacity="0.2"/>`;
      if (r() < peek) {
        const pk = `${p}-pk${seed}_${f}_${c}`; REG.peek.push(pk);
        const hc = pick(r, [C.skin, "#e8b58c", "#f3cfa8"]), hat = r();
        s += `<g id="${pk}"><circle cx="${f1(wx + ww / 2)}" cy="${f1(wy + wh * 0.55)}" r="17" fill="${hc}"/>
          <circle cx="${f1(wx + ww / 2 - 6)}" cy="${f1(wy + wh * 0.53)}" r="2.6" fill="${C.ink}"/><circle cx="${f1(wx + ww / 2 + 6)}" cy="${f1(wy + wh * 0.53)}" r="2.6" fill="${C.ink}"/>
          ${hat < 0.4 ? `<path d="M${f1(wx + ww / 2 - 20)},${f1(wy + wh * 0.5)} q20,-26 40,0 z" fill="${pick(r, ["#e9d7a8", "#c06a5a", "#6a5a8a"])}"/>` : hat < 0.7 ? `<path d="M${f1(wx + ww / 2 - 17)},${f1(wy + wh * 0.5)} q17,-20 34,0 z" fill="#4a2e1c"/>` : ""}
          <rect x="${f1(wx + ww / 2 - 18)}" y="${f1(wy + wh * 0.55 + 15)}" width="36" height="${f1(wh * 0.45 - 15)}" fill="${pick(r, ["#5a6a8a", "#8a4a3a", "#3a5a4a", "#d8c8a8"])}"/></g>`;
      }
      s += `<path d="M${f1(wx + ww / 2)},${f1(wy)} v${f1(wh)} M${f1(wx)},${f1(wy + wh * 0.42)} h${ww}" stroke="${trim}" stroke-width="6"/>`;
      s += `<path d="M${f1(wx + 6)},${f1(wy + 6)} l18,18" stroke="#fff" stroke-width="4" opacity="0.5"/>`;
      if (r() < 0.35) s += `<rect x="${f1(wx - 6)}" y="${f1(wy + wh - 4)}" width="${ww + 12}" height="16" fill="#7a4a2a"/>${strokes(seed * 7 + f * 13 + c, 6, wx, wy + wh - 14, wx + ww, wy + wh, ["#d8403a", "#f0c040", "#e86a8a", "#5a9a3a"], 10, 18, 10, 16, 0.95)}`;
    }
  }
  // door / shopfront
  if (shop) {
    s += `<rect x="10" y="-210" width="${w - 20}" height="210" fill="${shop.color}"/>
      <rect x="20" y="-250" width="${w - 40}" height="46" fill="${C.ink}"/><text x="${w / 2}" y="-216" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="30" fill="${C.gold}">${shop.text}</text>
      <rect x="30" y="-190" width="${w * 0.5}" height="140" fill="url(#${p}-warmglass)"/><path d="M${30 + w * 0.25},-190 v140" stroke="${shop.color}" stroke-width="6"/>
      <rect x="${w * 0.62}" y="-190" width="${w * 0.28}" height="190" fill="#3a2418"/><circle cx="${w * 0.66}" cy="-90" r="6" fill="${C.gold}"/>`;
    for (let k = 0; k < 6; k++) s += `<path d="M${10 + k * (w - 20) / 6},-204 l${(w - 20) / 12},40 l${(w - 20) / 12},-40" fill="${k % 2 ? "#e9dcc0" : "#b8262e"}"/>`;
  } else {
    const dx = Math.floor(cols / 2) * cw + cw / 2;
    s += `<path d="M${dx - 50},0 V-150 a50,50 0 0 1 100,0 V0 Z" fill="${trim}"/><path d="M${dx - 38},0 V-150 a38,38 0 0 1 76,0 V0 Z" fill="#4a2c1c"/><path d="M${dx},0 V-186" stroke="#2e1a10" stroke-width="4"/><circle cx="${dx + 18}" cy="-70" r="5" fill="${C.gold}"/>`;
  }
  s += `<rect x="0" y="${-h - 18}" width="${w}" height="${h + 18}" fill="url(#${p}-wallLight)"/><rect x="0" y="${-h - 18}" width="${w}" height="${h + 18}" fill="url(#${p}-wallSide)"/>`;
  s += `<rect x="0" y="-12" width="${w}" height="12" fill="#000" opacity="0.18"/></g>`;
  return s;
}

// ---------- Köpenick town hall: red brick, neo-Gothic, central tower ----------
export function rathaus(p, x, base, s = 1) {
  const wW = 820, wH = 560;
  let win = "";
  for (let row = 0; row < 2; row++) for (let c = 0; c < 6; c++) {
    if (row === 0 && (c === 2 || c === 3)) continue;
    const cx = -wW / 2 + 70 + c * ((wW - 140) / 5), y = -wH + 90 + row * 230;
    win += `<path d="M${f1(cx - 40)},${y + 150} V${y + 40} Q${f1(cx)},${y - 20} ${f1(cx + 40)},${y + 40} V${y + 150} Z" fill="${C.stone}"/>
      <path d="M${f1(cx - 30)},${y + 142} V${y + 44} Q${f1(cx)},${y - 4} ${f1(cx + 30)},${y + 44} V${y + 142} Z" fill="url(#${p}-glass)"/>
      <path d="M${f1(cx)},${y + 4} V${y + 142} M${f1(cx - 30)},${y + 80} H${f1(cx + 30)}" stroke="${C.stone}" stroke-width="5"/>`;
  }
  let gable = "";
  for (const sx of [-1, 1]) {
    const gx = sx * 300;
    gable += `<path d="M${gx - 100},${-wH} V${-wH - 60} H${gx - 70} V${-wH - 120} H${gx - 40} V${-wH - 180} H${gx + 40} V${-wH - 120} H${gx + 70} V${-wH - 60} H${gx + 100} V${-wH} Z" fill="url(#${p}-brick)" stroke="${C.stone}" stroke-width="6"/>
      <circle cx="${gx}" cy="${-wH - 90}" r="26" fill="${C.stone}"/><circle cx="${gx}" cy="${-wH - 90}" r="18" fill="url(#${p}-glass)"/>`;
  }
  return `<g transform="translate(${x},${base}) scale(${s})">
    <ellipse cx="0" cy="6" rx="${wW / 2 + 60}" ry="22" fill="#000" opacity="0.2"/>
    <path d="M${-wW / 2 - 20},${-wH} L0,${-wH - 220} L${wW / 2 + 20},${-wH} Z" fill="#5b3a34"/>
    ${(() => { let t = ""; for (let k = 1; k < 7; k++) t += `<path d="M${f1(-wW / 2 - 20 + k * 58)},${f1(-wH - k * 30)} H${f1(wW / 2 + 20 - k * 58)}" stroke="#432a25" stroke-width="4"/>`; return t; })()}
    ${gable}
    <rect x="${-wW / 2}" y="${-wH}" width="${wW}" height="${wH}" fill="url(#${p}-brick)"/>
    <rect x="${-wW / 2}" y="${-wH}" width="${wW}" height="${wH}" fill="url(#${p}-wallLight)"/><rect x="${-wW / 2}" y="${-wH}" width="${wW}" height="${wH}" fill="url(#${p}-wallSide)"/>
    <rect x="${-wW / 2 - 8}" y="${-wH - 10}" width="${wW + 16}" height="18" fill="${C.stone}"/>
    <rect x="${-wW / 2 - 8}" y="${-wH + 300}" width="${wW + 16}" height="12" fill="${C.stone}"/>
    <rect x="${-wW / 2 - 8}" y="-40" width="${wW + 16}" height="40" fill="#cdb895"/>
    ${win}
    <!-- tower -->
    <rect x="-90" y="${-wH - 330}" width="180" height="${wH + 330}" fill="url(#${p}-brick)"/>
    <rect x="-90" y="${-wH - 330}" width="40" height="${wH + 330}" fill="#000" opacity="0.08"/>
    <rect x="-100" y="${-wH - 340}" width="200" height="22" fill="${C.stone}"/>
    ${[0, 1, 2, 3].map((k) => `<rect x="${-96 + k * 56}" y="${-wH - 372}" width="36" height="34" fill="url(#${p}-brick)" stroke="${C.stone}" stroke-width="4"/>`).join("")}
    <path d="M-80,${-wH - 372} L0,${-wH - 640} L80,${-wH - 372} Z" fill="#3f5f58"/>
    <path d="M0,${-wH - 640} L80,${-wH - 372} L30,${-wH - 372} Z" fill="#2f4a44"/>
    <path d="M0,${-wH - 640} V${-wH - 700}" stroke="${C.goldDark}" stroke-width="6"/><circle cx="0" cy="${-wH - 650}" r="10" fill="${C.gold}"/>
    <g transform="translate(0,${-wH - 230})">
      <circle r="62" fill="${C.stone}" stroke="${C.goldDark}" stroke-width="6"/><circle r="52" fill="#fbf4e2"/>
      ${Array.from({ length: 12 }, (_, i) => `<rect x="-3" y="-50" width="6" height="12" fill="${C.ink}" transform="rotate(${i * 30})"/>`).join("")}
      <g id="${p}-clockM"><rect x="-3" y="-44" width="6" height="46" rx="3" fill="${C.ink}"/></g>
      <g id="${p}-clockH"><rect x="-4" y="-28" width="8" height="30" rx="4" fill="${C.ink}" transform="rotate(95)"/></g>
      <circle r="6" fill="${C.gold}"/>
    </g>
    <path d="M-36,${-wH - 110} V${-wH - 40} Q0,${-wH - 90} 36,${-wH - 40} V${-wH - 110} Z" fill="url(#${p}-glass)" stroke="${C.stone}" stroke-width="6" transform="scale(1,-1) translate(0,${2 * (-wH - 75)})"/>
    <!-- entrance -->
    <path d="M-90,0 V-190 Q0,-300 90,-190 V0 Z" fill="${C.stone}"/>
    <path d="M-68,0 V-186 Q0,-270 68,-186 V0 Z" fill="#3a2418"/>
    <path d="M0,0 V-244" stroke="#24150d" stroke-width="5"/>
    <rect x="-140" y="-16" width="280" height="16" fill="#cdb895"/><rect x="-120" y="-28" width="240" height="12" fill="#d9c6a2"/>
    <text data-layout-ignore="" x="0" y="-306" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="34" fill="${C.cream}" stroke="${C.ink}" stroke-width="5" paint-order="stroke">РАТУША</text>
    <!-- flags -->
    ${[-260, 260].map((fx) => `<g transform="translate(${fx},${-wH + 40})"><path d="M0,0 L60,-60" stroke="#3a2a20" stroke-width="6"/>
      <g id="${p}-flag${fx > 0 ? "R" : "L"}"><path d="M60,-60 l70,10 l-12,24 l12,24 l-70,-10 z" fill="${C.black}"/><path d="M60,-44 l70,10 l-4,8 l-66,-10 z" fill="#f4f0e6"/><path d="M60,-28 l66,10 l4,8 l-70,-10 z" fill="${C.red}"/></g></g>`).join("")}
  </g>`;
}

// ---------- interiors ----------
export function wallInterior(p, { paper = "damask", wainscot = 1260, floor = 1500 } = {}) {
  return `<rect width="${W}" height="${floor}" fill="url(#${p}-${paper})"/>
    <rect y="${wainscot}" width="${W}" height="${floor - wainscot}" fill="${C.woodDark}"/>
    ${Array.from({ length: 6 }, (_, i) => `<rect x="${20 + i * 180}" y="${wainscot + 30}" width="150" height="${floor - wainscot - 60}" fill="${C.wood}" stroke="#3a2414" stroke-width="5"/>`).join("")}
    <rect y="${wainscot - 14}" width="${W}" height="18" fill="${C.woodLight}"/>
    <rect y="0" width="${W}" height="60" fill="${C.woodDark}"/><rect y="56" width="${W}" height="10" fill="${C.woodLight}"/>
    <rect y="${floor}" width="${W}" height="${H - floor}" fill="url(#${p}-planks)"/>
    <rect y="${floor}" width="${W}" height="16" fill="#000" opacity="0.25"/>`;
}
export function windowIn(p, x, y, w, h, { glass = "glass" } = {}) {
  return `<g transform="translate(${x},${y})">
    <rect x="-20" y="-20" width="${w + 40}" height="${h + 40}" fill="${C.woodLight}"/>
    <rect width="${w}" height="${h}" fill="url(#${p}-${glass})"/>
    <path d="M${w / 2},0 v${h} M0,${h * 0.4} h${w}" stroke="${C.woodLight}" stroke-width="12"/>
    <path d="M16,16 l60,60 M${w / 2 + 16},16 l40,40" stroke="#fff" stroke-width="6" opacity="0.45"/>
    <rect x="-34" y="${h + 14}" width="${w + 68}" height="20" fill="${C.woodDark}"/>
  </g>`;
}
export function portrait(x, y, s = 1) {
  // gilded frame with a little Kaiser bust (the man himself shows up later)
  return `<g transform="translate(${x},${y}) scale(${s})">
    <rect x="-90" y="-120" width="180" height="230" fill="${C.goldDark}"/><rect x="-80" y="-110" width="160" height="210" fill="${C.gold}"/>
    <rect x="-66" y="-96" width="132" height="182" fill="#5a6a7a"/>
    <path d="M-60,86 Q0,20 60,86 Z" fill="${C.prussian}"/><circle cx="0" cy="0" r="30" fill="${C.skin}"/>
    <path d="M-30,-14 Q0,-60 30,-14 Z" fill="${C.black}"/><path d="M0,-50 v-16" stroke="${C.gold}" stroke-width="5"/>
    <path d="M-2,12 C-12,8 -22,12 -28,-2 M2,12 C12,8 22,12 28,-2" stroke="#4a2e1c" stroke-width="5" fill="none" stroke-linecap="round"/>
  </g>`;
}

// ---------- props ----------
export function coin(x, y, r = 22, rot = 0) {
  return `<g transform="translate(${x},${y}) rotate(${rot})"><ellipse rx="${r}" ry="${f1(r * 0.42)}" fill="${C.goldDark}"/><ellipse cy="${f1(-r * 0.12)}" rx="${r}" ry="${f1(r * 0.42)}" fill="${C.gold}"/><ellipse cx="${f1(-r * 0.3)}" cy="${f1(-r * 0.2)}" rx="${f1(r * 0.3)}" ry="${f1(r * 0.1)}" fill="#fff2b8" opacity="0.7"/></g>`;
}
export function banknote(x, y, s = 1, rot = 0, val = "100") {
  return `<g transform="translate(${x},${y}) rotate(${rot}) scale(${s})">
    <rect x="-90" y="-46" width="180" height="92" rx="6" fill="#c9b98a" stroke="#6a5a3a" stroke-width="3"/>
    <rect x="-80" y="-36" width="160" height="72" rx="4" fill="none" stroke="#8a7a50" stroke-width="2"/>
    <circle cx="-46" cy="0" r="22" fill="#b5a473" stroke="#6a5a3a" stroke-width="2"/>
    <text data-layout-ignore="" x="30" y="12" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="30" fill="#4a3a20">${val}</text>
    <text data-layout-ignore="" x="30" y="34" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="13" fill="#4a3a20">МАРКА</text>
  </g>`;
}
export function cashbox(id, x, y, s = 1) {
  return `<g transform="translate(${x},${y}) scale(${s})">
    <ellipse cx="0" cy="8" rx="190" ry="20" fill="#000" opacity="0.25"/>
    <path d="M-170,0 L-170,-150 L170,-150 L170,0 Z" fill="#2e4a3e" stroke="#16261e" stroke-width="6"/>
    <path d="M-170,-150 L-130,-190 L210,-190 L170,-150 Z" fill="#243b31"/><path d="M170,0 L210,-40 L210,-190 L170,-150 Z" fill="#1a2c24"/>
    <rect x="-30" y="-100" width="60" height="44" rx="6" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="4"/><circle cx="0" cy="-82" r="6" fill="${C.ink}"/>
    <g id="${id}-lid"><path d="M-170,-150 L-170,-210 L170,-210 L170,-150 Z" fill="#3a5c4d" stroke="#16261e" stroke-width="6"/></g>
  </g>`;
}

// ---------- people ----------
// A person stands with feet at (0,0), about 560 units tall. Parts carry ids for animation:
// id-body (whole bob), id-lL / id-lR (legs), id-aL / id-aR (arms, pivot at shoulder), id-head, id-eN/eS/eH (faces).
export function person(id, o = {}) {
  const {
    coat = C.prussian, coatDark = C.prussianDark, trim = C.red, pants = "#1e2230", skin = C.skin, shade = C.skinShade,
    hair = "#5a3a22", hat = "none", hatColor = C.black, len = "short", moustache = "none", chops = false, beard = false,
    glasses = false, belly = 0, buttons = C.gold, prop = "none", bald = false, age = 0, expr = "N", apron = false,
    chain = false, medals = false, sash = false, skirt = "#6a3a4a", belt = C.black, gloves = false, collar = trim,
    shirt = null, tie = null, buttonRows = 1, epaulettes = false, kid = false, scarf = null, fur = null,
  } = o;
  const bw = 66 + belly * 26; // half width at belly
  const hand = gloves ? "#f3efe4" : skin;
  const handShade = gloves ? "#cfc8b8" : shade;
  let legs = `<g id="${id}-lL"></g><g id="${id}-lR"></g>`;
  if (len !== "dress") {
    const leg = (sx) => `<path d="M${sx * 6},-262 L${sx * 46},-262 L${sx * 44},-34 L${sx * 8},-34 Z" fill="${pants}"/>
      ${pants === C.black || pants === "#1e2230" ? `<path d="M${sx * 44},-262 L${sx * 42},-34" stroke="${C.red}" stroke-width="5" opacity="${coat === C.prussian ? 0.9 : 0}"/>` : ""}
      <path d="M${sx * 4},-44 L${sx * 48},-44 L${sx * 50},-8 Q${sx * 70},-4 ${sx * 72},6 L${sx * 2},6 Z" fill="#141216"/>
      <path d="M${sx * 12},-36 l${sx * 24},0" stroke="#4a4652" stroke-width="4" stroke-linecap="round"/>`;
    legs = `<g id="${id}-lL">${leg(-1)}</g><g id="${id}-lR">${leg(1)}</g>`;
  }
  // torso
  let torso = "";
  const hem = len === "long" ? -86 : len === "frock" ? -150 : -224;
  const hemW = len === "long" ? 96 + belly * 26 : len === "frock" ? 80 + belly * 26 : 64 + belly * 30;
  if (len === "dress") {
    torso = `<path d="M-60,-420 Q0,-430 60,-420 L64,-280 C100,-200 130,-90 140,-4 Q0,14 -140,-4 C-130,-90 -100,-200 -64,-280 Z" fill="${coat}" stroke="${coatDark}" stroke-width="5"/>
      <path d="M-120,-60 Q0,-40 120,-60" stroke="${coatDark}" stroke-width="5" fill="none" opacity="0.6"/>
      <path d="M-62,-290 Q0,-276 62,-290 L62,-270 Q0,-256 -62,-270 Z" fill="${coatDark}"/>
      <path d="M-30,-410 Q0,-380 30,-410" fill="${shirt || "#f3ecdc"}" stroke="#cbbfa6" stroke-width="3"/>
      <path d="M-100,-150 C-104,-110 -110,-60 -114,-20 M100,-150 C104,-110 110,-60 114,-20" stroke="${coatDark}" stroke-width="4" fill="none" opacity="0.5"/>`;
  } else {
    torso = `<path d="M-62,-428 Q0,-440 62,-428 C${bw + 4},-360 ${bw + 10},-300 ${hemW},${hem} L${-hemW},${hem} C${-bw - 10},-300 ${-bw - 4},-360 -62,-428 Z" fill="${coat}" stroke="${coatDark}" stroke-width="5"/>
      <path d="M26,-428 C${bw},-360 ${bw + 6},-300 ${hemW},${hem} L${hemW - 30},${hem} C${bw - 30},-300 ${bw - 30},-360 18,-428 Z" fill="#000" opacity="0.14"/>`;
    if (len === "frock" || shirt) torso += `<path d="M-22,-430 L0,-300 L22,-430 Z" fill="${shirt || "#f3ecdc"}"/>${tie ? `<path d="M-8,-424 L8,-424 L4,-330 L0,-318 L-4,-330 Z" fill="${tie}"/>` : ""}`;
    if (len === "long") torso += `<path d="M0,-300 L0,${hem}" stroke="${coatDark}" stroke-width="4"/><path d="M-50,-428 L-62,-360 L-30,-380 Z M50,-428 L62,-360 L30,-380 Z" fill="${coatDark}" opacity="0.8"/>`;
    // belt
    if (belt && len !== "frock") torso += `<rect x="${-bw - 4}" y="-276" width="${2 * bw + 8}" height="22" fill="${belt}"/><rect x="-16" y="-280" width="32" height="30" rx="4" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="3"/>`;
    // buttons
    const rows = buttonRows === 2 ? [-24, 24] : [0];
    for (const bx of rows) for (let k = 0; k < (len === "long" ? 6 : 5); k++) torso += `<circle cx="${bx}" cy="${-404 + k * (len === "long" ? 46 : 32)}" r="6" fill="${buttons}" stroke="#7a5a1a" stroke-width="1.5"/>`;
    if (apron) torso += `<path d="M-56,-380 L56,-380 L${hemW + 8},-120 L${-hemW - 8},-120 Z" fill="#7a5032" stroke="#4a2e1c" stroke-width="4"/><path d="M-56,-380 L-40,-430 M56,-380 L40,-430" stroke="#4a2e1c" stroke-width="6"/><rect x="-30" y="-300" width="60" height="44" fill="#6a4228" stroke="#4a2e1c" stroke-width="3"/>`;
    if (chain) torso += `<path d="M-56,-426 Q0,-330 56,-426" stroke="${C.gold}" stroke-width="12" fill="none" stroke-dasharray="10 6"/><circle cx="0" cy="-352" r="22" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="4"/><circle cx="0" cy="-352" r="10" fill="${C.goldDark}"/>`;
    if (sash) torso += `<path d="M-60,-424 L60,-270 L60,-246 L-60,-400 Z" fill="#f0a020" opacity="0.95"/>`;
    if (medals) torso += [[-36, -370, C.gold], [-14, -370, "#c0c8d0"], [-36, -340, "#d84040"], [-14, -340, C.gold]].map(([mx, my, mc]) => `<rect x="${mx - 6}" y="${my - 18}" width="12" height="14" fill="#2050a0"/><circle cx="${mx}" cy="${my}" r="9" fill="${mc}" stroke="#6a5020" stroke-width="2"/>`).join("") + `<path d="M28,-380 l10,22 l24,0 l-20,14 l8,24 l-22,-14 l-22,14 l8,-24 l-20,-14 l24,0 z" fill="#e8e8f0" stroke="#8a8aa0" stroke-width="2"/>`;
    if (epaulettes) torso += `<ellipse cx="-60" cy="-426" rx="26" ry="11" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="3"/><ellipse cx="60" cy="-426" rx="26" ry="11" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="3"/>`;
  }
  // collar
  const collarSvg = len === "dress" ? "" : `<path d="M-34,-440 L34,-440 L30,-420 L-30,-420 Z" fill="${collar}"/>`;
  // sword at left hip
  const sword = prop === "sword" ? `<g><path d="M-70,-250 L-138,-30" stroke="#2a2a30" stroke-width="14" stroke-linecap="round"/><path d="M-70,-250 L-138,-30" stroke="#8a8a98" stroke-width="4" stroke-linecap="round"/><path d="M-80,-262 l26,10" stroke="${C.gold}" stroke-width="8" stroke-linecap="round"/><path d="M-64,-272 q-4,-22 10,-30" stroke="${C.gold}" stroke-width="6" fill="none"/></g>` : "";
  // arms (pivot at shoulder)
  const arm = (sx) => {
    const sleeve = len === "dress" ? coat : coat;
    const path = `M${sx * 60},-416 C${sx * 92},-370 ${sx * 98},-320 ${sx * 92},-268`;
    let extra = "";
    if (sx > 0 && prop === "rifle") extra = `<g><rect x="82" y="-600" width="12" height="340" rx="4" fill="#4a4a52"/><rect x="78" y="-420" width="20" height="200" rx="6" fill="#7a4a2a"/><path d="M78,-236 l20,0 l6,50 l-30,0 z" fill="#6a3a1f"/><rect x="84" y="-640" width="6" height="44" fill="#c8c8d0"/></g>`;
    if (sx > 0 && prop === "cane") extra = `<path d="M96,-262 L112,-10" stroke="#3a2414" stroke-width="10" stroke-linecap="round"/>`;
    if (sx > 0 && prop === "paper") extra = `<g transform="translate(104,-280) rotate(-12)"><rect x="-6" y="-70" width="90" height="110" fill="${C.paper}" stroke="${C.paperDark}" stroke-width="3"/><path d="M6,-50 h60 M6,-34 h60 M6,-18 h44 M6,-2 h56" stroke="#7a6a50" stroke-width="3"/></g>`;
    if (sx > 0 && prop === "hammer") extra = `<g><path d="M92,-258 L92,-372" stroke="#7a4a2a" stroke-width="12" stroke-linecap="round"/><rect x="66" y="-396" width="56" height="28" rx="5" fill="#5a5a64" stroke="#2a2a30" stroke-width="3"/></g>`;
    if (sx < 0 && prop === "box") extra = `<g transform="translate(-96,-262)"><rect x="-50" y="-40" width="100" height="70" fill="#2e4a3e" stroke="#16261e" stroke-width="4"/><rect x="-12" y="-20" width="24" height="18" fill="${C.gold}"/></g>`;
    return `<g id="${id}-a${sx < 0 ? "L" : "R"}">
      <path d="${path}" stroke="${coatDark}" stroke-width="44" fill="none" stroke-linecap="round"/>
      <path d="${path}" stroke="${sleeve}" stroke-width="36" fill="none" stroke-linecap="round"/>
      ${len === "dress" ? "" : `<path d="M${sx * 76},-286 l${sx * 32},0" stroke="${trim}" stroke-width="12" stroke-linecap="round"/>`}
      ${extra}
      <circle cx="${sx * 92}" cy="-258" r="19" fill="${hand}" stroke="${handShade}" stroke-width="2"/>
    </g>`;
  };
  // head
  const hy = -500;
  let hairSvg = "";
  if (!bald) hairSvg = `<path d="M-58,${hy - 4} C-58,${hy - 70} 58,${hy - 70} 58,${hy - 4} C40,${hy - 40} -40,${hy - 40} -58,${hy - 4} Z" fill="${hair}"/>`;
  else hairSvg = `<path d="M-58,${hy} q-6,-20 4,-34 M58,${hy} q6,-20 -4,-34" stroke="${hair}" stroke-width="10" fill="none" stroke-linecap="round"/><ellipse cx="-14" cy="${hy - 40}" rx="18" ry="8" fill="#fff" opacity="0.35"/>`;
  let face = "";
  if (age) face += `<path d="M-26,${hy - 34} q26,-8 52,0 M-22,${hy - 24} q22,-6 44,0" stroke="${shade}" stroke-width="2.6" fill="none"/><path d="M-40,${hy + 14} q6,10 0,18 M40,${hy + 14} q-6,10 0,18" stroke="${shade}" stroke-width="3" fill="none"/>`;
  face += `<ellipse cx="-32" cy="${hy + 12}" rx="11" ry="7" fill="${C.cheek}" opacity="0.55"/><ellipse cx="32" cy="${hy + 12}" rx="11" ry="7" fill="${C.cheek}" opacity="0.55"/>`;
  face += `<path d="M-2,${hy - 8} q10,20 -2,26 q-6,2 -10,-2" fill="${shade}" stroke="${shade}" stroke-width="3" stroke-linecap="round"/>`;
  const eyes = {
    N: `<path d="M-34,${hy - 24} q12,-6 24,-2 M10,${hy - 26} q12,-4 24,2" stroke="${hair === "#e8e2d8" ? "#9a9088" : "#3a2414"}" stroke-width="5" fill="none" stroke-linecap="round"/>
      <ellipse cx="-22" cy="${hy - 8}" rx="9" ry="8" fill="#fff"/><ellipse cx="22" cy="${hy - 8}" rx="9" ry="8" fill="#fff"/>
      <circle cx="-21" cy="${hy - 7}" r="5" fill="${C.ink}"/><circle cx="23" cy="${hy - 7}" r="5" fill="${C.ink}"/>
      <path d="M-12,${hy + 30} q12,6 24,0" stroke="#7a2a20" stroke-width="5" fill="none" stroke-linecap="round"/>`,
    S: `<path d="M-38,${hy - 34} q14,-12 28,-2 M10,${hy - 36} q14,-10 28,2" stroke="#3a2414" stroke-width="6" fill="none" stroke-linecap="round"/>
      <circle cx="-22" cy="${hy - 10}" r="14" fill="#fff" stroke="${C.ink}" stroke-width="3"/><circle cx="22" cy="${hy - 10}" r="14" fill="#fff" stroke="${C.ink}" stroke-width="3"/>
      <circle cx="-22" cy="${hy - 12}" r="4.5" fill="${C.ink}"/><circle cx="22" cy="${hy - 12}" r="4.5" fill="${C.ink}"/>
      <ellipse cx="0" cy="${hy + 34}" rx="13" ry="17" fill="#4a1810" stroke="${C.ink}" stroke-width="3"/>`,
    H: `<path d="M-36,${hy - 30} q12,-10 26,-4 M10,${hy - 34} q12,-6 26,4" stroke="#3a2414" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M-34,${hy - 6} q12,-14 24,0 M10,${hy - 6} q12,-14 24,0" stroke="${C.ink}" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path d="M-24,${hy + 22} Q0,${hy + 58} 24,${hy + 22} Z" fill="#5a1a12" stroke="${C.ink}" stroke-width="3"/><path d="M-16,${hy + 24} h32" stroke="#fff" stroke-width="5"/>`,
    G: `<path d="M-36,${hy - 22} l24,8 M36,${hy - 22} l-24,8" stroke="#3a2414" stroke-width="6" fill="none" stroke-linecap="round"/>
      <ellipse cx="-22" cy="${hy - 6}" rx="9" ry="7" fill="#fff"/><ellipse cx="22" cy="${hy - 6}" rx="9" ry="7" fill="#fff"/>
      <circle cx="-20" cy="${hy - 6}" r="5" fill="${C.ink}"/><circle cx="24" cy="${hy - 6}" r="5" fill="${C.ink}"/>
      <path d="M-14,${hy + 30} q16,-6 30,-2" stroke="#7a2a20" stroke-width="5" fill="none" stroke-linecap="round"/>`,
  };
  const faces = ["N", "S", "H", "G"].map((k) => `<g id="${id}-e${k}" opacity="${k === expr ? 1 : 0}">${eyes[k]}</g>`).join("")
    + `<g id="${id}-blink" opacity="0"><ellipse cx="-22" cy="${hy - 9}" rx="17" ry="16" fill="${skin}"/><ellipse cx="22" cy="${hy - 9}" rx="17" ry="16" fill="${skin}"/><path d="M-36,${hy - 6} q14,6 28,0 M8,${hy - 6} q14,6 28,0" stroke="${C.ink}" stroke-width="4" fill="none" stroke-linecap="round"/></g>`;
  REG.people.push(id);
  let stache = "";
  const mc = hair === "#e8e2d8" ? "#d8d2c8" : hair;
  if (moustache === "kaiser") stache = `<path d="M-4,${hy + 18} C-20,${hy + 10} -38,${hy + 14} -48,${hy - 8}" stroke="${mc}" stroke-width="11" fill="none" stroke-linecap="round"/><path d="M4,${hy + 18} C20,${hy + 10} 38,${hy + 14} 48,${hy - 8}" stroke="${mc}" stroke-width="11" fill="none" stroke-linecap="round"/>`;
  if (moustache === "walrus") stache = `<path d="M-40,${hy + 30} C-36,${hy + 6} -8,${hy + 8} 0,${hy + 16} C8,${hy + 8} 36,${hy + 6} 40,${hy + 30} C24,${hy + 22} 10,${hy + 26} 0,${hy + 24} C-10,${hy + 26} -24,${hy + 22} -40,${hy + 30} Z" fill="${mc}"/>`;
  if (moustache === "thin") stache = `<path d="M-22,${hy + 20} q22,-10 44,0" stroke="${mc}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
  if (moustache === "bushy") stache = `<path d="M-36,${hy + 26} C-30,${hy + 8} -6,${hy + 10} 0,${hy + 16} C6,${hy + 10} 30,${hy + 8} 36,${hy + 26} C20,${hy + 30} -20,${hy + 30} -36,${hy + 26} Z" fill="${mc}"/>`;
  if (chops) stache += `<path d="M-58,${hy - 10} C-62,${hy + 30} -50,${hy + 50} -30,${hy + 44} L-36,${hy + 10} Z M58,${hy - 10} C62,${hy + 30} 50,${hy + 50} 30,${hy + 44} L36,${hy + 10} Z" fill="${mc}"/>`;
  if (beard) stache += `<path d="M-50,${hy + 10} C-50,${hy + 80} 50,${hy + 80} 50,${hy + 10} C30,${hy + 46} -30,${hy + 46} -50,${hy + 10} Z" fill="${mc}"/>`;
  const specs = glasses ? `<circle cx="-22" cy="${hy - 8}" r="15" fill="none" stroke="#5a4a2a" stroke-width="3"/><circle cx="22" cy="${hy - 8}" r="15" fill="none" stroke="#5a4a2a" stroke-width="3"/><path d="M-7,${hy - 10} h14" stroke="#5a4a2a" stroke-width="3"/>` : "";
  let hatSvg = "";
  if (hat === "pickel") hatSvg = `<path d="M-64,${hy - 22} C-70,${hy - 110} 70,${hy - 110} 64,${hy - 22} Z" fill="${hatColor}"/>
    <path d="M-70,${hy - 22} Q0,${hy - 8} 70,${hy - 22} L74,${hy - 12} Q0,${hy + 4} -74,${hy - 12} Z" fill="#0e0d10"/>
    <path d="M-30,${hy - 70} Q0,${hy - 100} 30,${hy - 70} L22,${hy - 30} Q0,${hy - 20} -22,${hy - 30} Z" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="3"/>
    <path d="M-10,${hy - 70} l10,-12 l10,12 l-4,22 h-12 z" fill="${C.goldDark}" opacity="0.7"/>
    <path d="M-6,${hy - 98} L0,${hy - 150} L6,${hy - 98} Z" fill="${C.gold}" stroke="${C.goldDark}" stroke-width="2"/><rect x="-14" y="${hy - 104}" width="28" height="10" rx="3" fill="${C.gold}"/>
    <path d="M-30,${hy - 90} q-10,6 -14,16" stroke="#fff" stroke-width="5" opacity="0.35" fill="none"/>
    <path d="M-60,${hy - 14} Q-60,${hy + 40} -40,${hy + 44}" stroke="${C.gold}" stroke-width="4" fill="none"/>`;
  if (hat === "cap") hatSvg = `<path d="M-60,${hy - 34} Q0,${hy - 46} 60,${hy - 34} L60,${hy - 56} Q0,${hy - 70} -60,${hy - 56} Z" fill="${C.red}"/>
    <path d="M-62,${hy - 56} C-80,${hy - 96} 80,${hy - 96} 62,${hy - 56} Q0,${hy - 70} -62,${hy - 56} Z" fill="${hatColor}"/>
    <path d="M-56,${hy - 34} Q0,${hy - 20} 56,${hy - 34} Q30,${hy - 4} 0,${hy - 6} Q-30,${hy - 4} -56,${hy - 34} Z" fill="#0e0d10"/>
    <circle cx="0" cy="${hy - 46}" r="8" fill="#f2f2f2" stroke="${C.red}" stroke-width="3"/><circle cx="0" cy="${hy - 74}" r="6" fill="${C.gold}"/>`;
  if (hat === "bowler") hatSvg = `<path d="M-50,${hy - 36} C-50,${hy - 110} 50,${hy - 110} 50,${hy - 36} Z" fill="${hatColor}"/><path d="M-74,${hy - 34} Q0,${hy - 50} 74,${hy - 34} Q0,${hy - 20} -74,${hy - 34} Z" fill="${hatColor}"/><path d="M-48,${hy - 44} Q0,${hy - 54} 48,${hy - 44}" stroke="#5a4a3a" stroke-width="6" fill="none"/>`;
  if (hat === "top") hatSvg = `<rect x="-44" y="${hy - 150}" width="88" height="114" fill="${hatColor}"/><path d="M-76,${hy - 34} Q0,${hy - 50} 76,${hy - 34} Q0,${hy - 22} -76,${hy - 34} Z" fill="${hatColor}"/><rect x="-44" y="${hy - 62}" width="88" height="14" fill="#5a4a3a"/>`;
  if (hat === "flatcap") hatSvg = `<path d="M-60,${hy - 30} C-66,${hy - 80} 50,${hy - 90} 66,${hy - 44} Q86,${hy - 30} 70,${hy - 24} Q0,${hy - 18} -60,${hy - 30} Z" fill="${hatColor}"/>`;
  if (hat === "lady") hatSvg = `<ellipse cx="0" cy="${hy - 40}" rx="104" ry="24" fill="${hatColor}"/><path d="M-50,${hy - 44} C-50,${hy - 100} 50,${hy - 100} 50,${hy - 44} Z" fill="${hatColor}"/><circle cx="-30" cy="${hy - 62}" r="14" fill="#e86a8a"/><circle cx="-10" cy="${hy - 70}" r="12" fill="#f0c040"/><path d="M30,${hy - 66} q40,-50 70,-40 q-30,10 -60,46" fill="#f4f0e6"/>`;
  if (hat === "kidcap") hatSvg = `<path d="M-56,${hy - 30} C-60,${hy - 84} 56,${hy - 84} 56,${hy - 30} Z" fill="${hatColor}"/><path d="M0,${hy - 34} Q50,${hy - 40} 76,${hy - 26} Q40,${hy - 20} 0,${hy - 24} Z" fill="${hatColor}"/>`;
  if (hat === "fur") hatSvg = `<path d="M-62,${hy - 26} C-70,${hy - 112} 70,${hy - 112} 62,${hy - 26} Z" fill="${hatColor}"/>
    <path d="M-72,${hy - 22} Q0,${hy - 44} 72,${hy - 22} Q76,${hy - 4} 64,${hy - 4} Q0,${hy - 22} -64,${hy - 4} Q-76,${hy - 4} -72,${hy - 22} Z" fill="${fur || "#e8dcc4"}"/>
    ${[-50, -26, 0, 26, 50].map((x) => `<path d="M${x - 6},${hy - 24} q6,-10 12,0" stroke="#000" stroke-width="2" opacity="0.18" fill="none"/>`).join("")}
    <path d="M-36,${hy - 84} q10,-14 28,-14" stroke="#fff" stroke-width="5" opacity="0.25" fill="none"/>`;
  if (hat === "beanie") hatSvg = `<path d="M-60,${hy - 24} C-64,${hy - 104} 64,${hy - 104} 60,${hy - 24} Z" fill="${hatColor}"/>
    <rect x="-64" y="${hy - 34}" width="128" height="22" rx="8" fill="${fur || "#f4f0e6"}"/>
    <path d="M-40,${hy - 60} h80 M-48,${hy - 46} h96" stroke="${fur || "#f4f0e6"}" stroke-width="6" opacity="0.6"/>
    <circle cx="0" cy="${hy - 100}" r="20" fill="${fur || "#f4f0e6"}"/>`;
  if (hat === "bonnet") hatSvg = `<path d="M-70,${hy + 10} C-80,${hy - 90} 80,${hy - 90} 70,${hy + 10} C56,${hy - 46} -56,${hy - 46} -70,${hy + 10} Z" fill="${hatColor}"/>`;
  const head = `<g id="${id}-head">
    <rect x="-16" y="${hy + 30}" width="32" height="40" fill="${shade}"/>
    <circle cx="-56" cy="${hy}" r="12" fill="${shade}"/><circle cx="56" cy="${hy}" r="12" fill="${shade}"/>
    <circle cx="0" cy="${hy}" r="58" fill="${skin}"/>
    <path d="M30,${hy - 46} C60,${hy - 26} 62,${hy + 22} 40,${hy + 50} C54,${hy + 20} 52,${hy - 20} 30,${hy - 46} Z" fill="${shade}" opacity="0.45"/>
    <ellipse cx="-22" cy="${hy - 30}" rx="24" ry="15" fill="#ffffff" opacity="0.16"/>
    ${hairSvg}${face}${faces}${stache}${specs}${hatSvg}
  </g>`;
  const sc = kid ? 0.68 : 1;
  return `<g id="${id}" transform="scale(${sc})"><g id="${id}-body">
    <ellipse cx="0" cy="6" rx="${len === "dress" ? 150 : 110}" ry="16" fill="#140c08" opacity="0.28"/>
    ${legs}${sword}${arm(-1)}${torso}${collarSvg}${scarf ? `<path d="M-50,-446 Q0,-418 50,-446 L54,-420 Q0,-392 -54,-420 Z" fill="${scarf}"/><path d="M20,-424 l10,90 l26,-4 l-14,-90 z" fill="${scarf}"/><path d="M24,-360 h28 M22,-380 h28" stroke="#fff" stroke-width="4" opacity="0.4"/>` : ""}${arm(1)}${head}
  </g></g>`;
}

// Presets
export const SOLDIER = { coat: C.prussian, coatDark: C.prussianDark, trim: C.red, pants: "#1e2230", hat: "pickel", prop: "rifle", belt: C.black, buttons: C.gold };
export const VOIGT_CAPT = { coat: C.greycoat, coatDark: C.greycoatDark, trim: C.red, collar: C.red, pants: "#1e2230", hat: "cap", hatColor: C.prussianDark, len: "long", moustache: "bushy", hair: "#e8e2d8", age: 1, prop: "sword", buttonRows: 2, belt: null, gloves: true, skin: "#e9b892", shade: "#c78f6a" };
export const VOIGT_SHOE = { coat: "#c9bfa6", coatDark: "#8a7d62", trim: "#c9bfa6", collar: "#e8e0cc", pants: "#4a3a2e", hat: "none", moustache: "bushy", hair: "#e8e2d8", age: 1, apron: true, belt: null, buttons: "#8a7d62", skin: "#e9b892", shade: "#c78f6a" };
export const MAYOR = { coat: "#1f1d24", coatDark: "#0c0b10", trim: "#1f1d24", collar: "#f4f0e6", pants: "#2a2830", len: "frock", belly: 1.4, moustache: "walrus", chops: true, bald: true, hair: "#7a6a58", chain: true, belt: null, buttons: "#3a3a42", shirt: "#f4f0e6", tie: "#1a1a1a" };
export const TREASURER = { coat: "#4a4a3a", coatDark: "#2a2a20", trim: "#4a4a3a", collar: "#f4f0e6", pants: "#3a3a30", glasses: true, moustache: "thin", hair: "#2a1a10", belt: null, buttons: "#6a6a5a", shirt: "#f4f0e6", tie: "#6a2a2a" };
export const KAISER = { coat: C.prussian, coatDark: C.prussianDark, trim: C.red, collar: C.red, pants: "#1e2230", hat: "pickel", hatColor: "#c9c9d2", moustache: "kaiser", hair: "#4a3020", medals: true, sash: true, epaulettes: true, belt: null, prop: "sword", gloves: true };
export const GENDARME = { coat: "#3e5a3c", coatDark: "#24361f", trim: "#d0b050", collar: "#d0b050", pants: "#1e2230", hat: "pickel", moustache: "bushy", hair: "#3a2414", belt: C.black, buttons: C.gold };

// Random townsperson
export function townsperson(id, seed) {
  const r = rng(seed);
  const kind = r();
  const skin = pick(r, [C.skin, "#e8b58c", "#f3cfa8", "#d9a27a"]);
  const shade = "#c98f66";
  if (kind < 0.42) {
    return person(id, { len: "dress", coat: pick(r, ["#6a3a4a", "#3a5a6a", "#7a5a3a", "#4a3a6a", "#8a3a3a", "#3a5a3a"]), coatDark: "#2a1a1a", hat: pick(r, ["lady", "lady", "bonnet"]), hatColor: pick(r, ["#e9d7a8", "#2a2a2a", "#6a4a8a", "#c06a5a", "#f0e8d8"]), hair: pick(r, ["#5a3a22", "#2a1a10", "#a86a3a"]), skin, shade, expr: "N" });
  }
  if (kind < 0.85) {
    return person(id, { coat: pick(r, ["#4a4038", "#2e3440", "#5a4a3a", "#3a3a3a", "#6a5040"]), coatDark: "#1a1612", trim: "#3a3028", collar: "#f0ead8", pants: pick(r, ["#3a3430", "#2a2a30", "#4a4038"]), hat: pick(r, ["bowler", "top", "flatcap", "bowler"]), hatColor: pick(r, ["#1f1c1a", "#3a2e24", "#5a4a3a"]), moustache: pick(r, ["thin", "bushy", "walrus", "none", "kaiser"]), hair: pick(r, ["#5a3a22", "#2a1a10", "#e8e2d8", "#a86a3a"]), belt: null, buttons: "#2a2420", shirt: "#f0ead8", tie: pick(r, ["#6a2a2a", "#2a3a6a", null]), skin, shade, prop: r() < 0.2 ? "cane" : "none", len: r() < 0.3 ? "long" : "short", belly: r() < 0.3 ? 0.8 : 0 });
  }
  return person(id, { kid: true, coat: pick(r, ["#5a6a8a", "#7a4a3a", "#3a5a4a"]), coatDark: "#1a1a1a", trim: "#3a3028", collar: "#f0ead8", pants: "#3a3430", hat: "kidcap", hatColor: pick(r, ["#3a2e24", "#2a3a5a"]), hair: "#a86a3a", belt: null, buttons: "#2a2420", skin, shade });
}

// light beam from a window with floating dust (interiors)
export function beam(p, x0, y0, x1, y1, w0, w1, n = 14, seed = 5) {
  const r = rng(seed);
  let motes = "";
  for (let i = 0; i < n; i++) {
    const k = r(), x = x0 + (x1 - x0) * k + (r() - 0.5) * (w0 + (w1 - w0) * k) * 0.8, y = y0 + (y1 - y0) * k;
    const id = `${p}-du${seed}_${i}`; REG.dust.push(id);
    motes += `<circle id="${id}" cx="${f1(x)}" cy="${f1(y)}" r="${f1(2.5 + r() * 3.5)}" fill="#fff6d8" opacity="0.8"/>`;
  }
  const fid = `${p}-bm${seed}`; REG.flicker.push(fid);
  return `<g id="${fid}" style="mix-blend-mode:screen"><path d="M${x0 - w0 / 2},${y0} L${x0 + w0 / 2},${y0} L${x1 + w1 / 2},${y1} L${x1 - w1 / 2},${y1} Z" fill="url(#${p}-beam)"/></g>${motes}`;
}

// falling autumn leaves (outdoors)
export function leafSvg(id, seed) {
  const r = rng(seed);
  const c = pick(r, ["#d58a2c", "#e0a93a", "#b8562a", "#c97a2a", "#e8c15a"]);
  return `<g id="${id}"><path d="M0,-14 C12,-8 12,8 0,14 C-12,8 -12,-8 0,-14 Z" fill="${c}"/><path d="M0,-12 V12" stroke="#7a3a1a" stroke-width="2"/></g>`;
}

// pigeon pecking on the cobbles (head group bobs)
export function pigeon(id, x, y, s = 1, flip = false) {
  REG.pigeons.push(id);
  return `<g transform="translate(${x},${y}) scale(${flip ? -s : s},${s})"><g id="${id}">
    <ellipse cx="0" cy="4" rx="34" ry="7" fill="#000" opacity="0.2"/>
    <path d="M-34,-20 Q-50,-16 -58,-26 L-40,-30 Z" fill="#5a5f6e"/>
    <ellipse cx="-6" cy="-24" rx="34" ry="20" fill="#8a90a0"/><path d="M-30,-26 Q-6,-40 18,-28 Q-6,-20 -30,-26 Z" fill="#6a7080"/>
    <path d="M-6,-4 v8 M6,-4 v8" stroke="#d06a4a" stroke-width="4"/>
    <g id="${id}-hd"><circle cx="24" cy="-40" r="13" fill="#7a8090"/><path d="M16,-30 q10,8 18,0" stroke="#6aa080" stroke-width="5" fill="none"/><circle cx="28" cy="-43" r="2.6" fill="#1a1a1a"/><path d="M36,-40 l9,3 l-9,2 z" fill="#2a2a2a"/></g>
  </g></g>`;
}

// horse-drawn cab, facing right; wheels and legs carry ids
export function carriage(id) {
  const wheel = (k, x, r) => `<g transform="translate(${x},${-r})"><g id="${id}-wh${k}"><circle r="${r}" fill="none" stroke="#2a1a10" stroke-width="10"/>${Array.from({ length: 8 }, (_, i) => `<path d="M0,0 L${f1(Math.cos(i * Math.PI / 4) * r)},${f1(Math.sin(i * Math.PI / 4) * r)}" stroke="#4a2e1c" stroke-width="5"/>`).join("")}<circle r="10" fill="#c9a24a"/></g></g>`;
  const leg = (k, x) => `<g id="${id}-lg${k}"><path d="M${x},-150 L${x + 4},-60 L${x},-6" stroke="#6a3a1c" stroke-width="16" stroke-linecap="round" fill="none"/><rect x="${x - 10}" y="-12" width="22" height="12" fill="#1a1010"/></g>`;
  return `<g id="${id}">
    <ellipse cx="80" cy="4" rx="360" ry="18" fill="#000" opacity="0.2"/>
    <path d="M-60,-150 L170,-110" stroke="#3a2418" stroke-width="8"/>
    <!-- cab -->
    <path d="M-300,-120 L-300,-330 Q-300,-360 -270,-360 L-80,-360 Q-50,-360 -50,-330 L-50,-120 Z" fill="#2f4a3a" stroke="#1a2a20" stroke-width="6"/>
    <rect x="-270" y="-320" width="90" height="110" rx="8" fill="url(#${id.split("-")[0]}-glass)"/><rect x="-170" y="-320" width="90" height="110" rx="8" fill="url(#${id.split("-")[0]}-warmglass)"/>
    <path d="M-300,-180 H-50" stroke="#c9a24a" stroke-width="5"/>
    <rect x="-60" y="-250" width="80" height="20" fill="#2a1a10"/>
    <!-- coachman -->
    <g transform="translate(-10,-250) scale(0.36)"><path d="M-50,0 L-44,-160 L44,-160 L50,0 Z" fill="#3a3030"/><circle cy="-200" r="46" fill="#f0c39a"/><path d="M-12,-190 q12,8 24,0" stroke="#5a3a22" stroke-width="7" fill="none"/><circle cx="-14" cy="-206" r="5" fill="#1a1a1a"/><circle cx="14" cy="-206" r="5" fill="#1a1a1a"/><rect x="-36" y="-330" width="72" height="90" fill="#1a1818"/><path d="M-60,-240 h120" stroke="#1a1818" stroke-width="14"/><path d="M40,-120 L200,-60" stroke="#3a3030" stroke-width="22" stroke-linecap="round"/></g>
    ${wheel(0, -250, 70)}${wheel(1, -90, 60)}
    <!-- horse -->
    ${leg(0, 150)}${leg(1, 180)}
    <path d="M110,-170 Q100,-230 160,-240 L280,-240 Q330,-236 330,-180 Q330,-140 290,-140 L150,-140 Q110,-140 110,-170 Z" fill="#8a4a24"/>
    <path d="M300,-230 L340,-330 Q350,-350 372,-340 L410,-300 Q418,-284 400,-278 L360,-290 L330,-200 Z" fill="#8a4a24"/>
    <path d="M322,-300 L340,-330 L328,-250 Z" fill="#3a2010"/><circle cx="372" cy="-322" r="5" fill="#1a1010"/><path d="M356,-344 l8,-22 l8,20" fill="#8a4a24"/>
    <path d="M112,-190 Q80,-170 86,-110" stroke="#3a2010" stroke-width="14" fill="none" stroke-linecap="round"/>
    ${leg(2, 270)}${leg(3, 300)}
    <path d="M150,-230 Q220,-250 290,-230" stroke="#b06a3a" stroke-width="8" fill="none" opacity="0.6"/>
  </g>`;
}
