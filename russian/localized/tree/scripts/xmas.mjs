// Winter / Christmas pieces for "Riga vs Tallinn: who had the first Christmas tree?" on top of the Fake Captain art kit.
import { W, H, rng, f1, pick, C, REG, person, strokes } from "./art.mjs";

// Winter afternoon sky (art.mjs sky() reads these)
C.skyTop = "#4f73ad"; C.skyMid = "#a6bfdd"; C.skyLow = "#f6dcc0";

export const X = {
  lvRed: "#9e3039", lvWhite: "#f6f2ea",
  eeBlue: "#1f6fc8", eeBlack: "#16161a", eeWhite: "#f6f6f2",
  fir: "#2f6b3e", firDark: "#1f4a2c", firLight: "#4a8a4e",
  snow: "#f4f8fc", snowShade: "#cfdcea", snowBlue: "#b8cbe0",
  limestone: "#d9d2c0", limeDark: "#a89e88", slate: "#3b3f4a",
};

// ---------- snow ----------
export function snowGround(seed, y0, y1 = H) {
  return `<rect x="-60" y="${y0}" width="${W + 120}" height="${y1 - y0}" fill="${X.snow}"/>
    ${strokes(seed, 40, -40, y0 + 10, W + 40, y1, [X.snowShade, "#ffffff", "#e2ebf4"], 90, 320, 10, 34, 0.7)}
    <rect x="-60" y="${y0}" width="${W + 120}" height="16" fill="${X.snowShade}" opacity="0.6"/>`;
}
// rounded snow cap along a line (roof edge, ledge)
export function snowCap(x0, y0, x1, y1, th = 18, seed = 1) {
  const r = rng(seed);
  const n = Math.max(3, Math.round(Math.hypot(x1 - x0, y1 - y0) / 40));
  let s = `<path d="M${f1(x0)},${f1(y0)} L${f1(x1)},${f1(y1)} L${f1(x1)},${f1(y1 - th)} L${f1(x0)},${f1(y0 - th)} Z" fill="${X.snow}"/>`;
  for (let i = 0; i <= n; i++) {
    const k = i / n, x = x0 + (x1 - x0) * k, y = y0 + (y1 - y0) * k;
    s += `<ellipse cx="${f1(x)}" cy="${f1(y - th * 0.5)}" rx="${f1(26 + r() * 14)}" ry="${f1(th * 0.7)}" fill="${X.snow}"/>`;
    if (r() < 0.4) s += `<path d="M${f1(x)},${f1(y)} q4,${f1(10 + r() * 14)} 0,${f1(16 + r() * 10)}" stroke="#dfeaf6" stroke-width="7" stroke-linecap="round"/>`;
  }
  return s + `<path d="M${f1(x0)},${f1(y0 - th * 0.15)} L${f1(x1)},${f1(y1 - th * 0.15)}" stroke="${X.snowShade}" stroke-width="4" opacity="0.8"/>`;
}
// falling snow; returns svg + js (seek-safe, finite)
export function snowfall(p, n, seed, d, { big = 1, op = 0.95 } = {}) {
  const r = rng(seed);
  let svg = "", js = "";
  for (let i = 0; i < n; i++) {
    // already on screen at t=0: first fall from its spot to the bottom, then loop top-to-bottom
    const id = `${p}-sf${seed}_${i}`, x = r() * W, cy = r() * H, dur = 5 + r() * 4, rad = (3 + r() * 6) * big;
    svg += `<circle id="${id}" cx="${f1(x)}" cy="${f1(cy)}" r="${f1(rad)}" fill="#ffffff" opacity="${op}"/>`;
    const span = H + 80, first = dur * (H + 40 - cy) / span;
    const reps = Math.max(0, Math.ceil((d - first) / dur));
    js += `tl.fromTo("#${id}", { y: 0 }, { y: ${f1(H + 40 - cy)}, duration: ${f1(first)}, ease: "none" }, 0);`;
    if (first < d) js += `tl.fromTo("#${id}", { y: ${f1(-cy - 40)} }, { y: ${f1(H + 40 - cy)}, duration: ${f1(dur)}, ease: "none", repeat: ${reps}, immediateRender: false }, ${f1(first)});`;
    js += `tl.fromTo("#${id}", { x: -18 }, { x: 18, duration: ${f1(0.9 + r() * 0.8)}, ease: "sine.inOut", repeat: ${Math.ceil(d / 0.9)}, yoyo: true }, 0);`;
  }
  return { svg, js };
}

