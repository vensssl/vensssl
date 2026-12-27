import "@fontsource/anton/400.css";
import "@fontsource/montserrat/700.css";
import "@fontsource/montserrat/800.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import words from "../../public/absurd-01/words.json";
import { clamp, ease, easeIO, lerp, ramp } from "../blackout/theme";

// ABSURD brand: warm paper, heavy ink, one loud yellow.
import { C, F, Motes } from "./art";
import { EndCard, L, SceneCouch, SceneFamily, SceneFinish, SceneHeat, SceneHome, SceneHook, SceneMissing, SceneRoute, SceneStockholm, SceneTime, T } from "./scenes";
const AUDIO = staticFile("absurd-01/audio.wav");

const SCENES: { from: number; render: (t: number) => React.ReactNode }[] = [
  { from: 0, render: (t) => <SceneHook t={t} /> },
  { from: L("02") - 0.15, render: (t) => <SceneStockholm t={t} /> },
  { from: L("03") - 0.15, render: (t) => <SceneHeat t={t} /> },
  { from: L("04") - 0.15, render: (t) => <SceneRoute t={t} /> },
  { from: L("06") - 0.15, render: (t) => <SceneCouch t={t} /> },
  { from: L("09") - 0.15, render: (t) => <SceneHome t={t} /> },
  { from: L("10") - 0.15, render: (t) => <SceneMissing t={t} /> },
  { from: L("12") - 0.35, render: (t) => <SceneFinish t={t} /> },
  { from: L("14") - 0.15, render: (t) => <SceneTime t={t} /> },
  { from: L("16") - 0.2, render: (t) => <SceneFamily t={t} /> },
  { from: T.endCardStart, render: (t) => <EndCard t={t} /> },
];

// ---------- captions ----------
type Word = { text: string; start: number; end: number; line: string };
type Group = { words: Word[]; start: number; end: number };
const GROUPS: Group[] = (() => {
  const out: Group[] = [];
  let cur: Word[] = [];
  const ws = words as Word[];
  ws.forEach((w, i) => {
    cur.push(w);
    const next = ws[i + 1];
    const len = cur.map((x) => x.text).join(" ").length;
    if (cur.length >= 3 || /[.,!?…]$/.test(w.text) || !next || next.line !== w.line || len + 1 + next.text.length > 16) {
      out.push({ words: cur, start: cur[0].start, end: w.end });
      cur = [];
    }
  });
  return out.map((g, i) => ({ ...g, end: Math.min(out[i + 1]?.start ?? Infinity, g.end + 0.35) }));
})();

const Captions: React.FC<{ t: number; dark: boolean }> = ({ t, dark }) => {
  const g = GROUPS.find((x) => t >= x.start && t < x.end);
  if (!g) return null;
  const k = ease(ramp(t, g.start, g.start + 0.1));
  return (
    <div style={{ position: "absolute", left: 110, right: 190, top: 1500, height: 220, display: "flex", alignItems: "flex-start", justifyContent: "center" }}>
      <div style={{ fontFamily: F.display, fontSize: 92, lineHeight: 1.05, letterSpacing: 2, textAlign: "center", textTransform: "uppercase", color: "#fff", WebkitTextStroke: `14px ${C.ink}`, paintOrder: "stroke", transform: `scale(${0.9 + 0.1 * k}) rotate(-1deg)`, opacity: k }}>
        {g.words.map((w, i) => {
          const active = t >= w.start && t < w.end + 0.05;
          return (
            <span key={i} style={{ color: active ? C.yellow : dark ? C.paper : "#fff" }}>
              {w.text}
              {i < g.words.length - 1 ? " " : ""}
            </span>
          );
        })}
      </div>
    </div>
  );
};

// Slow camera on every scene: push in, drift sideways (alternating), tiny handheld sway.
const camera = (t: number, idx: number, k: number) => {
  const from = SCENES[idx].from;
  const to = SCENES[idx + 1]?.from ?? T.duration;
  const u = clamp((t - from) / Math.max(0.5, to - from));
  const dir = idx % 2 ? 1 : -1;
  const zoom = lerp(1.09, 1.17, easeIO(u)) * lerp(1.06, 1, k);
  const px = dir * lerp(-28, 28, easeIO(u)) + Math.sin(t * 0.9) * 6;
  const py = lerp(12, -18, easeIO(u)) + Math.sin(t * 1.3 + 1) * 5;
  const rot = Math.sin(t * 0.6 + idx) * 0.35;
  return `translate(${px}px, ${py}px) scale(${zoom}) rotate(${rot}deg)`;
};

export const Absurd01: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(["400 10px Anton", "800 10px Montserrat", "700 10px Montserrat"].map((f) => document.fonts.load(f, "Aa1 АаЁё"))).then(() => continueRender(handle));
  }, [handle]);

  const idx = SCENES.reduce((acc, s, i) => (t >= s.from ? i : acc), 0);
  const sceneStart = SCENES[idx].from;
  // punchy cut: a quick scale-in on every scene change
  const k = idx === 0 ? 1 : ease(ramp(t, sceneStart, sceneStart + 0.18));
  const inStory = t < T.endCardStart;
  const dark = idx === 8;
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Audio src={AUDIO} />
      <AbsoluteFill style={{ transform: camera(t, idx, k), transformOrigin: "50% 24%" }}>{SCENES[idx].render(t)}</AbsoluteFill>
      {inStory && (
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <Motes t={t} n={20} c={dark ? "#FFC531" : "#ffffff"} o={0.35} seed="g" />
        </svg>
      )}
      {inStory && (
        <>
          {/* paper texture */}
          <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "multiply", opacity: 0.18, pointerEvents: "none" }}>
            <filter id="p">
              <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={Math.floor(frame / 3) % 6} />
              <feColorMatrix type="saturate" values="0" />
            </filter>
            <rect width="100%" height="100%" filter="url(#p)" />
          </svg>
          {/* series tag */}
          <div style={{ position: "absolute", top: 230, width: 1080, display: "flex", justifyContent: "center", gap: 14, alignItems: "center" }}>
            <div style={{ padding: "6px 18px", borderRadius: 8, background: C.ink, fontFamily: F.display, fontSize: 40, letterSpacing: 5, color: C.yellow, transform: "rotate(-3deg)" }}>АБСУРД</div>
            <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 28, letterSpacing: 4, color: dark ? C.paper : C.ink }}>АРХИВ</div>
          </div>
          <Captions t={t} dark={dark} />
        </>
      )}
    </AbsoluteFill>
  );
};

export const ABSURD_01_FRAMES = Math.ceil(T.duration * 30);
