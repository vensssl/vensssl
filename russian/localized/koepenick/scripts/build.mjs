// Generates index.html and compositions/*.html for "The Fake Captain" (Köpenick, 1906), 1080x1920.
// Same pipeline as meat-rain, in a clean animated-cartoon look: SVG scenes + GSAP, a living background in every shot, ElevenLabs narration with word timings, pop captions.
// Run: node scripts/build.mjs
import fs from "node:fs";
import path from "node:path";
import {
  W, H, rng, f1, pick, C, artDefs, sky, skyJs, cobbles, tree, lamp, sentryBox, townhouse, rathaus, wallInterior, windowIn, portrait,
  coin, banknote, cashbox, person, townsperson, REG, resetReg, beam, leafSvg, pigeon, carriage, SOLDIER, VOIGT_CAPT, VOIGT_SHOE, MAYOR, TREASURER, KAISER, GENDARME, strokes,
} from "./art.mjs";

const OUT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const VO_OFFSET = 0.3;
const r2 = (n) => Math.round(n * 100) / 100;

// ---------- words (ElevenLabs alignment, take 1) ----------
const words = JSON.parse(fs.readFileSync(path.join(OUT, "assets/words.json"), "utf8")).map((w) => ({ ...w, start: r2(w.start + VO_OFFSET), end: r2(w.end + VO_OFFSET) }));
const norm = (s) => s.toLowerCase().replace(/[^a-z0-9öü-]/g, "");
function at(text, n = 0) {
  const hits = words.filter((w) => norm(w.text) === norm(text));
  if (!hits[n]) throw new Error("word not found: " + text + " #" + n);
  return hits[n].start;
}

// Scene cuts land just before the word that needs the new picture.
const CUTS = [0, 4.95, 7.5, 12.85, 18.1, 20.2, 23.6, 27.25, 31.5, 35.85, 41.6];
const DUR = CUTS[CUTS.length - 1];
const sceneDur = (i) => r2(CUTS[i + 1] - CUTS[i]);
const loc = (i, abs) => r2(abs - CUTS[i]);

// ---------- shared defs / overlay / wrapper ----------
function defs(p) {
  return `<defs>${artDefs(p)}
    <filter id="${p}-paint" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="2" seed="7" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G"/>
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
    <radialGradient id="${p}-vig" cx="0.5" cy="0.48" r="0.75">
      <stop offset="0.65" stop-color="#140a1e" stop-opacity="0"/><stop offset="1" stop-color="#140a1e" stop-opacity="0.32"/>
    </radialGradient>
  </defs>`;
}
function overlay(p) {
  return `<rect width="${W}" height="${H}" fill="url(#${p}-vig)"/>`;
}
const TEXT_CSS = `
    .tx { font-family: "Archivo Black", "RuBlack", sans-serif; color: ${C.cream}; -webkit-text-stroke: 9px ${C.ink}; paint-order: stroke fill; text-shadow: 0 8px 0 rgba(36,22,15,0.55); line-height: 0.95; text-align: center; }
    .card { position: absolute; background: ${C.paper}; border: 8px solid ${C.ink}; border-radius: 18px; box-shadow: 0 14px 0 rgba(36,22,15,0.5); font-family: "Archivo Black", "RuBlack", sans-serif; color: ${C.ink}; }
    .stamp { position: absolute; font-family: "Archivo Black", "RuBlack", sans-serif; color: #c4242e; border: 10px solid #c4242e; border-radius: 14px; padding: 6px 26px; text-align: center; background: rgba(255,243,220,0.85); }`;
