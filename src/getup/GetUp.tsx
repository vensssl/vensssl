import "@fontsource/anton/400.css";
import "@fontsource/space-mono/400.css";
import "@fontsource/space-mono/700.css";
import "@fontsource/libre-caslon-text/400.css";
import "@fontsource/libre-caslon-text/400-italic.css";
import "@fontsource/permanent-marker/400.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import timing from "../../public/getup/timing.json";
import { Defs, FPS, Spotlight, back, clamp, ease, flickerOff, lerp, ramp } from "../dayone/kit";
import { Finish, Punch } from "../shorts/Shell";
import { CARDS, MONO, RED } from "./Cards";
import { FALLEN, KNEEL, Pose, SIT, STAND, Stick, VICTORY, mix, run } from "./Stick";

type Ev = { bpm: number; run: number; falls: number[]; alone: number; spin: number[]; rise: number; cards: number[]; hits: number[] };
const E = (timing as unknown as { events: Ev; duration: number }).events;
export const GETUP_FRAMES = Math.ceil((timing as { duration: number }).duration * FPS);
const BEAT = 60 / E.bpm;

export const useGetUpFonts = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(
      ["400 10px Anton", "400 10px 'Space Mono'", "700 10px 'Space Mono'", "400 10px 'Libre Caslon Text'", "italic 400 10px 'Libre Caslon Text'", "400 10px 'Permanent Marker'"].map((f) =>
        document.fonts.load(f),
      ),
    ).then(() => continueRender(handle));
  }, [handle]);
};

const FLOOR = 1250;
const XS = [170, 390, 610, 830];
const NAMES = ["TALENT", "LUCK", "MOTIVATION", "YOU"];
const HERO = 3;

/** which falls a runner takes part in, and the one it never gets up from */
const fallsFor = (i: number) => (i === HERO ? E.falls : E.falls.slice(0, i + 1));
const quitAt = (i: number) => (i === HERO ? Infinity : E.falls[i]);

/** pose of runner i at time t */
export const poseAt = (i: number, t: number): { pose: Pose; down: number } => {
  const ph = (t - E.run) * 15 + i * 0.9;
  const fs = fallsFor(i);
  const f = [...fs].reverse().find((x) => t >= x);
  if (t < E.run - 0.15) return { pose: STAND, down: 0 };
  if (t < E.run) return { pose: mix(STAND, run(ph), ramp(t, E.run - 0.15, E.run)), down: 0 };
  // hero stands up straight after the last fall, then raises both arms on the rise
  if (i === HERO && t >= E.falls[5] + 0.9) {
    if (t < E.rise) return { pose: mix(KNEEL, STAND, ease(ramp(t, E.falls[5] + 0.9, E.falls[5] + 1.15))), down: 0 };
    return { pose: mix(STAND, VICTORY, back(ramp(t, E.rise, E.rise + 0.25))), down: 0 };
  }
  if (f === undefined) return { pose: run(ph), down: 0 };
  const d = t - f;
  const fallen = mix(run(f * 15 - E.run * 15 + i * 0.9), FALLEN, ease(ramp(d, 0, 0.3)));
  if (d < 0.3) return { pose: fallen, down: 0 };
  if (f === quitAt(i)) return { pose: mix(FALLEN, SIT, ease(ramp(d, 0.7, 1.3))), down: ramp(d, 0.3, 1.3) };
  if (d < 0.45) return { pose: FALLEN, down: 0 };
  if (d < 0.7) return { pose: mix(FALLEN, KNEEL, ease(ramp(d, 0.45, 0.7))), down: 0 };
  if (i === HERO && f === E.falls[5]) return { pose: KNEEL, down: 0 };
  if (d < 0.9) return { pose: mix(KNEEL, STAND, ease(ramp(d, 0.7, 0.9))), down: 0 };
  return { pose: mix(STAND, run(ph), ramp(d, 0.9, 1.0)), down: 0 };
};

const CAPTIONS: [number, string][] = [
  [0, "Four runners. One race."], [E.run, "The race begins."], [E.falls[0], "Everyone falls."], [E.falls[0] + 1.1, "Talent stays down."],
  [E.falls[1], "Again."], [E.falls[1] + 1.1, "Luck runs out."], [E.falls[2], "And again."], [E.falls[2] + 1.1, "Motivation quits."],
  [E.alone, "One keeps going."], [E.falls[3], "They laugh."], [E.falls[4], "It hurts."], [E.falls[5], "Nobody is watching."],
  [E.spin[0], "It gets back up."], [E.rise, "Every. Single. Time."],
];

const gotUp = (t: number) => E.falls.filter((f) => t >= f + 0.9).length;

const Counter: React.FC<{ t: number }> = ({ t }) => {
  const [a, b] = E.spin;
  let n: string = String(gotUp(t));
  if (t >= a && t < b) n = String(Math.min(99, 6 + Math.floor(Math.pow(ramp(t, a, b), 2.2) * 93)));
  if (t >= b) n = "∞";
  const tick = t >= a && t < b + 0.3;
  return (
    <div style={{ position: "absolute", top: 300, left: 0, right: 0, textAlign: "center", opacity: ease(ramp(t, 0.1, 0.5)) }}>
      <div style={{ font: `700 30px ${MONO}`, letterSpacing: 6, color: "#e9e9e9" }}>HOW MANY TIMES</div>
      <div style={{ font: `700 30px ${MONO}`, letterSpacing: 6, color: "#e9e9e9", marginTop: 4 }}>DO YOU GET BACK UP?</div>
      <div style={{ font: `700 132px ${MONO}`, lineHeight: 1.1, marginTop: 26, color: t >= b ? RED : "#fff", textShadow: t >= b ? `0 0 34px ${RED}aa` : "0 0 24px rgba(255,255,255,.35)", transform: `scale(${tick ? 1.05 : 1})` }}>
        {n}
      </div>
    </div>
  );
};

