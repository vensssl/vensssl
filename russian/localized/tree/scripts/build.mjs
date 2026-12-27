// Generates index.html and compositions/*.html for "Riga vs Tallinn: who had the first Christmas tree?", 1080x1920.
// Same pipeline and look as "The Fake Captain": painted-cartoon SVG scenes + GSAP, a living background in every shot,
// ElevenLabs narration with word timings, pop captions, ElevenLabs music and sound effects.
// Run: node scripts/build.mjs
import fs from "node:fs";
import path from "node:path";
import { W, H, rng, f1, pick, C, artDefs, sky, skyJs, townhouse, wallInterior, windowIn, person, REG, resetReg, beam, strokes } from "./art.mjs";
import {
  X, snowGround, snowfall, fir, xmasTree, flag, flagDefs, flagJs, blackheads, tallinnHall, snowRoof, billboard, giftBox, podium, camera,
  RIGA_MERCH, TALLINN_MERCH, RIGA_MAYOR, TALLINN_MAYOR, medievalFolk, modernFolk,
} from "./xmas.mjs";

const OUT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const VO_OFFSET = 0.3;
const r2 = (n) => Math.round(n * 100) / 100;

// ---------- words (ElevenLabs Scribe on narration take A) ----------
const words = JSON.parse(fs.readFileSync(path.join(OUT, "assets/words.json"), "utf8")).map((w) => ({ ...w, start: r2(w.start + VO_OFFSET), end: r2(w.end + VO_OFFSET) }));
const norm = (s) => s.toLowerCase().replace(/[^a-z0-9-]/g, "");
function at(text, n = 0) {
  const hits = words.filter((w) => norm(w.text) === norm(text));
  if (!hits[n]) throw new Error("word not found: " + text + " #" + n);
  return hits[n].start;
}
const VO_END = words[words.length - 1].end;

// Scene cuts land just before the word that needs the new picture.
const CUTS = [0, r2(at("riga") - 0.12), r2(at("tallinn") - 0.11), r2(at("best") - 0.33), r2(at("in", 2) - 0.09), r2(at("latvias") - 0.09), r2(at("rigas", 1) - 0.11), r2(at("city") - 0.34), r2(VO_END + 2.6)];
const DUR = CUTS[CUTS.length - 1];
const sceneDur = (i) => r2(CUTS[i + 1] - CUTS[i]);
const loc = (i, abs) => r2(abs - CUTS[i]);

// ---------- shared defs / overlay / wrapper ----------
function defs(p) {
  return `<defs>${artDefs(p)}${flagDefs}
    <radialGradient id="${p}-vig" cx="0.5" cy="0.48" r="0.75">
      <stop offset="0.65" stop-color="#0e1630" stop-opacity="0"/><stop offset="1" stop-color="#0e1630" stop-opacity="0.34"/>
    </radialGradient>
    <linearGradient id="${p}-dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e1630" stop-opacity="0"/><stop offset="1" stop-color="#ffb070" stop-opacity="0.16"/></linearGradient>
  </defs>`;
}
const overlay = (p) => `<rect width="${W}" height="${H}" fill="url(#${p}-dusk)"/><rect width="${W}" height="${H}" fill="url(#${p}-vig)"/>`;
const TEXT_CSS = `
    .tx { font-family: "Archivo Black", "RuBlack", sans-serif; color: ${C.cream}; -webkit-text-stroke: 9px ${C.ink}; paint-order: stroke fill; text-shadow: 0 8px 0 rgba(36,22,15,0.55); line-height: 0.95; text-align: center; }
    .card { position: absolute; background: ${C.paper}; border: 8px solid ${C.ink}; border-radius: 18px; box-shadow: 0 14px 0 rgba(36,22,15,0.5); font-family: "Archivo Black", "RuBlack", sans-serif; color: ${C.ink}; }
    .stamp { position: absolute; font-family: "Archivo Black", "RuBlack", sans-serif; color: #c4242e; border: 10px solid #c4242e; border-radius: 14px; padding: 6px 26px; text-align: center; background: rgba(255,243,220,0.88); white-space: nowrap; }
    .lv { color: #c8404a; } .ee { color: #4a9af0; }`;