function scene(id, dur, svgBody, extraHtml, script, css = "") {
  script += ambient(id, dur);
  resetReg();
  return `<template>
  <style>
    #root { position: absolute; inset: 0; overflow: hidden; background: #3a2a22; }
    #${id}-cam { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; }
    #${id}-cam svg { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; }
    ${TEXT_CSS}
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

// ---------- motion helpers (all finite, seek-safe) ----------
// place a character: outer group positions + scales, inner "-mv" group is what moves.
const place = (id, x, y, s, inner) => `<g transform="translate(${x},${y}) scale(${s})"><g id="${id}-mv">${inner}</g></g>`;
// march / walk: alternate leg lifts, body bob, arm swing over [t0, t1)
function walk(id, t0, t1, { step = 0.3, lift = 18, arms = true, armsL = true } = {}) {
  const n = Math.max(1, Math.floor((t1 - t0) / step));
  const end = r2(t0 + n * step);
  const ir = t0 <= 0 ? "" : ", immediateRender: false";
  let s = `tl.fromTo("#${id}-lL", { y: 0 }, { y: ${-lift}, duration: ${step}, ease: "sine.inOut", repeat: ${n - 1}, yoyo: true${ir} }, ${r2(t0)});`;
  s += `tl.fromTo("#${id}-lR", { y: ${-lift} }, { y: 0, duration: ${step}, ease: "sine.inOut", repeat: ${n - 1}, yoyo: true${ir} }, ${r2(t0)});`;
  s += `tl.fromTo("#${id}-body", { y: 0 }, { y: -7, duration: ${r2(step / 2)}, ease: "sine.inOut", repeat: ${2 * n - 1}, yoyo: true${ir} }, ${r2(t0)});`;
  if (arms) s += `tl.fromTo("#${id}-aR", { rotation: -9, svgOrigin: "60 -416" }, { rotation: 9, svgOrigin: "60 -416", duration: ${step}, ease: "sine.inOut", repeat: ${n - 1}, yoyo: true${ir} }, ${r2(t0)});`;
  if (armsL) s += `tl.fromTo("#${id}-aL", { rotation: -9, svgOrigin: "-60 -416" }, { rotation: 9, svgOrigin: "-60 -416", duration: ${step}, ease: "sine.inOut", repeat: ${n - 1}, yoyo: true${ir} }, ${r2(t0)});`;
  s += `tl.to(["#${id}-lL", "#${id}-lR", "#${id}-body"], { y: 0, duration: 0.12, ease: "power2.out" }, ${end});`;
  return s;
}
// idle: breathing + slow head tilt, never fully still
function idle(id, t0, t1, ph = 0) {
  const n = Math.max(1, Math.floor((t1 - t0) / 1.1));
  const ir = t0 <= 0 ? "" : ", immediateRender: false";
  return `tl.fromTo("#${id}-body", { scaleY: 1, svgOrigin: "0 0" }, { scaleY: 1.014, svgOrigin: "0 0", duration: 0.55, ease: "sine.inOut", repeat: ${2 * n - 1}, yoyo: true${ir} }, ${r2(t0 + ph * 0.2)});
    tl.fromTo("#${id}-head", { rotation: ${-2 - ph}, svgOrigin: "0 -440" }, { rotation: ${2 + ph}, svgOrigin: "0 -440", duration: 1.1, ease: "sine.inOut", repeat: ${n - 1}, yoyo: true${ir} }, ${r2(t0)});`;
}
const face = (id, k, t) => ["N", "S", "H", "G"].map((e) => `tl.set("#${id}-e${e}", { opacity: ${e === k ? 1 : 0} }, ${r2(t)});`).join("");
const move = (id, t, dur, x, y = 0, ease = "none") => `tl.to("#${id}-mv", { x: ${f1(x)}, y: ${f1(y)}, duration: ${r2(dur)}, ease: "${ease}" }, ${r2(t)});`;
const startAt = (id, x, y = 0) => `tl.set("#${id}-mv", { x: ${f1(x)}, y: ${f1(y)} }, 0);`;
const armTo = (id, side, rot, t, dur = 0.25, ease = "back.out(2)") => `tl.to("#${id}-a${side}", { rotation: ${rot}, svgOrigin: "${side === "R" ? 60 : -60} -416", duration: ${dur}, ease: "${ease}" }, ${r2(t)});`;
const pop = (sel, t, from = 0.3) => `tl.fromTo("${sel}", { opacity: 0, scale: ${from} }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)" }, ${r2(t)});`;
const camDrift = (p, dur, s0, s1, ox = "50%", oy = "55%", x0 = 0, x1 = 0) => `tl.fromTo("#${p}-cam", { scale: ${s0}, x: ${x0}, transformOrigin: "${ox} ${oy}" }, { scale: ${s1}, x: ${x1}, duration: ${dur}, ease: "sine.inOut" }, 0);`;

// ---------- the background never stands still ----------
function ambient(p, d) {
  let s = "";
  REG.peek.forEach((id, i) => { const per = r2(0.55 + (i % 5) * 0.14); s += `tl.fromTo("#${id}", { x: 0, y: 0 }, { x: ${i % 2 ? 5 : -5}, y: -8, duration: ${per}, ease: "sine.inOut", repeat: ${Math.ceil(d / per)}, yoyo: true }, ${r2((i % 7) * 0.09)});`; });
  REG.smoke.forEach((id, j) => { for (let k = 0; k < 4; k++) s += `tl.fromTo("#${id}-${k}", { x: 0, y: 0, scale: 0.4, opacity: 0.8 }, { x: ${40 + (j % 3) * 10}, y: -200, scale: 1.9, opacity: 0, duration: 2.4, ease: "sine.out", repeat: ${Math.ceil(d / 2.4) + 1} }, ${r2(k * 0.6 - 0.0)});`; });
  REG.trees.forEach((id, i) => { s += `tl.fromTo("#${id}", { rotation: -1.6, svgOrigin: "0 -260" }, { rotation: 1.6, svgOrigin: "0 -260", duration: ${r2(1.3 + i * 0.2)}, ease: "sine.inOut", repeat: ${Math.ceil(d / 1.3)}, yoyo: true }, 0);`; });
  REG.people.forEach((id, i) => {
    const per = 2.4 + (i % 5) * 0.45;
    for (let t = 0.35 + (i % 7) * 0.31; t < d - 0.1; t += per) s += `tl.set("#${id}-blink", { opacity: 1 }, ${r2(t)}); tl.set("#${id}-blink", { opacity: 0 }, ${r2(t + 0.1)});`;
  });
  REG.dust.forEach((id, i) => { const per = r2(1.6 + (i % 4) * 0.35); s += `tl.fromTo("#${id}", { x: 0, y: 0, opacity: 0.25 }, { x: ${i % 2 ? 26 : -26}, y: -50, opacity: 0.9, duration: ${per}, ease: "sine.inOut", repeat: ${Math.ceil(d / per)}, yoyo: true }, ${r2((i % 5) * 0.13)});`; });
  REG.flicker.forEach((id) => { s += `tl.fromTo("#${id}", { opacity: 0.75 }, { opacity: 1, duration: 0.9, ease: "sine.inOut", repeat: ${Math.ceil(d / 0.9)}, yoyo: true }, 0);`; });
  REG.pigeons.forEach((id, i) => {
    s += `tl.fromTo("#${id}-hd", { rotation: 0, svgOrigin: "18 -34" }, { rotation: 38, svgOrigin: "18 -34", duration: 0.12, ease: "power2.in", repeat: ${Math.ceil(d / 0.5) * 2}, yoyo: true, repeatDelay: 0.26 }, ${r2(i * 0.17)});`;
    s += `tl.fromTo("#${id}", { x: 0 }, { x: ${i % 2 ? 30 : -30}, duration: ${r2(d / 2)}, ease: "steps(6)", repeat: 1, yoyo: true }, 0);`;
  });
  return s;
}
// depth: far layers drift and scale less than the camera
const parallax = (p, d, k = 1) => `tl.fromTo("#${p}-L0", { x: 0, scale: 1, svgOrigin: "540 900" }, { x: ${-30 * k}, scale: 0.95, svgOrigin: "540 900", duration: ${d}, ease: "sine.inOut" }, 0);
  tl.fromTo("#${p}-L1", { x: 0, scale: 1, svgOrigin: "540 1300" }, { x: ${-14 * k}, scale: 0.975, svgOrigin: "540 1300", duration: ${d}, ease: "sine.inOut" }, 0);`;
// falling leaves in front of everything
function leaves(p, n, seed, d) {
  const r = rng(seed);
  let svg = "", js = "";
  for (let i = 0; i < n; i++) {
    const id = `${p}-lf${i}`, x = r() * W, y0 = -60 - r() * 300, dur = 3.6 + r() * 2.4, t0 = r2(r() * Math.max(0.1, d - 2));
    svg += `<g transform="translate(${f1(x)},${f1(y0)}) scale(${f1(1 + r() * 0.8)})">${leafSvg(id, seed + i)}</g>`;
    js += `tl.fromTo("#${id}", { y: ${Math.round(-r() * 200)}, rotation: 0 }, { y: ${Math.round(2100 + r() * 300)}, rotation: ${Math.round(360 + r() * 540) * (i % 2 ? 1 : -1)}, duration: ${r2(dur)}, ease: "none" }, ${t0});`;
    js += `tl.fromTo("#${id}", { x: -50 }, { x: 50, duration: ${r2(0.7 + r() * 0.5)}, ease: "sine.inOut", repeat: ${Math.ceil(dur / 0.7)}, yoyo: true }, ${t0});`;
  }
  return { svg, js };
}
// a carriage crossing: wheels roll, legs trot
function carriageRun(id, t0, dur, dx, s) {
  let js = `tl.fromTo("#${id}-mv", { x: 0 }, { x: ${f1(dx / s)}, duration: ${dur}, ease: "none" }, ${t0});`;
  js += `tl.fromTo(["#${id}-wh0", "#${id}-wh1"], { rotation: 0, svgOrigin: "0 0" }, { rotation: ${Math.round((dx / s) / 3)}, svgOrigin: "0 0", duration: ${dur}, ease: "none" }, ${t0});`;
  [0, 1, 2, 3].forEach((k) => { js += `tl.fromTo("#${id}-lg${k}", { rotation: ${k % 2 ? 22 : -22}, svgOrigin: "${[150, 180, 270, 300][k]} -150" }, { rotation: ${k % 2 ? -22 : 22}, svgOrigin: "${[150, 180, 270, 300][k]} -150", duration: 0.22, ease: "sine.inOut", repeat: ${Math.ceil(dur / 0.22)}, yoyo: true }, ${t0});`; });
  js += `tl.fromTo("#${id}-body", { y: 0 }, { y: -6, duration: 0.11, ease: "sine.inOut", repeat: ${Math.ceil(dur / 0.11)}, yoyo: true }, ${t0});`;
  return js;
}

const files = {};

// ======================= S1: hook — Köpenick square, the fake captain leads real soldiers =======================
function squareBg(p, seed = 1) {
  return `<g id="${p}-L0">${sky(p, 880, 330)}</g>
  <g id="${p}-L1">
    ${townhouse(p, -70, 1300, 340, 780, "#e4c89a", seed + 1, { peek: 0.6 })}
    ${townhouse(p, 810, 1300, 340, 740, "#b9c8b4", seed + 2, { peek: 0.6, roof: "flat" })}
    ${rathaus(p, 540, 1300, 0.74)}
  </g>
  ${cobbles(seed + 5, 1290, 1920)}
  <rect x="0" y="1284" width="${W}" height="14" fill="#cdb895"/><rect y="1290" width="${W}" height="630" fill="url(#${p}-ground)"/>
  ${tree(255, 1330, 0.62, seed + 7, p)}${tree(830, 1330, 0.6, seed + 8, p)}
  ${lamp(120, 1520, 0.7)}${lamp(960, 1520, 0.7)}`;
}
{
  const p = "s1", d = sceneDur(0);
  const crowd = [];
  const spots = [[40, 1380, 0.4], [120, 1395, 0.42], [205, 1372, 0.38], [300, 1400, 0.43], [760, 1398, 0.43], [850, 1376, 0.38], [935, 1394, 0.42], [1030, 1382, 0.4], [370, 1350, 0.33], [690, 1352, 0.33]];
  let crowdSvg = "";
  spots.forEach(([x, y, s], i) => { const id = `${p}-c${i}`; crowd.push(id); crowdSvg += place(id, x, y, s, townsperson(id, 40 + i * 7)); });
  const march = ["capt", "s0", "s1", "s2", "s3", "s4", "s5"];
  let marchSvg = "";
  // back to front so the leader paints last
  march.slice().reverse().forEach((m, k) => {
    const i = march.length - 1 - k, id = `${p}-${m}`;
    marchSvg += place(id, 330 - i * 165, 1790 + (i % 2) * 14, 0.58, person(id, i === 0 ? { ...VOIGT_CAPT, expr: "G" } : SOLDIER));
  });
  // banknotes fluttering down on "robbed a whole town"
  const r = rng(11);
  let notes = "";
  const noteJs = [];
  for (let i = 0; i < 12; i++) {
    const x = 60 + r() * 960, t = 2.6 + r() * 1.6, yEnd = 1100 + r() * 600;
    notes += `<g transform="translate(${f1(x)},0)"><g id="${p}-n${i}" opacity="0">${banknote(0, 0, 0.55, 0, i % 3 ? "100" : "50")}</g></g>`;
    noteJs.push(`tl.fromTo("#${p}-n${i}", { y: -120, rotation: ${Math.round(-40 + r() * 80)}, opacity: 1 }, { y: ${Math.round(yEnd)}, rotation: ${Math.round(-200 + r() * 400)}, duration: ${r2(4.95 - t + 0.6)}, ease: "none", immediateRender: false }, ${r2(t)});`);
    noteJs.push(`tl.fromTo("#${p}-n${i}", { x: -30 }, { x: 30, duration: 0.45, ease: "sine.inOut", repeat: 5, yoyo: true, immediateRender: false }, ${r2(t)});`);
  }
  const lv = leaves(p, 9, 501, d);
  const body = `${squareBg(p, 1)}
    <g transform="translate(0,1318) scale(0.4)">${place(`${p}-car`, -500, 0, 1, carriage(`${p}-car`))}</g>
    ${crowdSvg}${marchSvg}
    ${pigeon(`${p}-pg0`, 930, 1890, 0.8)}${pigeon(`${p}-pg1`, 1010, 1870, 0.7, true)}
    ${notes}${lv.svg}`;
  const html = `
    <div id="s1-title" class="clip" data-start="0" data-duration="${d}">
      <div id="s1-t1" class="tx">ФАЛЬШИВЫЙ</div>
      <div id="s1-t2" class="tx">КАПИТАН</div>
      <div id="s1-t3" class="tx">К&#1025;ПЕНИК &middot; 1906</div>
    </div>`;
  const css = `
    #s1-title { position: absolute; left: 110px; top: 300px; width: 860px; z-index: 5; }
    #s1-t1 { font-size: 104px; }
    #s1-t2 { font-size: 172px; color: #f2c14e; }
    #s1-t3 { font-size: 54px; margin-top: 22px; letter-spacing: 0.08em; -webkit-text-stroke: 7px ${C.ink}; }`;
  let js = camDrift(p, d, 1.0, 1.07, "50%", "70%") + skyJs(p, d) + parallax(p, d) + lv.js + carriageRun(`${p}-car`, 0, d, 1700 / 0.4 * 0.4, 0.4);
  js += `tl.fromTo("#s1-t1", { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 0.05);`;
  js += `tl.fromTo("#s1-t2", { opacity: 0, scale: 1.6, rotation: -6, transformOrigin: "50% 60%" }, { opacity: 1, scale: 1, rotation: -2, duration: 0.3, ease: "back.out(2.5)" }, ${r2(at("uniform") - 0.1)});`;
  js += `tl.fromTo("#s1-t3", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, ${r2(at("robbed"))});`;
  march.forEach((m, i) => { const id = `${p}-${m}`; js += walk(id, 0, d, { step: 0.32, lift: 20, arms: i === 0, armsL: true }) + move(id, 0, d, 560 / 0.58); });
  js += armTo(`${p}-capt`, "R", -28, 0.2, 0.4, "sine.out");
  crowd.forEach((id, i) => { js += idle(id, 0, d, i % 3) + face(id, "S", r2(at("robbed") + (i % 4) * 0.08)); });
  js += `tl.fromTo("#${p}-flagL", { skewY: -6, svgOrigin: "60 -60" }, { skewY: 6, svgOrigin: "60 -60", duration: 0.6, ease: "sine.inOut", repeat: 7, yoyo: true }, 0);`;
  js += `tl.fromTo("#${p}-flagR", { skewY: 6, svgOrigin: "60 -60" }, { skewY: -6, svgOrigin: "60 -60", duration: 0.7, ease: "sine.inOut", repeat: 6, yoyo: true }, 0);`;
  js += `tl.fromTo("#${p}-clockM", { rotation: 0, svgOrigin: "0 0" }, { rotation: 90, svgOrigin: "0 0", duration: ${d}, ease: "none" }, 0);`;
  js += noteJs.join("");
  files.s1 = scene(p, d, body, html, js, css);
}

// ======================= S2: "In 1906, Wilhelm Voigt" — the shoemaker in his workshop =======================
{
  const p = "s2", d = sceneDur(1);
  const r = rng(22);
  let shelves = "";
  for (const [sy, n] of [[640, 5], [860, 5], [1080, 4]]) {
    shelves += `<rect x="40" y="${sy}" width="420" height="18" fill="${C.woodLight}"/><rect x="40" y="${sy + 18}" width="420" height="8" fill="#000" opacity="0.25"/>`;
    for (let k = 0; k < n; k++) {
      const x = 70 + k * 80, c = pick(r, ["#3a2418", "#6a3a20", "#1f1c1a", "#8a5a30", "#5a2a2a"]);
      shelves += `<path d="M${x},${sy} l0,-60 q8,-14 22,-14 l6,0 l0,40 q30,4 36,34 z" fill="${c}"/><path d="M${x + 4},${sy - 50} q10,-8 18,-6" stroke="#fff" stroke-width="3" opacity="0.3" fill="none"/>`;
    }
  }
  const cat = `<g transform="translate(330,1080)"><g id="${p}-cat"><ellipse cx="0" cy="-26" rx="58" ry="28" fill="#e08a3a"/><circle cx="48" cy="-40" r="22" fill="#e08a3a"/><path d="M36,-56 l6,-18 l10,14 M54,-58 l10,-16 l4,18" fill="#e08a3a"/><path d="M40,-40 q6,4 12,0 M54,-40 q6,4 12,0" stroke="${C.ink}" stroke-width="2.6" fill="none"/><path d="M-56,-20 q-40,-10 -30,-40" stroke="#e08a3a" stroke-width="14" fill="none" stroke-linecap="round"/><path d="M-20,-46 l0,30 M0,-50 l0,34 M20,-48 l0,32" stroke="#b8622a" stroke-width="5" opacity="0.6"/></g></g>`;
  const bench = `<g>
    <rect x="-20" y="1610" width="${W + 40}" height="40" fill="${C.woodLight}"/><rect x="-20" y="1650" width="${W + 40}" height="300" fill="${C.wood}"/>
    ${strokes(23, 14, 0, 1660, W, 1900, ["#6a4428", "#9a6a40"], 120, 300, 8, 18, 0.5)}
    <g id="${p}-boot" transform="translate(560,1610)"><path d="M-110,0 L-110,-150 Q-110,-170 -86,-170 L-30,-170 L-30,-70 Q60,-74 100,-30 Q110,0 90,0 Z" fill="#3a2418" stroke="#1a0e08" stroke-width="5"/><path d="M-100,-150 h60" stroke="#6a4a30" stroke-width="5"/><path d="M-30,-60 q50,0 90,30" stroke="#6a4a30" stroke-width="4" fill="none"/></g>
    <g transform="translate(820,1606)"><rect x="-50" y="-30" width="100" height="30" rx="6" fill="#7a5032"/>${[0, 1, 2, 3, 4].map((k) => `<path d="M${-36 + k * 18},-30 v-18" stroke="#9a9aa8" stroke-width="5"/>`).join("")}</g>
    <g transform="translate(210,1610)"><path d="M-70,0 q20,-50 70,-40 q50,10 70,40 z" fill="#a8774f" stroke="#6e4a30" stroke-width="4"/><path d="M-90,-10 l40,-20" stroke="#b8b8c4" stroke-width="8" stroke-linecap="round"/></g>
  </g>`;
  const body = `<g>
      ${wallInterior(p, { paper: "green-damask", wainscot: 1200, floor: 1600 })}
      ${windowIn(p, 600, 300, 340, 440)}
      <g transform="translate(600,300)"><clipPath id="${p}-wclip"><rect width="340" height="440"/></clipPath><g clip-path="url(#${p}-wclip)" opacity="0.7">
        <rect x="20" y="120" width="120" height="320" fill="#c9b28a"/><rect x="170" y="60" width="150" height="380" fill="#a8b8a0"/>
        ${[0, 1, 2].map((k) => `<rect x="40" y="${150 + k * 90}" width="30" height="50" fill="#6a7a8a"/><rect x="90" y="${150 + k * 90}" width="30" height="50" fill="#6a7a8a"/><rect x="200" y="${100 + k * 100}" width="34" height="56" fill="#6a7a8a"/><rect x="260" y="${100 + k * 100}" width="34" height="56" fill="#6a7a8a"/>`).join("")}
      </g></g>
      ${shelves}
      <g transform="translate(470,1180)"><rect x="-6" y="-140" width="12" height="140" fill="${C.woodDark}"/>${[0, 1, 2].map((k) => `<path d="M${-40 + k * 40},-120 q0,30 0,60" stroke="#c8a070" stroke-width="10" stroke-linecap="round"/>`).join("")}</g>
    </g>
    ${beam(p, 770, 560, 640, 1600, 300, 560, 16, 2)}
    <g id="${p}-lampg"><path d="M540,0 V230" stroke="#2a2a2a" stroke-width="5"/><path d="M490,230 h100 l-20,50 h-60 z" fill="#3a5a4a"/><circle cx="540" cy="292" r="16" fill="#ffe6a8"/><circle cx="540" cy="292" r="240" fill="url(#${p}-lamp)"/></g>
    ${cat}
    ${place(`${p}-v`, 540, 2190, 1.62, person(`${p}-v`, { ...VOIGT_SHOE, prop: "hammer", expr: "N" }))}
    ${bench}`;
  const html = `
    <div id="s2-card" class="card clip" data-start="0" data-duration="${d}">
      <div id="s2-c1">ВИЛЬГЕЛЬМ ФОЙГТ</div>
      <div id="s2-c2">САПОЖНИК &middot; СУДИМ &middot; 57 ЛЕТ</div>
    </div>
    <div id="s2-year" class="tx clip" data-start="0" data-duration="${d}">1906</div>`;
  const css = `
    #s2-card { left: 120px; top: 560px; width: 840px; padding: 26px 20px 22px; text-align: center; transform: rotate(-2deg); }
    #s2-c1 { font-size: 76px; line-height: 1; }
    #s2-c2 { font-size: 34px; margin-top: 12px; color: #7a2a20; letter-spacing: 0.03em; }
    #s2-year { position: absolute; left: 0; top: 300px; width: ${W}px; font-size: 190px; color: #f2c14e; }`;
  let js = camDrift(p, d, 1.1, 1.0, "50%", "60%");
  js += `tl.fromTo("#s2-year", { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)" }, ${loc(1, at("1906"))});`;
  js += `tl.fromTo("#s2-card", { opacity: 0, y: 60, rotation: 6 }, { opacity: 1, y: 0, rotation: -2, duration: 0.35, ease: "back.out(2)" }, ${loc(1, at("wilhelm") - 0.1)});`;
  // hammering: arm up/down, boot jolts on each hit
  const hits = 6, per = 0.36;
  js += `tl.fromTo("#${p}-v-aR", { rotation: -10, svgOrigin: "60 -416" }, { rotation: -62, svgOrigin: "60 -416", duration: ${per / 2}, ease: "power2.in", repeat: ${hits * 2 - 1}, yoyo: true }, 0.1);`;
  js += `tl.fromTo("#${p}-boot", { y: 0 }, { y: 6, duration: 0.06, ease: "power1.out", repeat: ${hits * 2 - 1}, yoyo: true, repeatDelay: ${r2(per - 0.06)} }, 0.1);`;
  js += idle(`${p}-v`, 0, d, 0);
  js += face(`${p}-v`, "H", loc(1, at("voigt")));
  js += `tl.fromTo("#${p}-lampg", { rotation: -2, svgOrigin: "540 0" }, { rotation: 2, svgOrigin: "540 0", duration: 1.2, ease: "sine.inOut", repeat: 2, yoyo: true }, 0);`;
  js += `tl.fromTo("#${p}-cat", { scaleY: 1, svgOrigin: "0 0" }, { scaleY: 1.06, svgOrigin: "0 0", duration: 0.8, ease: "sine.inOut", repeat: 3, yoyo: true }, 0);`;
  files.s2 = scene(p, d, body, html, js, css);
}

// ======================= S3: pieced together a uniform from second-hand shops and old army stores =======================
{
  const p = "s3", d = sceneDur(2), r = rng(33);
  let rack = `<rect x="40" y="720" width="380" height="14" rx="7" fill="#4a3a2a"/><rect x="60" y="720" width="12" height="880" fill="#4a3a2a"/><rect x="390" y="720" width="12" height="880" fill="#4a3a2a"/>`;
  for (let k = 0; k < 6; k++) {
    const x = 80 + k * 56, c = pick(r, ["#5a6a4a", "#6a4a3a", "#3a4a6a", "#7a6a5a", "#4a4a4a", "#8a3a3a"]);
    rack += `<path d="M${x},728 q-8,-20 6,-26" stroke="#2a2a2a" stroke-width="4" fill="none"/><path d="M${x - 34},740 L${x + 34},740 L${x + 44},${1060 + r() * 120} L${x - 44},${1060 + r() * 120} Z" fill="${c}" stroke="#1a1a1a" stroke-width="3"/><path d="M${x},740 v300" stroke="#000" stroke-width="3" opacity="0.25"/>`;
  }
  let hats = `<rect x="560" y="560" width="480" height="16" fill="${C.woodLight}"/><rect x="560" y="800" width="480" height="16" fill="${C.woodLight}"/>`;
  hats += `<g transform="translate(620,560)"><path d="M-40,0 C-40,-60 40,-60 40,0 Z" fill="#1f1c1a"/><path d="M-60,0 h120" stroke="#1f1c1a" stroke-width="8"/></g>`;
  hats += `<g transform="translate(860,560)"><path d="M-44,0 C-48,-70 48,-70 44,0 Z" fill="${C.black}"/><path d="M-4,-56 L0,-96 L4,-56 Z" fill="${C.gold}"/><path d="M-18,-40 q18,-16 36,0 l-6,26 h-24 z" fill="${C.gold}"/></g>`;
  hats += `<g transform="translate(980,560)"><rect x="-30" y="-90" width="60" height="86" fill="#2a2a2a"/><path d="M-50,-4 h100" stroke="#2a2a2a" stroke-width="10"/></g>`;
  hats += `<g transform="translate(700,800)"><path d="M-50,0 Q0,-16 50,0 Z" fill="#6a5a4a"/><path d="M-30,-6 C-34,-40 34,-40 30,-6" fill="#6a5a4a"/></g>`;
  hats += `<g transform="translate(900,800)">${[0, 1, 2, 3].map((k) => `<path d="M${-60 + k * 36},0 v-60 q8,-14 20,-14 v40 q24,6 28,34 z" fill="${pick(r, ["#3a2418", "#1f1c1a", "#6a3a20"])}"/>`).join("")}</g>`;
  const barrel = `<g transform="translate(980,1600)"><path d="M-70,0 Q-84,-110 -70,-220 L70,-220 Q84,-110 70,0 Z" fill="#8a5a36" stroke="#4a2e1c" stroke-width="5"/><path d="M-78,-60 H78 M-78,-160 H78" stroke="#3a3a3a" stroke-width="10"/>
    ${[-40, -10, 20, 45].map((x, k) => `<path d="M${x},-220 L${x + (k - 1.5) * 14},-420" stroke="#9a9aa8" stroke-width="8" stroke-linecap="round"/><path d="M${x - 16 + (k - 1.5) * 9},-300 h32" stroke="${C.gold}" stroke-width="7"/>`).join("")}</g>`;
  const counter = `<g><rect x="640" y="1450" width="460" height="40" fill="${C.woodLight}"/><rect x="660" y="1490" width="420" height="460" fill="${C.wood}" stroke="${C.woodDark}" stroke-width="6"/><rect x="700" y="1530" width="340" height="140" fill="none" stroke="${C.woodDark}" stroke-width="5"/>
    <g transform="translate(760,1446)"><rect x="-40" y="-60" width="80" height="60" fill="#5a5a64" stroke="#2a2a30" stroke-width="4"/><rect x="-30" y="-80" width="60" height="22" fill="#2a2a30"/><circle cx="0" cy="-30" r="10" fill="${C.gold}"/></g></g>`;
  // items that fly from the shelves onto Voigt
  const items = {
    cap: `<path d="M-50,0 Q0,-12 50,0 L50,-22 Q0,-34 -50,-22 Z" fill="${C.red}"/><path d="M-52,-22 C-68,-56 68,-56 52,-22 Q0,-34 -52,-22 Z" fill="${C.prussianDark}"/><path d="M-46,0 Q0,14 46,0 Q24,26 0,24 Q-24,26 -46,0 Z" fill="#0e0d10"/>`,
    coat: `<path d="M-60,-120 L60,-120 L90,140 L-90,140 Z" fill="${C.greycoat}" stroke="${C.greycoatDark}" stroke-width="5"/><path d="M-30,-120 L-24,-96 L24,-96 L30,-120" fill="${C.red}"/>${[0, 1, 2, 3].map((k) => `<circle cx="-20" cy="${-80 + k * 50}" r="6" fill="${C.gold}"/><circle cx="20" cy="${-80 + k * 50}" r="6" fill="${C.gold}"/>`).join("")}`,
    sword: `<path d="M0,-150 L0,130" stroke="#2a2a30" stroke-width="14" stroke-linecap="round"/><path d="M0,-150 L0,130" stroke="#8a8aa0" stroke-width="4"/><path d="M-22,-150 h44" stroke="${C.gold}" stroke-width="9" stroke-linecap="round"/><path d="M14,-150 q14,-30 -6,-46" stroke="${C.gold}" stroke-width="6" fill="none"/>`,
    gloves: `<path d="M-50,30 v-60 q0,-14 12,-14 h16 v-24 q0,-10 10,-10 q10,0 10,10 v24 h6 v-30 q0,-10 10,-10 q10,0 10,10 v90 z" fill="#f3efe4" stroke="#bdb6a6" stroke-width="3"/><g transform="translate(60,0)"><path d="M-30,30 v-60 q0,-14 12,-14 h16 v-24 q0,-10 10,-10 q10,0 10,10 v24 h6 v-30 q0,-10 10,-10 q10,0 10,10 v90 z" fill="#f3efe4" stroke="#bdb6a6" stroke-width="3"/></g>`,
  };
  const vx = 470, vy = 1940, vs = 0.98;
  const flights = [
    ["cap", 860, 520, vx, vy - vs * 560, at("prussian") - 0.05],
    ["coat", 200, 900, vx, vy - vs * 330, at("captain's") - 0.05],
    ["sword", 990, 1330, vx - 60, vy - vs * 160, at("uniform", 1) - 0.05],
    ["gloves", 700, 1400, vx, vy - vs * 270, at("uniform", 1) + 0.38],
  ];
  let flySvg = "";
  let js = camDrift(p, d, 1.0, 1.06, "45%", "62%");
  flights.forEach(([k, x0, y0, x1, y1, t], i) => {
    const tt = loc(2, t);
    flySvg += `<g id="${p}-fly${i}" opacity="0" transform="translate(${x0},${y0})">${items[k]}</g>`;
    js += `tl.fromTo("#${p}-fly${i}", { opacity: 1, x: 0, y: 0, rotation: 0, scale: 1 }, { x: ${x1 - x0}, y: ${y1 - y0}, rotation: ${i % 2 ? 360 : -360}, scale: 0.7, duration: 0.42, ease: "power2.in", immediateRender: false }, ${tt});`;
    js += `tl.to("#${p}-fly${i}", { opacity: 0, duration: 0.06 }, ${r2(tt + 0.42)});`;
    js += `tl.fromTo("#${p}-puff${i}", { opacity: 0.95, scale: 0.3 }, { opacity: 0, scale: 1.4, duration: 0.45, ease: "power2.out", immediateRender: false }, ${r2(tt + 0.42)});`;
    js += `tl.fromTo("#s3-li${i}", { opacity: 0.35 }, { opacity: 1, duration: 0.1 }, ${r2(tt + 0.42)});`;
    js += `tl.fromTo("#s3-ck${i}", { opacity: 0, scale: 2.4 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(3)" }, ${r2(tt + 0.42)});`;
  });
  let puffs = "";
  flights.forEach(([, , , x1, y1], i) => {
    let blobs = "";
    blobs += `<circle r="52" fill="#fbf4e6"/>`;
    for (let k = 0; k < 7; k++) { const a = (k / 7) * Math.PI * 2; blobs += `<circle cx="${f1(Math.cos(a) * 46)}" cy="${f1(Math.sin(a) * 34)}" r="${30 + (k % 3) * 8}" fill="#fbf4e6"/>`; }
    puffs += `<g transform="translate(${x1},${y1})"><g id="${p}-puff${i}" opacity="0">${blobs}</g></g>`;
  });
  const swapT = loc(2, at("uniform", 1) + 0.82);
  const body = `<g>
      ${wallInterior(p, { paper: "damask", wainscot: 1260, floor: 1600 })}
      ${rack}${hats}${barrel}
      <g transform="translate(540,250)"><rect x="-230" y="-60" width="460" height="100" fill="${C.ink}" rx="10"/><text x="0" y="10" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="44" fill="${C.gold}">СТАРЬЁ И ТРЯПЬЁ</text></g>
    </g>
    ${beam(p, 180, 0, 520, 1600, 160, 520, 16, 3)}
    ${place(`${p}-shop`, 900, 1510, 0.8, person(`${p}-shop`, { coat: "#5a4a3a", coatDark: "#2a2018", trim: "#5a4a3a", collar: "#f0ead8", pants: "#3a3430", hat: "bowler", hatColor: "#2a2420", moustache: "walrus", hair: "#7a5a3a", belly: 1.2, belt: null, buttons: "#2a2420", shirt: "#f0ead8", tie: "#6a2a2a", expr: "H" }))}
    ${counter}
    <g id="${p}-vshoe">${place(`${p}-vs`, vx, vy, vs, person(`${p}-vs`, { ...VOIGT_SHOE, expr: "N" }))}</g>
    <g id="${p}-vcapt" opacity="0">${place(`${p}-vc`, vx, vy, vs, person(`${p}-vc`, { ...VOIGT_CAPT, expr: "H" }))}</g>
    ${flySvg}${puffs}
    <g transform="translate(${vx},${vy - vs * 330})"><g id="${p}-bigpuff" opacity="0">${(() => { let b = ""; for (let k = 0; k < 11; k++) { const a = (k / 11) * Math.PI * 2; b += `<circle cx="${f1(Math.cos(a) * 150)}" cy="${f1(Math.sin(a) * 260)}" r="${70 + (k % 3) * 20}" fill="#fbf4e6"/>`; } return b + `<ellipse rx="170" ry="280" fill="#fbf4e6"/>`; })()}</g></g>`;
  const html = `
    <div id="s3-list" class="card clip" data-start="0" data-duration="${d}">
      <div id="s3-lt">СПИСОК ПОКУПОК</div>
      ${["ФУРАЖКА", "ШИНЕЛЬ", "САБЛЯ", "БЕЛЫЕ ПЕРЧАТКИ"].map((t, i) => `<div class="li" id="s3-li${i}"><span class="bx"><span class="ck" id="s3-ck${i}">&#10003;</span></span>${t}</div>`).join("")}
    </div>
    <div id="s3-tag1" class="stamp clip" data-start="0" data-duration="${d}">СТАРЬЁВЩИКИ</div>
    <div id="s3-tag2" class="stamp clip" data-start="0" data-duration="${d}">+ АРМЕЙСКИЕ ЛАВКИ</div>`;
  const css = `
    #s3-list { left: 150px; top: 360px; width: 560px; padding: 22px 30px 18px; transform: rotate(-3deg); }
    #s3-lt { font-size: 44px; color: #7a2a20; margin-bottom: 8px; border-bottom: 5px solid ${C.ink}; padding-bottom: 6px; }
    .li { font-size: 38px; line-height: 1.5; opacity: 0.35; display: flex; align-items: center; gap: 16px; }
    .bx { width: 40px; height: 40px; border: 5px solid ${C.ink}; border-radius: 6px; display: inline-flex; align-items: center; justify-content: center; position: relative; }
    .ck { color: #2f8a3a; font-size: 58px; line-height: 1; position: absolute; top: -18px; left: 0; opacity: 0; }
    #s3-tag1 { left: 300px; top: 760px; font-size: 48px; transform: rotate(4deg); opacity: 0; }
    #s3-tag2 { left: 250px; top: 880px; font-size: 48px; transform: rotate(-3deg); opacity: 0; }`;
  js += pop("#s3-list", 0.05, 0.6);
  js += `tl.to("#${p}-vshoe", { opacity: 0, duration: 0.05 }, ${r2(swapT + 0.12)});`;
  js += `tl.to("#${p}-vcapt", { opacity: 1, duration: 0.05 }, ${r2(swapT + 0.12)});`;
  js += `tl.fromTo("#${p}-bigpuff", { opacity: 1, scale: 0.4 }, { opacity: 0, scale: 1.3, duration: 0.6, ease: "power2.out", immediateRender: false }, ${swapT});`;
  js += idle(`${p}-vs`, 0, swapT, 0) + idle(`${p}-vc`, swapT, d, 1) + idle(`${p}-shop`, 0, d, 2);
  js += face(`${p}-vs`, "S", loc(2, at("prussian")));
  js += armTo(`${p}-vc`, "L", 18, r2(swapT + 0.4), 0.35) + armTo(`${p}-vc`, "R", -150, r2(swapT + 0.5), 0.35);
  js += `tl.fromTo("#${p}-shop-aR", { rotation: -20, svgOrigin: "60 -416" }, { rotation: 10, svgOrigin: "60 -416", duration: 0.22, ease: "sine.inOut", repeat: 21, yoyo: true }, 0);`;
  js += `tl.fromTo("#${p}-shop-aL", { rotation: 20, svgOrigin: "-60 -416" }, { rotation: -10, svgOrigin: "-60 -416", duration: 0.22, ease: "sine.inOut", repeat: 21, yoyo: true }, 0);`;
  js += `tl.fromTo("#s3-tag1", { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power4.in" }, ${loc(2, at("second-hand"))});`;
  js += `tl.fromTo("#s3-tag2", { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power4.in" }, ${loc(2, at("army"))});`;
  files.s3 = scene(p, d, body, html, js, css);
}

// ======================= S4: walked up to real soldiers, ordered them to follow — and they did =======================
{
  const p = "s4", d = sceneDur(3);
  const tReal = loc(3, at("real")), tOrd = loc(3, at("ordered")), tDid = loc(3, at("they"));
  let houses = "";
  [["#e4c89a", 0], ["#c9a9a0", 1], ["#b9c8b4", 2], ["#e8d8b0", 3]].forEach(([c, i]) => { houses += townhouse(p, -40 + i * 290, 1440, 280, 700 + (i % 2) * 90, c, 60 + i, { peek: 0.5, roof: i % 2 ? "flat" : "gable" }); });
  let byst = "";
  const bys = [];
  [[90, 1500, 0.36], [190, 1488, 0.34], [690, 1492, 0.35], [790, 1502, 0.36]].forEach(([x, y, s], i) => { const id = `${p}-b${i}`; bys.push(id); byst += place(id, x, y, s, townsperson(id, 140 + i * 9)); });
  const soldiers = [];
  let solSvg = "";
  for (let i = 7; i >= 0; i--) { const id = `${p}-sol${i}`; soldiers.unshift(id); solSvg += place(id, 520 + i * 118, 1760 + (i % 2) * 10, 0.5, person(id, SOLDIER)); }
  const lv = leaves(p, 10, 404, d);
  const body = `<g id="${p}-L0">${sky(p, 200, 300)}</g>
    <g id="${p}-L1">${houses}${sentryBox(1010, 1480, 0.55)}</g>
    <rect x="0" y="1440" width="${W}" height="60" fill="#cdb895"/><rect x="0" y="1496" width="${W}" height="10" fill="#8a7a60"/>
    ${cobbles(44, 1506, 1920)}<rect y="1500" width="${W}" height="420" fill="url(#${p}-ground)"/>
    ${lamp(600, 1500, 0.62)}
    ${byst}
    <g transform="translate(0,1590) scale(0.5)">${place(`${p}-car`, -420, 0, 1, carriage(`${p}-car`))}</g>
    ${solSvg}
    ${place(`${p}-v`, 260, 1770, 0.52, person(`${p}-v`, { ...VOIGT_CAPT, expr: "G" }))}
    <g transform="translate(330,880)"><g id="${p}-bub" opacity="0"><path d="M-170,-90 Q-170,-140 -120,-140 L170,-140 Q220,-140 220,-90 L220,-10 Q220,40 170,40 L-40,40 L-90,100 L-80,40 L-120,40 Q-170,40 -170,-10 Z" fill="#fff8e8" stroke="${C.ink}" stroke-width="8"/><text x="25" y="-30" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="50" fill="${C.ink}">ЗА МНОЙ!</text><path d="M-80,100 L-170,470" stroke="${C.ink}" stroke-width="8" stroke-dasharray="4 16" stroke-linecap="round"/></g></g>
    ${lv.svg}
    <g id="${p}-q" opacity="0" transform="translate(760,1300)"><text x="0" y="0" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="90" fill="${C.cream}" stroke="${C.ink}" stroke-width="8" paint-order="stroke">?</text></g>`;
  const html = `<div id="s4-real" class="stamp clip" data-start="0" data-duration="${d}">СОЛДАТЫ НАСТОЯЩИЕ &#8600;</div>`;
  const css = `#s4-real { left: 150px; top: 560px; font-size: 54px; transform: rotate(-4deg); opacity: 0; }`;
  let js = camDrift(p, d, 1.06, 1.0, "50%", "75%", 0, 0) + skyJs(p, d) + parallax(p, d, -1) + lv.js + carriageRun(`${p}-car`, 0, d, 1900, 0.5);
  // soldiers march in from the right, halt, wait, then follow him out to the left
  soldiers.forEach((id, i) => {
    js += walk(id, 0, 1.5, { step: 0.3, lift: 18, arms: false }) + move(id, 0, 1.5, -300 / 0.5);
    js += idle(id, 1.5, r2(tDid + 0.05 + i * 0.04), i % 3);
    js += walk(id, r2(tDid + 0.05 + i * 0.04), d, { step: 0.3, lift: 18, arms: false }) + move(id, r2(tDid + 0.05 + i * 0.04), r2(d - tDid), -1100 / 0.5);
  });
  js += walk(`${p}-v`, 0, 1.3, { step: 0.34 }) + startAt(`${p}-v`, -420 / 0.52) + move(`${p}-v`, 0, 1.3, 0, 0, "power1.out");
  js += idle(`${p}-v`, 1.3, tDid, 0);
  js += armTo(`${p}-v`, "R", -100, r2(tOrd - 0.1), 0.25);
  js += pop(`#${p}-bub`, r2(tOrd - 0.05), 0.2);
  js += `tl.to("#${p}-bub", { opacity: 0, duration: 0.2 }, ${r2(tDid + 0.4)});`;
  js += armTo(`${p}-sol0`, "R", -150, r2(tOrd + 0.55), 0.25);
  js += armTo(`${p}-sol0`, "R", 0, r2(tDid - 0.1), 0.2, "power2.out");
  js += pop(`#${p}-q`, r2(tOrd + 0.3), 0.2) + `tl.to("#${p}-q", { opacity: 0, duration: 0.15 }, ${r2(tDid - 0.2)});`;
  js += face(`${p}-v`, "H", tDid) + armTo(`${p}-v`, "R", 70, tDid, 0.3, "power2.out");
  js += walk(`${p}-v`, r2(tDid), d, { step: 0.3 }) + move(`${p}-v`, tDid, r2(d - tDid), -700 / 0.52);
  js += `tl.fromTo("#s4-real", { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power4.in" }, ${tReal});`;
  js += `tl.to("#s4-real", { opacity: 0, duration: 0.2 }, ${r2(tOrd - 0.2)});`;
  bys.forEach((id, i) => { js += idle(id, 0, d, i % 3) + face(id, "S", r2(tDid + 0.2 + i * 0.1)); });
  files.s4 = scene(p, d, body, html, js, css);
}

// ======================= S5: took them to Köpenick =======================
{
  const p = "s5", d = sceneDur(4);
  const crowd = [];
  let crowdSvg = "";
  [[60, 1420, 0.38], [150, 1440, 0.4], [930, 1430, 0.4], [1020, 1416, 0.38], [240, 1410, 0.34]].forEach(([x, y, s], i) => { const id = `${p}-c${i}`; crowd.push(id); crowdSvg += place(id, x, y, s, townsperson(id, 220 + i * 5)); });
  const marchers = ["v", "a", "b", "c", "d", "e"];
  let mSvg = "";
  marchers.slice().reverse().forEach((m, k) => { const i = marchers.length - 1 - k, id = `${p}-${m}`; mSvg += place(id, 700 + i * 130, 1800 - (i % 2) * 12, 0.56, person(id, i === 0 ? { ...VOIGT_CAPT, expr: "G" } : SOLDIER)); });
  const sign = `<g transform="translate(150,1880)"><g id="${p}-sign"><rect x="-10" y="-520" width="20" height="520" fill="#5a3d2b"/>
      <path d="M-120,-500 L190,-500 L230,-450 L190,-400 L-120,-400 Z" fill="#f4ead6" stroke="${C.ink}" stroke-width="7"/><text x="50" y="-432" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="56" fill="${C.ink}">КЁПЕНИК</text>
      <path d="M120,-380 L-190,-380 L-230,-330 L-190,-280 L120,-280 Z" fill="#e8d8b0" stroke="${C.ink}" stroke-width="6"/><text x="-50" y="-316" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="34" fill="${C.ink}">БЕРЛИН 15 КМ</text></g></g>`;
  const lv = leaves(p, 8, 505, d);
  const body = `<g id="${p}-L0">${sky(p, 860, 300)}</g>
    <g id="${p}-L1">
      ${townhouse(p, -120, 1420, 300, 640, "#e4c89a", 81, { peek: 0.6 })}
      ${townhouse(p, 900, 1420, 300, 620, "#c9a9a0", 82, { peek: 0.6, roof: "flat" })}
      ${rathaus(p, 540, 1420, 0.92)}
    </g>
    ${cobbles(85, 1410, 1920)}<rect y="1410" width="${W}" height="510" fill="url(#${p}-ground)"/>
    ${crowdSvg}${pigeon(`${p}-pg0`, 470, 1900, 0.75)}${mSvg}${sign}${lv.svg}`;
  const html = `<div id="s5-date" class="card clip" data-start="0" data-duration="${d}">16 ОКТЯБРЯ 1906</div>`;
  const css = `#s5-date { left: 250px; top: 250px; width: 580px; font-size: 52px; text-align: center; padding: 14px 10px; transform: rotate(-2deg); }`;
  let js = camDrift(p, d, 1.12, 1.02, "50%", "62%") + skyJs(p, d) + parallax(p, d) + lv.js;
  marchers.forEach((m) => { const id = `${p}-${m}`; js += walk(id, 0, d, { step: 0.3, lift: 18, arms: m === "v" }) + move(id, 0, d, -380 / 0.56); });
  js += `tl.fromTo("#${p}-sign", { rotation: -24, svgOrigin: "0 0", opacity: 0 }, { rotation: 0, svgOrigin: "0 0", opacity: 1, duration: 0.45, ease: "back.out(2.6)" }, ${loc(4, at("köpenick") - 0.15)});`;
  js += pop("#s5-date", 0.1, 0.5);
  crowd.forEach((id, i) => { js += idle(id, 0, d, i % 3) + face(id, i % 2 ? "S" : "N", 0.6 + i * 0.12); });
  js += `tl.fromTo("#${p}-flagL", { skewY: -6, svgOrigin: "60 -60" }, { skewY: 6, svgOrigin: "60 -60", duration: 0.6, ease: "sine.inOut", repeat: 3, yoyo: true }, 0);`;
  js += `tl.fromTo("#${p}-flagR", { skewY: 6, svgOrigin: "60 -60" }, { skewY: -6, svgOrigin: "60 -60", duration: 0.7, ease: "sine.inOut", repeat: 2, yoyo: true }, 0);`;
  files.s5 = scene(p, d, body, html, js, css);
}

// ======================= S6: arrested the mayor and the treasurer for "corruption" =======================
function officeBg(p) {
  return `<g>
    ${wallInterior(p, { paper: "green-damask", wainscot: 1260, floor: 1620 })}
    ${windowIn(p, 80, 330, 260, 560)}
    ${windowIn(p, 760, 330, 260, 560)}
    <g transform="translate(540,0)"><rect x="-140" y="270" width="280" height="40" fill="${C.woodLight}"/></g>
  </g>
  ${beam(p, 210, 610, 380, 1700, 240, 460, 10, 6)}${beam(p, 890, 610, 740, 1700, 240, 460, 10, 7)}
  ${portrait(540, 520, 1.25)}
  <g transform="translate(540,1000)"><circle r="70" fill="${C.woodDark}"/><circle r="58" fill="#fbf4e2"/>${Array.from({ length: 12 }, (_, i) => `<rect x="-2.5" y="-54" width="5" height="10" fill="${C.ink}" transform="rotate(${i * 30})"/>`).join("")}<g id="${p}-clk"><rect x="-3" y="-48" width="6" height="50" rx="3" fill="${C.ink}"/></g><rect x="-4" y="-30" width="8" height="32" rx="4" fill="${C.ink}" transform="rotate(100)"/></g>`;
}
function desk(p, { papers = true } = {}) {
  return `<g><rect x="-30" y="1640" width="${W + 60}" height="40" fill="${C.woodLight}"/><rect x="-30" y="1680" width="${W + 60}" height="260" fill="${C.wood}" stroke="${C.woodDark}" stroke-width="6"/>
    ${[0, 1, 2].map((k) => `<rect x="${60 + k * 340}" y="1720" width="280" height="150" fill="none" stroke="${C.woodDark}" stroke-width="5"/><circle cx="${200 + k * 340}" cy="1795" r="9" fill="${C.gold}"/>`).join("")}
    ${papers ? `<g transform="translate(300,1650) rotate(-6)"><rect x="-80" y="-14" width="160" height="16" fill="${C.paper}"/><rect x="-70" y="-28" width="150" height="14" fill="#efe0bc"/></g>
    <g transform="translate(720,1642)"><rect x="-26" y="-44" width="52" height="44" rx="8" fill="#2a2a3a"/><path d="M10,-44 L60,-130" stroke="#f4f0e6" stroke-width="6"/></g>
    <g transform="translate(900,1646)"><rect x="-30" y="-20" width="60" height="20" fill="#6a2a2a"/><rect x="-8" y="-60" width="16" height="40" fill="#3a2a20"/></g>` : ""}
  </g>`;
}
{
  const p = "s6", d = sceneDur(5);
  const tTr = loc(5, at("treasurer")), tCor = loc(5, at('"corruption"'));
  let papers = "";
  const pr = rng(66);
  for (let i = 0; i < 8; i++) papers += `<g transform="translate(870,1500)"><g id="${p}-pp${i}" opacity="0"><rect x="-40" y="-52" width="80" height="104" fill="${C.paper}" stroke="${C.paperDark}" stroke-width="3"/><path d="M-28,-34 h56 M-28,-18 h56 M-28,-2 h40" stroke="#7a6a50" stroke-width="3"/></g></g>`;
  const body = `${officeBg(p)}
    ${place(`${p}-sa`, 330, 2300, 1.45, person(`${p}-sa`, SOLDIER))}
    ${place(`${p}-sb`, 1000, 2300, 1.45, person(`${p}-sb`, SOLDIER))}
    ${place(`${p}-m`, 560, 2330, 1.55, person(`${p}-m`, { ...MAYOR, expr: "N" }))}
    ${place(`${p}-t`, 850, 2310, 1.45, person(`${p}-t`, { ...TREASURER, prop: "paper", expr: "N" }))}
    ${place(`${p}-v`, 110, 2300, 1.5, person(`${p}-v`, { ...VOIGT_CAPT, expr: "G" }))}
    <g transform="translate(0,90)">${desk(p)}</g>${papers}`;
  const html = `<div id="s6-cor" class="stamp clip" data-start="0" data-duration="${d}">&laquo;КОРРУПЦИЯ!&raquo;</div>
    <div id="s6-l1" class="tx clip" data-start="0" data-duration="${d}">БУРГОМИСТР</div>
    <div id="s6-l2" class="tx clip" data-start="0" data-duration="${d}">КАЗНАЧЕЙ</div>`;
  const css = `#s6-cor { left: 170px; top: 330px; font-size: 92px; transform: rotate(-7deg); opacity: 0; }
    #s6-l1, #s6-l2 { position: absolute; font-size: 38px; color: #f2c14e; -webkit-text-stroke: 7px ${C.ink}; opacity: 0; }
    #s6-l1 { left: 330px; top: 960px; } #s6-l2 { left: 660px; top: 960px; }`;
  let js = camDrift(p, d, 1.0, 1.06, "55%", "65%");
  js += startAt(`${p}-sa`, -620 / 1.45) + walk(`${p}-sa`, 0, 0.6, { step: 0.3, arms: false }) + move(`${p}-sa`, 0, 0.6, 0, 0, "power2.out");
  js += startAt(`${p}-sb`, 420 / 1.45) + walk(`${p}-sb`, r2(tTr - 0.6), r2(tTr), { step: 0.3, arms: false }) + move(`${p}-sb`, r2(tTr - 0.6), 0.6, 0, 0, "power2.out");
  js += armTo(`${p}-v`, "R", -95, 0.05, 0.25);
  js += face(`${p}-m`, "S", 0.3) + armTo(`${p}-m`, "L", 150, 0.35, 0.3) + armTo(`${p}-m`, "R", -150, 0.35, 0.3);
  js += `tl.fromTo("#${p}-m-body", { x: -4 }, { x: 4, duration: 0.06, ease: "none", repeat: 21, yoyo: true }, 0.4);`;
  js += pop("#s6-l1", 0.35, 0.4) + `tl.to("#s6-l1", { opacity: 0, duration: 0.2 }, ${r2(tCor - 0.1)});`;
  js += face(`${p}-t`, "S", tTr) + armTo(`${p}-t`, "L", 150, r2(tTr + 0.05), 0.3) + armTo(`${p}-t`, "R", -150, r2(tTr + 0.05), 0.3);
  js += pop("#s6-l2", r2(tTr), 0.4) + `tl.to("#s6-l2", { opacity: 0, duration: 0.2 }, ${r2(tCor - 0.1)});`;
  for (let i = 0; i < 8; i++) js += `tl.fromTo("#${p}-pp${i}", { opacity: 1, x: 0, y: 0, rotation: 0 }, { x: ${Math.round(-260 + pr() * 520)}, y: ${Math.round(-700 + pr() * 300)}, rotation: ${Math.round(-300 + pr() * 600)}, duration: 0.7, ease: "power2.out", immediateRender: false }, ${r2(tTr + 0.1)});` + `tl.to("#${p}-pp${i}", { y: "+=500", rotation: "+=90", duration: ${r2(d - tTr - 0.85)}, ease: "power1.in" }, ${r2(tTr + 0.8)});`;
  js += `tl.fromTo("#s6-cor", { opacity: 0, scale: 2.6 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power4.in" }, ${tCor});`;
  js += `tl.fromTo("#${p}-cam", { y: 0 }, { y: 14, duration: 0.05, repeat: 3, yoyo: true, ease: "none" }, ${r2(tCor + 0.2)});`;
  js += idle(`${p}-v`, 0, d, 0) + idle(`${p}-sa`, 0.6, d, 1) + idle(`${p}-sb`, tTr, d, 2);
  js += `tl.fromTo("#${p}-clk", { rotation: 0, svgOrigin: "0 0" }, { rotation: 60, svgOrigin: "0 0", duration: ${d}, ease: "none" }, 0);`;
  files.s6 = scene(p, d, body, html, js, css);
}

// ======================= S7: took 4,002 marks and 37 pfennigs =======================
{
  const p = "s7", d = sceneDur(6);
  const tLid = 0.15, tNum = loc(6, at("4,002")), tPf = loc(6, at("37"));
  const r = rng(77);
  let coins = "", cjs = "";
  for (let i = 0; i < 18; i++) {
    const tx = -380 + r() * 760, ty = -60 + r() * 150, t = tLid + 0.25 + r() * 1.6;
    coins += `<g transform="translate(540,1600)"><g id="${p}-co${i}" opacity="0">${coin(0, 0, 24 + r() * 10, Math.round(r() * 40 - 20))}</g></g>`;
    cjs += `tl.fromTo("#${p}-co${i}", { opacity: 1, x: 0, y: 0 }, { x: ${Math.round(tx)}, duration: 0.6, ease: "none", immediateRender: false }, ${r2(t)});`;
    cjs += `tl.fromTo("#${p}-co${i}", { y: 0 }, { y: ${Math.round(-260 - r() * 200)}, duration: 0.28, ease: "power2.out", immediateRender: false }, ${r2(t)});`;
    cjs += `tl.to("#${p}-co${i}", { y: ${Math.round(ty)}, duration: 0.32, ease: "bounce.out" }, ${r2(t + 0.28)});`;
  }
  let notes = "", njs = "";
  for (let i = 0; i < 10; i++) {
    const t = tLid + 0.4 + i * 0.22;
    notes += `<g transform="translate(540,1560)"><g id="${p}-nt${i}" opacity="0">${banknote(0, 0, 0.9, 0, i % 3 ? "1000" : "100")}</g></g>`;
    njs += `tl.fromTo("#${p}-nt${i}", { opacity: 1, x: 0, y: 0, rotation: 0, scale: 0.6 }, { x: ${-300 + (i % 2) * 30}, y: ${-40 - i * 8}, rotation: ${Math.round(-20 + r() * 40)}, scale: 1, duration: 0.5, ease: "power2.out", immediateRender: false }, ${r2(t)});`;
  }
  const body = `<g>${wallInterior(p, { paper: "green-damask", wainscot: 1100, floor: 1500 })}${windowIn(p, 760, 260, 240, 480)}</g>
    ${beam(p, 880, 500, 700, 1560, 220, 480, 14, 8)}
    ${portrait(170, 900, 0.9)}
    ${place(`${p}-t`, 880, 2080, 1.4, person(`${p}-t`, { ...TREASURER, expr: "G" }))}
    ${place(`${p}-v`, 190, 2090, 1.45, person(`${p}-v`, { ...VOIGT_CAPT, expr: "H" }))}
    ${place(`${p}-s`, 560, 1830, 0.95, person(`${p}-s`, SOLDIER))}
    <rect x="-30" y="1500" width="${W + 60}" height="440" fill="url(#${p}-planks)"/><rect x="-30" y="1500" width="${W + 60}" height="12" fill="#000" opacity="0.25"/>
    <rect x="-30" y="1560" width="${W + 60}" height="400" fill="${C.wood}"/><rect x="-30" y="1556" width="${W + 60}" height="14" fill="${C.woodLight}"/>
    ${cashbox(`${p}-box`, 560, 1720, 1.05)}
    ${notes}${coins}`;
  const html = `
    <div id="s7-count" class="clip" data-start="0" data-duration="${d}">
      <div id="s7-num" class="tx">0</div>
      <div id="s7-unit" class="tx">МАРКИ</div>
      <div id="s7-pf" class="stamp">+ 37 ПФЕННИГОВ</div>
    </div>`;
  const css = `#s7-count { position: absolute; left: 0; top: 290px; width: ${W}px; }
    #s7-num { font-size: 230px; color: #f2c14e; }
    #s7-unit { font-size: 80px; margin-top: 6px; }
    #s7-pf { position: absolute; left: 290px; top: 410px; font-size: 64px; transform: rotate(-5deg); opacity: 0; }`;
  let js = camDrift(p, d, 1.0, 1.08, "50%", "80%");
  js += `tl.fromTo("#${p}-box-lid", { rotation: 0, svgOrigin: "-170 -150", y: 0 }, { rotation: -32, svgOrigin: "-170 -150", y: -30, duration: 0.3, ease: "back.out(2)" }, ${tLid});`;
  js += cjs + njs;
  js += `(function () { var o = { v: 0 }; var el = document.querySelector("#s7-num"); tl.fromTo(o, { v: 0 }, { v: 4002, duration: ${r2(Math.max(0.5, loc(6, at("marks")) - tNum + 0.3))}, ease: "power2.out", onUpdate: function () { el.textContent = Math.round(o.v).toString(); } }, ${r2(Math.max(0, tNum - 0.3))}); })();`;
  js += `tl.fromTo("#s7-num", { scale: 1 }, { scale: 1.12, duration: 0.12, ease: "power2.out", yoyo: true, repeat: 1 }, ${r2(loc(6, at("marks")))});`;
  js += `tl.fromTo("#s7-pf", { opacity: 0, scale: 2.4 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power4.in" }, ${tPf});`;
  js += armTo(`${p}-v`, "R", -40, 0.6, 0.25, "sine.inOut") + `tl.fromTo("#${p}-v-aR", { rotation: -40, svgOrigin: "60 -416" }, { rotation: 10, svgOrigin: "60 -416", duration: 0.25, ease: "sine.inOut", repeat: 9, yoyo: true, immediateRender: false }, 0.85);`;
  js += idle(`${p}-v`, 0, d, 0) + idle(`${p}-t`, 0, d, 1) + idle(`${p}-s`, 0, d, 2);
  js += `tl.fromTo("#${p}-t-head", { y: 0 }, { y: 10, duration: 0.6, ease: "sine.inOut", repeat: 4, yoyo: true }, 0.4);`;
  files.s7 = scene(p, d, body, html, js, css);
}

// ======================= S8: the receipt, signed with his old prison warden's name =======================
{
  const p = "s8", d = sceneDur(7);
  const tRec = loc(7, at("receipt")), tSig = loc(7, at("signed")), tWar = loc(7, at("prison"));
  // receipt lines: keep text clear of the caption band (y 1060–1260)
  const lines = [
    [430, 560, "РАСПИСКА", 84, "Archivo Black"],
    [530, 0, "Получено из городской казны", 40, "Playfair Display"],
    [590, 0, "Кёпеника на служебные нужды:", 40, "Playfair Display"],
    [700, 0, "4002 марки 37 пф.", 64, "Playfair Display"],
    [800, 0, "Подпись, 16 октября 1906", 36, "Playfair Display"],
  ];
  let txt = "", tjs = "";
  lines.forEach(([y, , s, fs, ff], i) => {
    txt += `<clipPath id="${p}-cl${i}"><rect id="${p}-clr${i}" x="140" y="${y - fs}" width="0" height="${fs + 24}"/></clipPath>
      <text x="${i === 0 ? 540 : 180}" y="${y}" text-anchor="${i === 0 ? "middle" : "start"}" font-family="${ff}, ${ff === "Playfair Display" ? "RuSerif" : "RuBlack"}, serif" font-style="${ff === "Playfair Display" ? "italic" : "normal"}" font-size="${fs}" fill="${C.inkBlue}" clip-path="url(#${p}-cl${i})">${s}</text>`;
    const t = i === 0 ? 0.1 : r2(0.15 + i * 0.32);
    tjs += `tl.fromTo("#${p}-clr${i}", { attr: { width: 0 } }, { attr: { width: 820 }, duration: ${i === 0 ? 0.3 : 0.45}, ease: "none" }, ${t});`;
  });
  // signature, drawn as a scribble path
  const sig = "M210,1380 c30,-80 50,-90 40,10 c-6,40 20,-60 50,-40 c20,14 -10,50 10,40 c20,-10 30,-60 50,-50 c16,8 0,50 16,46 c20,-6 24,-50 46,-46 c14,4 -4,40 14,40 c30,0 40,-70 60,-60 c18,10 -8,60 10,60 c40,0 120,-20 200,-40";
  const body = `<rect width="${W}" height="${H}" fill="${C.woodDark}"/>
    <g><rect width="${W}" height="${H}" fill="url(#${p}-planks)" opacity="0.8"/></g>
    <g id="${p}-paper"><g transform="rotate(-2 540 960)">
      <rect x="110" y="300" width="860" height="1360" fill="#000" opacity="0.35" transform="translate(16,20)"/>
      <rect x="110" y="300" width="860" height="1360" fill="${C.paper}" stroke="${C.paperDark}" stroke-width="6"/>
      ${strokes(81, 18, 120, 310, 960, 1650, ["#e8d8b0", "#f8eed6"], 80, 260, 20, 60, 0.5)}
      <rect x="150" y="340" width="780" height="1280" fill="none" stroke="#b8a070" stroke-width="4" stroke-dasharray="14 8"/>
      ${txt}
      <path d="M180,1440 H900" stroke="#7a6a50" stroke-width="3"/>
      <path id="${p}-sig" d="${sig}" fill="none" stroke="${C.inkBlue}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1600" stroke-dashoffset="1600"/>
      <g id="${p}-name" opacity="0"><text x="560" y="1500" text-anchor="middle" font-family="Playfair Display, RuSerif, serif" font-style="italic" font-size="54" fill="${C.inkBlue}">&#8212; фон Мальцан, капитан</text></g>
      <g transform="translate(820,880) rotate(-14)"><g id="${p}-seal" opacity="0"><circle r="96" fill="none" stroke="#c4242e" stroke-width="10"/><circle r="74" fill="none" stroke="#c4242e" stroke-width="4"/><text data-layout-ignore="" y="-10" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="30" fill="#c4242e">ОПЛАЧЕНО</text><text data-layout-ignore="" y="30" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="22" fill="#c4242e">КЁПЕНИК</text></g></g>
    </g></g>
    <g id="${p}-pen" transform="translate(210,1380)" opacity="0"><g transform="rotate(-35)"><path d="M0,0 L-12,-30 L12,-30 Z" fill="#2a2a2a"/><rect x="-10" y="-260" width="20" height="230" rx="8" fill="#3a2418"/><path d="M0,-260 C-60,-340 -40,-430 10,-470 C10,-400 30,-330 0,-260 Z" fill="#f4f0e6" stroke="#bdb6a6" stroke-width="3"/></g></g>
    <g transform="translate(880,1770) scale(1.0)"><g id="${p}-warden" opacity="0">
      <rect x="-150" y="-170" width="300" height="300" rx="16" fill="#3a3a44" stroke="${C.ink}" stroke-width="8"/>
      <g transform="translate(0,130) scale(0.42)">${person(`${p}-w`, { coat: "#2a2a30", coatDark: "#141418", trim: "#2a2a30", collar: "#5a5a64", pants: "#2a2a30", hat: "cap", hatColor: "#2a2a30", moustache: "walrus", hair: "#5a5a5a", age: 1, belt: C.black, buttons: "#c8c8d0", expr: "G" })}</g>
      ${[-110, -55, 0, 55, 110].map((x) => `<rect x="${x - 7}" y="-170" width="14" height="300" fill="#2a2a30"/>`).join("")}
    </g></g>`;
  const html = `<div id="s8-war" class="stamp clip" data-start="0" data-duration="${d}">= ЕГО ТЮРЕМЩИК!</div>`;
  const css = `#s8-war { left: 40px; top: 1690px; font-size: 44px; transform: rotate(-4deg); opacity: 0; }`;
  let js = camDrift(p, d, 1.0, 1.08, "40%", "72%");
  js += tjs;
  js += pop(`#${p}-seal`, r2(tRec), 2.4);
  // pen follows the signature while it draws
  const sigDur = r2(Math.max(0.8, tWar - tSig - 0.1));
  js += `tl.to("#${p}-sig", { strokeDashoffset: 0, duration: ${sigDur}, ease: "none" }, ${tSig});`;
  js += `(function () { var path = document.querySelector("#${p}-sig"); var pen = document.querySelector("#${p}-pen"); var L = 1600; try { L = path.getTotalLength(); } catch (e) {} var o = { k: 0 }; tl.fromTo(o, { k: 0 }, { k: 1, duration: ${sigDur}, ease: "none", onUpdate: function () { var pt; try { pt = path.getPointAtLength(o.k * L); } catch (e) { pt = { x: 210 + 600 * o.k, y: 1380 }; } pen.setAttribute("transform", "translate(" + pt.x.toFixed(1) + "," + pt.y.toFixed(1) + ")"); } }, ${tSig}); })();`;
  js += `tl.set("#${p}-pen", { opacity: 1 }, ${r2(tSig - 0.05)}); tl.to("#${p}-pen", { opacity: 0, duration: 0.2 }, ${r2(tSig + sigDur + 0.05)});`;
  js += `tl.fromTo("#${p}-name", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.25 }, ${r2(tSig + sigDur * 0.7)});`;
  js += pop(`#${p}-warden`, tWar, 0.2);
  js += `tl.fromTo("#s8-war", { opacity: 0, scale: 2.4 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power4.in" }, ${r2(tWar + 0.2)});`;
  js += `tl.fromTo("#${p}-w-head", { rotation: -4, svgOrigin: "0 -440" }, { rotation: 4, svgOrigin: "0 -440", duration: 0.4, ease: "sine.inOut", repeat: 3, yoyo: true }, ${r2(tWar)});`;
  files.s8 = scene(p, d, body, html, js, css);
}

// ======================= S9: the Kaiser laughed out loud =======================
{
  const p = "s9", d = sceneDur(8);
  const tLaugh = loc(8, at("laughed"));
  const paper = `<g transform="translate(540,1630)"><g id="${p}-paper"><g transform="rotate(-4)">
    <rect x="-250" y="-330" width="500" height="340" fill="#efe6cf" stroke="#8a7a5a" stroke-width="5"/>
    <text data-layout-ignore="" x="0" y="-286" text-anchor="middle" font-family="Playfair Display, RuSerif, serif" font-weight="700" font-size="34" fill="#2a2018">BERLINER ZEITUNG</text>
    <path d="M-230,-272 H230" stroke="#2a2018" stroke-width="3"/>
    <text data-layout-ignore="" x="0" y="-220" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="40" fill="#2a2018">ЛЖЕКАПИТАН</text>
    <text data-layout-ignore="" x="0" y="-176" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="40" fill="#b8262e">ОГРАБИЛ КЁПЕНИК!</text>
    <rect x="-220" y="-150" width="170" height="140" fill="#8a8070"/><path d="M-200,-20 q35,-90 70,0 z" fill="#5a5048"/><circle cx="-165" cy="-100" r="20" fill="#5a5048"/>
    ${[0, 1, 2, 3, 4, 5].map((k) => `<path d="M-30,${-140 + k * 22} H220" stroke="#6a6050" stroke-width="5"/>`).join("")}
  </g></g></g>`;
  const pillars = [60, 1020].map((x) => `<g transform="translate(${x},0)"><rect x="-50" y="0" width="100" height="1640" fill="#e8d8b0"/><rect x="-50" y="0" width="22" height="1640" fill="#fff" opacity="0.3"/><rect x="18" y="0" width="32" height="1640" fill="#000" opacity="0.12"/><rect x="-66" y="0" width="132" height="70" fill="${C.gold}"/><rect x="-66" y="1580" width="132" height="60" fill="${C.gold}"/></g>`).join("");
  const curtains = `<g id="${p}-curL"><path d="M0,0 H330 Q270,600 210,980 Q150,1300 0,1400 Z" fill="url(#${p}-curtain)"/></g><g id="${p}-curR"><path d="M${W},0 H${W - 330} Q${W - 270},600 ${W - 210},980 Q${W - 150},1300 ${W},1400 Z" fill="url(#${p}-curtain)"/></g>
    <path d="M0,0 H${W} V90 Q${W * 0.75},170 ${W / 2},100 Q${W * 0.25},170 0,90 Z" fill="#8a1520"/><path d="M0,90 Q${W * 0.25},170 ${W / 2},100 Q${W * 0.75},170 ${W},90" stroke="${C.gold}" stroke-width="10" fill="none"/>`;
  const court = [["g1", 160, 1700, 0.78, { ...SOLDIER, coat: "#f0ebe0", coatDark: "#bdb6a6", hat: "pickel", hatColor: "#c9c9d2", prop: "sword", moustache: "bushy", hair: "#8a8a8a", medals: true, epaulettes: true, belt: null, expr: "N" }],
    ["g2", 920, 1690, 0.76, { ...SOLDIER, coat: C.prussian, hat: "cap", prop: "sword", moustache: "walrus", hair: "#e8e2d8", belly: 1, medals: true, epaulettes: true, belt: null, expr: "N" }],
    ["sv", 780, 1600, 0.6, { coat: "#2a2a30", coatDark: "#141418", trim: "#2a2a30", collar: "#f4f0e6", pants: "#2a2a30", hair: "#e8e2d8", belt: null, buttons: C.gold, shirt: "#f4f0e6", tie: "#f4f0e6", moustache: "thin", expr: "N" }]];
  let courtSvg = "";
  court.forEach(([n, x, y, s, o]) => { courtSvg += place(`${p}-${n}`, x, y, s, person(`${p}-${n}`, o)); });
  const body = `<g><rect width="${W}" height="1640" fill="url(#${p}-damask)"/><rect y="1640" width="${W}" height="280" fill="#7a1a22"/>${strokes(91, 16, 0, 1650, W, 1920, ["#5a0f16", "#9a2a30"], 120, 300, 10, 30, 0.5)}
      <g transform="translate(540,620)"><rect x="-260" y="-300" width="520" height="560" fill="${C.goldDark}"/><rect x="-240" y="-280" width="480" height="520" fill="${C.gold}"/><rect x="-210" y="-250" width="420" height="460" fill="#3a4a5a"/><path d="M-210,210 L-60,-20 L40,120 L120,40 L210,210 Z" fill="#5a7a6a"/><circle cx="120" cy="-140" r="40" fill="#f6e0a0"/></g>
      ${pillars}</g>
    ${curtains}
    <g transform="translate(540,1250)"><circle r="200" fill="url(#${p}-lamp)"/></g>
    ${beam(p, 540, 0, 540, 1700, 220, 760, 20, 9)}
    ${courtSvg}
    ${place(`${p}-k`, 540, 1980, 1.06, person(`${p}-k`, { ...KAISER, expr: "N" }))}
    ${paper}`;
  const html = `<div id="s9-h1" class="tx clip" data-start="0" data-duration="${d}">ХА!</div><div id="s9-h2" class="tx clip" data-start="0" data-duration="${d}">ХА!</div><div id="s9-h3" class="tx clip" data-start="0" data-duration="${d}">ХА-ХА!</div>
    <div id="s9-name" class="card clip" data-start="0" data-duration="${d}">КАЙЗЕР ВИЛЬГЕЛЬМ II</div>`;
  const css = `#s9-h1, #s9-h2, #s9-h3 { position: absolute; font-size: 130px; color: #f2c14e; opacity: 0; }
    #s9-h1 { left: 120px; top: 380px; transform: rotate(-12deg); } #s9-h2 { left: 680px; top: 520px; transform: rotate(10deg); } #s9-h3 { left: 250px; top: 760px; transform: rotate(-4deg); font-size: 150px; }
    #s9-name { left: 230px; top: 290px; width: 620px; font-size: 40px; text-align: center; padding: 12px 10px; }`;
  let js = camDrift(p, d, 1.12, 1.0, "50%", "62%");
  js += `tl.fromTo("#${p}-curL", { skewX: -2, svgOrigin: "0 0" }, { skewX: 2, svgOrigin: "0 0", duration: 1.4, ease: "sine.inOut", repeat: 3, yoyo: true }, 0);`;
  js += `tl.fromTo("#${p}-curR", { skewX: 2, svgOrigin: "${W} 0" }, { skewX: -2, svgOrigin: "${W} 0", duration: 1.6, ease: "sine.inOut", repeat: 3, yoyo: true }, 0);`;
  js += pop("#s9-name", 0.1, 0.5) + `tl.to("#s9-name", { opacity: 0, duration: 0.25 }, ${r2(tLaugh - 0.3)});`;
  js += idle(`${p}-k`, 0, tLaugh, 0);
  js += face(`${p}-k`, "S", r2(tLaugh - 0.6)) + face(`${p}-k`, "H", tLaugh);
  js += `tl.fromTo("#${p}-k-body", { rotation: -2.5, svgOrigin: "0 0" }, { rotation: 2.5, svgOrigin: "0 0", duration: 0.12, ease: "sine.inOut", repeat: ${Math.floor((d - tLaugh) / 0.12) - 1}, yoyo: true, immediateRender: false }, ${tLaugh});`;
  js += `tl.fromTo("#${p}-k-head", { rotation: -10, svgOrigin: "0 -440" }, { rotation: 6, svgOrigin: "0 -440", duration: 0.24, ease: "sine.inOut", repeat: ${Math.floor((d - tLaugh) / 0.24) - 1}, yoyo: true, immediateRender: false }, ${tLaugh});`;
  js += `tl.to("#${p}-paper", { y: 300, rotation: 8, duration: 0.35, ease: "power2.in" }, ${r2(tLaugh - 0.55)});`;
  js += `tl.fromTo("#${p}-paper", { y: 300, rotation: 8 }, { y: 286, rotation: 11, duration: 0.12, ease: "sine.inOut", repeat: ${Math.floor((d - tLaugh) / 0.12) - 1}, yoyo: true, immediateRender: false }, ${tLaugh});`;
  js += armTo(`${p}-k`, "L", 40, 0.2, 0.3, "sine.out") + armTo(`${p}-k`, "R", -40, 0.2, 0.3, "sine.out");
  ["g1", "g2", "sv"].forEach((n, i) => {
    const id = `${p}-${n}`, t = r2(tLaugh + 0.35 + i * 0.2);
    js += idle(id, 0, t, i) + face(id, "H", t);
    js += `tl.fromTo("#${id}-body", { y: 0 }, { y: -10, duration: 0.14, ease: "sine.inOut", repeat: ${Math.max(1, Math.floor((d - t) / 0.14) - 1)}, yoyo: true, immediateRender: false }, ${t});`;
  });
  ["#s9-h1", "#s9-h2", "#s9-h3"].forEach((s, i) => { js += pop(s, r2(tLaugh + 0.05 + i * 0.3), 0.2) + `tl.fromTo("${s}", { y: 0 }, { y: -40, duration: 1.2, ease: "sine.out", immediateRender: false }, ${r2(tLaugh + 0.05 + i * 0.3)});`; });
  files.s9 = scene(p, d, body, html, js, css);
}

// ======================= S10: caught — folk hero — pardoned =======================
{
  const p = "s10", d = sceneDur(9);
  const tHero = loc(9, at("folk")), tPard = loc(9, at("pardoned"));
  const crowd = [];
  let crowdSvg = "";
  const r = rng(101);
  const spots = [];
  for (let i = 0; i < 14; i++) { const side = i % 2 ? 1 : -1; const k = Math.floor(i / 2); spots.push([540 + side * (180 + k * 70 + r() * 30), 1560 + (k % 3) * 70 + r() * 30, 0.42 + (k % 3) * 0.05, side]); }
  spots.sort((a, b) => a[1] - b[1]);
  spots.forEach(([x, y, s, side], i) => { const id = `${p}-c${i}`; crowd.push([id, side]); crowdSvg += place(id, x, y, s, townsperson(id, 300 + i * 11)); });
  let hats = "";
  for (let i = 0; i < 8; i++) hats += `<g transform="translate(${f1(120 + r() * 840)},${f1(1300 + r() * 200)})"><g id="${p}-hat${i}" opacity="0">${i % 2 ? `<path d="M-40,0 C-40,-60 40,-60 40,0 Z" fill="#1f1c1a"/><path d="M-60,0 h120" stroke="#1f1c1a" stroke-width="10"/>` : `<rect x="-28" y="-70" width="56" height="70" fill="#2a2420"/><path d="M-46,0 h92" stroke="#2a2420" stroke-width="10"/>`}</g></g>`;
  let conf = "";
  for (let i = 0; i < 40; i++) conf += `<rect id="${p}-cf${i}" x="${f1(r() * W)}" y="-40" width="18" height="30" fill="${pick(r, ["#e8403a", "#f2c14e", "#3a8ae8", "#f4f0e6", "#4ab84a"])}" opacity="0"/>`;
  const bars = `<g id="${p}-bars" transform="translate(0,-1200)">${Array.from({ length: 9 }, (_, i) => `<rect x="${40 + i * 125}" y="0" width="34" height="1950" fill="#2a2a30"/><rect x="${44 + i * 125}" y="0" width="8" height="1950" fill="#6a6a78"/>`).join("")}<rect x="0" y="980" width="${W}" height="40" fill="#2a2a30"/></g>`;
  const lv = leaves(p, 8, 1010, d);
  const body = `${squareBg(p, 3)}
    ${pigeon(`${p}-pg0`, 140, 1900, 0.75)}
    ${crowdSvg}
    ${place(`${p}-v`, 540, 1830, 0.72, person(`${p}-v`, { ...VOIGT_CAPT, expr: "G" }))}
    ${place(`${p}-g`, 760, 1840, 0.72, person(`${p}-g`, { ...GENDARME, expr: "G" }))}
    ${lv.svg}${hats}${conf}${bars}
    <g transform="translate(540,620)"><g id="${p}-scroll" opacity="0">
      <rect x="-330" y="-260" width="660" height="520" fill="${C.paper}" stroke="${C.paperDark}" stroke-width="8"/>
      <rect x="-360" y="-290" width="720" height="50" rx="25" fill="${C.paperDark}"/><rect x="-360" y="240" width="720" height="50" rx="25" fill="${C.paperDark}"/>
      <text x="0" y="-150" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="80" fill="${C.ink}">ПОМИЛОВАН</text>
      <text x="0" y="-80" text-anchor="middle" font-family="Playfair Display, RuSerif, serif" font-style="italic" font-size="40" fill="${C.inkBlue}">по указу Его Величества</text>
      <text x="0" y="-26" text-anchor="middle" font-family="Playfair Display, RuSerif, serif" font-style="italic" font-size="40" fill="${C.inkBlue}">кайзера</text>
      <path d="M-180,60 c40,-60 80,40 120,-10 c30,-40 60,30 100,0 c30,-20 60,10 120,-6" stroke="${C.inkBlue}" stroke-width="6" fill="none" stroke-linecap="round"/>
      <g transform="translate(190,150)"><g id="${p}-seal" opacity="0"><circle r="80" fill="#b8262e"/><circle r="62" fill="none" stroke="#e8a0a0" stroke-width="5"/><path d="M-30,10 l30,-50 l30,50 z M-36,20 h72" stroke="#f4d0c0" stroke-width="7" fill="none"/><path d="M-30,70 l-20,70 l30,-20 l20,30 l10,-70 z" fill="#b8262e"/></g></g>
    </g></g>`;
  const html = `<div id="s10-hero" class="tx clip" data-start="0" data-duration="${d}">НАРОДНЫЙ ГЕРОЙ!</div>`;
  const css = `#s10-hero { position: absolute; left: 0; top: 300px; width: ${W}px; font-size: 88px; color: #f2c14e; opacity: 0; }`;
  let js = camDrift(p, d, 1.0, 1.08, "50%", "75%") + skyJs(p, d) + parallax(p, d) + lv.js;
  // caught: the gendarme grabs him, bars slam down
  js += startAt(`${p}-g`, 500 / 0.72) + walk(`${p}-g`, 0, 0.5, { step: 0.25, arms: false }) + move(`${p}-g`, 0, 0.5, 0, 0, "power2.out");
  js += armTo(`${p}-g`, "L", 70, 0.45, 0.2);
  js += face(`${p}-v`, "S", 0.45) + `tl.fromTo("#${p}-v-body", { x: -5 }, { x: 5, duration: 0.05, ease: "none", repeat: 9, yoyo: true }, 0.5);`;
  js += `tl.to("#${p}-bars", { y: 0, duration: 0.3, ease: "bounce.out" }, 0.6);`;
  // folk hero: bars fly up, crowd rushes in cheering, hats in the air
  js += `tl.to("#${p}-bars", { y: -2100, duration: 0.45, ease: "power3.in" }, ${r2(tHero - 0.35)});`;
  js += `tl.to("#${p}-g-mv", { x: ${f1(700 / 0.72)}, duration: 0.6, ease: "power2.in" }, ${r2(tHero - 0.3)});`;
  js += face(`${p}-v`, "H", tHero) + armTo(`${p}-v`, "L", 150, tHero, 0.3) + armTo(`${p}-v`, "R", -150, tHero, 0.3);
  js += `tl.fromTo("#${p}-v-mv", { y: 0 }, { y: -40, duration: 0.25, ease: "sine.out", repeat: ${Math.floor((d - tHero) / 0.25) - 1}, yoyo: true, immediateRender: false }, ${tHero});`;
  crowd.forEach(([id, side], i) => {
    js += startAt(id, side * 600) + face(id, "H", tHero);
    js += walk(id, r2(tHero - 0.4), r2(tHero + 0.5), { step: 0.2, arms: false }) + move(id, r2(tHero - 0.4), 0.9, 0, 0, "power2.out");
    js += armTo(id, "L", 140, r2(tHero + 0.5 + (i % 4) * 0.05), 0.25) + armTo(id, "R", -140, r2(tHero + 0.5 + (i % 4) * 0.05), 0.25);
    js += `tl.fromTo("#${id}-body", { y: 0 }, { y: -26, duration: 0.2, ease: "sine.out", repeat: ${Math.floor((d - tHero - 0.6) / 0.2) - 1}, yoyo: true, immediateRender: false }, ${r2(tHero + 0.6 + (i % 3) * 0.07)});`;
  });
  for (let i = 0; i < 8; i++) js += `tl.fromTo("#${p}-hat${i}", { opacity: 1, y: 0, rotation: 0 }, { y: -1700, rotation: ${i % 2 ? 540 : -540}, duration: 1.6, ease: "power1.out", immediateRender: false }, ${r2(tHero + 0.5 + i * 0.07)});`;
  const cr = rng(303);
  for (let i = 0; i < 40; i++) js += `tl.fromTo("#${p}-cf${i}", { opacity: 1, y: 0, rotation: 0 }, { y: ${Math.round(1500 + cr() * 500)}, x: ${Math.round(-120 + cr() * 240)}, rotation: ${Math.round(-720 + cr() * 1440)}, duration: ${r2(2.4 + cr() * 1.4)}, ease: "none", immediateRender: false }, ${r2(tHero + 0.2 + cr() * 1.2)});`;
  js += `tl.fromTo("#s10-hero", { opacity: 0, scale: 2 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, ${r2(tHero + 0.15)});`;
  js += `tl.to("#s10-hero", { opacity: 0, y: -60, duration: 0.25 }, ${r2(tPard - 0.5)});`;
  js += `tl.fromTo("#${p}-scroll", { opacity: 0, y: -700, rotation: -8 }, { opacity: 1, y: 0, rotation: -2, duration: 0.5, ease: "back.out(1.4)" }, ${r2(tPard - 0.4)});`;
  js += `tl.fromTo("#${p}-seal", { opacity: 0, scale: 3 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power4.in" }, ${r2(tPard + 0.35)});`;
  js += `tl.fromTo("#${p}-cam", { y: 0 }, { y: 12, duration: 0.05, repeat: 3, yoyo: true, ease: "none", immediateRender: false }, ${r2(tPard + 0.55)});`;
  files.s10 = scene(p, d, body, html, js, css);
}

// ======================= captions (same style as meat-rain) =======================
{
  const ws = JSON.parse(fs.readFileSync(path.join(OUT, "assets/words_ru.json"), "utf8")); // the title carries the hook line
  const groups = [];
  let g = [];
  ws.forEach((w, i) => {
    g.push(w);
    const next = ws[i + 1];
    const endSentence = /[.!?]"?$/.test(w.text);
    const pause = next ? next.start - w.end >= 0.15 : true;
    if (!next || endSentence || g.length >= 3 || (pause && g.length >= 2) || /,$/.test(w.text)) { groups.push(g); g = []; }
  });
  let html = "", js = "";
  groups.forEach((grp, gi) => {
    const s = Math.max(grp[0].start - 0.05, 0), e = grp[grp.length - 1].end + 0.12;
    const nextS = groups[gi + 1] ? groups[gi + 1][0].start - 0.05 : e + 1;
    const end = Math.min(e + 0.25, nextS);
    html += `<div id="cap-g${gi}" class="cap-g">${grp.map((w, wi) => `<span id="cap-g${gi}-w${wi}" class="cap-w">${w.text.replace(/[,.]$/, "").replace(/"/g, "&quot;")}</span>`).join(" ")}</div>\n`;
    js += `tl.fromTo("#cap-g${gi}", { opacity: 0, y: 24, scale: 0.92 }, { opacity: 1, y: 0, scale: 1, duration: 0.14, ease: "back.out(2)" }, ${r2(s)});\n`;
    grp.forEach((w, wi) => {
      js += `tl.fromTo("#cap-g${gi}-w${wi}", { color: "${C.cream}", scale: 1 }, { color: "#ffcf4a", scale: 1.08, duration: 0.08, ease: "power2.out", immediateRender: false }, ${r2(w.start)});\n`;
      js += `tl.to("#cap-g${gi}-w${wi}", { color: "${C.cream}", scale: 1, duration: 0.12, ease: "power2.in" }, ${r2(Math.max(w.end, w.start + 0.12))});\n`;
    });
    js += `tl.to("#cap-g${gi}", { opacity: 0, duration: 0.1, ease: "power2.in" }, ${r2(end - 0.1)});\n`;
    js += `tl.set("#cap-g${gi}", { opacity: 0, visibility: "hidden" }, ${r2(end)});\n`;
  });
  files.captions = `<template>
  <style>
    #root { position: absolute; inset: 0; pointer-events: none; }
    .cap-g { position: absolute; left: 0; width: ${W}px; top: 1090px; text-align: center; opacity: 0; padding: 0 200px 0 130px; box-sizing: border-box;
      font-family: "Archivo Black", "RuBlack", sans-serif; font-size: 64px; line-height: 1.08; color: ${C.cream}; -webkit-text-stroke: 9px ${C.ink}; paint-order: stroke fill; text-shadow: 0 7px 0 rgba(36,22,15,0.6); text-transform: uppercase; overflow: visible; }
    .cap-w { display: inline-block; margin: 0 0.07em; }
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

// ======================= index =======================
const ids = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"];
const hosts = ids.map((id, i) => `      <div id="${id}" data-composition-id="${id}" data-composition-src="compositions/${id}.html" data-start="${CUTS[i]}" data-duration="${sceneDur(i)}" data-track-index="1" data-track-kind="graphics" data-width="${W}" data-height="${H}" style="z-index:1"></div>`).join("\n");
const sfx = [];
let tr = 5;
const add = (id, src, t, vol, extra = "") => sfx.push(`      <audio id="${id}" class="clip" src="assets/${src}" data-start="${r2(t)}" data-track-index="${tr++}" data-volume="${vol}"${extra}></audio>`);
CUTS.slice(1, -1).forEach((t, i) => add(`sfx-wh${i}`, "sfx-whoosh.mp3", t - 0.25, 0.22));
add("sfx-march1", "sfx-march.mp3", 0, 0.32, ` data-duration="4.95" data-fade-out="0.4"`);
add("sfx-march2", "sfx-march.mp3", CUTS[3], 0.3, ` data-duration="1.6" data-fade-out="0.3"`);
add("sfx-march3", "sfx-march.mp3", at("they") + 0.05, 0.32, ` data-duration="${r2(CUTS[5] - at("they"))}" data-fade-out="0.4"`);
add("sfx-coins", "sfx-coins.mp3", CUTS[6] + 0.3, 0.5);
add("sfx-sign", "sfx-sign.mp3", at("signed") - 0.1, 0.55);
if (fs.existsSync(path.join(OUT, "assets/sfx-laugh.mp3"))) add("sfx-laugh", "sfx-laugh.mp3", at("laughed") - 0.05, 0.6);
add("sfx-cheer", "sfx-cheer.mp3", at("folk") - 0.1, 0.45, ` data-fade-out="0.6"`);
const music = fs.existsSync(path.join(OUT, "assets/music.mp3")) ? `      <audio id="music" class="clip" src="assets/music.mp3" data-start="0" data-duration="${DUR}" data-track-index="4" data-volume="0.13" data-fade-out="1.2"></audio>` : "";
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
  <style>@font-face{font-family:'RuBlack';src:url('assets/rubik.woff2') format('woff2');font-weight:100 900;font-style:normal;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;}@font-face{font-family:'RuSerif';src:url('assets/playfair.woff2') format('woff2');font-weight:100 900;font-style:normal;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;}@font-face{font-family:'RuSerif';src:url('assets/playfair-i.woff2') format('woff2');font-weight:100 900;font-style:italic;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;}</style>
</head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${DUR}" data-width="${W}" data-height="${H}">
${hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="${DUR}" data-track-index="2" data-track-kind="captions" data-width="${W}" data-height="${H}" style="z-index:10"></div>
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="${VO_OFFSET}" data-track-index="3" data-volume="1"></audio>
${music}
${sfx.join("\n")}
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
