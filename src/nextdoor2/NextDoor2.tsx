import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import words from "../../public/next-door-2/words.json";
import timing from "../../public/next-door-2/timing.json";
import { CAP, Defs, INK, Look, LookCtx, ease, ramp, wob } from "../nextdoor/kit";
import * as S from "./scenes";
import { NameCard } from "./props";
const { st, en } = S;

type Word = { text: string; start: number; end: number; line: string };
const AUDIO = staticFile("next-door-2/audio.wav");
export const NEXT_DOOR_2_FRAMES = Math.ceil(timing.duration * 30);

type Mood = "night" | "red" | "day" | "cctv" | "phone";
const SCENES: { from: number; C: React.FC<S.SP>; mood: Mood }[] = [
  { from: 0, C: S.S01Name, mood: "night" },
  { from: st("p02") - 0.15, C: S.SRecap, mood: "phone" },
  { from: st("p06") - 0.15, C: S.SWarn, mood: "phone" },
  { from: st("p08") - 0.1, C: S.S03Grave, mood: "cctv" },
  { from: st("p09") - 0.15, C: S.SLit, mood: "night" },
  { from: st("p10") - 0.1, C: S.S02Call, mood: "phone" },
  { from: st("p11") - 0.15, C: S.S04Same, mood: "night" },
  { from: st("p14") - 0.15, C: S.S05Ring, mood: "night" },
  { from: st("p16") - 0.15, C: S.S06Missed, mood: "phone" },
  { from: st("p18") - 0.15, C: S.S07Voicemail, mood: "phone" },
  { from: st("p23") - 0.1, C: S.S08Ear, mood: "phone" },
  { from: st("p24") - 0.1, C: S.S09Door, mood: "night" },
  { from: st("p25") - 0.15, C: S.S10Type, mood: "phone" },
  { from: st("p27") - 0.15, C: S.S11Nothing, mood: "phone" },
  { from: st("p30") - 0.15, C: S.S12Peep, mood: "night" },
  { from: st("p32") - 0.1, C: S.S13Seal, mood: "red" },
  { from: st("p33") - 0.15, C: S.S14Buzz, mood: "phone" },
  { from: st("p34") - 0.15, C: S.S15Banner, mood: "phone" },
  { from: st("p36") - 0.2, C: S.S16Inside, mood: "red" },
  { from: en("p36") + 0.35, C: S.S17Behind, mood: "night" },
];

// caption groups: up to 3 words, break on punctuation, never across phrases
type Group = { text: string; start: number; end: number };
const GROUPS: Group[] = (() => {
  const out: Group[] = [];
  let cur: Word[] = [];
  const ws = words as Word[];
  ws.forEach((w, i) => {
    cur.push(w);
    const next = ws[i + 1];
    if (cur.length >= 3 || /[.,!?…:]["”]?$/.test(w.text) || !next || next.line !== w.line) {
      out.push({ text: cur.map((c) => c.text).join(" ").replace(/[“”"]/g, ""), start: cur[0].start, end: w.end });
      cur = [];
    }
  });
  return out.map((g, i) => ({ ...g, end: i === out.length - 1 ? 999 : Math.min(out[i + 1].start, g.end + 0.4) }));
})();

const Captions: React.FC<{ t: number }> = ({ t }) => {
  const g = GROUPS.find((x) => t >= x.start - 0.03 && t < x.end);
  if (!g) return null;
  const pop = ease(ramp(t, g.start - 0.03, g.start + 0.1));
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: 250, height: 260, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          fontFamily: CAP,
          fontWeight: 800,
          fontSize: 82,
          lineHeight: 1.05,
          textAlign: "center",
          textTransform: "uppercase",
          color: "#fff",
          WebkitTextStroke: `16px ${INK}`,
          paintOrder: "stroke",
          transform: `scale(${0.85 + 0.15 * pop})`,
          textShadow: "0 6px 0 rgba(0,0,0,.35)",
        }}
      >
        {g.text}
      </div>
    </div>
  );
};

const Grain: React.FC<{ frame: number; o: number }> = ({ frame, o }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: o, pointerEvents: "none" }}>
    <filter id="grain">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={frame % 24} />
      <feColorMatrix type="saturate" values="0" />
    </filter>
    <rect width="100%" height="100%" filter="url(#grain)" />
  </svg>
);

