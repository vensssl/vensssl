import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { F } from "../blackout/theme";
import words from "../../public/swiss/words.json";
import { ease, ramp } from "../wojtek/art";
import { TM } from "./art";
import { BrandEndCard, SeriesTag } from "../brand/archive";
import { SceneBorder, SceneHook, SceneMarch, SceneNoArmy, SceneRewind, SceneSpokesman, SceneStorm } from "./scenes";

type Word = { text: string; start: number; end: number };
const AUDIO = staticFile("swiss/audio.wav");

// Scene cuts come from build_audio.py (timing.json), so picture and sound stay in sync.
const SCENES: { from: number; render: (t: number) => React.ReactNode }[] = [
  { from: 0, render: (t) => <SceneHook t={t} /> },
  { from: TM.cuts[0], render: (t) => <SceneMarch t={t} /> },
  { from: TM.cuts[1], render: (t) => <SceneBorder t={t} /> },
  { from: TM.cuts[2], render: (t) => <SceneSpokesman t={t} /> },
  { from: TM.cuts[3], render: (t) => <SceneRewind t={t} /> },
  { from: TM.cuts[4], render: (t) => <SceneStorm t={t} /> },
  { from: TM.cuts[5], render: (t) => <SceneNoArmy t={t} /> },
  { from: TM.endCardStart, render: (t) => <BrandEndCard t={t} start={TM.endCardStart} file={FILE} /> },
];

// Caption groups: up to 3 words, break on punctuation (same rules as BLACKOUT).
type Group = { words: Word[]; start: number; end: number };
const GROUPS: Group[] = (() => {
  const out: Group[] = [];
  let cur: Word[] = [];
  const ws = words as Word[];
  ws.forEach((w, i) => {
    cur.push(w);
    if (cur.length >= 3 || (ws[i + 1] && [...cur, ws[i + 1]].map((x) => x.text).join(" ").length > 18) || /[.,!?…:]$/.test(w.text) || !ws[i + 1]) {
      out.push({ words: cur, start: cur[0].start, end: w.end });
      cur = [];
    }
  });
  return out.map((g, i) => ({ ...g, end: Math.min(out[i + 1]?.start ?? Infinity, g.end + 0.35) }));
})();

const Captions: React.FC<{ t: number }> = ({ t }) => {
  const g = GROUPS.find((x) => t >= x.start && t < x.end);
  if (!g || t >= TM.endCardStart) return null;
  const pop = ease(ramp(t, g.start, g.start + 0.12));
  return (
    // bottom of the 9:16 safe band (<= y 1248), clear of the right-hand rail
    <div style={{ position: "absolute", left: 120, right: 190, top: 1000, height: 240, display: "flex", alignItems: "flex-end", justifyContent: "center" }}>
      <div
        style={{
          fontFamily: F.display,
          fontSize: 88,
          lineHeight: 1.08,
          letterSpacing: 2,
          textAlign: "center",
          textTransform: "uppercase",
          color: "#fffaf0",
          WebkitTextStroke: "13px #1d140c",
          paintOrder: "stroke",
          transform: `scale(${0.92 + 0.08 * pop}) rotate(${(g.start * 37) % 2 > 1 ? -1.5 : 1.5}deg)`,
          opacity: pop,
        }}
      >
        {g.words.map((w, i) => {
          const active = t >= w.start && t < w.end + 0.05;
          return (
            <span key={i} style={{ color: active ? "#FFD34D" : "#fffaf0" }}>
              {w.text}
              {i < g.words.length - 1 ? " " : ""}
            </span>
          );
        })}
      </div>
    </div>
  );
};

const Grain: React.FC<{ frame: number }> = ({ frame }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.1, pointerEvents: "none" }}>
    <filter id="g">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame % 12} />
      <feColorMatrix type="saturate" values="0" />
    </filter>
    <rect width="100%" height="100%" filter="url(#g)" />
  </svg>
);

export const FILE = "003";
export const Swiss: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(["400 10px Anton", "800 10px Montserrat", "700 10px Montserrat", "400 10px 'Patrick Hand'"].map((f) => document.fonts.load(f, "Aa1 АаЁё"))).then(() => continueRender(handle));
  }, [handle]);

  const idx = SCENES.reduce((acc, s, i) => (t >= s.from ? i : acc), 0);
  const sceneStart = SCENES[idx].from;
  // quick punch-in on every cut
  const cut = idx === 0 ? 1 : ease(ramp(t, sceneStart, sceneStart + 0.18));
  const inStory = t < TM.endCardStart;

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={AUDIO} />
      <AbsoluteFill style={{ opacity: 0.4 + 0.6 * cut, transform: `scale(${1.06 - 0.06 * cut})` }}>{SCENES[idx].render(t)}</AbsoluteFill>
      {inStory && (
        <>
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(60,40,20,.18) 100%)" }} />
          <Grain frame={frame} />
          <SeriesTag file={FILE} />
          <Captions t={t} />
        </>
      )}
    </AbsoluteFill>
  );
};

export const SWISS_FRAMES = Math.ceil(TM.duration * 30);