function scene(id, dur, svgBody, extraHtml, script, css = "") {
  script += ambient(id, dur);
  resetReg();
  return `<template>
  <style>
    #root { position: absolute; inset: 0; overflow: hidden; background: #24304a; }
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
const place = (id, x, y, s, inner, flip = false) => `<g transform="translate(${x},${y}) scale(${flip ? -s : s},${s})"><g id="${id}-mv">${inner}</g></g>`;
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
const slam = (sel, t, from = 2.4) => `tl.fromTo("${sel}", { opacity: 0, scale: ${from} }, { opacity: 1, scale: 1, duration: 0.22, ease: "power4.in" }, ${r2(t)});`;
const out = (sel, t, dur = 0.2) => `tl.to("${sel}", { opacity: 0, duration: ${dur} }, ${r2(t)});`;
const camDrift = (p, dur, s0, s1, ox = "50%", oy = "55%", x0 = 0, x1 = 0) => `tl.fromTo("#${p}-cam", { scale: ${s0}, x: ${x0}, transformOrigin: "${ox} ${oy}" }, { scale: ${s1}, x: ${x1}, duration: ${dur}, ease: "sine.inOut" }, 0);`;
const shake = (p, t, amp = 14) => `tl.fromTo("#${p}-cam", { y: 0 }, { y: ${amp}, duration: 0.05, repeat: 3, yoyo: true, ease: "none", immediateRender: false }, ${r2(t)});`;
// pop a tree's ornaments, star and lights in, a twinkle on the star after
const decorate = (id, t) => `tl.fromTo("#${id}-orn", { opacity: 0, scale: 0.6, svgOrigin: "0 -400" }, { opacity: 1, scale: 1, svgOrigin: "0 -400", duration: 0.35, ease: "back.out(2.5)" }, ${r2(t)});
  tl.fromTo("#${id}-gar", { opacity: 0 }, { opacity: 1, duration: 0.3 }, ${r2(t + 0.1)});
  tl.fromTo("#${id}-star", { opacity: 0, scale: 0.2, svgOrigin: "0 -850" }, { opacity: 1, scale: 1, svgOrigin: "0 -850", duration: 0.35, ease: "back.out(3)" }, ${r2(t + 0.25)});
  tl.fromTo("#${id}-lt", { opacity: 0 }, { opacity: 1, duration: 0.2 }, ${r2(t + 0.15)});`;
const hideDeco = (id) => `tl.set(["#${id}-orn", "#${id}-gar", "#${id}-star", "#${id}-lt"], { opacity: 0 }, 0);`;
const sway = (id, d, a = 1.5, per = 1.4, oy = 0) => `tl.fromTo("#${id}", { rotation: ${-a}, svgOrigin: "0 ${oy}" }, { rotation: ${a}, svgOrigin: "0 ${oy}", duration: ${per}, ease: "sine.inOut", repeat: ${Math.ceil(d / per)}, yoyo: true }, 0);`;

// ---------- the background never stands still ----------
function ambient(p, d) {
  let s = "";
  REG.peek.forEach((id, i) => { const per = r2(0.55 + (i % 5) * 0.14); s += `tl.fromTo("#${id}", { x: 0, y: 0 }, { x: ${i % 2 ? 5 : -5}, y: -8, duration: ${per}, ease: "sine.inOut", repeat: ${Math.ceil(d / per)}, yoyo: true }, ${r2((i % 7) * 0.09)});`; });
  REG.smoke.forEach((id, j) => { for (let k = 0; k < 4; k++) s += `tl.fromTo("#${id}-${k}", { x: 0, y: 0, scale: 0.4, opacity: 0.8 }, { x: ${40 + (j % 3) * 10}, y: -200, scale: 1.9, opacity: 0, duration: 2.4, ease: "sine.out", repeat: ${Math.ceil(d / 2.4) + 1} }, ${r2(k * 0.6)});`; });
  REG.people.forEach((id, i) => {
    const per = 2.4 + (i % 5) * 0.45;
    for (let t = 0.35 + (i % 7) * 0.31; t < d - 0.1; t += per) s += `tl.set("#${id}-blink", { opacity: 1 }, ${r2(t)}); tl.set("#${id}-blink", { opacity: 0 }, ${r2(t + 0.1)});`;
  });
  REG.dust.forEach((id, i) => { const per = r2(1.6 + (i % 4) * 0.35); s += `tl.fromTo("#${id}", { x: 0, y: 0, opacity: 0.25 }, { x: ${i % 2 ? 26 : -26}, y: -50, opacity: 0.9, duration: ${per}, ease: "sine.inOut", repeat: ${Math.ceil(d / per)}, yoyo: true }, ${r2((i % 5) * 0.13)});`; });
  REG.flicker.forEach((id, i) => { s += `tl.fromTo("#${id}", { filter: "brightness(0.8)" }, { filter: "brightness(1.25)", duration: ${r2(0.35 + (i % 3) * 0.1)}, ease: "steps(2)", repeat: ${Math.ceil(d / 0.35)}, yoyo: true }, 0);`; });
  return s;
}
const parallax = (p, d, k = 1) => `tl.fromTo("#${p}-L0", { x: 0, scale: 1, svgOrigin: "540 900" }, { x: ${-30 * k}, scale: 0.95, svgOrigin: "540 900", duration: ${d}, ease: "sine.inOut" }, 0);
  tl.fromTo("#${p}-L1", { x: 0, scale: 1, svgOrigin: "540 1300" }, { x: ${-14 * k}, scale: 0.975, svgOrigin: "540 1300", duration: ${d}, ease: "sine.inOut" }, 0);`;

// a burst of baubles flying off a point (tug-of-war, celebrations)
function baubles(p, tag, n, cx, cy, seed, t0) {
  const r = rng(seed);
  let svg = "", js = "";
  for (let i = 0; i < n; i++) {
    const c = pick(r, ["#d8302e", "#f2c14e", "#3a7ad8", "#e86a2a", "#c03aa0", "#f4f0e6"]), t = r2(t0 + r() * 1.6);
    svg += `<g transform="translate(${cx},${cy})"><g id="${p}-${tag}${i}" opacity="0"><circle r="${f1(14 + r() * 8)}" fill="${c}" stroke="#2a1a10" stroke-width="3"/><circle cx="-5" cy="-5" r="4" fill="#fff" opacity="0.7"/></g></g>`;
    js += `tl.fromTo("#${p}-${tag}${i}", { opacity: 1, x: 0 }, { x: ${Math.round(-420 + r() * 840)}, duration: 0.8, ease: "none", immediateRender: false }, ${t});`;
    js += `tl.fromTo("#${p}-${tag}${i}", { y: 0 }, { y: ${Math.round(-200 - r() * 260)}, duration: 0.35, ease: "power2.out", immediateRender: false }, ${t});`;
    js += `tl.to("#${p}-${tag}${i}", { y: ${Math.round(260 + r() * 200)}, duration: 0.45, ease: "power2.in" }, ${r2(t + 0.35)});`;
  }
  return { svg, js };
}

const files = {};

// ======================= S1: hook — Riga and Tallinn in a tug-of-war over one Christmas tree =======================
{
  const p = "s1", d = sceneDur(0);
  const sn = snowfall(p, 46, 101, d);
  let crowd = "";
  const crowdIds = [];
  [[60, 1420, 0.34], [150, 1440, 0.36], [930, 1440, 0.36], [1020, 1420, 0.34], [330, 1400, 0.3], [750, 1400, 0.3]].forEach(([x, y, s], i) => { const id = `${p}-c${i}`; crowdIds.push(id); crowd += place(id, x, y, s, medievalFolk(id, 40 + i * 7)); });
  const bb = baubles(p, "bb", 10, 540, 1500, 13, r2(at("fighting") - 0.1));
  const body = `<g id="${p}-L0">${sky(p, 540, 560)}</g>
    <g id="${p}-L1">
      ${blackheads(p, 250, 1320, 0.62)}
      ${tallinnHall(p, 800, 1320, 0.56)}
      ${flag(`${p}-flv`, 80, 1330, 0.8, "lv")}${flag(`${p}-fee`, 990, 1330, 0.8, "ee", { pole: 360 })}
    </g>
    ${snowGround(5, 1310)}
    ${fir(40, 1420, 0.45, 3)}${fir(1050, 1420, 0.45, 4)}
    ${crowd}
    <g id="${p}-tug">
      ${xmasTree(`${p}-tree`, 540, 1830, 0.6, { seed: 21 })}
      ${place(`${p}-rm`, 250, 1950, 0.78, person(`${p}-rm`, { ...RIGA_MERCH, expr: "G" }))}
      ${place(`${p}-tm`, 830, 1950, 0.78, person(`${p}-tm`, { ...TALLINN_MERCH, expr: "G" }))}
    </g>
    ${bb.svg}${sn.svg}`;
  const html = `
    <div id="s1-title" class="clip" data-start="0" data-duration="${d}">
      <div id="s1-t1" class="tx">У КОГО БЫЛА ПЕРВАЯ</div>
      <div id="s1-t2" class="tx">ЁЛКА?</div>
      <div id="s1-t3" class="tx"><span class="lv">РИГА</span> или <span class="ee">ТАЛЛИН</span></div>
    </div>`;
  const css = `
    #s1-title { position: absolute; left: 60px; top: 280px; width: 960px; z-index: 5; }
    #s1-t1 { font-size: 66px; white-space: nowrap; }
    #s1-t2 { font-size: 120px; color: #f2c14e; margin-top: 10px; }
    #s1-t3 { font-size: 78px; margin-top: 22px; letter-spacing: 0.04em; }`;
  let js = camDrift(p, d, 1.0, 1.07, "50%", "75%") + skyJs(p, d) + parallax(p, d) + sn.js + bb.js;
  js += flagJs(`${p}-flv`, d) + flagJs(`${p}-fee`, d, 1);
  js += `tl.fromTo("#s1-t1", { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 0.05);`;
  js += `tl.fromTo("#s1-t2", { opacity: 0, scale: 1.6, rotation: -6, transformOrigin: "50% 60%" }, { opacity: 1, scale: 1, rotation: -2, duration: 0.3, ease: "back.out(2.5)" }, 0.9);`;
  js += `tl.fromTo("#s1-t3", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, ${r2(at("baltic"))});`;
  // the tug: both grab the tree and yank it back and forth
  js += armTo(`${p}-rm`, "R", -78, 0.05, 0.3) + armTo(`${p}-tm`, "L", 78, 0.05, 0.3);
  js += `tl.fromTo("#${p}-tug", { x: -34 }, { x: 34, duration: 0.32, ease: "sine.inOut", repeat: ${Math.floor(d / 0.32)}, yoyo: true }, 0.3);`;
  js += `tl.fromTo("#${p}-tree", { rotation: 6, svgOrigin: "0 0" }, { rotation: -6, svgOrigin: "0 0", duration: 0.32, ease: "sine.inOut", repeat: ${Math.floor(d / 0.32)}, yoyo: true }, 0.3);`;
  js += `tl.fromTo(["#${p}-rm-body", "#${p}-tm-body"], { rotation: -4, svgOrigin: "0 0" }, { rotation: 4, svgOrigin: "0 0", duration: 0.32, ease: "sine.inOut", repeat: ${Math.floor(d / 0.32)}, yoyo: true }, 0.3);`;
  crowdIds.forEach((id, i) => { js += idle(id, 0, d, i % 3) + face(id, i % 2 ? "H" : "S", r2(at("fighting") + (i % 3) * 0.1)); });
  files.s1 = scene(p, d, body, html, js, css);
}

