import React from "react";
import { random } from "remotion";
import { clamp, ease, easeIO, lerp, ramp } from "../blackout/theme";
import timing from "../../public/emu/timing.json";

export const W = 1080;
export const H = 1920;
export const TM = timing as {
  offset: number;
  cuts: number[];
  marks: Record<"stomp_lost" | "farms" | "guns" | "ran" | "every" | "faster" | "after" | "gave" | "won", number>;
  endCardStart: number;
  duration: number;
};
export const M = TM.marks;

// Outback comedy palette
export const E = {
  ink: "#1d140c", // outline
  sky: "#7cc6f2",
  sky2: "#bfe6fb",
  dirt: "#c8562b",
  dirt2: "#a8431f",
  sand: "#e9a25a",
  wheat: "#f2c14e",
  wheat2: "#d99a2b",
  khaki: "#b39a5c",
  khaki2: "#8f7a43",
  olive: "#5d6338",
  skin: "#f3c59a",
  emu: "#5b4a3b",
  emu2: "#7a6652",
  emuNeck: "#7b8aa0",
  red: "#E5243B",
  white: "#fffaf0",
  sunset1: "#ff9a4d",
  sunset2: "#ff5e7a",
  sunset3: "#6b3d8f",
};
const SW = 7; // outline width

export const Svg: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0, ...style }}>
    {children}
  </svg>
);

/* ---------------- Emu ----------------
   origin = between the feet, facing right, ~330px tall at scale 1 */
