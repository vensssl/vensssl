import React, { createContext, useContext } from "react";
import "@fontsource/inter/400.css";
import "@fontsource/inter/500.css";
import "@fontsource/inter/600.css";
import "@fontsource/inter/700.css";
import "@fontsource/montserrat/800.css";
import "@fontsource/reenie-beanie/400.css";

/** "flat" = clean outlined cartoon. "film" = same drawings, lit like a film: shading, light pools, glow, depth of field, grade. */
export type Look = "flat" | "film";
export const LookCtx = createContext<Look>("flat");
export const useLook = () => useContext(LookCtx);

/** which side the key light comes from, for the shading gradients on every shape */
export type Dir = "l" | "r" | "t" | "b" | "tl" | "tr";
export const DirCtx = createContext<Dir>("tl");

export const W = 1080;
export const H = 1920;
export const INK = "#15121b";
export const UI = "Inter, sans-serif";
export const CAP = "Montserrat, sans-serif";

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ramp = (t: number, t0: number, t1: number) => clamp((t - t0) / (t1 - t0));
export const ease = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const easeIO = (x: number) => {
  const c = clamp(x);
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
};
export const back = (x: number) => {
  const c = clamp(x);
  const k = 1.70158;
  return 1 + (k + 1) * Math.pow(c - 1, 3) + k * Math.pow(c - 1, 2);
};
export const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
/** smooth pseudo-noise in [-1, 1] */
export const wob = (t: number, seed = 0) => Math.sin(t * 1.7 + seed) * 0.6 + Math.sin(t * 3.1 + seed * 2.3) * 0.4;
/** decaying shake after an impact at time t0 */
export const hit = (t: number, t0: number, amp = 14, d = 0.35) => (t < t0 || t > t0 + d ? 0 : amp * Math.sin((t - t0) * 70) * (1 - (t - t0) / d));

// ---------- path helpers ----------
export const rr = (x: number, y: number, w: number, h: number, r = 0) => {
  const q = Math.min(r, w / 2, h / 2);
  return `M ${x + q} ${y} H ${x + w - q} Q ${x + w} ${y} ${x + w} ${y + q} V ${y + h - q} Q ${x + w} ${y + h} ${x + w - q} ${y + h} H ${x + q} Q ${x} ${y + h} ${x} ${y + h - q} V ${y + q} Q ${x} ${y} ${x + q} ${y} Z`;
};
export const ell = (cx: number, cy: number, rx: number, ry = rx) =>
  `M ${cx - rx} ${cy} a ${rx} ${ry} 0 1 0 ${2 * rx} 0 a ${rx} ${ry} 0 1 0 ${-2 * rx} 0 Z`;
export const poly = (pts: number[][], close = true) => `M ${pts.map((p) => p.join(" ")).join(" L ")}${close ? " Z" : ""}`;

export const useSW = () => (useLook() === "film" ? 5 : 8);

/** One outlined, filled shape. In film it also gets a form-shading gradient from the scene's light direction. */
export const Sh: React.FC<{ d: string; fill: string; light?: Dir; k?: number; stroke?: string | false; o?: number; sw?: number }> = ({
  d,
  fill,
  light,
  k = 1,
  stroke = INK,
  o,
  sw,
}) => {
  const look = useLook();
  const ctxDir = useContext(DirCtx);
  const w = sw ?? (look === "film" ? 5 : 8);
  return (
    <g opacity={o}>
      <path d={d} fill={fill} stroke={stroke === false ? "none" : stroke} strokeWidth={w} strokeLinejoin="round" />
      {look === "film" && k > 0 && <path d={d} fill={`url(#shade-${light ?? ctxDir})`} opacity={0.9 * k} />}
    </g>
  );
};

/** A round-capped limb with an outline. */
export const Limb: React.FC<{ pts: number[][]; w: number; color: string; o?: number }> = ({ pts, w, color, o }) => {
  const sw = useSW();
  const look = useLook();
  const d = pts.length === 3 ? `M ${pts[0].join(" ")} Q ${pts[1].join(" ")} ${pts[2].join(" ")}` : poly(pts, false);
  return (
    <g opacity={o} fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path d={d} stroke={INK} strokeWidth={w + sw * 2} />
      <path d={d} stroke={color} strokeWidth={w} />
      {look === "film" && <path d={d} stroke="#07050f" strokeOpacity={0.28} strokeWidth={w * 0.45} transform={`translate(${w * 0.22} ${w * 0.1})`} />}
    </g>
  );
};

/** Gradients and filters shared by every scene (ids are document-wide). */
export const Defs: React.FC = () => {
  const dirs: Record<Dir, [number, number, number, number]> = {
    l: [0, 0.5, 1, 0.5],
    r: [1, 0.5, 0, 0.5],
    t: [0.5, 0, 0.5, 1],
    b: [0.5, 1, 0.5, 0],
    tl: [0, 0, 1, 1],
    tr: [1, 0, 0, 1],
  };
  return (
    <svg width={0} height={0} style={{ position: "absolute" }}>
      <defs>
        {Object.entries(dirs).map(([k, [x1, y1, x2, y2]]) => (
          <linearGradient key={k} id={`shade-${k}`} x1={x1} y1={y1} x2={x2} y2={y2}>
            <stop offset="0" stopColor="#fff6e6" stopOpacity={0.2} />
            <stop offset="0.38" stopColor="#fff6e6" stopOpacity={0} />
            <stop offset="0.62" stopColor="#0a0716" stopOpacity={0.12} />
            <stop offset="1" stopColor="#0a0716" stopOpacity={0.62} />
          </linearGradient>
        ))}
        <filter id="dof" x="-5%" y="-5%" width="110%" height="110%">
          <feGaussianBlur stdDeviation={3.2} />
        </filter>
        <filter id="dof2" x="-5%" y="-5%" width="110%" height="110%">
          <feGaussianBlur stdDeviation={7} />
        </filter>
        <filter id="soft" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={18} />
        </filter>
        <radialGradient id="hole">
          <stop offset="0" stopColor="#000" stopOpacity={1} />
          <stop offset="0.45" stopColor="#000" stopOpacity={0.75} />
          <stop offset="1" stopColor="#000" stopOpacity={0} />
        </radialGradient>
      </defs>
    </svg>
  );
};

