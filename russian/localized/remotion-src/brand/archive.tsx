import "@fontsource/anton/400.css";
import "@fontsource/montserrat/800.css";
import React from "react";
import { AbsoluteFill } from "remotion";

/* Absurd Archive — brand kit (logo, series tag, end card). Topic-neutral: no story characters here. */
export const A = {
  ink: "#1d140c",
  paper: "#f6ecd0",
  paper2: "#e9d9b0",
  card: "#c9945a",
  card2: "#a8743e",
  red: "#E5243B",
  yellow: "#FFD34D",
  orange: "#ff9a4d",
  white: "#fffaf0",
};
const FD = "Anton, sans-serif";
const FB = "Montserrat, sans-serif";

const clamp = (x: number) => Math.min(1, Math.max(0, x));
const ease = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
/** overshoot spring for the "!" popping out, x: 0..1 */
const springOut = (x: number) => {
  const c = clamp(x);
  return 1 - Math.cos(c * Math.PI * 2.5) * Math.exp(-c * 5);
};

/** Archive box with the lid bursting open and a red "!" springing out.
 *  Drawn around (0,0) = centre of the box front; ~520px wide at s=1. pop: 0..1 animation progress. */
export const ArchiveBox: React.FC<{ x: number; y: number; s?: number; pop?: number; t?: number; label?: string }> = ({ x, y, s = 1, pop = 1, t = 0, label = "ABSURD" }) => {
  const k = springOut(pop);
  const lid = ease(pop * 1.6);
  const wob = Math.sin(t * 3) * 2 * clamp(pop);
  const SW = 9;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {/* burst lines */}
      <g opacity={clamp(pop * 2)} stroke={A.ink} strokeWidth={10} strokeLinecap="round">
        {[-62, -38, 38, 62].map((a) => {
          const r0 = 250, r1 = 250 + 60 * k;
          const rad = ((a - 90) * Math.PI) / 180;
          return <line key={a} x1={Math.cos(rad) * r0} y1={-170 + Math.sin(rad) * r0 * 0.9} x2={Math.cos(rad) * r1} y2={-170 + Math.sin(rad) * r1 * 0.9} />;
        })}
      </g>
      {/* the "!" on its spring */}
      <g transform={`translate(0 ${-120 - 250 * k}) rotate(${wob})`}>
        <path d={`M 0 ${120 + 250 * k - 120} ${Array.from({ length: 6 }).map((_, i) => `L ${i % 2 ? -26 : 26} ${(120 + 250 * k - 120) * (1 - (i + 1) / 7)}`).join(" ")} L 0 0`} fill="none" stroke={A.ink} strokeWidth={8} strokeLinejoin="round" />
        <path d="M -48 -250 L 48 -250 L 30 -40 L -30 -40 Z" fill={A.red} stroke={A.ink} strokeWidth={SW} strokeLinejoin="round" />
        <circle cx={0} cy={18} r={36} fill={A.red} stroke={A.ink} strokeWidth={SW} />
        <path d="M -30 -230 L -14 -60" stroke="#ff7a8a" strokeWidth={10} strokeLinecap="round" />
      </g>
      {/* back lid flap (flipped open) */}
      <path d={`M -240 -170 L 240 -170 L ${200 + 40 * lid} ${-170 - 90 * lid} L ${-200 - 40 * lid} ${-170 - 90 * lid} Z`} fill={A.card2} stroke={A.ink} strokeWidth={SW} strokeLinejoin="round" />
      {/* box front */}
      <rect x={-250} y={-170} width={500} height={300} rx={10} fill={A.card} stroke={A.ink} strokeWidth={SW} />
      {/* hand hole */}
      <rect x={-60} y={-140} width={120} height={36} rx={18} fill={A.ink} />
      {/* label card */}
      <g transform="rotate(-2)">
        <rect x={-170} y={-70} width={340} height={150} rx={6} fill={A.paper} stroke={A.ink} strokeWidth={7} />
        <path d="M -140 -30 H 140 M -140 10 H 90 M -140 50 H 120" stroke={A.paper2} strokeWidth={10} strokeLinecap="round" />
        <text x={0} y={30} textAnchor="middle" fontFamily={FD} fontSize={64} fill={A.ink} letterSpacing={3}>{label}</text>
      </g>
      {/* front lid flap */}
      <path d={`M -250 -170 L 250 -170 L ${265} ${-170 + 40 * (1 - lid) - 20 * lid} L ${-265} ${-170 + 40 * (1 - lid) - 20 * lid} Z`} fill={A.card} stroke={A.ink} strokeWidth={SW} strokeLinejoin="round" />
      {/* side flaps flying open */}
      <path d={`M -250 -170 L ${-250 - 110 * lid} ${-170 - 60 * lid} L ${-250 - 90 * lid} ${-120 + 10 * lid} L -250 -120 Z`} fill={A.card2} stroke={A.ink} strokeWidth={SW} strokeLinejoin="round" />
      <path d={`M 250 -170 L ${250 + 110 * lid} ${-170 - 60 * lid} L ${250 + 90 * lid} ${-120 + 10 * lid} L 250 -120 Z`} fill={A.card2} stroke={A.ink} strokeWidth={SW} strokeLinejoin="round" />
    </g>
  );
};