const Stage: React.FC<{ t: number }> = ({ t }) => {
  const scroll = Math.max(0, t - E.run) * 520;
  const lightsOut = flickerOff(t, E.alone);
  const rise = ramp(t, E.rise, E.rise + 0.3);
  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      <Defs />
      {XS.map((x, i) => {
        const out = i === HERO ? 1 : lerp(0.25, 1, lightsOut);
        return <Spotlight key={i} x={x} floor={FLOOR} top={660} spread={115 + (i === HERO ? 60 * rise : 0)} on={out * ease(ramp(t, 0.05 + i * 0.08, 0.3 + i * 0.08))} />;
      })}
      <rect x={40} y={FLOOR} width={1000} height={3} fill="url(#floorFade)" />
      {/* track dashes scrolling under the runners */}
      {[...Array(14)].map((_, k) => {
        const x = ((k * 90 - scroll) % 1260 + 1260) % 1260 - 90;
        const o = 0.25 * (1 - Math.abs(x - 540) / 600);
        return o > 0 ? <rect key={k} x={x} y={FLOOR + 26} width={40} height={3} fill="#fff" opacity={o * (t < E.rise ? 1 : 0)} /> : null;
      })}
      {XS.map((x, i) => {
        const { pose, down } = poseAt(i, t);
        const grey = Math.round(lerp(244, 110, down));
        const dim = i === HERO ? 1 : lerp(1, 0.55, down) * lerp(0.45, 1, lightsOut);
        const named = ramp(t, 0.2 + i * 0.1, 0.4 + i * 0.1);
        return (
          <g key={i}>
            <Stick pose={pose} x={x} y={FLOOR} s={1.0} color={`rgb(${grey},${grey},${Math.round(grey * 0.98)})`} glow={i === HERO ? 1 + rise : 1 - down * 0.7} accent={i === HERO ? RED : undefined} opacity={dim} />
            <text x={x} y={FLOOR - 270} textAnchor="middle" fill={i === HERO ? RED : down > 0.5 ? "#555" : "#cfcfcf"} opacity={named} style={{ font: `700 23px ${MONO}`, letterSpacing: 3 }}>
              {NAMES[i]}
            </text>
          </g>
        );
      })}
      {/* "HA HA" from the ones sitting down */}
      {t >= E.falls[3] && t < E.falls[4] + 0.2 &&
        [0, 1, 2].map((i) => {
          const p = back(ramp(t, E.falls[3] + i * 0.12, E.falls[3] + 0.25 + i * 0.12));
          return (
            <text key={i} x={XS[i] + 20} y={FLOOR - 140 - 10 * Math.sin(t * 20 + i)} textAnchor="middle" fill="#9a9a9a" opacity={clamp(p)} transform={`rotate(${-8 + i * 6},${XS[i]},${FLOOR - 140})`} style={{ font: `700 28px ${MONO}` }}>
              HA HA
            </text>
          );
        })}
      {rise > 0 && <circle cx={XS[HERO] + 2} cy={FLOOR - 120} r={lerp(60, 520, ease(ramp(t, E.rise, E.rise + 0.6)))} fill="none" stroke={RED} strokeWidth={5} opacity={1 - ramp(t, E.rise, E.rise + 0.7)} />}
    </svg>
  );
};

const Caption: React.FC<{ t: number }> = ({ t }) => {
  const i = CAPTIONS.findIndex(([s], k) => t >= s && t < (CAPTIONS[k + 1]?.[0] ?? E.cards[0]));
  if (i < 0) return null;
  const [s, text] = CAPTIONS[i];
  return (
    <div style={{ position: "absolute", top: 1360, left: 100, right: 100, textAlign: "center", font: `700 32px ${MONO}`, letterSpacing: 4, color: i >= 12 ? RED : "#e8e8e8", textTransform: "uppercase", opacity: ramp(t, s, s + 0.12), textShadow: i >= 12 ? `0 0 18px ${RED}88` : undefined }}>
      {text}
    </div>
  );
};

export const GetUp: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  useGetUpFonts();
  const card = [...E.cards].reverse().findIndex((c) => t >= c);
  const ci = card < 0 ? -1 : E.cards.length - 1 - card;
  const cut = ci >= 0 ? E.cards[ci] : E.rise;
  const flash = t >= cut ? Math.max(0, 1 - (t - cut) * 9) : 0;
  const Card = ci >= 0 ? CARDS[ci] : null;
  const u = ci >= 0 ? t - E.cards[ci] : 0;
  const zoom = ci >= 0 ? 1.04 + 0.05 * ease(ramp(u, 0, 1.5)) : 1 + 0.06 * ease(ramp(t, E.spin[0], E.cards[0]));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("getup/audio.wav")} />
      <Punch t={t} hits={E.hits}>
        <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
          {Card ? (
            <Card u={u} beat={BEAT} />
          ) : (
            <>
              <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 40% at 50% 62%, #141414 0%, #000 70%)" }} />
              <Stage t={t} />
            </>
          )}
        </AbsoluteFill>
      </Punch>
      {!Card && <Counter t={t} />}
      {!Card && <Caption t={t} />}
      <AbsoluteFill style={{ background: "#fff", opacity: flash * 0.9, pointerEvents: "none" }} />
      <Finish frame={frame} />
    </AbsoluteFill>
  );
};