// ---------- fir trees ----------
export function fir(x, y, s = 1, seed = 1, snowy = true) {
  const r = rng(seed);
  let tiers = "";
  for (let k = 0; k < 4; k++) {
    const w = 190 - k * 38, ty = -60 - k * 95, h = 170;
    tiers += `<path d="M${-w},${ty} Q0,${ty + 26} ${w},${ty} L0,${ty - h} Z" fill="${k % 2 ? X.fir : X.firLight}"/><path d="M0,${ty - h} L${w},${ty} Q${w * 0.5},${ty + 14} 0,${ty + 14} Z" fill="${X.firDark}" opacity="0.55"/>`;
    if (snowy) tiers += `<path d="M${-w * 0.9},${ty - 6} Q${-w * 0.4},${ty - 30 - r() * 10} 0,${ty - 18} Q${w * 0.45},${ty - 34} ${w * 0.85},${ty - 8} Q${w * 0.4},${ty - 10} 0,${ty - 4} Q${-w * 0.4},${ty + 2} ${-w * 0.9},${ty - 6} Z" fill="${X.snow}"/>`;
  }
  return `<g transform="translate(${x},${y}) scale(${s})"><ellipse cx="0" cy="4" rx="170" ry="18" fill="#000" opacity="0.15"/><rect x="-20" y="-70" width="40" height="74" fill="#5a3d2b"/>${tiers}</g>`;
}
// decorated Christmas tree: ids id-orn (ornaments group), id-star, id-lt (lights, flicker), id-gar (garland)
export function xmasTree(id, x, y, s = 1, { deco = true, snowy = false, seed = 9 } = {}) {
  const r = rng(seed);
  let body = "", orn = "", lights = "";
  const tiers = 5;
  for (let k = 0; k < tiers; k++) {
    const w = 250 - k * 44, ty = -80 - k * 120, h = 210;
    body += `<path d="M${-w},${ty} Q${-w * 0.5},${ty + 30} 0,${ty + 16} Q${w * 0.5},${ty + 30} ${w},${ty} L0,${ty - h} Z" fill="${k % 2 ? X.fir : X.firLight}" stroke="${X.firDark}" stroke-width="5"/>`;
    body += `<path d="M0,${ty - h} L${w},${ty} Q${w * 0.5},${ty + 30} 0,${ty + 16} Z" fill="${X.firDark}" opacity="0.4"/>`;
    for (let j = 0; j < 4; j++) body += `<path d="M${f1(-w * 0.8 + j * w * 0.5)},${f1(ty + 6)} l${f1(12 + r() * 10)},${f1(-30 - r() * 20)}" stroke="${X.firDark}" stroke-width="4" opacity="0.5"/>`;
    if (snowy) body += `<path d="M${-w * 0.85},${ty - 4} Q0,${ty - 40} ${w * 0.85},${ty - 4} Q0,${ty - 8} ${-w * 0.85},${ty - 4} Z" fill="${X.snow}"/>`;
    if (deco) {
      const n = 4 - Math.floor(k / 2);
      for (let j = 0; j < n; j++) {
        const ox = -w * 0.7 + (j + 0.5) * (w * 1.4 / n) + (r() - 0.5) * 20, oy = ty - 10 - r() * 30;
        const c = pick(r, ["#d8302e", "#f2c14e", "#3a7ad8", "#e86a2a", "#c03aa0", "#f4f0e6"]);
        orn += `<g><path d="M${f1(ox)},${f1(oy - 32)} v14" stroke="#c9a24a" stroke-width="3"/><circle cx="${f1(ox)}" cy="${f1(oy)}" r="17" fill="${c}" stroke="#2a1a10" stroke-width="3"/><circle cx="${f1(ox - 6)}" cy="${f1(oy - 6)}" r="5" fill="#fff" opacity="0.7"/></g>`;
      }
      for (let j = 0; j < 7; j++) {
        const lx = -w * 0.85 + j * (w * 1.7 / 6), ly = ty - 60 - Math.sin((j / 6) * Math.PI) * 30 - 40;
        lights += `<circle cx="${f1(lx * 0.75)}" cy="${f1(ly)}" r="8" fill="${j % 2 ? "#fff2a8" : "#ffd26a"}"/><circle cx="${f1(lx * 0.75)}" cy="${f1(ly)}" r="20" fill="#fff2a8" opacity="0.35"/>`;
      }
    }
  }
  const top = -80 - (tiers - 1) * 120 - 210;
  const gar = deco ? [0, 1, 2, 3].map((k) => { const ty = -150 - k * 120, w = 220 - k * 44; return `<path d="M${-w * 0.8},${ty} Q0,${ty + 60} ${w * 0.8},${ty - 40}" stroke="#e8c44a" stroke-width="8" fill="none" stroke-dasharray="14 8" opacity="0.9"/>`; }).join("") : "";
  const star = deco ? `<g id="${id}-star"><path d="M0,${top - 70} l20,44 l48,4 l-36,32 l12,48 l-44,-26 l-44,26 l12,-48 l-36,-32 l48,-4 z" fill="#f6d04a" stroke="#a8781a" stroke-width="5"/><circle cx="0" cy="${top - 10}" r="70" fill="#fff6c0" opacity="0.35"/></g>` : "";
  if (deco) REG.flicker.push(`${id}-lt`);
  return `<g transform="translate(${x},${y}) scale(${s})"><g id="${id}">
    <ellipse cx="0" cy="6" rx="260" ry="26" fill="#000" opacity="0.2"/>
    <rect x="-30" y="-90" width="60" height="96" fill="#6a4228"/><rect x="-30" y="-90" width="20" height="96" fill="#000" opacity="0.15"/>
    ${body}
    <g id="${id}-gar">${gar}</g>
    <g id="${id}-lt">${lights}</g>
    <g id="${id}-orn">${orn}</g>
    ${star}
  </g></g>`;
}

