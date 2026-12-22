// Titles and captions, drawn on a transparent canvas. Pure function of time.
const W = 1920, H = 1080, VO = 0.3, c = document.getElementById("o"), x = c.getContext("2d"); c.width = W; c.height = H;
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), back = (u, s = 1.9) => ((u = cl(u) - 1), 1 + (s + 1) * u * u * u + s * u * u);
const words = await (await fetch("/marathon1904/assets/audio/words-1.json")).json(); await document.fonts.load('40px "Archivo Black"');
const G = []; let g = []; for (const w of words) { g.push(w); if (/[.,?!]$/.test(w.text) && !/^St\.$/.test(w.text) || g.reduce((n, q) => n + q.text.length + 1, 0) > 30) { G.push(g); g = []; } } if (g.length) G.push(g);
const F = (n) => `${n}px "Archivo Black"`, IN = "#24160f";
function txt(s, px, py, n, col, o = {}) { x.font = F(n); x.textAlign = o.al || "center"; x.textBaseline = "alphabetic"; x.lineJoin = "round"; x.shadowColor = "rgba(36,22,15,.55)"; x.shadowOffsetY = n * 0.07; x.shadowBlur = 0; x.strokeStyle = IN; x.lineWidth = n * 0.17; x.strokeText(s, px, py); x.shadowColor = "transparent"; x.fillStyle = col; x.fillText(s, px, py); }
function pop(t, a, b, px, py, rot, f, from = 0.4) { if (t < a || t > b) return; const u = (t - a) / 0.32, k = from + (1 - from) * back(u), o = Math.min(cl(u * 4), cl((b - t) / 0.14)); x.save(); x.globalAlpha = o; x.translate(px, py); x.rotate(rot * (2 - cl(u))); x.scale(k, k); f(); x.restore(); }
const Y = "#ffcf4a", C = "#fff3dc";
export function draw(t) { x.clearRect(0, 0, W, H); x.globalAlpha = 1;
  pop(t, 1.95, 4.0, 330, 250, -0.06, () => { txt("1ST PLACE", 0, 0, 92, Y); txt("poisoned", 0, 72, 58, C); });
  pop(t, 5.0, 7.05, 1500, 240, 0.05, () => { txt("FIRST ACROSS", 0, 0, 76, C); txt("THE LINE", 0, 88, 92, Y); });
  pop(t, 8.4, 10.8, 1480, 260, 0.05, () => { txt("4TH PLACE", 0, 0, 96, Y); txt("asleep", 0, 76, 60, C); });
  pop(t, 14.75, 16.05, 960, 660, -0.03, () => txt("1904", 0, 0, 300, Y), 1.8);
  pop(t, 16.4, 17.95, 960, 235, -0.02, () => { txt("32", -165, 0, 190, Y); txt("started", 215, -12, 88, C); });
  pop(t, 18.05, 20.3, 960, 235, 0.02, () => { txt("14", -175, 0, 190, Y); txt("finished", 215, -12, 88, C); }, 1.7);
  pop(t, 21.35, 23.6, 960, 170, -0.02, () => { txt("THE WORST RACE", 0, 0, 104, Y); txt("IN OLYMPIC HISTORY", 0, 92, 74, C); });
  pop(t, 24.0, 27.6, 400, 850, -0.04, () => { txt("ST. LOUIS", 0, 0, 104, Y); txt("August 30, 1904", 0, 76, 54, C); });
  pop(t, 49.0, 50.2, 1290, 250, 0.04, () => txt("3:00 PM", 0, 0, 120, Y)); pop(t, 50.7, 51.55, 1440, 250, 0.04, () => txt("AUGUST", 0, 0, 120, Y));
  pop(t, 53.6, 55.95, 1390, 250, 0.04, () => { txt("90°F", 0, 0, 130, Y); if (t > 54.75) txt("32°C", 0, 105, 82, C); });
  // captions
  const i = G.findIndex((q, k) => t >= q[0].start + VO - 0.05 && t < (G[k + 1] ? Math.min(G[k + 1][0].start + VO - 0.05, q.at(-1).end + VO + 0.45) : q.at(-1).end + VO + 0.5)); if (i < 0) return; const q = G[i], a = q[0].start + VO - 0.05, u = cl((t - a) / 0.12), n = 54; x.font = F(n); const ws = q.map((w) => w.text === "St." ? w.text : w.text.replace(/[.,]$/, "")), sp = 17, wd = ws.map((w) => x.measureText(w).width), tot = wd.reduce((p, v) => p + v, 0) + sp * (ws.length - 1); let px = W / 2 - tot / 2; x.save(); x.globalAlpha = u; const py = 1006 + (1 - back(u)) * 18; q.forEach((w, j) => { const on = t >= w.start + VO && t < Math.max(w.end, (q[j + 1]?.start ?? w.end)) + VO; txt(ws[j], px + wd[j] / 2, py, on ? n * 1.05 : n, on ? Y : C); px += wd[j] + sp; }); x.restore(); }
window.__ov = { draw, key: (t) => 0 };