const GRADE: Record<Mood, string> = {
  night: "linear-gradient(180deg, rgba(40,70,120,.55), rgba(10,30,60,.6))",
  phone: "linear-gradient(180deg, rgba(40,80,130,.45), rgba(20,30,70,.55))",
  red: "linear-gradient(180deg, rgba(120,20,30,.4), rgba(40,10,30,.5))",
  day: "linear-gradient(180deg, rgba(255,200,130,.35), rgba(120,80,60,.35))",
  cctv: "linear-gradient(180deg, rgba(60,110,90,.35), rgba(20,50,40,.4))",
};

export const NextDoor2: React.FC<{ look: Look }> = ({ look = "film" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(["800 10px Montserrat", "500 10px Inter", "600 10px Inter", "700 10px Inter", "400 10px 'Reenie Beanie'"].map((f) => document.fonts.load(f))).then(() =>
      continueRender(handle),
    );
  }, [handle]);

  const idx = SCENES.reduce((acc, s, i) => (t >= s.from ? i : acc), 0);
  const { C, from, mood } = SCENES[idx];
  const film = look === "film";
  const sinceCut = t - from;
  // film: a 2-frame exposure dip on each cut + gate weave
  const dip = film && idx > 0 ? 1 - 0.35 * (1 - ramp(sinceCut, 0, 0.08)) : 1;
  const weave = film ? `translate(${wob(t * 7, 3) * 1.5}px, ${wob(t * 6, 8) * 2}px)` : undefined;
  const END = st("p37") - 0.1;
  const endCard = t >= END;

  return (
    <LookCtx.Provider value={look}>
      <AbsoluteFill style={{ background: "#000" }}>
        <Audio src={AUDIO} />
        <Defs />
        <AbsoluteFill
          style={{
            transform: weave,
            opacity: dip,
            filter: film ? `contrast(1.08) saturate(${mood === "day" ? 0.95 : 0.85}) brightness(${1 - (random(`fl${Math.floor(t * 24)}`) > 0.9 ? 0.03 : 0)})` : undefined,
          }}
        >
          <C t={t} s={sinceCut} />
        </AbsoluteFill>
        {film && (
          <>
            <AbsoluteFill style={{ background: GRADE[mood], mixBlendMode: "soft-light" }} />
            <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 48%, transparent 40%, rgba(0,0,0,.72) 100%)" }} />
            <Grain frame={frame} o={0.28} />
          </>
        )}
        {endCard && <AbsoluteFill style={{ background: "rgba(5,4,10,.62)", opacity: ease(ramp(t, END, END + 0.3)) }} />}
        <NameCard t={t} at={st("p01")} out={st("p02") - 0.3} />
        {endCard ? (
          <div style={{ position: "absolute", top: 700, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", gap: 10, transform: `scale(${0.8 + 0.2 * ease(ramp(t, END, END + 0.3))})` }}>
            <div style={{ fontFamily: CAP, fontWeight: 800, fontSize: 70, color: "#fff", WebkitTextStroke: `14px ${INK}`, paintOrder: "stroke" }}>FOLLOW FOR</div>
            <div
              style={{
                fontFamily: CAP,
                fontWeight: 800,
                fontSize: 150,
                color: "#ff3b4e",
                WebkitTextStroke: `20px ${INK}`,
                paintOrder: "stroke",
                textShadow: film ? "0 0 40px rgba(255,59,78,.6)" : undefined,
              }}
            >
              PART 3
            </div>
          </div>
        ) : (
          <Captions t={t} />
        )}
      </AbsoluteFill>
    </LookCtx.Provider>
  );
};
