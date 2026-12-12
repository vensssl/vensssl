import React from "react";
import timing from "../../public/swiss/timing.json";
import { HAND, K, Ln, Sh, clamp, ease, ell, rnd, rr } from "../wojtek/art";

/* File #003 — Swiss accidental invasions. Same ink + watercolor kit as File #002 (src/wojtek/art.tsx). */

export const TM = timing as {
  offset: number;
  cuts: number[];
  marks: Record<
    | "neutral" | "invaded" | "more" | "once" | "y2007" | "about" | "n170" | "training" | "lost" | "rain" | "mile" | "into" | "before"
    | "noticed" | "reaction" | "spokesman" | "said" | "attack" | "helicopters" | "first" | "time" | "y1985" | "missiles" | "fired"
    | "storm" | "landed" | "started" | "fire" | "oh" | "even" | "army",
    number
  >;
  endCardStart: number;
  duration: number;
};
export const M = TM.marks;

export const S = {
  swiss: "#d8342c",
  lieBlue: "#2d55a6",
  lieRed: "#cf2a32",
  gold: "#e9b93c",
  storm: "#6f7488",
  storm2: "#4c5064",
  rain: "#7f9ab3",
  pine: "#3f6b3a",
  pine2: "#5c8a4a",
  suit: "#34405e",
  mtn: "#c9cfd8",
  snow: "#ffffff",
  flame: "#f08a2c",
  flame2: "#f6c343",
  mud: "#9c8a6a",
};