// ---------- flags ----------
export function flag(id, x, y, s, country, { pole = 420 } = {}) {
  const st = country === "lv" ? [[X.lvRed, 0.4], [X.lvWhite, 0.2], [X.lvRed, 0.4]] : [[X.eeBlue, 1 / 3], [X.eeBlack, 1 / 3], [X.eeWhite, 1 / 3]];
  let yy = 0, bands = "";
  for (const [c, k] of st) { bands += `<rect x="0" y="${f1(yy * 130)}" width="220" height="${f1(k * 130 + 1)}" fill="${c}"/>`; yy += k; }
  return `<g transform="translate(${x},${y}) scale(${s})">
    <rect x="-6" y="-${pole}" width="12" height="${pole}" fill="#5a4a3a"/><circle cx="0" cy="-${pole + 8}" r="12" fill="#d8b14e"/>
    <g transform="translate(6,-${pole - 10})"><g id="${id}">${bands}<rect width="220" height="130" fill="url(#flagshade)" opacity="0.35"/></g></g>
  </g>`;
}
export const flagDefs = `<linearGradient id="flagshade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="0.3" stop-color="#fff" stop-opacity="0.35"/><stop offset="0.55" stop-color="#000" stop-opacity="0.3"/><stop offset="0.8" stop-color="#fff" stop-opacity="0.25"/><stop offset="1" stop-color="#000" stop-opacity="0.2"/></linearGradient>`;
export const flagJs = (id, d, k = 0) => `tl.fromTo("#${id}", { skewY: -7, scaleX: 0.94, svgOrigin: "0 65" }, { skewY: 7, scaleX: 1, svgOrigin: "0 65", duration: ${f1(0.55 + k * 0.1)}, ease: "sine.inOut", repeat: ${Math.ceil(d / 0.55)}, yoyo: true }, 0);`;