// ======================= S2: Riga, 1510 — the world's first decorated tree? =======================
{
  const p = "s2", d = sceneDur(1);
  const tTree = loc(1, at("tree", 1)), tDec = loc(1, at("decorated")), tYear = loc(1, at("1510")), tFirst = loc(1, at("first"));
  const sn = snowfall(p, 40, 202, d);
  let folk = "";
  const ids = [];
  [[130, 1590, 0.42], [230, 1610, 0.44], [860, 1600, 0.44], [960, 1585, 0.42]].forEach(([x, y, s], i) => { const id = `${p}-f${i}`; ids.push(id); folk += place(id, x, y, s, medievalFolk(id, 70 + i * 3)); });
  const body = `<g id="${p}-L0">${sky(p, 900, 300)}</g>
    <g id="${p}-L1">
      ${townhouse(p, -150, 1480, 260, 640, "#e4c89a", 31, { peek: 0.5 })}${snowRoof(-150, 1480, 260, 640, "gable", 31)}
      ${townhouse(p, 960, 1480, 260, 620, "#b9c8b4", 32, { peek: 0.5, roof: "flat" })}${snowRoof(960, 1480, 260, 620, "flat", 32)}
      ${blackheads(p, 540, 1480, 0.95)}
      ${flag(`${p}-flv`, 150, 1490, 0.9, "lv", { pole: 470 })}
    </g>
    ${snowGround(7, 1470)}
    ${folk}
    <g transform="translate(540,1770)"><g id="${p}-treeIn">${xmasTree(`${p}-tree`, 0, 0, 0.72, { seed: 31 })}</g></g>
    ${place(`${p}-rm`, 170, 2080, 1.0, person(`${p}-rm`, { ...RIGA_MERCH, expr: "H" }))}
    ${sn.svg}`;
  const html = `
    <div id="s2-year" class="tx clip" data-start="0" data-duration="${d}">1510</div>
    <div id="s2-card" class="card clip" data-start="0" data-duration="${d}">РИГА &middot; ЛАТВИЯ</div>
    <div id="s2-first" class="stamp clip" data-start="0" data-duration="${d}">ПЕРВАЯ В МИРЕ?</div>`;
  const css = `
    #s2-year { position: absolute; left: 0; top: 250px; width: ${W}px; font-size: 200px; color: #f2c14e; opacity: 0; }
    #s2-card { left: 250px; top: 470px; width: 580px; font-size: 56px; text-align: center; padding: 14px 10px; transform: rotate(-2deg); }
    #s2-first { left: 520px; top: 860px; font-size: 56px; transform: rotate(5deg); opacity: 0; }`;
  let js = camDrift(p, d, 1.08, 1.0, "50%", "70%") + skyJs(p, d) + parallax(p, d) + sn.js + flagJs(`${p}-flv`, d);
  js += pop("#s2-card", 0.05, 0.5);
  js += hideDeco(`${p}-tree`);
  js += `tl.fromTo("#${p}-treeIn", { scale: 0, svgOrigin: "0 0" }, { scale: 1, svgOrigin: "0 0", duration: 0.45, ease: "back.out(2)" }, ${r2(tTree - 0.3)});`;
  js += decorate(`${p}-tree`, r2(tDec + 0.05));
  js += slam("#s2-first", tFirst) + out("#s2-first", r2(tYear - 0.15));
  js += out("#s2-card", r2(tYear - 0.2));
  js += `tl.fromTo("#s2-year", { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)" }, ${r2(tYear - 0.05)});`;
  js += idle(`${p}-rm`, 0, d, 0) + armTo(`${p}-rm`, "R", -120, r2(tTree), 0.3);
  js += `tl.fromTo("#${p}-rm-aR", { rotation: -120, svgOrigin: "60 -416" }, { rotation: -100, svgOrigin: "60 -416", duration: 0.3, ease: "sine.inOut", repeat: 6, yoyo: true, immediateRender: false }, ${r2(tTree + 0.35)});`;
  ids.forEach((id, i) => { js += idle(id, 0, d, i % 3) + face(id, "H", r2(tDec + 0.2 + i * 0.1)); });
  files.s2 = scene(p, d, body, html, js, css);
}