/** Swiss flag, centred on (x,y), side a */
export const SwissFlag: React.FC<{ x: number; y: number; a?: number; rot?: number }> = ({ x, y, a = 120, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <Sh d={rr(-a / 2, -a / 2, a, a, 6)} fill={S.swiss} op={1} />
    <path d={`M ${-a * 0.1} ${-a * 0.31} h ${a * 0.2} v ${a * 0.21} h ${a * 0.21} v ${a * 0.2} h ${-a * 0.21} v ${a * 0.21} h ${-a * 0.2} v ${-a * 0.21} h ${-a * 0.21} v ${-a * 0.2} h ${a * 0.21} Z`} fill={K.white} />
  </g>
);

/** Liechtenstein flag (blue over red, gold crown), top-left corner at (x,y) */
export const LieFlag: React.FC<{ x: number; y: number; w?: number; wave?: number }> = ({ x, y, w = 180, wave = 0 }) => {
  const h = w * 0.6;
  const q = wave * 10;
  return (
    <g transform={`translate(${x} ${y})`}>
      <Sh d={`M 0 0 Q ${w / 2} ${-q} ${w} 0 L ${w} ${h / 2} Q ${w / 2} ${h / 2 - q} 0 ${h / 2} Z`} fill={S.lieBlue} op={1} />
      <Sh d={`M 0 ${h / 2} Q ${w / 2} ${h / 2 - q} ${w} ${h / 2} L ${w} ${h} Q ${w / 2} ${h - q} 0 ${h} Z`} fill={S.lieRed} op={1} />
      <g transform={`translate(${w * 0.26} ${h * 0.24}) scale(${w / 180})`}>
        <path d="M -24 10 L -26 -10 L -12 0 L 0 -16 L 12 0 L 26 -10 L 24 10 Z" fill={S.gold} stroke={K.ink} strokeWidth={2.5} />
      </g>
    </g>
  );
};

/** flag on a pole; pole foot at (x,y) */
export const PoleFlag: React.FC<{ x: number; y: number; h?: number; w?: number; t: number; swiss?: boolean }> = ({ x, y, h = 300, w = 150, t, swiss }) => (
  <g>
    <Ln d={`M ${x} ${y} L ${x} ${y - h}`} sw={6} />
    <circle cx={x} cy={y - h - 6} r={8} fill={S.gold} stroke={K.ink} strokeWidth={3} />
    {swiss ? <SwissFlag x={x + w * 0.42} y={y - h + w * 0.42} a={w * 0.8} rot={Math.sin(t * 3) * 3} /> : <LieFlag x={x} y={y - h} w={w} wave={Math.sin(t * 4)} />}
  </g>
);

/** diagonal rain over the whole frame */
export const Rain: React.FC<{ t: number; n?: number; op?: number; speed?: number }> = ({ t, n = 90, op = 0.55, speed = 1 }) => (
  <g opacity={op}>
    {Array.from({ length: n }).map((_, i) => {
      const x0 = rnd(`rx${i}`) * 1400 - 100;
      const sp = (1700 + rnd(`rs${i}`) * 700) * speed;
      const y = ((rnd(`ry${i}`) * 2100 + t * sp) % 2100) - 100;
      const x = x0 - (y * 0.22);
      return <line key={i} x1={x} y1={y} x2={x - 14} y2={y + 60} stroke={S.rain} strokeWidth={4} strokeLinecap="round" />;
    })}
  </g>
);

/** Swiss soldier in a rain cape, marching; side-ish front view, origin between feet, ~420px tall at s=1 */
export const Trooper: React.FC<{ x: number; y: number; s?: number; t: number; phase?: number; face?: "calm" | "shock" | "lost"; marching?: boolean; map?: boolean }> = ({
  x, y, s = 1, t, phase = 0, face = "calm", marching = true, map = false,
}) => {
  const w = marching ? t * 9 + phase : 0;
  const step = Math.sin(w) * 14;
  const bob = -Math.abs(Math.cos(w)) * 8;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={4} rx={80} ry={11} fill="#000" opacity={0.08} />
      <g transform={`translate(0 ${bob})`}>
        {/* boots + legs */}
        <Sh d={rr(-46 + step, -130, 40, 126, 12)} fill={K.olive} />
        <Sh d={rr(6 - step, -130, 40, 126, 12)} fill={K.olive} />
        <Sh d={rr(-54 + step, -26, 54, 30, 10)} fill="#3b2c20" />
        <Sh d={rr(0 - step, -26, 54, 30, 10)} fill="#3b2c20" />
        {/* rain cape */}
        <Sh d="M -70 -330 Q 0 -350 70 -330 L 96 -120 Q 0 -100 -96 -120 Z" fill={K.tree} />
        <Ln d="M -40 -310 L -56 -130 M 40 -310 L 56 -130" sw={3} />
        {/* rifle strap */}
        <Ln d="M 50 -330 L 80 -380" sw={6} />
        {/* map in hands */}
        {map && (
          <g transform="translate(0 -250) rotate(180)">
            <Sh d={rr(-70, -40, 140, 90, 4)} fill="#f3ead2" op={1} />
            <Ln d="M -50 -20 Q -10 0 20 -18 T 56 20 M -40 24 L 30 30" sw={3} c={K.red2} />
          </g>
        )}
        {/* head */}
        <g transform="translate(0 -380)">
          <Sh d={ell(0, 0, 50, 54)} fill={K.skin} />
          {face === "shock" ? (
            <>
              <Sh d={ell(-18, -4, 12, 14)} fill={K.white} sw={3} op={1} />
              <Sh d={ell(18, -4, 12, 14)} fill={K.white} sw={3} op={1} />
              <circle cx={-18} cy={-2} r={4} fill={K.ink} />
              <circle cx={18} cy={-2} r={4} fill={K.ink} />
              <Sh d={ell(0, 32, 10, 13)} fill={K.red2} sw={3} />
            </>
          ) : (
            <>
              <ellipse cx={-17} cy={-4} rx={5} ry={7} fill={K.ink} />
              <ellipse cx={17} cy={-4} rx={5} ry={7} fill={K.ink} />
              {face === "lost" ? <Ln d="M -14 34 Q 0 26 14 34" sw={4} /> : <Ln d="M -14 30 Q 0 40 14 30" sw={4} />}
            </>
          )}
          <ellipse cx={-30} cy={16} rx={9} ry={6} fill={K.red} opacity={0.3} />
          <ellipse cx={30} cy={16} rx={9} ry={6} fill={K.red} opacity={0.3} />
          {/* helmet */}
          <Sh d="M -76 -20 Q 0 0 76 -20 Q 68 -34 52 -36 Q 42 -92 0 -94 Q -42 -92 -52 -36 Q -68 -34 -76 -20 Z" fill={K.olive} />
        </g>
      </g>
    </g>
  );
};