// ---------- Riga: House of the Blackheads (stepped gable, brick, clock) ----------
export function blackheads(p, x, base, s = 1) {
  const w = 560, h = 520;
  let steps = "";
  const lv = [[280, 0], [230, 110], [180, 210], [130, 300], [80, 380], [40, 440]];
  let d = `M${-w / 2},${-h}`;
  lv.forEach(([hw, up], i) => { const nx = lv[i + 1]; d += ` L${-hw},${-h - up}`; if (nx) d += ` L${-hw},${-h - nx[1]}`; });
  d += ` L0,${-h - 500}`;
  [...lv].reverse().forEach(([hw, up], i, a) => { const nx = a[i + 1]; d += ` L${hw},${-h - up}`; if (nx) d += ` L${nx[0]},${-h - up}`; });
  d += " Z";
  steps = `<path d="${d}" fill="url(#${p}-brick)" stroke="${C.stone}" stroke-width="8"/>`;
  let snow = "";
  lv.forEach(([hw, up], i) => { const nx = lv[i + 1]; if (nx) snow += `<rect x="${-hw - 6}" y="${-h - nx[1] - 12}" width="${hw - nx[0] + 10}" height="16" rx="8" fill="${X.snow}"/><rect x="${nx[0] - 4}" y="${-h - nx[1] - 12}" width="${hw - nx[0] + 10}" height="16" rx="8" fill="${X.snow}"/>`; });
  let win = "";
  for (let row = 0; row < 3; row++) for (let c = 0; c < 5; c++) {
    if (row === 0 && c === 2) continue;
    const cx = -w / 2 + 70 + c * ((w - 140) / 4), y = -h + 50 + row * 160;
    win += `<rect x="${f1(cx - 30)}" y="${y}" width="60" height="110" fill="${C.stone}"/><rect x="${f1(cx - 22)}" y="${y + 8}" width="44" height="94" fill="url(#${p}-${row === 2 && c % 2 ? "warmglass" : "glass"})"/><path d="M${f1(cx)},${y + 8} v94 M${f1(cx - 22)},${y + 50} h44" stroke="${C.stone}" stroke-width="4"/><rect x="${f1(cx - 36)}" y="${y + 108}" width="72" height="10" fill="${X.snow}"/>`;
  }
  let statues = "";
  [-170, -60, 60, 170].forEach((sx) => { statues += `<g transform="translate(${sx},${-h - 60})"><path d="M-22,40 L-22,-30 Q0,-56 22,-30 L22,40 Z" fill="#7a6a58"/><circle cx="0" cy="-8" r="12" fill="#cfc6b4"/><path d="M-12,8 h24 v30 h-24 z" fill="#cfc6b4"/></g>`; });
  return `<g transform="translate(${x},${base}) scale(${s})">
    <ellipse cx="0" cy="6" rx="${w / 2 + 50}" ry="20" fill="#000" opacity="0.2"/>
    ${steps}${statues}
    <rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="url(#${p}-brick)"/>
    <rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="url(#${p}-wallLight)"/>
    ${[0, 1, 2].map((k) => `<rect x="${-w / 2 - 8}" y="${-h + 160 * k - 8}" width="${w + 16}" height="14" fill="${C.stone}"/>`).join("")}
    ${win}
    <g transform="translate(0,${-h - 230})"><circle r="56" fill="${C.goldDark}"/><circle r="46" fill="#1d3a6a"/>${Array.from({ length: 12 }, (_, i) => `<rect x="-2.5" y="-42" width="5" height="10" fill="${C.gold}" transform="rotate(${i * 30})"/>`).join("")}<g id="${p}-bhM"><rect x="-3" y="-38" width="6" height="40" rx="3" fill="${C.gold}"/></g><rect x="-4" y="-24" width="8" height="26" rx="4" fill="${C.gold}" transform="rotate(120)"/></g>
    <path d="M-80,0 V-170 Q0,-250 80,-170 V0 Z" fill="${C.stone}"/><path d="M-60,0 V-166 Q0,-226 60,-166 V0 Z" fill="#3a2418"/><path d="M0,0 V-200" stroke="#24150d" stroke-width="5"/>
    <rect x="-140" y="-14" width="280" height="14" fill="#cdb895"/>
    ${snow}
    <path d="M-20,${-h - 500} L0,${-h - 560} L20,${-h - 500} Z" fill="${C.gold}"/>
  </g>`;
}