// ======================= S3: Tallinn says 1441 — sixty-nine years earlier =======================
{
  const p = "s3", d = sceneDur(2);
  const tOne = loc(2, at("one")), tYear = loc(2, at("1441")), t69 = loc(2, at("sixty-nine")), tEarl = loc(2, at("earlier"));
  const sn = snowfall(p, 40, 303, d);
  let folk = "";
  const ids = [];
  [[90, 1600, 0.42], [960, 1600, 0.42], [870, 1620, 0.44]].forEach(([x, y, s], i) => { const id = `${p}-f${i}`; ids.push(id); folk += place(id, x, y, s, medievalFolk(id, 90 + i * 5)); });
  const body = `<g id="${p}-L0">${sky(p, 180, 360)}</g>
    <g id="${p}-L1">
      ${townhouse(p, -140, 1480, 240, 600, "#d8c8a8", 41, { peek: 0.5 })}${snowRoof(-140, 1480, 240, 600, "gable", 41)}
      ${tallinnHall(p, 470, 1480, 0.9)}
      ${flag(`${p}-fee`, 980, 1490, 0.9, "ee", { pole: 470 })}
    </g>
    ${snowGround(9, 1470)}
    ${folk}
    <g transform="translate(560,1770)"><g id="${p}-treeIn">${xmasTree(`${p}-tree`, 0, 0, 0.72, { seed: 41, snowy: true })}</g></g>
    ${place(`${p}-tm`, 900, 2080, 1.0, person(`${p}-tm`, { ...TALLINN_MERCH, expr: "G" }))}
    <g id="${p}-peek">${place(`${p}-rm`, 150, 2120, 0.95, person(`${p}-rm`, { ...RIGA_MERCH, expr: "N" }))}</g>
    ${sn.svg}`;
  const html = `
    <div id="s3-card" class="card clip" data-start="0" data-duration="${d}">ТАЛЛИН &middot; ЭСТОНИЯ</div>
    <div id="s3-year" class="tx clip" data-start="0" data-duration="${d}">1441</div>
    <div id="s3-math" class="clip" data-start="0" data-duration="${d}">
      <div id="s3-m1" class="tx">НА 69 ЛЕТ</div>
      <div id="s3-m2" class="stamp">РАНЬШЕ!</div>
    </div>`;
  const css = `
    #s3-card { left: 60px; top: 470px; width: 640px; font-size: 54px; text-align: center; padding: 14px 10px; transform: rotate(2deg); }
    #s3-year { position: absolute; left: 0; top: 250px; width: 700px; font-size: 200px; color: #f2c14e; opacity: 0; }
    #s3-math { position: absolute; left: 0; top: 500px; width: 700px; }
    #s3-m1 { font-size: 110px; opacity: 0; }
    #s3-m2 { position: relative; display: inline-block; left: 150px; margin-top: 30px; font-size: 64px; transform: rotate(-5deg); opacity: 0; }`;
  let js = camDrift(p, d, 1.0, 1.07, "55%", "70%") + skyJs(p, d) + parallax(p, d, -1) + sn.js + flagJs(`${p}-fee`, d);
  js += pop("#s3-card", 0.05, 0.5) + out("#s3-card", r2(tYear - 0.2));
  js += hideDeco(`${p}-tree`);
  js += `tl.fromTo("#${p}-treeIn", { scale: 0, svgOrigin: "0 0" }, { scale: 1, svgOrigin: "0 0", duration: 0.45, ease: "back.out(2)" }, ${r2(tOne - 0.25)});`;
  js += decorate(`${p}-tree`, r2(tOne + 0.15));
  js += `tl.fromTo("#s3-year", { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)" }, ${r2(tYear - 0.05)});`;
  js += pop("#s3-m1", r2(t69 - 0.05), 0.4);
  js += slam("#s3-m2", r2(tEarl));
  js += idle(`${p}-tm`, 0, d, 1) + armTo(`${p}-tm`, "L", 120, r2(tOne), 0.3);
  // the Riga merchant slides in from the left edge, jaw drops at "earlier"
  js += startAt(`${p}-rm`, -420 / 0.95) + move(`${p}-rm`, r2(t69 - 0.4), 0.5, 0, 0, "back.out(1.6)");
  js += idle(`${p}-rm`, 0, d, 2) + face(`${p}-rm`, "S", r2(tEarl)) + face(`${p}-tm`, "H", r2(tEarl + 0.2));
  js += `tl.fromTo("#${p}-rm-body", { x: -4 }, { x: 4, duration: 0.06, ease: "none", repeat: 11, yoyo: true, immediateRender: false }, ${r2(tEarl + 0.05)});`;
  ids.forEach((id, i) => { js += idle(id, 0, d, i % 3); });
  files.s3 = scene(p, d, body, html, js, css);
}

// ======================= S4: "The best part is how it played out" — versus card =======================
{
  const p = "s4", d = sceneDur(3);
  const sn = snowfall(p, 30, 404, d, { op: 0.7 });
  let bolt = `<path d="M560,640 L470,900 L560,890 L480,1160 L660,840 L565,850 L640,640 Z" fill="#f6d04a" stroke="${C.ink}" stroke-width="10" stroke-linejoin="round"/>`;
  const body = `<rect width="${W}" height="${H}" fill="${X.eeBlue}"/>
    <path d="M0,0 L640,0 L440,${H} L0,${H} Z" fill="${X.lvRed}"/>
    <path d="M0,0 L640,0 L440,${H} L0,${H} Z" fill="url(#${p}-wallLight)"/>
    ${strokes(44, 30, 0, 0, W, H, ["#ffffff", "#000000"], 120, 360, 30, 90, 0.07)}
    <path d="M0,820 L640,700 L640,760 L0,880 Z" fill="${X.lvWhite}" opacity="0.9"/>
    <path d="M520,900 L1080,780 L1080,860 L520,980 Z" fill="${X.eeBlack}" opacity="0.9"/>
    ${xmasTree(`${p}-tree`, 540, 1880, 0.5, { seed: 44 })}
    <g id="${p}-L">${place(`${p}-rm`, 230, 2240, 1.35, person(`${p}-rm`, { ...RIGA_MERCH, expr: "G" }))}</g>
    <g id="${p}-R">${place(`${p}-tm`, 850, 2240, 1.35, person(`${p}-tm`, { ...TALLINN_MERCH, expr: "G" }))}</g>
    <g id="${p}-bolt">${bolt}</g>
    ${sn.svg}`;
  const html = `
    <div id="s4-t" class="tx clip" data-start="0" data-duration="${d}">САМОЕ ЛУЧШЕЕ...</div>
    <div id="s4-vs" class="tx clip" data-start="0" data-duration="${d}">VS</div>`;
  const css = `
    #s4-t { position: absolute; left: 0; top: 300px; width: ${W}px; font-size: 104px; }
    #s4-vs { position: absolute; left: 0; top: 880px; width: ${W}px; font-size: 220px; color: #f2c14e; opacity: 0; }`;
  let js = camDrift(p, d, 1.12, 1.0, "50%", "55%");
  js += `tl.fromTo("#s4-t", { opacity: 0, y: -60 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }, 0.05);`;
  js += `tl.fromTo("#${p}-L", { x: -600 }, { x: 0, duration: 0.35, ease: "power3.out" }, 0.1);`;
  js += `tl.fromTo("#${p}-R", { x: 600 }, { x: 0, duration: 0.35, ease: "power3.out" }, 0.2);`;
  js += `tl.fromTo("#${p}-bolt", { opacity: 0, scale: 0.3, svgOrigin: "560 900" }, { opacity: 1, scale: 1, svgOrigin: "560 900", duration: 0.2, ease: "back.out(3)" }, 0.45);`;
  js += `tl.fromTo("#${p}-bolt", { rotation: -4, svgOrigin: "560 900" }, { rotation: 4, svgOrigin: "560 900", duration: 0.08, ease: "none", repeat: ${Math.floor((d - 0.7) / 0.08)}, yoyo: true, immediateRender: false }, 0.65);`;
  js += pop("#s4-vs", 0.5, 2) + shake(p, 0.55, 16);
  js += idle(`${p}-rm`, 0, d, 0) + idle(`${p}-tm`, 0, d, 1);
  js += armTo(`${p}-rm`, "R", -40, 0.5, 0.2) + armTo(`${p}-tm`, "L", 40, 0.55, 0.2);
  js += `tl.fromTo(["#${p}-rm-body"], { rotation: 0, svgOrigin: "0 0" }, { rotation: 5, svgOrigin: "0 0", duration: 0.3, ease: "sine.inOut", repeat: 5, yoyo: true }, 0.5);`;
  js += `tl.fromTo(["#${p}-tm-body"], { rotation: 0, svgOrigin: "0 0" }, { rotation: -5, svgOrigin: "0 0", duration: 0.3, ease: "sine.inOut", repeat: 5, yoyo: true }, 0.5);`;
  js += sn.js;
  files.s4 = scene(p, d, body, html, js, css);
}

