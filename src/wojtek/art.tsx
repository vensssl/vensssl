import "@fontsource/patrick-hand/400.css";
import React from "react";
import { random } from "remotion";
import { clamp, ease, easeIO, lerp, ramp } from "../blackout/theme";
import timing from "../../public/wojtek/timing.json";

/* File #002 — Wojtek. Look: loose black ink line + soft watercolor wash on white paper
   (matches the user's comic reference panels). Every shape = wash layer (wobbly, offset) + ink layer. */

export const W = 1080;
export const H = 1920;
export const TM = timing as {
  offset: number;
  cuts: number[];
  marks: Record<
    | "bear" | "year" | "cub" | "name" | "problem" | "pets" | "allowed" | "drafted" | "paybook" | "serial" | "monte" | "carried"
    | "kilos" | "never" | "dropped" | "corporal" | "cigs" | "beer" | "arm" | "usually" | "won",
    number
  >;
  endCardStart: number;
  duration: number;
};
export const M = TM.marks;

export const K = {
  paper: "#fbf8f0",
  ink: "#22201c",
  sky: "#a9cfe8",
  sky2: "#d7e9f4",
  sand: "#e8c98f",
  sand2: "#d9ad6a",
  grass: "#a9c47f",
  tree: "#7fa35a",
  fur: "#8b5a33",
  fur2: "#b07a48",
  muzzle: "#dcb88d",
  khaki: "#b9a26a",
  khaki2: "#958050",
  olive: "#6f7646",
  skin: "#f1c9a5",
  red: "#d9483b",
  red2: "#c0392b",
  blue: "#6f9cc9",
  yellow: "#f4cf55",
  wood: "#b98552",
  wood2: "#8d6038",
  stone: "#ece3cf",
  roof: "#c96a4a",
  smoke: "#b9b4ab",
  white: "#ffffff",
};
export const HAND = "'Patrick Hand', 'Comic Sans MS', cursive";
const SW = 5;

/** Filters shared by every scene: ink wobble, watercolor wash, paper grain */
export const Defs: React.FC = () => (
  <defs>
    <filter id="ink" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={2} seed={4} />
      <feDisplacementMap in="SourceGraphic" scale={4} />
    </filter>
    <filter id="wash" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves={3} seed={9} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={16} result="d" />
      <feGaussianBlur in="d" stdDeviation={1.4} result="b" />
      <feTurbulence type="fractalNoise" baseFrequency="0.25" numOctaves={2} seed={2} result="g" />
      <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.35 1.12" result="ga" />
      <feComposite in="b" in2="ga" operator="in" />
    </filter>
    <filter id="soft">
      <feGaussianBlur stdDeviation={18} />
    </filter>
  </defs>
);

export const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
    <Defs />
    {children}
  </svg>
);

export const ell = (cx: number, cy: number, rx: number, ry: number) =>
  `M ${cx - rx} ${cy} a ${rx} ${ry} 0 1 0 ${rx * 2} 0 a ${rx} ${ry} 0 1 0 ${-rx * 2} 0 Z`;
export const rr = (x: number, y: number, w: number, h: number, r: number) =>
  `M ${x + r} ${y} h ${w - 2 * r} a ${r} ${r} 0 0 1 ${r} ${r} v ${h - 2 * r} a ${r} ${r} 0 0 1 ${-r} ${r} h ${-(w - 2 * r)} a ${r} ${r} 0 0 1 ${-r} ${-r} v ${-(h - 2 * r)} a ${r} ${r} 0 0 1 ${r} ${-r} Z`;