// ---------- Tallinn: Town Hall (grey limestone, arcade, battlements, slender spire with Old Thomas) ----------
export function tallinnHall(p, x, base, s = 1) {
  const w = 760, h = 470;
  let arc = "";
  for (let i = 0; i < 6; i++) { const ax = -w / 2 + 70 + i * ((w - 140) / 5); arc += `<path d="M${f1(ax - 44)},0 V-110 Q${f1(ax)},-190 ${f1(ax + 44)},-110 V0 Z" fill="#2e2a26"/><path d="M${f1(ax - 44)},-110 Q${f1(ax)},-190 ${f1(ax + 44)},-110" stroke="${X.limeDark}" stroke-width="8" fill="none"/>`; }
  let win = "";
  for (let i = 0; i < 6; i++) { const ax = -w / 2 + 70 + i * ((w - 140) / 5); win += `<path d="M${f1(ax - 30)},-260 V-360 Q${f1(ax)},-410 ${f1(ax + 30)},-360 V-260 Z" fill="url(#${p}-${i === 2 ? "warmglass" : "glass"})" stroke="${X.limeDark}" stroke-width="6"/><path d="M${f1(ax)},-400 V-260" stroke="${X.limeDark}" stroke-width="4"/><rect x="${f1(ax - 38)}" y="-262" width="76" height="12" fill="${X.snow}"/>`; }
  let bat = "";
  for (let i = 0; i < 14; i++) bat += `<rect x="${-w / 2 + i * (w / 14) + 4}" y="${-h - 40}" width="${w / 14 - 18}" height="44" fill="${X.limestone}" stroke="${X.limeDark}" stroke-width="3"/><rect x="${-w / 2 + i * (w / 14) + 2}" y="${-h - 52}" width="${w / 14 - 14}" height="14" rx="6" fill="${X.snow}"/>`;
  const tx = 250;
  const tower = `<g transform="translate(${tx},0)">
    <rect x="-56" y="${-h - 380}" width="112" height="${h + 380}" fill="${X.limestone}"/><rect x="-56" y="${-h - 380}" width="30" height="${h + 380}" fill="#000" opacity="0.08"/>
    ${[0, 1, 2].map((k) => `<path d="M-20,${-h - 120 - k * 90} V${-h - 170 - k * 90} Q0,${-h - 196 - k * 90} 20,${-h - 170 - k * 90} V${-h - 120 - k * 90} Z" fill="#2e2a26"/>`).join("")}
    <path d="M-74,${-h - 380} H74 L60,${-h - 420} H-60 Z" fill="${X.slate}"/>
    <rect x="-46" y="${-h - 500}" width="92" height="80" fill="${X.limestone}" stroke="${X.limeDark}" stroke-width="4"/>
    ${[-26, 0, 26].map((ax) => `<path d="M${ax - 8},${-h - 440} V${-h - 474} Q${ax},${-h - 486} ${ax + 8},${-h - 474} V${-h - 440} Z" fill="#2e2a26"/>`).join("")}
    <path d="M-56,${-h - 500} H56 L40,${-h - 540} H-40 Z" fill="${X.slate}"/>
    <rect x="-30" y="${-h - 600}" width="60" height="60" fill="${X.limestone}" stroke="${X.limeDark}" stroke-width="4"/>
    <path d="M-40,${-h - 600} L0,${-h - 800} L40,${-h - 600} Z" fill="${X.slate}"/><path d="M0,${-h - 800} L40,${-h - 600} L14,${-h - 600} Z" fill="#000" opacity="0.2"/>
    <path d="M0,${-h - 800} V${-h - 840}" stroke="${C.goldDark}" stroke-width="5"/>
    <g transform="translate(0,${-h - 860})"><g id="${p}-thomas"><path d="M-4,22 L-4,-10 L4,-10 L4,22 Z M-12,-4 h24 M0,-10 v-10 M8,-24 l18,-14 M-4,-18 l-6,-14 l10,0 z" stroke="${C.ink}" stroke-width="4" fill="${C.ink}"/><circle cx="0" cy="-26" r="5" fill="${C.ink}"/><path d="M8,-6 l20,-6 v14 z" fill="${C.ink}"/></g></g>
    ${[-h - 382, -h - 502, -h - 602].map((yy, k) => `<rect x="${-62 + k * 12}" y="${yy - 12}" width="${124 - k * 24}" height="14" rx="7" fill="${X.snow}"/>`).join("")}
  </g>`;
  return `<g transform="translate(${x},${base}) scale(${s})">
    <ellipse cx="0" cy="6" rx="${w / 2 + 60}" ry="22" fill="#000" opacity="0.2"/>
    <path d="M${-w / 2 - 10},${-h - 30} L${-w / 2 + 60},${-h - 190} L${w / 2 - 60},${-h - 190} L${w / 2 + 10},${-h - 30} Z" fill="${X.slate}"/>
    ${snowCap(-w / 2 + 50, -h - 180, w / 2 - 50, -h - 180, 26, 41)}
    <rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${X.limestone}"/>
    ${strokes(77, 30, -w / 2, -h, w / 2, 0, ["#cbc3ae", "#e4ddcc", "#bfb59c"], 30, 90, 10, 24, 0.6)}
    <rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="url(#${p}-wallLight)"/>
    ${bat}${arc}${win}
    <rect x="${-w / 2 - 8}" y="-212" width="${w + 16}" height="14" fill="${X.limeDark}"/>
    ${tower}
  </g>`;
}