// ======================= S5: 2010 — Tallinn's mayor sends Riga's mayor a short Christmas tree =======================
{
  const p = "s5", d = sceneDur(4);
  const tTm = loc(4, at("tallinns")), tRm = loc(4, at("rigas")), tShort = loc(4, at("short")), tPres = loc(4, at("present"));
  const body = `<g>
      ${wallInterior(p, { paper: "green-damask", wainscot: 1200, floor: 1640 })}
      ${windowIn(p, 360, 330, 360, 520)}
      <g transform="translate(360,330)"><clipPath id="${p}-wclip"><rect width="360" height="520"/></clipPath><g clip-path="url(#${p}-wclip)">
        <rect width="360" height="520" fill="#9ab4d4"/>${fir(80, 520, 0.5, 51)}${fir(270, 540, 0.62, 52)}<rect y="470" width="360" height="60" fill="${X.snow}"/>
        ${strokes(505, 16, 0, 0, 360, 470, ["#ffffff"], 6, 12, 6, 12, 0.9)}
      </g></g>
      ${flag(`${p}-fee`, 120, 1250, 0.75, "ee", { pole: 520 })}${flag(`${p}-flv`, 900, 1250, 0.75, "lv", { pole: 520 })}
    </g>
    ${beam(p, 540, 600, 540, 1640, 300, 560, 14, 5)}
    ${place(`${p}-tmy`, 250, 2170, 1.45, person(`${p}-tmy`, { ...TALLINN_MAYOR, expr: "H" }))}
    ${place(`${p}-rmy`, 840, 2170, 1.45, person(`${p}-rmy`, { ...RIGA_MAYOR, expr: "N" }))}
    <g><rect x="-30" y="1720" width="${W + 60}" height="40" fill="${C.woodLight}"/><rect x="-30" y="1760" width="${W + 60}" height="200" fill="${C.wood}" stroke="${C.woodDark}" stroke-width="6"/>
      ${[0, 1, 2].map((k) => `<rect x="${60 + k * 340}" y="1790" width="280" height="110" fill="none" stroke="${C.woodDark}" stroke-width="5"/><circle cx="${200 + k * 340}" cy="1845" r="9" fill="${C.gold}"/>`).join("")}</g>
    <g transform="translate(540,1600)"><g id="${p}-mini" opacity="0">${xmasTree(`${p}-mt`, 0, 0, 0.17, { seed: 55 })}</g></g>
    <g id="${p}-gift">${giftBox(`${p}-gb`, 540, 1726, 0.75)}</g>`;
  const html = `
    <div id="s5-year" class="tx clip" data-start="0" data-duration="${d}">2010</div>
    <div id="s5-l1" class="card clip" data-start="0" data-duration="${d}">МЭР ТАЛЛИНА</div>
    <div id="s5-l2" class="card clip" data-start="0" data-duration="${d}">МЭР РИГИ</div>
    <div id="s5-short" class="stamp clip" data-start="0" data-duration="${d}">МИНИ-ЁЛКА</div>`;
  const css = `
    #s5-year { position: absolute; left: 0; top: 250px; width: ${W}px; font-size: 180px; color: #f2c14e; opacity: 0; }
    #s5-l1, #s5-l2 { top: 1275px; font-size: 36px; padding: 8px 18px; opacity: 0; white-space: nowrap; }
    #s5-l1 { left: 30px; transform: rotate(-3deg); } #s5-l2 { left: 690px; transform: rotate(3deg); }
    #s5-short { left: 240px; top: 860px; font-size: 76px; transform: rotate(-6deg); opacity: 0; }`;
  let js = camDrift(p, d, 1.0, 1.06, "50%", "75%") + flagJs(`${p}-fee`, d) + flagJs(`${p}-flv`, d, 1);
  js += `tl.fromTo("#s5-year", { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)" }, 0.05);`;
  js += `tl.to("#s5-year", { y: -40, scale: 0.7, duration: 0.4, ease: "power2.inOut" }, ${r2(tShort - 0.6)});`;
  js += pop("#s5-l1", tTm, 0.4) + pop("#s5-l2", tRm, 0.4);
  // the gift slides across the desk from Tallinn to Riga
  js += `tl.fromTo("#${p}-gift", { x: -300 }, { x: 0, duration: 0.6, ease: "power2.out" }, ${r2(tTm + 0.3)});`;
  js += armTo(`${p}-tmy`, "R", -70, r2(tTm + 0.2), 0.3) + armTo(`${p}-tmy`, "R", -10, r2(tTm + 1.0), 0.3, "power2.out");
  js += armTo(`${p}-rmy`, "L", 60, r2(tShort - 0.3), 0.25);
  // lid pops, the tiny tree boings out
  js += `tl.to("#${p}-gb-lid", { y: -260, x: 120, rotation: 40, svgOrigin: "0 -190", duration: 0.35, ease: "power2.out" }, ${r2(tShort - 0.1)});`;
  js += `tl.to("#${p}-gb-lid", { y: 400, opacity: 0, duration: 0.4, ease: "power2.in" }, ${r2(tShort + 0.25)});`;
  js += `tl.set("#${p}-mini", { opacity: 1 }, ${r2(tShort)});`;
  js += `tl.fromTo("#${p}-mini", { scaleY: 0.1, scaleX: 1.4, svgOrigin: "0 0" }, { scaleY: 1, scaleX: 1, svgOrigin: "0 0", duration: 0.6, ease: "elastic.out(1.2, 0.35)" }, ${r2(tShort)});`;
  js += slam("#s5-short", r2(tShort + 0.25));
  js += face(`${p}-rmy`, "S", r2(tShort + 0.15)) + face(`${p}-tmy`, "G", r2(tShort + 0.3));
  js += `tl.fromTo("#${p}-tmy-body", { y: 0 }, { y: -10, duration: 0.14, ease: "sine.inOut", repeat: 9, yoyo: true, immediateRender: false }, ${r2(tPres)});`;
  js += idle(`${p}-tmy`, 0, d, 0) + idle(`${p}-rmy`, 0, d, 1);
  files.s5 = scene(p, d, body, html, js, css);
}