/** one inked + watercolored shape */
export const Sh: React.FC<{ d: string; fill?: string; sw?: number; op?: number; noInk?: boolean; inkFill?: boolean }> = ({ d, fill, sw = SW, op = 0.9, noInk, inkFill }) => (
  <>
    {fill && op >= 0.85 && <path d={d} fill={K.paper} />}
    {fill && <path d={d} fill={fill} opacity={op} filter="url(#wash)" transform="translate(3 4)" />}
    {!noInk && <path d={d} fill={inkFill ? K.ink : fill ? K.paper : "none"} fillOpacity={inkFill ? 1 : 0} stroke={K.ink} strokeWidth={sw} strokeLinejoin="round" strokeLinecap="round" filter="url(#ink)" />}
  </>
);
/** ink-only line */
export const Ln: React.FC<{ d: string; sw?: number; c?: string }> = ({ d, sw = SW, c = K.ink }) => (
  <path d={d} fill="none" stroke={c} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" filter="url(#ink)" />
);

/** limb capsule hanging down from (0,0), length L, width w, ending in a round paw/hand */
const Limb: React.FC<{ L: number; w: number; fill: string; end: string; endR: number; children?: React.ReactNode }> = ({ L, w, fill, end, endR, children }) => (
  <>
    <Sh d={rr(-w / 2, -w / 2, w, L + w / 2, w / 2)} fill={fill} />
    {children}
    <Sh d={ell(0, L, endR, endR)} fill={end} />
  </>
);

export type Mouth = "smile" | "open" | "strain" | "grin" | "o";

/* ---------------- Wojtek ----------------
   front view, origin between the feet. Adult ~560px tall at s=1. Arm angles in degrees: 0 = hanging down,
   positive = swung outward, 180 = straight up, negative = across the chest. */
export const Bear: React.FC<{
  x: number; y: number; s?: number; cub?: boolean; armL?: number; armR?: number; mouth?: Mouth; hat?: "none" | "cap" | "helmet";
  chevrons?: number; blink?: boolean; look?: number; walk?: number; tilt?: number; cig?: number; t?: number; sweat?: number; children?: React.ReactNode;
}> = ({ x, y, s = 1, cub = false, armL = 8, armR = 8, mouth = "smile", hat = "none", chevrons = 0, blink = false, look = 0, walk, tilt = 0, cig = 0, t = 0, sweat = 0, children }) => {
  const hs = cub ? 1.3 : 1; // head scale
  const bs = cub ? 0.72 : 1; // body scale
  const step = walk !== undefined ? Math.sin(walk) * 16 : 0;
  const bob = walk !== undefined ? -Math.abs(Math.cos(walk)) * 10 : 0;
  const bodyTop = -330 * bs;
  const headY = bodyTop - 70 * hs;
  const sh = 300 * bs; // shoulder height
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={6} rx={150 * bs} ry={18} fill="#000" opacity={0.08} />
      <g transform={`translate(0 ${bob})`}>
        {/* legs */}
        <Sh d={rr(-95 * bs + step, -140 * bs, 80 * bs, 140 * bs, 36 * bs)} fill={K.fur} />
        <Sh d={rr(15 * bs - step, -140 * bs, 80 * bs, 140 * bs, 36 * bs)} fill={K.fur} />
        <Sh d={ell(-55 * bs + step, -8, 52 * bs, 22 * bs)} fill={K.fur2} />
        <Sh d={ell(55 * bs - step, -8, 52 * bs, 22 * bs)} fill={K.fur2} />
        {/* body */}
        <Sh d={ell(0, -215 * bs, 135 * bs, 150 * bs)} fill={K.fur} />
        <Sh d={ell(0, -195 * bs, 80 * bs, 100 * bs)} fill={K.muzzle} sw={4} />
        {/* fur ticks */}
        <Ln d={`M ${-110 * bs} ${-260 * bs} l 14 -8 M ${100 * bs} ${-150 * bs} l -14 -8 M ${-95 * bs} ${-120 * bs} l 12 -10`} sw={4} />
        {/* arms */}
        <g transform={`translate(${-108 * bs} ${-sh}) rotate(${armL})`}>
          <Limb L={150 * bs} w={58 * bs} fill={K.fur} end={K.fur2} endR={34 * bs}>
            {chevrons > 0 && (
              <g transform={`translate(0 ${70 * bs}) scale(${ease(chevrons) * bs})`} opacity={clamp(chevrons * 3)}>
                {[0, 22].map((dy) => (
                  <Sh key={dy} d={`M -30 ${dy - 6} L 0 ${dy + 14} L 30 ${dy - 6} L 30 ${dy + 6} L 0 ${dy + 26} L -30 ${dy + 6} Z`} fill={K.yellow} sw={3} op={1} />
                ))}
              </g>
            )}
          </Limb>
        </g>
        <g transform={`translate(${108 * bs} ${-sh}) rotate(${-armR})`}>
          <Limb L={150 * bs} w={58 * bs} fill={K.fur} end={K.fur2} endR={34 * bs} />
        </g>
        {children}
        {/* head */}
        <g transform={`translate(0 ${headY}) rotate(${tilt}) scale(${hs})`}>
          <Sh d={ell(-74, -66, 32, 32)} fill={K.fur} />
          <Sh d={ell(74, -66, 32, 32)} fill={K.fur} />
          <Sh d={ell(-74, -66, 15, 15)} fill={K.muzzle} sw={3} />
          <Sh d={ell(74, -66, 15, 15)} fill={K.muzzle} sw={3} />
          <Sh d={ell(0, 0, 104, 92)} fill={K.fur} />
          <Sh d={ell(0, 30, 50, 38)} fill={K.muzzle} sw={4} />
          <Sh d={ell(0, 12, 19, 13)} inkFill />
          {/* eyes */}
          {blink ? (
            <Ln d="M -48 -24 q 12 8 24 0 M 24 -24 q 12 8 24 0" sw={5} />
          ) : (
            <>
              <circle cx={-36 + look * 4} cy={-22} r={9} fill={K.ink} />
              <circle cx={36 + look * 4} cy={-22} r={9} fill={K.ink} />
              <circle cx={-33 + look * 4} cy={-25} r={3} fill={K.white} />
              <circle cx={39 + look * 4} cy={-25} r={3} fill={K.white} />
            </>
          )}
          {mouth === "strain" && <Ln d="M -52 -40 L -22 -32 M 22 -32 L 52 -40" sw={5} />}
          {/* cheeks */}
          <ellipse cx={-62} cy={18} rx={14} ry={9} fill={K.red} opacity={0.3} />
          <ellipse cx={62} cy={18} rx={14} ry={9} fill={K.red} opacity={0.3} />
          {/* mouth */}
          {mouth === "smile" && <Ln d="M 0 25 L 0 38 M -20 40 Q 0 54 20 40" sw={4} />}
          {mouth === "grin" && <Sh d="M -28 38 Q 0 70 28 38 Z" fill={K.red2} sw={4} />}
          {mouth === "open" && <Sh d={ell(0, 48, 14, 16)} fill={K.red2} sw={4} />}
          {mouth === "o" && <Sh d={ell(0, 46, 8, 9)} fill={K.red2} sw={4} />}
          {mouth === "strain" && <Sh d="M -26 42 h 52 v 12 h -52 Z" fill={K.white} sw={4} />}
          {cig > 0 && (
            <g transform={`translate(22 46) rotate(-14) scale(${cig})`}>
              <Sh d={rr(0, -5, 58, 10, 3)} fill={K.white} sw={3} op={1} />
              <rect x={52} y={-5} width={8} height={10} fill={K.red} />
              {[0, 1, 2].map((k) => {
                const a = (t * 0.7 + k / 3) % 1;
                return <circle key={k} cx={64 + a * 30 + Math.sin(a * 9 + k) * 8} cy={-10 - a * 90} r={6 + a * 12} fill={K.smoke} opacity={0.45 * (1 - a)} />;
              })}
            </g>
          )}
          {sweat > 0 &&
            [0, 1].map((k) => {
              const a = (t * 1.8 + k * 0.5) % 1;
              return <Sh key={k} d={`M ${98 + k * 16} ${-40 + a * 40} q -9 15 0 19 q 9 -4 0 -19 Z`} fill={K.sky} sw={3} />;
            })}
          {hat === "cap" && (
            <g transform="translate(-6 -84) rotate(-12)">
              <Sh d="M -70 0 Q -60 -40 0 -44 Q 66 -40 76 0 Z" fill={K.khaki} />
              <Ln d="M -66 -8 Q 0 -20 72 -8" sw={4} />
              <Sh d={ell(-36, -14, 9, 9)} fill={K.yellow} sw={3} />
            </g>
          )}
          {hat === "helmet" && (
            <g transform="translate(0 -60) rotate(-6)">
              <Sh d="M -160 10 Q 0 40 160 10 Q 150 -6 110 -10 Q 90 -96 0 -98 Q -90 -96 -110 -10 Q -150 -6 -160 10 Z" fill={K.olive} />
              <Ln d="M -110 -10 Q 0 6 110 -10" sw={4} />
            </g>
          )}
        </g>
      </g>
    </g>
  );
};