// ---------- snowy old-town house (wraps the kit's townhouse) ----------
export function snowRoof(x, base, w, h, roof = "gable", seed = 3) {
  if (roof === "gable") return `<g transform="translate(${x},${base})">${snowCap(-14, -h - 18, w / 2, -h - 18 - w * 0.42, 22, seed)}${snowCap(w / 2, -h - 18 - w * 0.42, w + 14, -h - 18, 22, seed + 1)}</g>`;
  return `<g transform="translate(${x},${base})">${snowCap(-6, -h - 70, w + 6, -h - 70, 24, seed)}</g>`;
}

// ---------- billboard ----------
export function billboard(id, x, y, s = 1) {
  const bw = 820, bh = 520;
  return `<g transform="translate(${x},${y}) scale(${s})">
    <rect x="-300" y="-40" width="26" height="560" fill="#4a4e58"/><rect x="274" y="-40" width="26" height="560" fill="#4a4e58"/>
    <path d="M-300,200 L300,420 M300,200 L-300,420" stroke="#4a4e58" stroke-width="10"/>
    <rect x="${-bw / 2 - 20}" y="${-bh - 30}" width="${bw + 40}" height="${bh + 40}" fill="#3a3e48"/>
    <rect x="${-bw / 2}" y="${-bh - 10}" width="${bw}" height="${bh}" fill="#e8e2d4"/>
    ${[-260, 0, 260].map((lx) => `<g transform="translate(${lx},${-bh - 40})"><path d="M0,0 v-30 h-30" stroke="#3a3e48" stroke-width="8" fill="none"/><path d="M-54,-40 h50 l-10,22 h-30 z" fill="#3a3e48"/><path d="M-50,-18 L-110,220 L60,220 L-14,-18 Z" fill="#fff4c0" opacity="0.18"/></g>`).join("")}
    ${snowCap(-bw / 2 - 20, -bh - 30, bw / 2 + 20, -bh - 30, 22, 61)}
    <g id="${id}-poster"></g>
  </g>`;
}

