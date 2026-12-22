// Renders the 3D picture to JPEG frames, fast and resumable:  node scripts/plate.mjs <outDir> <worker> <workers> [from] [to]
import { createRequire } from "module"; import http from "http"; import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const { chromium } = createRequire("/opt/node22/lib/node_modules/")("playwright");
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../.."), [, , out, w = 0, n = 1, from = 0, to = 1170] = process.argv; fs.mkdirSync(out, { recursive: true });
const page0 = `<!doctype html><style>@font-face{font-family:"Archivo Black";src:url(/beavers/assets/fonts/ArchivoBlack.woff2)}</style><canvas id="film" style="display:none"></canvas><script type="module" src="/whale/assets/render.js"></script>`;
const mt = { ".js": "text/javascript", ".woff2": "font/woff2" };
const srv = http.createServer((q, r) => { const u = q.url.split("?")[0]; if (u === "/") { r.writeHead(200, { "content-type": "text/html" }); return r.end(page0); } fs.readFile(path.join(root, u), (e, d) => { r.writeHead(e ? 404 : 200, { "content-type": mt[path.extname(u)] || "application/octet-stream" }); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), pg = await b.newPage(); pg.on("pageerror", (e) => console.log("ERR", e.message));
const todo = []; const span = Math.ceil((to - from) / n); for (let f = +from + w * span; f < Math.min(+to, +from + (+w + 1) * span); f++) if (!fs.existsSync(`${out}/f${String(f).padStart(5, "0")}.jpg`)) todo.push(f);
if (todo.length) { await pg.goto(`http://localhost:${srv.address().port}/?t=${todo[0] / 30}`); await pg.evaluate(() => window.__film.ready);
  for (const f of todo) { const d = await pg.evaluate(async (t) => { await window.__film.draw(t); return document.getElementById("film").toDataURL("image/jpeg", 0.96).slice(23); }, f / 30); const p = `${out}/f${String(f).padStart(5, "0")}.jpg`; fs.writeFileSync(p + ".tmp", Buffer.from(d, "base64")); fs.renameSync(p + ".tmp", p); } }
await b.close(); srv.close();