/* ---------------- Soldier (Polish II Corps, battledress) ----------------
   front view, origin between the feet, ~560px tall at s=1 */
export const Soldier: React.FC<{
  x: number; y: number; s?: number; armL?: number; armR?: number; face?: "smile" | "shock" | "grin" | "stern" | "strain" | "cheer";
  hat?: "beret" | "officer" | "helmet"; moustache?: boolean; hair?: string; tilt?: number; t?: number; sweat?: number; skin?: string; look?: number;
}> = ({ x, y, s = 1, armL = 6, armR = 6, face = "smile", hat = "beret", moustache = false, hair = "#5a3a22", tilt = 0, t = 0, sweat = 0, skin = K.skin, look = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse cx={0} cy={6} rx={110} ry={14} fill="#000" opacity={0.08} />
    {/* legs + boots */}
    <Sh d={rr(-62, -250, 56, 240, 16)} fill={K.khaki2} />
    <Sh d={rr(6, -250, 56, 240, 16)} fill={K.khaki2} />
    <Sh d={rr(-74, -36, 74, 40, 14)} fill="#4a3424" />
    <Sh d={rr(0, -36, 74, 40, 14)} fill="#4a3424" />
    {/* blouse */}
    <Sh d="M -88 -420 Q 0 -446 88 -420 L 80 -232 L -80 -232 Z" fill={K.khaki} />
    <Sh d={rr(-82, -262, 164, 30, 6)} fill={K.khaki2} sw={4} />
    <Ln d="M 0 -432 L 0 -262 M -56 -392 h 34 v 26 h -34 Z M 22 -392 h 34 v 26 h -34 Z" sw={4} />
    {hat === "officer" && <Ln d="M -80 -424 L 70 -250" sw={7} c="#6b4a2b" />}
    {/* arms */}
    <g transform={`translate(-92 -406) rotate(${armL})`}>
      <Limb L={170} w={46} fill={K.khaki} end={skin} endR={24} />
    </g>
    <g transform={`translate(92 -406) rotate(${-armR})`}>
      <Limb L={170} w={46} fill={K.khaki} end={skin} endR={24} />
    </g>
    {/* head */}
    <g transform={`translate(0 -500) rotate(${tilt})`}>
      <Sh d={rr(-22, 30, 44, 40, 10)} fill={skin} />
      <Sh d={ell(-62, 6, 13, 18)} fill={skin} sw={4} />
      <Sh d={ell(62, 6, 13, 18)} fill={skin} sw={4} />
      <Sh d={ell(0, 0, 62, 70)} fill={skin} />
      {/* eyes */}
      {face === "shock" ? (
        <>
          <Sh d={ell(-24, -8, 15, 17)} fill={K.white} sw={4} op={1} />
          <Sh d={ell(24, -8, 15, 17)} fill={K.white} sw={4} op={1} />
          <circle cx={-24 + look * 5} cy={-6} r={5} fill={K.ink} />
          <circle cx={24 + look * 5} cy={-6} r={5} fill={K.ink} />
        </>
      ) : face === "strain" || face === "cheer" ? (
        <Ln d="M -36 -10 l 22 6 l -22 6 M 36 -10 l -22 6 l 22 6" sw={5} />
      ) : (
        <>
          <ellipse cx={-22 + look * 5} cy={-6} rx={6} ry={8} fill={K.ink} />
          <ellipse cx={22 + look * 5} cy={-6} rx={6} ry={8} fill={K.ink} />
        </>
      )}
      {face === "stern" && <Ln d="M -42 -32 L -8 -22 M 8 -22 L 42 -32" sw={7} />}
      {face === "shock" && <Ln d="M -40 -40 q 14 -10 28 -2 M 12 -42 q 14 -8 28 2" sw={4} />}
      <Ln d="M -2 2 Q 10 20 -4 24" sw={4} />
      <ellipse cx={-36} cy={22} rx={11} ry={7} fill={K.red} opacity={0.28} />
      <ellipse cx={36} cy={22} rx={11} ry={7} fill={K.red} opacity={0.28} />
      {face === "smile" && <Ln d="M -20 40 Q 0 54 20 40" sw={4} />}
      {face === "stern" && <Ln d="M -16 46 L 16 46" sw={4} />}
      {(face === "grin" || face === "cheer") && <Sh d="M -26 36 Q 0 66 26 36 Z" fill={K.red2} sw={4} />}
      {face === "shock" && <Sh d={ell(0, 46, 13, 17)} fill={K.red2} sw={4} />}
      {face === "strain" && <Sh d="M -22 40 h 44 v 12 h -44 Z" fill={K.white} sw={4} />}
      {moustache && <Sh d="M 0 30 C -18 20 -46 22 -54 38 C -38 32 -22 40 0 36 C 22 40 38 32 54 38 C 46 22 18 20 0 30 Z" fill="#6b4a2b" sw={4} />}
      {sweat > 0 &&
        [0, 1].map((k) => {
          const a = (t * 1.8 + k * 0.5) % 1;
          return <Sh key={k} d={`M ${70 + k * 14} ${-40 + a * 40} q -8 13 0 17 q 8 -4 0 -17 Z`} fill={K.sky} sw={3} />;
        })}
      {/* hair + hats */}
      {hat !== "helmet" && <Sh d="M -60 -26 Q -54 -74 0 -74 Q 54 -74 60 -26 Q 30 -50 0 -46 Q -30 -50 -60 -26 Z" fill={hair} sw={4} />}
      {hat === "beret" && (
        <g transform="rotate(-8)">
          <Sh d="M -68 -44 Q -70 -98 6 -100 Q 84 -96 78 -50 Q 20 -60 -68 -44 Z" fill={K.olive} />
          <Sh d={ell(-34, -64, 10, 10)} fill={K.yellow} sw={3} />
        </g>
      )}
      {hat === "officer" && (
        <>
          <Sh d="M -70 -48 Q -66 -112 0 -112 Q 66 -112 70 -48 Z" fill={K.khaki} />
          <Sh d={rr(-70, -56, 140, 18, 6)} fill={K.red} sw={4} />
          <Sh d="M -76 -40 Q 0 -20 76 -40 L 60 -30 Q 0 -14 -60 -30 Z" fill="#3a2e22" sw={4} />
          <Sh d={ell(0, -82, 11, 11)} fill={K.yellow} sw={3} />
        </>
      )}
      {hat === "helmet" && (
        <Sh d="M -110 -30 Q 0 -6 110 -30 Q 100 -44 74 -46 Q 60 -112 0 -114 Q -60 -112 -74 -46 Q -100 -44 -110 -30 Z" fill={K.olive} />
      )}
    </g>
  </g>
);

/* ---------------- props & backgrounds ---------------- */
export const Paper: React.FC = () => (
  <>
    <rect width={W} height={H} fill={K.paper} />
  </>
);

export const SkyWash: React.FC<{ y?: number; h?: number; c?: string }> = ({ y = 120, h = 700, c = K.sky2 }) => (
  <path d={`M -40 ${y + 60} Q 300 ${y - 40} 620 ${y + 30} Q 900 ${y - 20} 1120 ${y + 40} L 1120 ${y + h} Q 540 ${y + h - 80} -40 ${y + h} Z`} fill={c} opacity={0.7} filter="url(#wash)" />
);

export const Cloud: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <Sh d="M -90 20 Q -100 -20 -60 -24 Q -50 -60 -10 -56 Q 20 -84 56 -54 Q 100 -60 100 -14 Q 120 20 80 24 Z" fill={K.white} sw={4} op={1} />
  </g>
);

