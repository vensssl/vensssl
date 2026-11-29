// Usage: node scripts/stills.mjs <outDir> <comp1,comp2> <t1,t2,...>   (times in seconds) -> PNG per comp/time
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import { mkdirSync } from "node:fs";
const [out, comps, times, scale = "0.5"] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
for (const id of comps.split(",")) {
  const browserExecutable = process.env.REMOTION_BROWSER || "/opt/pw-browsers/chromium_headless_shell";
  const composition = await selectComposition({ serveUrl, id, browserExecutable });
  for (const t of times.split(",")) {
    const frame = Math.min(composition.durationInFrames - 1, Math.round(Number(t) * 30));
    await renderStill({ serveUrl, composition, frame, output: `${out}/${id}-${t}.png`, scale: Number(scale), browserExecutable });
    process.stdout.write(".");
  }
}
console.log("done");