/** Background layer: soft-focus in film. */
export const Far: React.FC<{ children: React.ReactNode; strong?: boolean }> = ({ children, strong }) =>
  useLook() === "film" ? <g filter={`url(#${strong ? "dof2" : "dof"})`}>{children}</g> : <>{children}</>;

export type Light = { x: number; y: number; r: number; c: string; i?: number; g?: number };

/** Film only: darkens the frame except where lights fall, then adds their glow. World coordinates. */
export const Lights: React.FC<{ id: string; dark: number; lights: Light[]; tint?: string }> = ({ id, dark, lights, tint = "#04030c" }) => {
  if (useLook() !== "film") return null;
  return (
    <g style={{ pointerEvents: "none" }}>
      <defs>
        <mask id={`${id}-m`} maskUnits="userSpaceOnUse" x={-3000} y={-3000} width={8000} height={8000}>
          <rect x={-3000} y={-3000} width={8000} height={8000} fill="#fff" />
          {lights.map((l, i) => (
            <circle key={i} cx={l.x} cy={l.y} r={l.r} fill="url(#hole)" opacity={clamp(l.i ?? 1)} />
          ))}
        </mask>
        {lights.map((l, i) => (
          <radialGradient key={i} id={`${id}-g${i}`}>
            <stop offset="0" stopColor={l.c} stopOpacity={0.75} />
            <stop offset="0.35" stopColor={l.c} stopOpacity={0.25} />
            <stop offset="1" stopColor={l.c} stopOpacity={0} />
          </radialGradient>
        ))}
      </defs>
      <rect x={-3000} y={-3000} width={8000} height={8000} fill={tint} opacity={dark} mask={`url(#${id}-m)`} />
      {lights.map((l, i) => (
        <circle key={i} cx={l.x} cy={l.y} r={l.r * 0.75} fill={`url(#${id}-g${i})`} opacity={(l.i ?? 1) * (l.g ?? 0.6)} style={{ mixBlendMode: "screen" }} />
      ))}
    </g>
  );
};

/** Film only: a beam of light (window, lamp, doorway). */
export const Beam: React.FC<{ id: string; pts: number[][]; c: string; o?: number; from?: [number, number]; to?: [number, number] }> = ({
  id,
  pts,
  c,
  o = 0.35,
  from = [0.5, 0],
  to = [0.5, 1],
}) => {
  if (useLook() !== "film") return null;
  return (
    <g style={{ mixBlendMode: "screen" }} opacity={o}>
      <defs>
        <linearGradient id={id} x1={from[0]} y1={from[1]} x2={to[0]} y2={to[1]}>
          <stop offset="0" stopColor={c} stopOpacity={0.9} />
          <stop offset="1" stopColor={c} stopOpacity={0} />
        </linearGradient>
      </defs>
      <path d={poly(pts)} fill={`url(#${id})`} filter="url(#soft)" />
    </g>
  );
};

/** Film only: soft contact shadow under a character or object. */
export const Contact: React.FC<{ x: number; y: number; rx: number; ry?: number; o?: number }> = ({ x, y, rx, ry = rx * 0.16, o = 0.55 }) =>
  useLook() === "film" ? <ellipse cx={x} cy={y} rx={rx} ry={ry} fill="#05030a" opacity={o} filter="url(#soft)" /> : null;

/** A full-frame SVG with a camera: (x, y) is the point at the centre of the frame, s the zoom. */
export const Stage: React.FC<{ cam?: { x?: number; y?: number; s?: number; r?: number }; bg: string; dir?: Dir; children: React.ReactNode }> = ({
  cam = {},
  bg,
  dir = "tl",
  children,
}) => {
  const { x = 540, y = 960, s = 1, r = 0 } = cam;
  return (
    <DirCtx.Provider value={dir}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0, background: bg }}>
        <g transform={`translate(540 960) rotate(${r}) scale(${s}) translate(${-x} ${-y})`}>{children}</g>
      </svg>
    </DirCtx.Provider>
  );
};

/** Text with a hard outline, for comic sound effects. */
export const FxText: React.FC<{ x: number; y: number; size: number; text: string; rot?: number; fill?: string; o?: number; s?: number }> = ({
  x,
  y,
  size,
  text,
  rot = 0,
  fill = "#fff",
  o = 1,
  s = 1,
}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={o}>
    <text textAnchor="middle" fontFamily={CAP} fontWeight={800} fontSize={size} fill={fill} stroke={INK} strokeWidth={size * 0.16} paintOrder="stroke" strokeLinejoin="round">
      {text}
    </text>
  </g>
);