export type Mood = "confused" | "sneaky" | "proud" | "plain";
export const Emu: React.FC<{
  x: number; y: number; s?: number; flip?: boolean; run?: number; // run phase (radians); undefined = standing
  mood?: Mood; look?: number; // pupil offset -1..1
  neck?: number; // 0 upright .. 1 leaning forward/down
  tilt?: number; // head tilt deg
  flag?: number; // 0..1 victory flag in beak
  t?: number;
}> = ({ x, y, s = 1, flip = false, run, mood = "plain", look = 0, neck = 0, tilt = 0, flag = 0, t = 0 }) => {
  const running = run !== undefined;
  const ph = run ?? 0;
  const bob = running ? Math.abs(Math.sin(ph)) * -14 : 0;
  const leg = (side: number) => {
    const a = running ? Math.sin(ph + side * Math.PI) * 0.75 : side * 0.12;
    const hx = side * 18, hy = -120;
    const kx = hx + Math.sin(a) * 60, ky = hy + Math.cos(a) * 62;
    const fx = kx - Math.sin(a * 0.6) * 30 + 6, fy = Math.min(0, ky + 60 - (running ? Math.max(0, Math.sin(ph + side * Math.PI)) * 30 : 0));
    return (
      <g>
        <path d={`M ${hx} ${hy} L ${kx} ${ky} L ${fx} ${fy}`} fill="none" stroke={E.ink} strokeWidth={22} strokeLinecap="round" strokeLinejoin="round" />
        <path d={`M ${hx} ${hy} L ${kx} ${ky} L ${fx} ${fy}`} fill="none" stroke="#8a7a62" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
        <path d={`M ${fx - 14} ${fy} L ${fx + 26} ${fy} M ${fx} ${fy} L ${fx + 18} ${fy - 10}`} stroke={E.ink} strokeWidth={8} strokeLinecap="round" />
      </g>
    );
  };
  // neck: from body front to head
  const hx = lerp(62, 150, neck), hy = lerp(-318, -205, neck);
  const eyeSize = mood === "confused" ? [11, 6] : [9, 9];
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <ellipse cx={0} cy={6} rx={85} ry={12} fill="#000" opacity={0.18} />
      <g transform={`translate(0 ${bob})`}>
        {leg(-1)}
        {leg(1)}
        {/* body: shaggy blob */}
        <path
          d="M -110 -165 C -120 -230, -30 -250, 40 -230 C 100 -215, 120 -175, 95 -140 C 80 -112, 20 -100, -40 -104 C -80 -106, -115 -125, -110 -165 Z"
          fill={E.emu} stroke={E.ink} strokeWidth={SW} strokeLinejoin="round"
        />
        <path d="M -95 -150 q 15 -12 30 0 M -60 -190 q 15 -12 30 0 M -20 -150 q 15 -12 30 0 M 20 -195 q 15 -12 30 0 M 45 -150 q 12 -10 24 0" fill="none" stroke={E.emu2} strokeWidth={6} strokeLinecap="round" />
        {/* tail fluff */}
        <path d="M -108 -170 l -28 -8 l 14 18 l -26 6 l 30 10 Z" fill={E.emu} stroke={E.ink} strokeWidth={5} strokeLinejoin="round" />
        {/* neck */}
        <path d={`M 55 -200 Q ${lerp(70, 130, neck)} ${lerp(-260, -230, neck)} ${hx} ${hy + 10}`} fill="none" stroke={E.ink} strokeWidth={34} strokeLinecap="round" />
        <path d={`M 55 -200 Q ${lerp(70, 130, neck)} ${lerp(-260, -230, neck)} ${hx} ${hy + 10}`} fill="none" stroke={E.emuNeck} strokeWidth={20} strokeLinecap="round" />
        {/* head */}
        <g transform={`translate(${hx} ${hy}) rotate(${tilt})`}>
          <ellipse cx={0} cy={0} rx={30} ry={26} fill={E.emuNeck} stroke={E.ink} strokeWidth={SW} />
          <path d="M -28 -14 q 8 -22 26 -18 q -4 8 -10 10" fill={E.emu} stroke={E.ink} strokeWidth={4} />
          {/* beak */}
          <path d="M 24 -6 Q 66 0 62 10 Q 40 14 24 10 Z" fill="#3a3330" stroke={E.ink} strokeWidth={5} strokeLinejoin="round" />
          {mood === "sneaky" && <path d="M 26 12 q 14 8 30 0" fill="none" stroke={E.ink} strokeWidth={4} strokeLinecap="round" />}
          {/* eyes */}
          <circle cx={4} cy={-6} r={15} fill={E.white} stroke={E.ink} strokeWidth={4} />
          <circle cx={4 + 5 + look * 4} cy={-5} r={eyeSize[0] * 0.55} fill={E.ink} />
          {mood === "confused" && (
            <>
              <circle cx={-16} cy={-2} r={10} fill={E.white} stroke={E.ink} strokeWidth={4} />
              <circle cx={-14} cy={-4} r={eyeSize[1] * 0.45} fill={E.ink} />
            </>
          )}
          {mood === "sneaky" && <path d="M -14 -14 L 22 -10" stroke={E.ink} strokeWidth={6} strokeLinecap="round" />}
          {mood === "sneaky" && <path d="M -12 -18 Q 4 -12 22 -14 L 20 -4 Q 4 -8 -12 -8 Z" fill={E.emuNeck} />}
          {mood === "proud" && <path d="M -10 -22 L 20 -16" stroke={E.ink} strokeWidth={5} strokeLinecap="round" />}
          {/* flag in beak */}
          {flag > 0 && (
            <g transform={`translate(52 6) scale(${flag})`}>
              <path d="M 0 0 L 0 -110" stroke={E.ink} strokeWidth={6} strokeLinecap="round" />
              <path d={`M 0 -110 Q 30 ${-118 + Math.sin(t * 9) * 8} 62 -106 Q 46 -92 62 -76 Q 30 ${-86 + Math.sin(t * 9 + 1) * 8} 0 -74 Z`} fill={E.red} stroke={E.ink} strokeWidth={4} strokeLinejoin="round" />
              <circle cx={28} cy={-92} r={8} fill={E.white} />
            </g>
          )}
        </g>
      </g>
    </g>
  );
};