// ---------- props ----------
export function giftBox(id, x, y, s = 1) {
  return `<g transform="translate(${x},${y}) scale(${s})">
    <ellipse cx="0" cy="6" rx="130" ry="16" fill="#000" opacity="0.2"/>
    <rect x="-110" y="-170" width="220" height="170" fill="#c4242e" stroke="#7a1218" stroke-width="6"/>
    <rect x="-18" y="-170" width="36" height="170" fill="#f2c14e"/>
    <g id="${id}-lid"><rect x="-124" y="-214" width="248" height="50" fill="#d8303a" stroke="#7a1218" stroke-width="6"/><rect x="-18" y="-214" width="36" height="50" fill="#f2c14e"/>
      <path d="M0,-214 C-60,-290 -110,-230 -10,-214 M0,-214 C60,-290 110,-230 10,-214" stroke="#f2c14e" stroke-width="16" fill="none" stroke-linecap="round"/></g>
  </g>`;
}
export function podium(x, y, s = 1) {
  return `<g transform="translate(${x},${y}) scale(${s})">
    <path d="M-170,0 L-140,-330 L140,-330 L170,0 Z" fill="#5a3820" stroke="#2a1a10" stroke-width="6"/>
    <rect x="-190" y="-360" width="380" height="40" fill="#7a5032" stroke="#2a1a10" stroke-width="6"/>
    <g transform="translate(0,-200)"><rect x="-110" y="-60" width="220" height="104" fill="${X.lvRed}"/><rect x="-110" y="-18" width="220" height="20" fill="${X.lvWhite}"/></g>
    ${[-60, 0, 60].map((mx, k) => `<g transform="translate(${mx},-360) rotate(${(k - 1) * 14})"><rect x="-4" y="-110" width="8" height="110" fill="#2a2a30"/><rect x="-16" y="-160" width="32" height="56" rx="14" fill="#2a2a30"/><rect x="-18" y="-130" width="36" height="16" fill="${["#e8403a", "#3a8ae8", "#f2c14e"][k]}"/></g>`).join("")}
  </g>`;
}
export function camera(id, x, y, s = 1) {
  return `<g transform="translate(${x},${y}) scale(${s})">
    <path d="M-10,0 L-60,160 M10,0 L60,160 M0,0 L0,170" stroke="#2a2a30" stroke-width="8"/>
    <rect x="-80" y="-80" width="140" height="80" rx="10" fill="#2a2a30"/><rect x="60" y="-64" width="40" height="48" rx="6" fill="#4a4a54"/><circle cx="100" cy="-40" r="20" fill="#7aa0d8" stroke="#1a1a20" stroke-width="5"/>
    <g id="${id}-fl" opacity="0"><circle cx="-40" cy="-100" r="70" fill="#ffffff" opacity="0.9"/><path d="M-40,-200 L-28,-112 L60,-100 L-28,-88 L-40,0 L-52,-88 L-140,-100 L-52,-112 Z" fill="#fff"/></g>
  </g>`;
}

// ---------- people ----------
export const RIGA_MERCH = { coat: "#8a2632", coatDark: "#561620", trim: "#e8c44a", collar: "#e8dcc4", pants: "#2a1e18", len: "long", hat: "fur", hatColor: "#8a2632", fur: "#5a3a22", moustache: "walrus", beard: true, hair: "#a86a3a", chain: true, belt: "#3a2418", buttons: "#e8c44a", belly: 0.9 };
export const TALLINN_MERCH = { coat: "#24508e", coatDark: "#14305a", trim: "#e8c44a", collar: "#e8dcc4", pants: "#1e1e24", len: "long", hat: "fur", hatColor: "#24508e", fur: "#2a2a2a", moustache: "kaiser", beard: true, hair: "#3a2414", chain: true, belt: "#1a1a1a", buttons: "#e8c44a", belly: 0.9 };
// 2010 mayors: modern suits (generic cartoon officials, no likeness)
export const RIGA_MAYOR = { coat: "#2a2e3a", coatDark: "#14161e", trim: "#2a2e3a", collar: "#f4f0e6", pants: "#2a2e3a", len: "short", hair: "#2a1a10", belt: null, buttons: "#14161e", shirt: "#f4f0e6", tie: X.lvRed, scarf: null };
export const TALLINN_MAYOR = { coat: "#3a3a40", coatDark: "#1e1e24", trim: "#3a3a40", collar: "#f4f0e6", pants: "#3a3a40", len: "short", bald: true, hair: "#8a8a8a", glasses: true, belly: 1.1, belt: null, buttons: "#1e1e24", shirt: "#f4f0e6", tie: X.eeBlue };
export function medievalFolk(id, seed) {
  const r = rng(seed);
  const skin = pick(r, [C.skin, "#e8b58c", "#f3cfa8", "#d9a27a"]);
  if (r() < 0.45) return person(id, { len: "dress", coat: pick(r, ["#6a3a4a", "#3a5a6a", "#7a5a3a", "#4a3a6a", "#8a3a3a"]), coatDark: "#2a1a1a", hat: "bonnet", hatColor: pick(r, ["#f0e8d8", "#e9d7a8", "#c06a5a"]), hair: pick(r, ["#5a3a22", "#a86a3a"]), skin, shade: "#c98f66", scarf: pick(r, ["#c4242e", "#e8c44a", null]) });
  return person(id, { coat: pick(r, ["#5a4a3a", "#4a5a3a", "#6a3a2a", "#3a4a5a"]), coatDark: "#1a1612", trim: "#3a3028", collar: "#e8dcc4", pants: pick(r, ["#3a3430", "#4a4038"]), len: "long", hat: pick(r, ["fur", "flatcap", "fur"]), hatColor: pick(r, ["#5a3a22", "#3a2e24", "#6a2a2a"]), fur: "#d8ccb4", moustache: pick(r, ["bushy", "walrus", "none"]), beard: r() < 0.4, hair: pick(r, ["#5a3a22", "#2a1a10", "#a86a3a"]), belt: "#3a2418", buttons: "#2a2420", skin, shade: "#c98f66" });
}
export function modernFolk(id, seed) {
  const r = rng(seed);
  const skin = pick(r, [C.skin, "#e8b58c", "#f3cfa8", "#d9a27a", "#b9805a"]);
  const coat = pick(r, ["#c4242e", "#2a5a9a", "#3a6a3a", "#e8a030", "#6a3a7a", "#2a2a30", "#9a5a2a"]);
  return person(id, { coat, coatDark: "#1a1a1e", trim: coat, collar: coat, pants: pick(r, ["#2a3a5a", "#2a2a30", "#4a4038"]), len: r() < 0.5 ? "long" : "short", hat: pick(r, ["beanie", "beanie", "fur", "none"]), hatColor: pick(r, ["#e8403a", "#3a8ae8", "#f2c14e", "#4ab84a", "#f4f0e6", "#2a2a30"]), fur: "#f4f0e6", hair: pick(r, ["#5a3a22", "#2a1a10", "#e8c070", "#a86a3a"]), belt: null, buttons: "#1a1a1e", scarf: pick(r, ["#f2c14e", "#e8403a", "#f4f0e6", "#3a8ae8"]), skin, shade: "#c98f66", kid: r() < 0.15, gloves: r() < 0.3 });
}