/** "ABSURD" wordmark + red "ARCHIVE" stamp. Centred on x; top at y. width ~ 760 at s=1 */
export const Wordmark: React.FC<{ x: number; y: number; s?: number; stamp?: number }> = ({ x, y, s = 1, stamp = 1 }) => {
  const k = ease(stamp);
  return (
    <div style={{ position: "absolute", left: x - 500 * s, top: y, width: 1000 * s, textAlign: "center" }}>
      <div style={{ fontFamily: FD, fontSize: 200 * s, lineHeight: 1, letterSpacing: 6 * s, color: A.white, WebkitTextStroke: `${16 * s}px ${A.ink}`, paintOrder: "stroke" }}>АБСУРД</div>
      <div style={{ display: "flex", justifyContent: "center", marginTop: -6 * s }}>
        <div
          style={{
            transform: `rotate(-4deg) scale(${1.6 - 0.6 * k})`,
            opacity: k,
            padding: `${6 * s}px ${30 * s}px`,
            border: `${8 * s}px solid ${A.ink}`,
            borderRadius: 14 * s,
            background: A.red,
            fontFamily: FD,
            fontSize: 104 * s,
            lineHeight: 1.05,
            letterSpacing: 14 * s,
            color: A.white,
            boxShadow: `${8 * s}px ${8 * s}px 0 ${A.ink}`,
          }}
        >
          АРХИВ
        </div>
      </div>
    </div>
  );
};

/** Paper background with faint ruled lines (index card / archive paper) */
export const PaperBg: React.FC<{ w: number; h: number; tint?: string }> = ({ w, h, tint = A.paper }) => (
  <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
    <defs>
      <radialGradient id="pv" cx="50%" cy="42%" r="75%">
        <stop offset="0" stopColor={tint} />
        <stop offset="1" stopColor={A.paper2} />
      </radialGradient>
    </defs>
    <rect width={w} height={h} fill="url(#pv)" />
    {Array.from({ length: Math.ceil(h / 64) }).map((_, i) => (
      <line key={i} x1={0} x2={w} y1={i * 64 + 40} y2={i * 64 + 40} stroke="#d9c79a" strokeWidth={3} />
    ))}
    <line x1={110} x2={110} y1={0} y2={h} stroke="#f0a8a8" strokeWidth={4} />
  </svg>
);

/** Top-of-video series tag: ABSURD ARCHIVE [FILE #001] */
export const SeriesTag: React.FC<{ file: string; top?: number }> = ({ file, top = 300 }) => (
  <div style={{ position: "absolute", top, width: 1080, display: "flex", justifyContent: "center", gap: 14, alignItems: "center" }}>
    <div style={{ fontFamily: FB, fontWeight: 800, fontSize: 30, letterSpacing: 6, color: A.white, WebkitTextStroke: `5px ${A.ink}`, paintOrder: "stroke" }}>АБСУРД АРХИВ</div>
    <div style={{ padding: "4px 14px", borderRadius: 8, background: A.red, border: `3px solid ${A.ink}`, fontFamily: FB, fontWeight: 800, fontSize: 26, letterSpacing: 3, color: "#fff", transform: "rotate(-3deg)" }}>ДЕЛО №{file}</div>
  </div>
);