/* ---------------- People ---------------- */
const Moustache: React.FC<{ x: number; y: number; s?: number; c?: string }> = ({ x, y, s = 1, c = "#e8e2d6" }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M 0 0 C -20 -12 -50 -10 -62 6 C -46 2 -30 10 -14 8 Q -4 6 0 2 Q 4 6 14 8 C 30 10 46 2 62 6 C 50 -10 20 -12 0 0 Z" fill={c} stroke={E.ink} strokeWidth={4} strokeLinejoin="round" />
);

export const General: React.FC<{ x: number; y: number; s?: number; point?: number; puff?: number; shock?: number; t: number }> = ({ x, y, s = 1, point = 1, puff = 0, shock = 0, t }) => {
  const chest = 1 + 0.06 * puff;
  const armA = lerp(70, -28, point) + Math.sin(t * 7) * 3 * point; // pointing arm angle (deg, 0 = horizontal left)
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={6} rx={120} ry={16} fill="#000" opacity={0.2} />
      {/* legs + boots */}
      <rect x={-58} y={-230} width={48} height={210} fill={E.khaki2} stroke={E.ink} strokeWidth={SW} />
      <rect x={10} y={-230} width={48} height={210} fill={E.khaki2} stroke={E.ink} strokeWidth={SW} />
      <rect x={-70} y={-40} width={66} height={44} rx={10} fill="#3a2a1c" stroke={E.ink} strokeWidth={SW} />
      <rect x={4} y={-40} width={66} height={44} rx={10} fill="#3a2a1c" stroke={E.ink} strokeWidth={SW} />
      {/* torso */}
      <g transform={`translate(0 -330) scale(${chest} 1)`}>
        <path d="M -95 -130 Q 0 -160 95 -130 L 85 120 L -85 120 Z" fill={E.khaki} stroke={E.ink} strokeWidth={SW} strokeLinejoin="round" />
        <rect x={-88} y={70} width={176} height={26} fill="#5a3b22" stroke={E.ink} strokeWidth={5} />
        <rect x={-14} y={70} width={28} height={26} fill="#e0b84a" stroke={E.ink} strokeWidth={4} />
        <path d="M 0 -140 L 0 120" stroke={E.khaki2} strokeWidth={5} />
        {[0, 1, 2].map((i) => <circle key={i} cx={0} cy={-90 + i * 55} r={7} fill="#e0b84a" stroke={E.ink} strokeWidth={3} />)}
        {/* medals */}
        {[[-62, E.red], [-40, "#3a6fd8"], [-18, "#e0b84a"]].map(([mx, c], i) => (
          <g key={i} transform={`translate(${mx as number} ${-70 + (i === 2 ? shock * 380 : 0)}) rotate(${i === 2 ? shock * 200 : 0})`}>
            <rect x={-8} y={-26} width={16} height={22} fill={c as string} stroke={E.ink} strokeWidth={3} />
            <circle cx={0} cy={6} r={10} fill="#e0b84a" stroke={E.ink} strokeWidth={3} />
          </g>
        ))}
        {/* epaulettes */}
        <rect x={-110} y={-140} width={50} height={18} rx={6} fill="#e0b84a" stroke={E.ink} strokeWidth={4} />
        <rect x={60} y={-140} width={50} height={18} rx={6} fill="#e0b84a" stroke={E.ink} strokeWidth={4} />
      </g>
      {/* back arm (on hip) */}
      <path d="M 92 -440 Q 140 -380 100 -320" fill="none" stroke={E.ink} strokeWidth={42} strokeLinecap="round" />
      <path d="M 92 -440 Q 140 -380 100 -320" fill="none" stroke={E.khaki} strokeWidth={28} strokeLinecap="round" />
      {/* pointing arm with stick */}
      <g transform={`translate(-80 -440) rotate(${-armA + 180} ) `}>
        <path d="M 0 0 L 120 0" stroke={E.ink} strokeWidth={42} strokeLinecap="round" />
        <path d="M 0 0 L 120 0" stroke={E.khaki} strokeWidth={28} strokeLinecap="round" />
        <circle cx={135} cy={0} r={20} fill={E.skin} stroke={E.ink} strokeWidth={5} />
        <path d="M 140 0 L 330 -6" stroke="#5a3b22" strokeWidth={9} strokeLinecap="round" />
        <path d="M 140 0 L 330 -6" stroke={E.ink} strokeWidth={2} />
      </g>
      {/* head */}
      <g transform={`translate(0 -545)`}>
        <rect x={-26} y={30} width={52} height={40} fill={E.skin} stroke={E.ink} strokeWidth={5} />
        <ellipse cx={0} cy={0} rx={66} ry={72} fill={E.skin} stroke={E.ink} strokeWidth={SW} />
        <ellipse cx={-62} cy={6} rx={12} ry={18} fill={E.skin} stroke={E.ink} strokeWidth={5} />
        {/* eyes: stern brows / shocked */}
        {shock > 0.5 ? (
          <>
            <circle cx={-26} cy={-6} r={14} fill={E.white} stroke={E.ink} strokeWidth={4} />
            <circle cx={22} cy={-6} r={14} fill={E.white} stroke={E.ink} strokeWidth={4} />
            <circle cx={-26} cy={-6} r={5} fill={E.ink} />
            <circle cx={22} cy={-6} r={5} fill={E.ink} />
            <ellipse cx={-2} cy={46} rx={12} ry={16} fill="#5a1a1a" stroke={E.ink} strokeWidth={4} />
          </>
        ) : (
          <>
            <path d="M -46 -26 L -10 -16 M 8 -16 L 44 -26" stroke={E.ink} strokeWidth={9} strokeLinecap="round" />
            <ellipse cx={-26} cy={-4} rx={7} ry={6} fill={E.ink} />
            <ellipse cx={24} cy={-4} rx={7} ry={6} fill={E.ink} />
          </>
        )}
        <path d="M -4 0 Q 8 22 -6 26" fill="none" stroke={E.ink} strokeWidth={4} strokeLinecap="round" />
        <circle cx={-40} cy={20} r={10} fill="#f29a8a" opacity={0.6} />
        <circle cx={40} cy={20} r={10} fill="#f29a8a" opacity={0.6} />
        <Moustache x={-2} y={34 + (shock > 0.5 ? -6 : 0)} s={1.15} />
        {/* peaked cap */}
        <path d="M -72 -40 Q 0 -120 72 -40 Z" fill={E.olive} stroke={E.ink} strokeWidth={SW} strokeLinejoin="round" />
        <rect x={-72} y={-48} width={144} height={18} fill={E.red} stroke={E.ink} strokeWidth={4} />
        <path d="M -84 -30 Q -20 -10 60 -30 L 64 -22 Q -20 0 -90 -20 Z" fill="#2a2a1a" stroke={E.ink} strokeWidth={4} />
        <circle cx={0} cy={-62} r={10} fill="#e0b84a" stroke={E.ink} strokeWidth={3} />
      </g>
    </g>
  );
};

