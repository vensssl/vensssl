// Transparent title and caption frames:  node scripts/overlay.mjs <outDir> <worker> <workers> <frames>
import { createRequire } from "module"; import http from "http"; import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const { chromium } = createRequire("/opt/node22/lib/node_modules/")("playwright"); const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../.."), [, , out, w, n, N] = process.argv; fs.mkdirSync(out, { recursive: true });
const srv = http.createServer((q, r) => { const f = path.join(root, q.url.split("?")[0]); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { "content-type": { ".js": "text/javascript", ".html": "text/html", ".woff2": "font/woff2" }[path.extname(f)] || "application/octet-stream" }); r.end(d); }); }).listen(0);
const b = await chromium.launch(), pg = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await pg.goto(`http://localhost:${srv.address().port}/whale/overlay.html`); await pg.evaluate(() => document.fonts.load('40px "Archivo Black"'));
for (let f = +w; f < +N; f += +n) { await pg.evaluate((t) => new Promise((r) => { window.seek(t); requestAnimationFrame(() => requestAnimationFrame(r)); }), f / 30); await pg.screenshot({ path: `${out}/o${String(f).padStart(5, "0")}.png`, omitBackground: true }); }
await b.close(); srv.close();