/** 9:16 branded end card. t = absolute seconds, start = when the card begins */
export const BrandEndCard: React.FC<{ t: number; start: number; file: string }> = ({ t, start, file }) => {
  const lt = t - start;
  const k2 = ease((lt - 0.7) / 0.5);
  return (
    <AbsoluteFill>
      <PaperBg w={1080} h={1920} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <ArchiveBox x={540} y={760} s={0.8} pop={lt / 1.1} t={t} label="ДЕЛА" />
      </svg>
      <Wordmark x={540} y={900} s={0.82} stamp={(lt - 0.35) / 0.3} />
      <div style={{ position: "absolute", top: 1180, width: 1080, display: "flex", justifyContent: "center", opacity: k2 }}>
        <div style={{ padding: "10px 28px", borderRadius: 12, background: A.ink, fontFamily: FB, fontWeight: 800, fontSize: 40, letterSpacing: 4, color: A.yellow }}>ДЕЛО №{file} · РЕАЛЬНАЯ ИСТОРИЯ</div>
      </div>
      <div style={{ position: "absolute", top: 1270, width: 1080, textAlign: "center", fontFamily: FB, fontWeight: 800, fontSize: 34, letterSpacing: 5, color: A.ink, opacity: k2 }}>
        ПОДПИШИСЬ: ДАЛЬШЕ БОЛЬШЕ АБСУРДА
      </div>
    </AbsoluteFill>
  );
};

/** 1080x1080 profile picture: box + "!" on a red circle, wordmark below. Everything inside the centre circle. */
export const ArchiveAvatar: React.FC = () => (
  <AbsoluteFill style={{ background: A.paper }}>
    <svg width={1080} height={1080} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <clipPath id="av"><circle cx={540} cy={540} r={500} /></clipPath>
      </defs>
      <circle cx={540} cy={540} r={500} fill={A.yellow} />
      <g clipPath="url(#av)">
        {Array.from({ length: 16 }).map((_, i) => {
          const a = (i / 16) * Math.PI * 2;
          return <path key={i} d={`M 540 540 L ${540 + Math.cos(a) * 560} ${540 + Math.sin(a) * 560} L ${540 + Math.cos(a + 0.2) * 560} ${540 + Math.sin(a + 0.2) * 560} Z`} fill={A.orange} opacity={0.35} />;
        })}
      </g>
      <circle cx={540} cy={540} r={500} fill="none" stroke={A.ink} strokeWidth={14} />
      <ArchiveBox x={540} y={700} s={0.95} pop={1} />
    </svg>
  </AbsoluteFill>
);

/** wide logo lockup for banners: avatar mark on the left, wordmark right (used by covers) */
export const LogoLockup: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, transform: `scale(${s})`, transformOrigin: "top left", display: "flex", alignItems: "center", gap: 16 }}>
    <svg width={110} height={110} viewBox="0 0 1080 1080">
      <circle cx={540} cy={540} r={500} fill={A.yellow} stroke={A.ink} strokeWidth={40} />
      <ArchiveBox x={540} y={700} s={0.95} pop={1} />
    </svg>
    <div style={{ fontFamily: FD, fontSize: 64, letterSpacing: 3, color: A.white, WebkitTextStroke: `10px ${A.ink}`, paintOrder: "stroke" }}>
      ABSURD <span style={{ color: A.red }}>ARCHIVE</span>
    </div>
  </div>
);

/* ---------- Banners ---------- */
const TAGLINE = "TRUE STORIES TOO ABSURD TO MAKE UP";