/** slouch-hat digger, side view facing right; pose: 'stand' | 'walk' | 'crouch' */
export const Soldier: React.FC<{
  x: number; y: number; s?: number; flip?: boolean; walk?: number; sad?: number; dizzy?: number; squint?: number; t: number; whiteFlag?: number;
}> = ({ x, y, s = 1, flip = false, walk, sad = 0, dizzy = 0, squint = 0, t, whiteFlag = 0 }) => {
  const w = walk ?? 0;
  const step = walk !== undefined ? Math.sin(w) * 22 : 0;
  const bob = walk !== undefined ? Math.abs(Math.cos(w)) * -6 : 0;
  const droop = sad * 22;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <ellipse cx={0} cy={4} rx={70} ry={11} fill="#000" opacity={0.2} />
      <g transform={`translate(0 ${bob})`}>
        {/* legs */}
        <path d={`M -12 -150 L ${-12 - step} 0`} stroke={E.ink} strokeWidth={34} strokeLinecap="round" />
        <path d={`M -12 -150 L ${-12 - step} 0`} stroke={E.khaki2} strokeWidth={20} strokeLinecap="round" />
        <path d={`M 14 -150 L ${14 + step} 0`} stroke={E.ink} strokeWidth={34} strokeLinecap="round" />
        <path d={`M 14 -150 L ${14 + step} 0`} stroke={E.khaki2} strokeWidth={20} strokeLinecap="round" />
        <path d={`M ${-20 - step} 0 h 34 M ${6 + step} 0 h 34`} stroke="#3a2a1c" strokeWidth={16} strokeLinecap="round" />
        {/* torso */}
        <g transform={`rotate(${sad * 10} 0 -150)`}>
          <rect x={-48} y={-290} width={96} height={150} rx={22} fill={E.khaki} stroke={E.ink} strokeWidth={SW} />
          <rect x={-48} y={-180} width={96} height={18} fill="#5a3b22" stroke={E.ink} strokeWidth={4} />
          <path d={`M 20 -270 Q ${50} ${-210 + droop} ${36} ${-150 + droop}`} fill="none" stroke={E.ink} strokeWidth={30} strokeLinecap="round" />
          <path d={`M 20 -270 Q ${50} ${-210 + droop} ${36} ${-150 + droop}`} fill="none" stroke={E.khaki} strokeWidth={18} strokeLinecap="round" />
          {whiteFlag > 0 && (
            <g transform={`translate(40 ${-150 + droop}) scale(${whiteFlag})`}>
              <path d="M 0 0 L 6 -150" stroke={E.ink} strokeWidth={6} />
              <path d={`M 6 -150 Q 36 ${-158 + Math.sin(t * 6) * 5} 66 -146 L 64 -100 Q 36 ${-110 + Math.sin(t * 6 + 1) * 5} 6 -104 Z`} fill={E.white} stroke={E.ink} strokeWidth={4} />
            </g>
          )}
          {/* head */}
          <g transform={`translate(${6 + sad * 10} ${-330 + sad * 14}) rotate(${sad * 22 + dizzy * 0})`}>
            <ellipse cx={0} cy={0} rx={44} ry={48} fill={E.skin} stroke={E.ink} strokeWidth={SW} />
            {dizzy > 0.3 ? (
              <g stroke={E.ink} strokeWidth={4} fill="none">
                <path d={`M 8 -12 m -9 0 a 9 9 0 1 1 18 0 a 6 6 0 1 1 -12 0`} transform={`rotate(${t * 720} 8 -12)`} />
                <path d={`M 30 -10 m -8 0 a 8 8 0 1 1 16 0 a 5 5 0 1 1 -10 0`} transform={`rotate(${-t * 720} 30 -10)`} />
              </g>
            ) : squint > 0.5 ? (
              <path d="M 0 -10 L 22 -8 M 26 -9 L 40 -10" stroke={E.ink} strokeWidth={6} strokeLinecap="round" />
            ) : (
              <>
                <ellipse cx={14} cy={-6 + sad * 4} rx={5} ry={6} fill={E.ink} />
                <ellipse cx={34} cy={-6 + sad * 4} rx={4} ry={6} fill={E.ink} />
                {sad > 0.3 && <path d="M 4 -20 L 20 -14 M 28 -14 L 42 -20" stroke={E.ink} strokeWidth={4} strokeLinecap="round" />}
              </>
            )}
            <path d={sad > 0.3 ? "M 14 26 Q 26 16 38 26" : "M 16 22 L 36 22"} fill="none" stroke={E.ink} strokeWidth={5} strokeLinecap="round" />
            {/* slouch hat, brim pinned up on one side */}
            <path d="M -62 -18 Q 0 -6 62 -24 L 54 -34 Q 0 -22 -50 -30 Z" fill={E.khaki2} stroke={E.ink} strokeWidth={5} strokeLinejoin="round" />
            <path d="M -40 -26 Q -36 -78 2 -80 Q 40 -78 42 -30 Z" fill={E.khaki2} stroke={E.ink} strokeWidth={SW} strokeLinejoin="round" />
            <rect x={-40} y={-40} width={82} height={12} fill="#5a3b22" />
            <path d="M -50 -30 Q -74 -60 -46 -70 L -38 -32 Z" fill={E.khaki2} stroke={E.ink} strokeWidth={5} strokeLinejoin="round" />
          </g>
        </g>
      </g>
    </g>
  );
};