/** man in a suit, origin between feet, ~520px tall */
export const Suit: React.FC<{ x: number; y: number; s?: number; armL?: number; armR?: number; face?: "calm" | "smirk"; t?: number; blink?: boolean }> = ({
  x, y, s = 1, armL = 8, armR = 8, face = "calm", blink = false,
}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <Sh d={rr(-58, -240, 52, 236, 14)} fill={S.suit} />
    <Sh d={rr(6, -240, 52, 236, 14)} fill={S.suit} />
    <Sh d="M -88 -420 Q 0 -446 88 -420 L 84 -220 L -84 -220 Z" fill={S.suit} />
    <Sh d="M -26 -432 L 0 -380 L 26 -432 Z" fill={K.white} sw={4} op={1} />
    <Sh d="M -9 -418 L 9 -418 L 14 -310 L 0 -290 L -14 -310 Z" fill={K.red2} sw={3} />
    <g transform={`translate(-92 -406) rotate(${armL})`}>
      <Sh d={rr(-23, -23, 46, 190, 23)} fill={S.suit} />
      <Sh d={ell(0, 170, 24, 24)} fill={K.skin} />
    </g>
    <g transform={`translate(92 -406) rotate(${-armR})`}>
      <Sh d={rr(-23, -23, 46, 190, 23)} fill={S.suit} />
      <Sh d={ell(0, 170, 24, 24)} fill={K.skin} />
    </g>
    <g transform="translate(0 -500)">
      <Sh d={rr(-20, 30, 40, 40, 10)} fill={K.skin} />
      <Sh d={ell(-60, 6, 12, 17)} fill={K.skin} sw={4} />
      <Sh d={ell(60, 6, 12, 17)} fill={K.skin} sw={4} />
      <Sh d={ell(0, 0, 60, 68)} fill={K.skin} />
      {blink ? <Ln d="M -34 -6 q 10 6 20 0 M 14 -6 q 10 6 20 0" sw={4} /> : (
        <>
          <ellipse cx={-22} cy={-6} rx={6} ry={8} fill={K.ink} />
          <ellipse cx={22} cy={-6} rx={6} ry={8} fill={K.ink} />
        </>
      )}
      <Ln d="M -38 -30 L -10 -24 M 10 -24 L 38 -30" sw={5} />
      <Ln d="M -2 2 Q 10 18 -4 22" sw={4} />
      {face === "calm" ? <Ln d="M -18 40 Q 0 50 18 40" sw={4} /> : <Ln d="M -18 42 Q 6 48 22 34" sw={4} />}
      <ellipse cx={-36} cy={22} rx={10} ry={6} fill={K.red} opacity={0.28} />
      <ellipse cx={36} cy={22} rx={10} ry={6} fill={K.red} opacity={0.28} />
      {/* glasses */}
      <g fill="none" stroke={K.ink} strokeWidth={4}>
        <circle cx={-22} cy={-6} r={16} />
        <circle cx={22} cy={-6} r={16} />
        <path d="M -6 -6 L 6 -6" />
      </g>
      <Sh d="M -60 -20 Q -58 -80 0 -80 Q 58 -80 60 -20 Q 40 -54 0 -52 Q -30 -52 -60 -20 Z" fill="#8a8a8a" sw={4} />
    </g>
  </g>
);

export const Pine: React.FC<{ x: number; y: number; s?: number; burn?: number; t?: number }> = ({ x, y, s = 1, burn = 0, t = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <Sh d={rr(-12, -60, 24, 60, 4)} fill={K.wood2} sw={4} />
    <Sh d="M -90 -50 L 0 -170 L 90 -50 Z" fill={burn > 0.6 ? "#4a3a2c" : S.pine} sw={4} />
    <Sh d="M -70 -130 L 0 -240 L 70 -130 Z" fill={burn > 0.6 ? "#4a3a2c" : S.pine2} sw={4} />
    {burn > 0 && <Flames x={0} y={-60} s={clamp(burn * 1.4)} t={t} />}
  </g>
);

export const Flames: React.FC<{ x: number; y: number; s?: number; t: number }> = ({ x, y, s = 1, t }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[-40, 0, 40].map((dx, i) => {
      const h = 150 + Math.sin(t * 14 + i * 2) * 30;
      return (
        <g key={i}>
          <Sh d={`M ${dx - 40} 0 Q ${dx - 50} ${-h * 0.5} ${dx + Math.sin(t * 9 + i) * 12} ${-h} Q ${dx + 50} ${-h * 0.5} ${dx + 40} 0 Z`} fill={S.flame} op={0.95} sw={4} />
          <Sh d={`M ${dx - 20} 0 Q ${dx - 24} ${-h * 0.3} ${dx} ${-h * 0.6} Q ${dx + 24} ${-h * 0.3} ${dx + 20} 0 Z`} fill={S.flame2} op={0.95} noInk />
        </g>
      );
    })}
  </g>
);

/** hand-lettered text in svg */
export const Hand: React.FC<{ x: number; y: number; size?: number; children: React.ReactNode; fill?: string; anchor?: "start" | "middle" | "end"; rot?: number; op?: number }> = ({
  x, y, size = 60, children, fill = K.ink, anchor = "middle", rot = 0, op = 1,
}) => (
  <text x={x} y={y} textAnchor={anchor} fontFamily={HAND} fontSize={size} fill={fill} transform={`rotate(${rot} ${x} ${y})`} opacity={op}>
    {children}
  </text>
);

export { ease };