/** scattered archive props for the outer (TV/desktop-only) area */
const Scatter: React.FC<{ w: number; h: number; avoid: [number, number, number, number] }> = ({ w, h, avoid }) => {
  const items: React.ReactNode[] = [];
  const stamps = ["TRUE STORY", "CLASSIFIED?", "REALLY HAPPENED", "FILE #???", "NO, SERIOUSLY"];
  let n = 0;
  for (let gy = 0; gy < 6; gy++)
    for (let gx = 0; gx < 9; gx++) {
      const x = (gx + 0.5) * (w / 9) + ((gy % 2) * w) / 18;
      const y = (gy + 0.5) * (h / 6);
      const [ax, ay, aw, ah] = avoid;
      if (x > ax - 120 && x < ax + aw + 120 && y > ay - 90 && y < ay + ah + 90) continue;
      const r = ((gx * 37 + gy * 53) % 30) - 15;
      const kind = (gx + gy * 2) % 3;
      n++;
      items.push(
        kind === 0 ? (
          <g key={n} transform={`translate(${x} ${y}) rotate(${r})`} opacity={0.55}>
            <rect x={-130} y={-34} width={260} height={68} rx={10} fill="none" stroke={A.red} strokeWidth={7} />
            <text x={0} y={16} textAnchor="middle" fontFamily={FD} fontSize={40} fill={A.red} letterSpacing={3}>{stamps[n % stamps.length]}</text>
          </g>
        ) : kind === 1 ? (
          <g key={n} transform={`translate(${x} ${y}) rotate(${r}) scale(0.9)`} opacity={0.5}>
            <path d="M -90 -60 L -30 -60 L -15 -78 L 90 -78 L 90 60 L -90 60 Z" fill={A.card} stroke={A.ink} strokeWidth={6} strokeLinejoin="round" />
            <rect x={-60} y={-30} width={120} height={40} fill={A.paper} stroke={A.ink} strokeWidth={4} />
          </g>
        ) : (
          <g key={n} transform={`translate(${x} ${y}) rotate(${r})`} opacity={0.45}>
            <path d="M -14 -60 L 14 -60 L 9 6 L -9 6 Z" fill={A.red} stroke={A.ink} strokeWidth={5} />
            <circle cx={0} cy={26} r={12} fill={A.red} stroke={A.ink} strokeWidth={5} />
          </g>
        ),
      );
    }
  return <>{items}</>;
};

/** Generic wide banner: logo mark + wordmark + tagline centred in a safe box */
const Banner: React.FC<{ w: number; h: number; safe: [number, number, number, number]; s: number }> = ({ w, h, safe, s }) => {
  const [sx, sy, sw, sh] = safe;
  const cy = sy + sh / 2;
  return (
    <AbsoluteFill>
      <PaperBg w={w} h={h} />
      <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <Scatter w={w} h={h} avoid={safe} />
        {/* yellow band behind the safe area */}
        <rect x={0} y={sy - 10 * s} width={w} height={sh + 20 * s} fill={A.yellow} />
        <line x1={0} x2={w} y1={sy - 10 * s} y2={sy - 10 * s} stroke={A.ink} strokeWidth={8 * s} />
        <line x1={0} x2={w} y1={sy + sh + 10 * s} y2={sy + sh + 10 * s} stroke={A.ink} strokeWidth={8 * s} />
        <ArchiveBox x={sx + 200 * s} y={cy + 118 * s} s={0.5 * s} pop={1} />
      </svg>
      <div style={{ position: "absolute", left: sx + 385 * s, top: cy - 150 * s, display: "flex", flexDirection: "column", alignItems: "flex-start" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 26 * s }}>
          <div style={{ fontFamily: FD, fontSize: 190 * s, lineHeight: 1, letterSpacing: 6 * s, color: A.white, WebkitTextStroke: `${16 * s}px ${A.ink}`, paintOrder: "stroke" }}>АБСУРД</div>
          <div style={{ transform: "rotate(-4deg)", padding: `${4 * s}px ${26 * s}px`, border: `${8 * s}px solid ${A.ink}`, borderRadius: 14 * s, background: A.red, fontFamily: FD, fontSize: 120 * s, lineHeight: 1.05, letterSpacing: 12 * s, color: A.white, boxShadow: `${8 * s}px ${8 * s}px 0 ${A.ink}` }}>ARCHIVE</div>
        </div>
        <div style={{ marginTop: 22 * s, padding: `${8 * s}px ${22 * s}px`, borderRadius: 10 * s, background: A.ink, fontFamily: FB, fontWeight: 800, fontSize: 44 * s, letterSpacing: 5 * s, color: A.yellow }}>{TAGLINE}</div>
      </div>
    </AbsoluteFill>
  );
};

/** YouTube channel banner 2560x1440; safe area for all devices = centred 1546x423 */
export const YouTubeBanner: React.FC = () => <Banner w={2560} h={1440} safe={[600, 508, 1546, 423]} s={0.86} />;
/** Wide header 1500x500 (X / Twitter style); keep content in the middle, avatar overlaps bottom-left */
export const WideBanner: React.FC = () => <Banner w={1500} h={500} safe={[180, 110, 1140, 280]} s={0.66} />;