/* Lewis-gun-ish machine gun on a bipod, facing right */
export const MachineGun: React.FC<{ x: number; y: number; s?: number; aim?: number; fire?: number; t: number }> = ({ x, y, s = 1, aim = 0, fire = 0, t }) => {
  const flash = fire > 0 && Math.floor(t * 24) % 2 === 0;
  return (
    <g transform={`translate(${x} ${y}) scale(${s}) rotate(${aim})`}>
      <path d="M 80 0 L 40 90 M 80 0 L 130 90" stroke={E.ink} strokeWidth={10} strokeLinecap="round" />
      <rect x={-120} y={-36} width={300} height={44} rx={10} fill="#3b3f3a" stroke={E.ink} strokeWidth={SW} />
      <rect x={180} y={-28} width={140} height={22} rx={6} fill="#2b2e2a" stroke={E.ink} strokeWidth={5} />
      {[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={-90 + i * 40} y={-30} width={10} height={32} fill="#575c55" />)}
      <ellipse cx={-10} cy={-62} rx={70} ry={20} fill="#2b2e2a" stroke={E.ink} strokeWidth={5} />
      <path d="M -120 -14 L -210 10 L -200 40 L -110 8 Z" fill="#6b4a2b" stroke={E.ink} strokeWidth={5} strokeLinejoin="round" />
      {flash && (
        <g transform="translate(330 -17)">
          <path d="M 0 0 L 70 -34 L 52 -6 L 110 0 L 52 6 L 70 34 Z" fill="#ffd34d" stroke="#ff8a1e" strokeWidth={5} strokeLinejoin="round" />
          <circle cx={10} cy={0} r={16} fill="#fff6c2" />
        </g>
      )}
    </g>
  );
};