// ======================= S6: Latvia rents billboards in Tallinn: "come see the home of the tree" =======================
{
  const p = "s6", d = sceneDur(5);
  const tLv = loc(5, at("latvias")), tBill = loc(5, at("billboards")), tTal = loc(5, at("tallinn", 1)), tEst = loc(5, at("estonians")), tHome = loc(5, at("home"));
  const sn = snowfall(p, 40, 606, d);
  let folk = "";
  const ids = [];
  [[110, 1900, 0.62], [300, 1930, 0.66], [760, 1930, 0.66], [960, 1900, 0.62], [530, 1960, 0.7]].forEach(([x, y, s], i) => { const id = `${p}-e${i}`; ids.push(id); folk += place(id, x, y, s, modernFolk(id, 600 + i * 13)); });
  // the poster, in two halves that get slapped on
  const poster = (half) => {
    const cx = half ? 205 : -205;
    return `<g id="${p}-ph${half}"><clipPath id="${p}-pc${half}"><rect x="${half ? 0 : -410}" y="-540" width="410" height="520"/></clipPath>
      <g clip-path="url(#${p}-pc${half})">
        <rect x="-410" y="-540" width="820" height="520" fill="#fbf4e2"/>
        <rect x="-410" y="-540" width="820" height="70" fill="${X.lvRed}"/><rect x="-410" y="-498" width="820" height="16" fill="${X.lvWhite}"/>
        <rect x="-410" y="-90" width="820" height="70" fill="${X.lvRed}"/><rect x="-410" y="-76" width="820" height="16" fill="${X.lvWhite}"/>
        <text data-layout-ignore="" x="-210" y="-390" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="52" fill="${C.ink}">ПОСМОТРИ</text>
        <text data-layout-ignore="" x="-210" y="-320" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="40" fill="${C.ink}">НА РОДИНУ</text>
        <text data-layout-ignore="" x="-210" y="-260" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="40" fill="${C.ink}">ЁЛКИ</text>
        <text data-layout-ignore="" x="-210" y="-160" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="60" fill="${X.lvRed}">РИГА &#8594;</text>
        ${xmasTree(`${p}-pt${half}`, 220, -110, 0.42, { seed: 66 })}
      </g></g>`;
  };
  const body = `<g id="${p}-L0">${sky(p, 860, 420)}</g>
    <g id="${p}-L1">
      ${tallinnHall(p, 560, 1520, 0.5)}
      ${townhouse(p, -60, 1540, 300, 700, "#e8d8b0", 61, { peek: 0.4 })}${snowRoof(-60, 1540, 300, 700, "gable", 61)}
      ${townhouse(p, 840, 1540, 300, 680, "#c9a9a0", 62, { peek: 0.4 })}${snowRoof(840, 1540, 300, 680, "gable", 62)}
      ${flag(`${p}-fee`, 1010, 1560, 0.8, "ee", { pole: 480 })}
    </g>
    ${snowGround(11, 1530)}
    <g transform="translate(540,1010)">${billboard(`${p}-bb`, 0, 0, 1)}<g transform="translate(0,-10)">${poster(0)}${poster(1)}</g></g>
    <g id="${p}-guy">${place(`${p}-g`, 860, 1560, 0.5, person(`${p}-g`, { coat: "#e8a030", coatDark: "#8a5a10", trim: "#e8a030", collar: "#e8a030", pants: "#2a3a5a", hat: "beanie", hatColor: X.lvRed, fur: X.lvWhite, hair: "#5a3a22", belt: null, buttons: "#2a2a30", scarf: X.lvRed, gloves: true, expr: "G" }))}</g>
    ${folk}${sn.svg}`;
  const html = `
    <div id="s6-card" class="card clip" data-start="0" data-duration="${d}">ТУРОФИС ЛАТВИИ</div>
    <div id="s6-in" class="stamp clip" data-start="0" data-duration="${d}">В ТАЛЛИНЕ!</div>`;
  const css = `
    #s6-card { left: 150px; top: 250px; width: 780px; font-size: 48px; text-align: center; padding: 14px 10px; transform: rotate(-2deg); opacity: 0; }
    #s6-in { left: 600px; top: 1340px; font-size: 60px; transform: rotate(6deg); opacity: 0; }`;
  let js = camDrift(p, d, 1.04, 1.0, "50%", "50%") + skyJs(p, d) + parallax(p, d) + sn.js + flagJs(`${p}-fee`, d);
  js += pop("#s6-card", r2(tLv), 0.5) + out("#s6-card", r2(tHome + 0.4));
  // a Latvian in a maroon beanie sneaks in with the brush
  js += startAt(`${p}-g`, 500 / 0.5) + walk(`${p}-g`, 0, r2(tBill - 0.3), { step: 0.22 }) + move(`${p}-g`, 0, r2(tBill - 0.3), 0, 0, "power1.out");
  js += idle(`${p}-g`, r2(tBill - 0.3), d, 0);
  js += `tl.fromTo("#${p}-g-aR", { rotation: -150, svgOrigin: "60 -416" }, { rotation: -110, svgOrigin: "60 -416", duration: 0.18, ease: "sine.inOut", repeat: 9, yoyo: true, immediateRender: false }, ${r2(tBill - 0.25)});`;
  [0, 1].forEach((h) => {
    const t = r2(tBill - 0.2 + h * 0.45);
    js += `tl.fromTo("#${p}-ph${h}", { opacity: 0, x: ${h ? 160 : -160}, y: -80, rotation: ${h ? 10 : -10}, svgOrigin: "${h ? 205 : -205} -280" }, { opacity: 1, x: 0, y: 0, rotation: 0, svgOrigin: "${h ? 205 : -205} -280", duration: 0.18, ease: "power4.in" }, ${t});`;
  });
  js += shake(p, r2(tBill + 0.0), 10) + shake(p, r2(tBill + 0.45), 10);
  js += slam("#s6-in", r2(tTal));
  ids.forEach((id, i) => { js += idle(id, 0, d, i % 3) + face(id, "S", r2(tEst + i * 0.08)); js += `tl.to("#${id}-head", { rotation: ${i % 2 ? 10 : -10}, svgOrigin: "0 -440", duration: 0.3, ease: "back.out(2)" }, ${r2(tHome + (i % 3) * 0.1)});`; });
  ids.forEach((id, i) => { if (i % 2) js += armTo(id, "R", -160, r2(tHome + 0.2 + i * 0.05), 0.3); });
  files.s6 = scene(p, d, body, html, js, css);
}

