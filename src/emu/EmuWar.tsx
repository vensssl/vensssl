import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { F } from "../blackout/theme";
import words from "../../public/emu/words.json";
import { E, TM, ease, ramp } from "./art";
import { EndCard, SceneFarm, SceneGeneral, SceneGun, SceneScatter, SceneVictory } from "./scenes";

type Word = { text: string; start: number; end: number };
const AUDIO = staticFile("emu/audio.wav");

// Scene cuts come from build_audio.py (timing.json), so picture and sound stay in sync.
const SCENES: { from: number; render: (t: number) => React.ReactNode }[] = [
  { from: 0, render: (t) => <SceneGeneral t={t} /> },
  { from: TM.cuts[0], render: (t) => <SceneFarm t={t} /> },
  { from: TM.cuts[1], render: (t) => <SceneGun t={t} /> },
  { from: TM.cuts[2], render: (t) => <SceneScatter t={t} /> },
  { from: TM.cuts[3], render: (t) => <SceneVictory t={t} /> },
  { from: TM.endCardStart, render: (t) => <EndCard t={t} /> },
];

// Caption groups: up to 3 words, break on punctuation (same rules as BLACKOUT).
type Group = { words: Word[]; start: number; end: number };
const GROUPS: Group[] = (() => {
  const out: Group[] = [];
  let cur: Word[] = [];
  const ws = words as Word[];
  ws.forEach((w, i) => {
    cur.push(w);
    if (cur.length >= 3 || /[.,!?…]$/.test(w.text) || !ws[i + 1]) {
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
          fontSize: 96,
          lineHeight: 1.08,
          letterSpacing: 2,
          textAlign: "center",
          textTransform: "uppercase",
          color: E.white,
          WebkitTextStroke: "13px #1d140c",
          paintOrder: "stroke",
          transform: `scale(${0.92 + 0.08 * pop}) rotate(${(g.start * 37) % 2 > 1 ? -1.5 : 1.5}deg)`,
          opacity: pop,
        }}
      >
        {g.words.map((w, i) => {
          const active = t >= w.start && t < w.end + 0.05;
          return (
            <span key={i} style={{ color: active ? "#FFD34D" : E.white }}>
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
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.16, pointerEvents: "none" }}>
    <filter id="g">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame % 12} />
      <feColorMatrix type="saturate" values="0" />
    </filter>
    <rect width="100%" height="100%" filter="url(#g)" />
  </svg>
);

export const EmuWar: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(["400 10px Anton", "800 10px Montserrat", "700 10px Montserrat"].map((f) => document.fonts.load(f))).then(() => continueRender(handle));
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
          <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,.35) 100%)" }} />
          <Grain frame={frame} />
          {/* series tag, inside the top safe line */}
          <div style={{ position: "absolute", top: 300, width: 1080, display: "flex", justifyContent: "center", gap: 14, alignItems: "center" }}>
            <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 30, letterSpacing: 6, color: E.white, WebkitTextStroke: "5px #1d140c", paintOrder: "stroke" }}>WEIRD HISTORY</div>
            <div style={{ padding: "4px 14px", borderRadius: 8, background: E.red, border: "3px solid #1d140c", fontFamily: F.body, fontWeight: 800, fontSize: 26, letterSpacing: 3, color: "#fff" }}>1932</div>
          </div>
          <Captions t={t} />
        </>
      )}
    </AbsoluteFill>
  );
};

export const EMU_WAR_FRAMES = Math.ceil(TM.duration * 30);