/* ---------------- Backgrounds ---------------- */
export const Sky: React.FC<{ top?: string; bottom?: string }> = ({ top = E.sky, bottom = E.sky2 }) => (
  <>
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={top} />
        <stop offset="1" stopColor={bottom} />
      </linearGradient>
    </defs>
    <rect width={W} height={H} fill="url(#sky)" />
  </>
);

export const Cloud: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} fill={E.white} stroke={E.ink} strokeWidth={5}>
    <path d="M -90 20 Q -100 -20 -60 -24 Q -50 -60 -10 -56 Q 20 -84 56 -54 Q 100 -60 100 -14 Q 120 20 80 24 Z" />
  </g>
);

export const Dust: React.FC<{ x: number; y: number; age: number; s?: number }> = ({ x, y, age, s = 1 }) => {
  if (age < 0 || age > 1) return null;
  const k = ease(age);
  return (
    <g transform={`translate(${x} ${y}) scale(${s * (0.5 + k)})`} opacity={1 - age}>
      <circle cx={0} cy={0} r={34} fill="#e8c9a0" stroke={E.ink} strokeWidth={4} />
      <circle cx={-32} cy={10} r={22} fill="#e8c9a0" stroke={E.ink} strokeWidth={4} />
      <circle cx={30} cy={12} r={24} fill="#e8c9a0" stroke={E.ink} strokeWidth={4} />
    </g>
  );
};

export const rnd = (k: string) => random(k);
export { clamp, ease, easeIO, lerp, ramp };