export const Tent: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <Sh d="M -150 0 L 0 -170 L 150 0 Z" fill={K.khaki} />
    <Sh d="M -40 0 L 0 -120 L 40 0 Z" fill={K.khaki2} sw={4} />
    <Ln d="M 0 -170 L 0 -196 M -150 0 L -190 10 M 150 0 L 190 10" sw={4} />
  </g>
);

export const Palm: React.FC<{ x: number; y: number; s?: number; t: number }> = ({ x, y, s = 1, t }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <Sh d="M -10 0 Q 10 -150 -20 -300 L 4 -300 Q 34 -150 14 0 Z" fill={K.wood} sw={4} />
    {[-150, -100, -40, 20, 70].map((a, i) => (
      <g key={i} transform={`translate(-8 -300) rotate(${a + Math.sin(t * 1.5 + i) * 3})`}>
        <Sh d="M 0 0 Q 60 -30 130 10 Q 60 -6 0 0 Z" fill={K.tree} sw={4} />
      </g>
    ))}
  </g>
);

export const Crate: React.FC<{ x: number; y: number; s?: number; rot?: number; label?: boolean }> = ({ x, y, s = 1, rot = 0, label = true }) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${rot})`}>
    {/* shells peeking out */}
    {[-60, -20, 20, 60].map((sx) => (
      <g key={sx}>
        <Sh d={`M ${sx - 15} -70 L ${sx - 15} -100 Q ${sx} -128 ${sx + 15} -100 L ${sx + 15} -70 Z`} fill={K.yellow} sw={4} />
      </g>
    ))}
    <Sh d={rr(-110, -80, 220, 140, 6)} fill={K.wood} />
    <Ln d="M -110 -34 L 110 -34 M -110 12 L 110 12 M -80 -80 L -80 60 M 80 -80 L 80 60" sw={4} />
    {label && (
      <text x={0} y={2} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={40} fill={K.ink} opacity={0.85}>45 KG</text>
    )}
  </g>
);

export const Smoke: React.FC<{ x: number; y: number; age: number; s?: number }> = ({ x, y, age, s = 1 }) => {
  if (age < 0 || age > 1) return null;
  const k = ease(age);
  return (
    <g transform={`translate(${x} ${y - k * 120}) scale(${s * (0.4 + k)})`} opacity={1 - age * 0.9}>
      <Sh d={ell(0, 0, 60, 46)} fill={K.smoke} sw={3} />
      <Sh d={ell(-50, 20, 40, 32)} fill={K.smoke} sw={3} />
      <Sh d={ell(50, 18, 44, 34)} fill={K.smoke} sw={3} />
    </g>
  );
};

/** red rubber stamp with a rough edge, pops in at `at` */
export const Stamp: React.FC<{ x: number; y: number; text: string; t: number; at: number; rot?: number; size?: number; color?: string }> = ({ x, y, text, t, at, rot = -10, size = 90, color = K.red2 }) => {
  if (t < at) return null;
  const k = ease(ramp(t, at, at + 0.12));
  const w = text.length * size * 0.5 + 60;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${lerp(2.2, 1, k)})`} opacity={0.9 * k} filter="url(#ink)">
      <rect x={-w / 2} y={-size * 0.72} width={w} height={size * 1.25} rx={12} fill="none" stroke={color} strokeWidth={9} />
      <text x={0} y={size * 0.33} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={size} letterSpacing={4} fill={color}>{text}</text>
    </g>
  );
};

