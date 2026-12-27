// Generates index.html and compositions/*.html for "It Rained Meat" (1080x1920).
// Art is drawn as SVG with a painterly displacement + grain so it reads as a painted storybook.
// Run: node scripts/build.mjs
import fs from "node:fs";
import path from "node:path";

const W = 1080, H = 1920;
const OUT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const VO_OFFSET = 0.3;

import { W as _W, H as _H, rng, f1, C, artDefs, sky, sun, sunJs, hills, field, grassBlades, wildflowers, tree, house, fence, meatArt, splatArt, wife, kettle, jeb, silas, vulture, strokes } from "./art.mjs";

// ---------- shared defs (prefixed per scene so ids stay unique) ----------
function defs(p) {
  return `
  <defs>${artDefs(p)}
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
function meatRain(p, list, { fallH } = {}) {
  let svg = "";
  const data = [];
  list.forEach((m, i) => {
    const cid = `${p}-m${i}`;
    svg += `<g transform="translate(${f1(m.x)},${f1(m.y)}) scale(${m.s})">
      <g id="${cid}-sp" opacity="0">${splatArt()}</g>
      <g id="${cid}">${meatArt(i * 7 + 3)}</g></g>`;
    const drop = fallH ?? (m.y + 260); // screen px from above the top edge to the landing point
    const fall = m.fall ?? drop / 1500;
    data.push([cid, f1(m.land * 100) / 100, f1(fall * 100) / 100, Math.round(drop / m.s), m.splat === false ? 0 : 1, Math.round(m.rot ?? 400)]);
  });
  const js = `
      ${JSON.stringify(data)}.forEach(function (m) {
        var id = "#" + m[0], land = m[1], fall = m[2], h = m[3], rot = m[5];
        var t0 = Math.max(0, land - fall), frac = (land - t0) / fall;
        if (t0 > 0) tl.set(id, { opacity: 0 }, 0);
        tl.fromTo(id, { y: -h * frac, rotation: -rot * frac, opacity: 1 }, { y: 0, rotation: 0, duration: land - t0, ease: "none", immediateRender: t0 === 0 }, t0);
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
    ${sky(p, 860, 300)}
    ${hills(p, 1150, 3)}
    ${field(p, 1150, 102, { flowers: 140, tufts: 650 })}
    ${tree(p, 130, 1200, 1.05, 5)}
    ${house(p, 700, 1225, 1.02)}
    ${fence(1290, -40, 1200, 0.85)}
    ${wildflowers(104, 60, 0, 1300, W, 1920)}
    <g transform="translate(330,1360) scale(0.5)"><g id="${p}-wifebox">${wife(p, { paddle: false })}</g></g>
    ${rain.svg}`;
  const html = `
    <div id="s1-title" class="clip" data-start="0" data-duration="${sceneDur(0)}">
      <div id="s1-t1">ДОЖДЬ</div>
      <div id="s1-t2">ИЗ МЯСА</div>
      <div id="s1-t3">КЕНТУККИ &middot; 1876</div>
    </div>`;
  const css = `
    #s1-title { position: absolute; left: 120px; top: 330px; width: 768px; text-align: center; z-index: 5; }
    #s1-t1, #s1-t2, #s1-t3 { font-family: "Archivo Black", "RuBlack", sans-serif; color: ${C.cream}; -webkit-text-stroke: 10px ${C.ink}; paint-order: stroke fill; text-shadow: 0 10px 0 rgba(42,26,20,0.55); line-height: 0.95; }
    #s1-t1 { font-size: 100px; }
    #s1-t2 { font-size: 150px; color: #e0473f; }
    #s1-t3 { font-size: 54px; margin-top: 26px; letter-spacing: 0.08em; -webkit-text-stroke: 7px ${C.ink}; }`;
  const js = `
      tl.fromTo("#s1-cam", { scale: 1.0, transformOrigin: "50% 60%" }, { scale: 1.09, duration: ${sceneDur(0)}, ease: "none" }, 0);
      tl.set("#s1-wife-calm", { opacity: 0 }, 0); tl.set("#s1-wife-shock", { opacity: 1 }, 0);
      tl.fromTo("#s1-t1", { scale: 1, transformOrigin: "50% 50%" }, { scale: 1.04, duration: 2.3, ease: "sine.inOut" }, 0);
      tl.fromTo("#s1-t2", { scale: 1, rotation: -3, transformOrigin: "50% 60%" }, { scale: 1.16, rotation: 2, duration: 0.16, ease: "back.out(3)" }, 2.66);
      tl.to("#s1-t2", { scale: 1.06, rotation: 0, duration: 0.5, ease: "power2.out" }, 2.82);
      tl.fromTo("#s1-t3", { opacity: 0.0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 3.2);
      ${rain.js}
      ${sunJs(p, sceneDur(0))}`;
  files.s1 = scene(p, sceneDur(0), body, html, js, css);
}

// ===== S2: wife making soap, calm =====
{
  const p = "s2";
  const body = `
    ${sky(p, 900, 300)}
    ${hills(p, 980, 5)}
    ${field(p, 1010, 202, { flowers: 150, tufts: 700 })}
    ${house(p, 170, 1080, 1.22)}
    ${tree(p, 960, 1060, 1.2, 9)}
    ${fence(1100, 420, 1200, 0.9)}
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
      ["#s2-flame0", "#s2-flame1", "#s2-flame2", "#s2-flame3"].forEach(function (f, i) {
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
      tl.to("#s2-note", { opacity: 0, y: -70, duration: 0.6 }, 4.2);
      ${sunJs(p, sceneDur(1))}`;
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
    ${field(p, 1010, 202, { flowers: 150, tufts: 700 })}
    ${house(p, 170, 1080, 1.22)}
    ${tree(p, 960, 1060, 1.2, 9)}
    ${fence(1100, 420, 1200, 0.9)}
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
      ["#s3-flame0", "#s3-flame1", "#s3-flame2", "#s3-flame3"].forEach(function (f, i) {
        tl.fromTo(f, { scaleY: 0.85, svgOrigin: "0 0" }, { scaleY: 1.15, svgOrigin: "0 0", duration: 0.17 + i * 0.04, ease: "sine.inOut", repeat: 26, yoyo: true }, 0);
      });
      ${sunJs(p, d)}`;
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
      
    </g>
    ${house(p, 250, 1345, 0.34)}
    ${wildflowers(407, 120, 0, 0, W, H)}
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
    <div id="s4-l90" class="clip" data-start="0" data-duration="${d}">90 м</div>
    <div id="s4-l45" class="clip" data-start="0" data-duration="${d}">45 м</div>`;
  const css = `
    #s4-l90, #s4-l45 { position: absolute; z-index: 5; font-family: "Archivo Black", "RuBlack", sans-serif; font-size: 76px; color: ${C.cream}; -webkit-text-stroke: 8px ${C.ink}; paint-order: stroke fill; opacity: 0; }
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
    ${sky(p, 170, 240)}
    ${hills(p, 1000, 7)}
    ${field(p, 1020, 502, { flowers: 150, tufts: 700 })}
    ${house(p, 960, 1050, 0.55)}
    ${tree(p, 70, 1080, 1.1, 13)}
    ${fence(1080, -40, 1200, 0.85)}
    ${ground}
    <g transform="translate(330,1220) scale(1.15)"><g id="${p}-jeb">${jeb(p)}</g></g>
    <g transform="translate(760,1220) scale(1.15)"><g id="${p}-silas">${silas(p)}</g></g>
    ${bubble(p + "-b1", 300, 430, sheep)}
    ${bubble(p + "-b2", 770, 360, deer)}`;
  const html = `
    <div id="s5-w1" class="clip" data-start="0" data-duration="${d}">БАРАНИНА?</div>
    <div id="s5-w2" class="clip" data-start="0" data-duration="${d}">ОЛЕНИНА?</div>`;
  const css = `
    #s5-w1, #s5-w2 { position: absolute; z-index: 5; font-family: "Archivo Black", "RuBlack", sans-serif; font-size: 38px; color: ${C.ink}; opacity: 0; width: 300px; text-align: center; }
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
      ${sunJs(p, d)}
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
      ${sun(p, 840, 300)}
      <g filter="url(#${p}-soft)">${strokes(611, 26, -50, 80, W + 50, 1500, ["#8dbfe6", "#4d8bcb", "#b7d9ef"], 260, 520, 40, 90, 0.35)}</g>
      <g transform="translate(0,1500)">
        ${hills(p, 300, 9)}
        ${field(p, 330, 612, { flowers: 80, tufts: 300, y1: 1100 })}
        ${tree(p, 200, 430, 0.7, 21)}
        ${house(p, 600, 440, 0.6)}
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
      ${sunJs(p, d)}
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
      ${sun(p, 190, 260)}
      <g filter="url(#${p}-soft)">${strokes(711, 26, -50, 80, W + 50, 1500, ["#8dbfe6", "#4d8bcb", "#b7d9ef"], 260, 520, 40, 90, 0.35)}</g>
      ${spew}
      ${svgB}
      <g transform="translate(0,1700)">
        ${hills(p, 200, 11)}
        ${field(p, 230, 712, { flowers: 190, tufts: 700, y1: 2100 })}
        ${house(p, 880, 420, 0.75)}
        ${tree(p, 120, 470, 0.95, 31)}
        ${fence(560, -40, 1200, 0.8)}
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
          tl.fromTo(sid, { opacity: 1, x: 0, y: 0, rotation: 0 }, { x: (k - 2) * 26, y: 1300, rotation: 300 + k * 60, duration: 1.3, ease: "power2.in", immediateRender: false }, t + k * 0.06);
        }
      });
      ${sunJs(p, d)}
      tl.to("#s7-world", { y: -1700, duration: 0.7, ease: "power3.inOut" }, ${t2});
      tl.set("#s7-wife-calm", { opacity: 0 }, 0); tl.set("#s7-wife-shock", { opacity: 1 }, 0);
      tl.fromTo("#s7-plop", { opacity: 1, y: -900 }, { y: 0, duration: 0.45, ease: "power2.in", immediateRender: false }, ${t2 + 0.55});
      tl.to("#s7-plop", { scaleY: 0.7, scaleX: 1.2, svgOrigin: "0 30", duration: 0.1 }, ${t2 + 1.0});
      tl.to("#s7-wife-head", { y: 8, duration: 0.1, ease: "power2.out" }, ${t2 + 1.0});
      // deadpan: shock face relaxes to a flat stare
      tl.set("#s7-wife-shock", { opacity: 0 }, ${t2 + 1.35}); tl.set("#s7-wife-flat", { opacity: 1 }, ${t2 + 1.35});`;
  files.s7 = scene(p, d, body, "", js);
}

// ===== captions =====
{
  // drop the hook (title carries it): first 7 words
  const ws = JSON.parse(fs.readFileSync(path.join(OUT, "assets/words_ru.json"), "utf8"));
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
      font-family: "Archivo Black", "RuBlack", sans-serif; font-size: 64px; line-height: 1.08; color: ${C.cream}; -webkit-text-stroke: 9px ${C.ink}; paint-order: stroke fill; text-shadow: 0 7px 0 rgba(42,26,20,0.6); text-transform: uppercase; overflow: visible; }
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
  <style>@font-face{font-family:'RuBlack';src:url('assets/rubik.woff2') format('woff2');font-weight:100 900;font-style:normal;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;}@font-face{font-family:'RuSerif';src:url('assets/playfair.woff2') format('woff2');font-weight:100 900;font-style:normal;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;}@font-face{font-family:'RuSerif';src:url('assets/playfair-i.woff2') format('woff2');font-weight:100 900;font-style:italic;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116;}</style>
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