// ======================= S7: Riga's mayor admits nobody knows when the first tree was decorated =======================
{
  const p = "s7", d = sceneDur(6);
  const tAdm = loc(6, at("admitted")), tNob = loc(6, at("nobody")), tEx = loc(6, at("exactly")), tDec = loc(6, at("decorated", 1));
  let drops = "";
  for (let i = 0; i < 3; i++) drops += `<g transform="translate(${470 + i * 70},${1450 + (i % 2) * 20})"><path id="${p}-dr${i}" d="M0,-20 Q12,0 0,10 Q-12,0 0,-20 Z" fill="#8ad0f0" stroke="${C.ink}" stroke-width="3" opacity="0"/></g>`;
  const body = `<g>
      <rect width="${W}" height="1700" fill="#1f3358"/>
      ${strokes(71, 20, 0, 0, W, 1700, ["#2a4470", "#182a4a"], 200, 500, 40, 140, 0.5)}
      ${[0, 1, 2, 3].map((k) => `<g transform="translate(${135 + k * 270},620)"><rect x="-110" y="-70" width="220" height="140" rx="12" fill="#2a4470"/><rect x="-110" y="-20" width="220" height="40" fill="${X.lvRed}" opacity="0.5"/></g>`).join("")}
      <rect y="1700" width="${W}" height="220" fill="url(#${p}-planks)"/>
    </g>
    ${beam(p, 540, 0, 540, 1700, 260, 700, 16, 7)}
    ${camera(`${p}-c0`, 130, 1640, 0.9)}
    <g transform="translate(950,1640) scale(-1,1)">${camera(`${p}-c1`, 0, 0, 0.9)}</g>
    ${place(`${p}-m`, 540, 2000, 1.2, person(`${p}-m`, { ...RIGA_MAYOR, expr: "N" }))}
    ${podium(540, 1990, 0.95)}
    ${drops}
    <g id="${p}-q" opacity="0"><text x="300" y="1440" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="140" fill="${C.cream}" stroke="${C.ink}" stroke-width="10" paint-order="stroke">?</text><text x="790" y="1400" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="110" fill="${C.cream}" stroke="${C.ink}" stroke-width="10" paint-order="stroke">?</text></g>`;
  const html = `
    <div id="s7-card" class="card clip" data-start="0" data-duration="${d}">МЭР РИГИ, ПОЗЖЕ</div>
    <div id="s7-cal" class="card clip" data-start="0" data-duration="${d}"><div id="s7-ct">ПЕРВАЯ ЁЛКА</div><div id="s7-cy">15<span id="s7-q">??</span></div></div>
    <div id="s7-nob" class="stamp clip" data-start="0" data-duration="${d}">НИКТО НЕ ЗНАЕТ</div>`;
  const css = `
    #s7-card { left: 200px; top: 250px; width: 680px; font-size: 48px; text-align: center; padding: 14px 10px; transform: rotate(-2deg); }
    #s7-cal { left: 320px; top: 380px; width: 440px; text-align: center; padding: 10px; transform: rotate(3deg); opacity: 0; }
    #s7-ct { font-size: 40px; color: #fff; background: #c4242e; margin: -10px -10px 0; padding: 8px 0; border-radius: 8px 8px 0 0; }
    #s7-cy { font-size: 170px; line-height: 1.05; }
    #s7-q { color: #c4242e; }
    #s7-nob { left: 220px; top: 850px; font-size: 80px; transform: rotate(-5deg); opacity: 0; }`;
  let js = camDrift(p, d, 1.0, 1.1, "50%", "72%");
  js += pop("#s7-card", 0.05, 0.5) + out("#s7-card", r2(tEx - 0.3));
  js += idle(`${p}-m`, 0, d, 0);
  [0, 1].forEach((k) => { for (let t = 0.3 + k * 0.5; t < d - 0.2; t += 0.9 + k * 0.3) js += `tl.fromTo("#${p}-c${k}-fl", { opacity: 1 }, { opacity: 0, duration: 0.18, immediateRender: false }, ${r2(t)});`; });
  js += face(`${p}-m`, "G", r2(tAdm)) + face(`${p}-m`, "S", r2(tNob));
  // the shrug
  js += armTo(`${p}-m`, "L", 110, r2(tNob), 0.25) + armTo(`${p}-m`, "R", -110, r2(tNob), 0.25);
  js += `tl.fromTo("#${p}-m-body", { y: 0 }, { y: -18, duration: 0.25, ease: "sine.inOut", repeat: 3, yoyo: true, immediateRender: false }, ${r2(tNob)});`;
  js += slam("#s7-nob", r2(tNob + 0.1));
  js += pop(`#${p}-q`, r2(tNob + 0.3), 0.2);
  js += `tl.fromTo("#${p}-q", { y: 0 }, { y: -30, duration: 0.5, ease: "sine.inOut", repeat: ${Math.floor((d - tNob) / 0.5)}, yoyo: true, immediateRender: false }, ${r2(tNob + 0.6)});`;
  js += pop("#s7-cal", r2(tEx), 0.5);
  js += `tl.fromTo("#s7-q", { opacity: 1 }, { opacity: 0.2, duration: 0.2, ease: "steps(1)", repeat: ${Math.floor((d - tEx) / 0.2)}, yoyo: true, immediateRender: false }, ${r2(tEx + 0.3)});`;
  for (let i = 0; i < 3; i++) js += `tl.fromTo("#${p}-dr${i}", { opacity: 1, y: 0 }, { opacity: 0, y: 140, duration: 0.7, ease: "power1.in", immediateRender: false, repeat: 2, repeatDelay: 0.3 }, ${r2(tNob + 0.2 + i * 0.25)});`;
  js += face(`${p}-m`, "G", r2(tDec + 0.4));
  files.s7 = scene(p, d, body, html, js, css);
}