/** comic speech bubble, tail toward (tx,ty) relative to centre */
export const Bubble: React.FC<{ x: number; y: number; text: string; t: number; at: number; w?: number; tx?: number; ty?: number; size?: number }> = ({ x, y, text, t, at, w = 420, tx = -60, ty = 140, size = 72 }) => {
  if (t < at) return null;
  const k = ease(ramp(t, at, at + 0.18));
  const h = size * 1.7;
  return (
    <g transform={`translate(${x} ${y}) scale(${0.6 + 0.4 * k})`} opacity={k}>
      <Sh d={`M ${-w / 2} 0 Q ${-w / 2} ${-h / 2} 0 ${-h / 2} Q ${w / 2} ${-h / 2} ${w / 2} 0 Q ${w / 2} ${h / 2} ${30} ${h / 2 - 4} L ${tx} ${ty} L ${-20} ${h / 2 - 2} Q ${-w / 2} ${h / 2} ${-w / 2} 0 Z`} fill={K.white} op={1} />
      <text x={0} y={size * 0.33} textAnchor="middle" fontFamily={HAND} fontSize={size} fill={K.ink}>{text}</text>
    </g>
  );
};

/** little action marks (like the reference's "!" ticks) around a point */
export const Ticks: React.FC<{ x: number; y: number; r?: number; t: number; on?: number }> = ({ x, y, r = 90, t, on = 1 }) => (
  <g transform={`translate(${x} ${y})`} opacity={on}>
    {[-60, -25, 15, 50].map((a, i) => {
      const rad = ((a - 90) * Math.PI) / 180;
      const j = Math.sin(t * 14 + i) * 4;
      return <Ln key={i} d={`M ${Math.cos(rad) * (r + j)} ${Math.sin(rad) * (r + j)} L ${Math.cos(rad) * (r + 34 + j)} ${Math.sin(rad) * (r + 34 + j)}`} sw={5} />;
    })}
  </g>
);

export const rnd = (k: string) => random(k);
export { clamp, ease, easeIO, lerp, ramp };
