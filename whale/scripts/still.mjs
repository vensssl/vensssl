// Quick stills:  node scripts/still.mjs <outDir> <scale> t1 t2 ...
import { createRequire } from "module"; import http from "http"; import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const { chromium } = createRequire("/opt/node22/lib/node_modules/")("playwright");
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../.."), [, , out, s, ...ts] = process.argv; fs.mkdirSync(out, { recursive: true });
const html = `<!doctype html><style>@font-face{font-family:"Archivo Black";src:url(/beavers/assets/fonts/ArchivoBlack.woff2)}</style><canvas id="film" style="display:none"></canvas><script type="module" src="/whale/assets/render.js"></script>`;
const mt = { ".js": "text/javascript", ".woff2": "font/woff2" };
const srv = http.createServer((q, r) => { const u = q.url.split("?")[0]; if (u === "/") { r.writeHead(200, { "content-type": "text/html" }); return r.end(html); } fs.readFile(path.join(root, u), (e, d) => { r.writeHead(e ? 404 : 200, { "content-type": mt[path.extname(u)] || "application/octet-stream" }); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), pg = await b.newPage(); pg.on("pageerror", (e) => console.log("ERR", e.message)); pg.on("console", (m) => m.type() === "error" && console.log("CON", m.text().slice(0, 600)));
await pg.goto(`http://localhost:${srv.address().port}/?s=${s}&t=${ts[0]}`); await pg.waitForFunction(() => window.__film, null, { timeout: 20000 }); await pg.evaluate(() => window.__film.ready);
for (const t of ts) { const a = Date.now(), d = await pg.evaluate(async (t) => { await window.__film.draw(t); return document.getElementById("film").toDataURL("image/png").slice(22); }, +t); fs.writeFileSync(`${out}/${t}.png`, Buffer.from(d, "base64")); console.log(t, Date.now() - a, "ms"); }
await b.close(); srv.close();