// ======================= S8: so Riga just declared it the oldest in Europe — and it was a huge success =======================
{
  const p = "s8", d = sceneDur(7);
  const tDecided = loc(7, at("decided")), tOld = loc(7, at("oldest")), tHuge = loc(7, at("huge")), tEnd = loc(7, VO_END + 0.1);
  const sn = snowfall(p, 50, 808, d);
  const r = rng(808);
  const crowd = [];
  let crowdSvg = "";
  const spots = [];
  for (let i = 0; i < 14; i++) { const side = i % 2 ? 1 : -1; const k = Math.floor(i / 2); spots.push([540 + side * (200 + k * 60 + r() * 30), 1640 + (k % 3) * 80 + r() * 30, 0.5 + (k % 3) * 0.06, side]); }
  spots.sort((a, b) => a[1] - b[1]);
  spots.forEach(([x, y, s, side], i) => { const id = `${p}-c${i}`; crowd.push([id, side]); crowdSvg += place(id, x, y, s, modernFolk(id, 800 + i * 11)); });
  let conf = "";
  for (let i = 0; i < 40; i++) conf += `<rect id="${p}-cf${i}" x="${f1(r() * W)}" y="-40" width="18" height="30" fill="${pick(r, [X.lvRed, "#f2c14e", "#f6f2ea", "#4ab84a", "#e8403a"])}" opacity="0"/>`;
  const body = `<g id="${p}-L0">${sky(p, 540, 300)}</g>
    <g id="${p}-L1">
      ${blackheads(p, 230, 1560, 0.68)}
      ${townhouse(p, 760, 1560, 330, 720, "#e4c89a", 81, { peek: 0.6 })}${snowRoof(760, 1560, 330, 720, "gable", 81)}
      ${flag(`${p}-flv`, 690, 1580, 0.85, "lv", { pole: 500 })}
    </g>
    ${snowGround(13, 1550)}
    ${xmasTree(`${p}-tree`, 560, 1900, 1.0, { seed: 88 })}
    <g transform="translate(560,1910)"><rect x="-150" y="-60" width="300" height="70" rx="10" fill="${C.goldDark}"/><rect x="-140" y="-52" width="280" height="54" rx="8" fill="${C.gold}"/><text data-layout-ignore="" x="0" y="-14" text-anchor="middle" font-family="Archivo Black, RuBlack, sans-serif" font-size="30" fill="${C.ink}">С 1510 г.</text></g>
    ${crowdSvg}${conf}${sn.svg}`;
  const html = `
    <div id="s8-ban" class="card clip" data-start="0" data-duration="${d}"><div id="s8-b1">СТАРЕЙШАЯ В ЕВРОПЕ</div><div id="s8-b2">ЁЛКА<span id="s8-ast">*</span></div></div>
    <div id="s8-foot" class="tx clip" data-start="0" data-duration="${d}">*ЧЕСТНОЕ СЛОВО</div>
    <div id="s8-huge" class="tx clip" data-start="0" data-duration="${d}">ОГРОМНЫЙ УСПЕХ!</div>
    <div id="s8-ask" class="tx clip" data-start="0" data-duration="${d}">ТЫ ЗА <span class="lv">РИГА</span><br/>ИЛИ ЗА <span class="ee">ТАЛЛИН</span>?</div>`;
  const css = `
    #s8-ban { left: 90px; top: 260px; width: 900px; text-align: center; padding: 18px 10px 14px; transform: rotate(-2deg); background: #fbf4e2; }
    #s8-b1 { font-size: 64px; color: ${X.lvRed}; }
    #s8-b2 { font-size: 80px; }
    #s8-ast { color: #c4242e; }
    #s8-foot { position: absolute; left: 600px; top: 520px; font-size: 46px; transform: rotate(-4deg); opacity: 0; -webkit-text-stroke: 7px ${C.ink}; }
    #s8-huge { position: absolute; left: 0; top: 640px; width: ${W}px; font-size: 120px; color: #f2c14e; opacity: 0; }
    #s8-ask { position: absolute; left: 0; top: 1000px; width: ${W}px; font-size: 96px; line-height: 1.05; opacity: 0; }`;
  let js = camDrift(p, d, 1.06, 1.0, "50%", "70%") + skyJs(p, d) + parallax(p, d) + sn.js + flagJs(`${p}-flv`, d);
  js += `tl.fromTo("#s8-ban", { opacity: 0, y: -500, rotation: -10 }, { opacity: 1, y: 0, rotation: -2, duration: 0.5, ease: "back.out(1.5)" }, ${r2(tDecided - 0.1)});`;
  js += `tl.fromTo("#s8-ast", { scale: 1 }, { scale: 1.6, duration: 0.15, ease: "power2.out", yoyo: true, repeat: 3, immediateRender: false }, ${r2(tOld + 0.6)});`;
  js += pop("#s8-foot", r2(tOld + 0.7), 0.3);
  js += `tl.fromTo("#${p}-tree-star", { rotation: -8, svgOrigin: "0 -900" }, { rotation: 8, svgOrigin: "0 -900", duration: 0.5, ease: "sine.inOut", repeat: ${Math.ceil(d / 0.5)}, yoyo: true }, 0);`;
  // tourists rush in on "huge success"
  crowd.forEach(([id, side], i) => {
    js += startAt(id, side * 700) + face(id, "H", r2(tHuge - 0.5));
    js += walk(id, r2(tHuge - 0.9 + (i % 4) * 0.05), r2(tHuge + 0.1), { step: 0.2, arms: false }) + move(id, r2(tHuge - 0.9 + (i % 4) * 0.05), 1.0, 0, 0, "power2.out");
    js += armTo(id, "L", 140, r2(tHuge + 0.2 + (i % 4) * 0.05), 0.25) + armTo(id, "R", -140, r2(tHuge + 0.2 + (i % 4) * 0.05), 0.25);
    js += `tl.fromTo("#${id}-body", { y: 0 }, { y: -26, duration: 0.2, ease: "sine.out", repeat: ${Math.floor((d - tHuge - 0.3) / 0.2) - 1}, yoyo: true, immediateRender: false }, ${r2(tHuge + 0.3 + (i % 3) * 0.07)});`;
  });
  const cr = rng(909);
  for (let i = 0; i < 40; i++) js += `tl.fromTo("#${p}-cf${i}", { opacity: 1, y: 0, rotation: 0 }, { y: ${Math.round(1500 + cr() * 500)}, x: ${Math.round(-120 + cr() * 240)}, rotation: ${Math.round(-720 + cr() * 1440)}, duration: ${r2(2.4 + cr() * 1.4)}, ease: "none", immediateRender: false }, ${r2(tHuge + cr() * 1.2)});`;
  js += `tl.fromTo("#s8-huge", { opacity: 0, scale: 2 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, ${r2(tHuge)});`;
  js += shake(p, r2(tHuge + 0.25), 12);
  js += `tl.fromTo("#s8-ask", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, ease: "back.out(2)" }, ${r2(tEnd + 0.2)});`;
  files.s8 = scene(p, d, body, html, js, css);
}

// ======================= captions (same style as The Fake Captain) =======================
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
const ids = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"];
const hosts = ids.map((id, i) => `      <div id="${id}" data-composition-id="${id}" data-composition-src="compositions/${id}.html" data-start="${CUTS[i]}" data-duration="${sceneDur(i)}" data-track-index="1" data-track-kind="graphics" data-width="${W}" data-height="${H}" style="z-index:1"></div>`).join("\n");
const sfx = [];
let tr = 5;
const add = (id, src, t, vol, extra = "") => sfx.push(`      <audio id="${id}" class="clip" src="assets/${src}" data-start="${r2(t)}" data-track-index="${tr++}" data-volume="${vol}"${extra}></audio>`);
CUTS.slice(1, -1).forEach((t, i) => { if (i !== 2) add(`sfx-wh${i}`, "sfx-whoosh.mp3", t - 0.25, 0.22); });
add("sfx-bells1", "sfx-bells.mp3", at("decorated") + 0.05, 0.45);
add("sfx-bells2", "sfx-bells.mp3", at("one") + 0.1, 0.4);
add("sfx-scratch", "sfx-scratch.mp3", CUTS[3] - 0.05, 0.5);
add("sfx-gift", "sfx-gift.mp3", at("short") - 0.15, 0.55, ` data-duration="1.6" data-fade-out="0.3"`);
add("sfx-slap", "sfx-slap.mp3", at("billboards") - 0.25, 0.55, ` data-duration="1.4" data-fade-out="0.2"`);
add("sfx-bells3", "sfx-bells.mp3", at("decided") - 0.1, 0.4);
add("sfx-cheer", "sfx-cheer.mp3", at("huge") - 0.1, 0.45, ` data-fade-out="0.6"`);
const music = `      <audio id="music" class="clip" src="assets/music.mp3" data-start="0" data-duration="${DUR}" data-track-index="4" data-volume="0.13" data-fade-out="1.2"></audio>`;
files.index = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: #24304a; }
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
console.log("built", Object.keys(files).join(", "), "duration", DUR, "cuts", CUTS.join(" "));
