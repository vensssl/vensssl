import React from "react";
import { AbsoluteFill, random } from "remotion";
import { clamp, draw, ease, lerp, ramp } from "../dayone/kit";

export const SERIF = "'Libre Caslon Text', Georgia, serif";
export const MONO = "'Space Mono', monospace";
export const HEAVY = "Anton, sans-serif";
export const BRUSH = "'Permanent Marker', cursive";
export const RED = "#FF3B3B";
const HL = "rgba(214, 236, 40, 0.88)";

/** grey book-paper with grain and a soft vignette */
export const Paper: React.FC<{ seed?: number; children: React.ReactNode }> = ({ seed = 1, children }) => (
  <AbsoluteFill style={{ background: "#b7b4ac" }}>
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
      <filter id={`paper${seed}`}>
        <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves={3} seed={seed} />
        <feColorMatrix type="saturate" values="0" />
        <feComponentTransfer><feFuncA type="linear" slope={0.5} /></feComponentTransfer>
      </filter>
      <filter id={`fibre${seed}`}>
        <feTurbulence type="fractalNoise" baseFrequency="0.012 0.08" numOctaves={2} seed={seed + 7} />
        <feColorMatrix type="saturate" values="0" />
        <feComponentTransfer><feFuncA type="linear" slope={0.25} /></feComponentTransfer>
      </filter>
      <rect width="100%" height="100%" filter={`url(#paper${seed})`} style={{ mixBlendMode: "multiply" }} />
      <rect width="100%" height="100%" filter={`url(#fibre${seed})`} style={{ mixBlendMode: "soft-light" }} />
    </svg>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 60% at 50% 50%, transparent 40%, rgba(40,38,34,.45) 100%)" }} />
    {children}
  </AbsoluteFill>
);

/** a highlighter-marked serif line: the marker swipes on left to right */
export const Marked: React.FC<{ text: string; size: number; p?: number }> = ({ text, size, p = 1 }) => (
  <span style={{ position: "relative", display: "inline-block", font: `400 ${size}px ${SERIF}`, color: "#151412", letterSpacing: -1, padding: `0 ${size * 0.12}px` }}>
    <span style={{ position: "absolute", left: 0, top: "8%", height: "92%", width: `${100 * ease(p)}%`, background: HL, mixBlendMode: "multiply", transform: "skewX(-2deg)", borderRadius: 3 }} />
    <span style={{ position: "relative" }}>{text}</span>
  </span>
);

export const Black: React.FC<{ children: React.ReactNode; bg?: string }> = ({ children, bg = "#050505" }) => <AbsoluteFill style={{ background: bg }}>{children}</AbsoluteFill>;

// ---------- the cards. u = seconds since the card cut, beat = seconds per beat ----------

export const YouVsYou: React.FC<{ u: number }> = ({ u }) => (
  <Paper seed={3}>
    <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", transform: "rotate(-1.2deg)" }}>
      <Marked text="It’s you vs you." size={112} p={ramp(u, 0.05, 0.4)} />
    </AbsoluteFill>
  </Paper>
);

export const TryAgain: React.FC<{ u: number; beat: number }> = ({ u, beat }) => (
  <Paper seed={9}>
    <div style={{ position: "absolute", left: 200, top: 560, transform: "rotate(-0.6deg)" }}>
      <Marked text="Try Again." size={104} p={ramp(u, 0, 0.3)} />
      {[...Array(7)].map((_, i) => {
        const on = u >= beat * (i + 1) * 0.5;
        return (
          <div key={i} style={{ font: `400 104px ${SERIF}`, color: "#151412", lineHeight: 1.06, paddingLeft: 12, letterSpacing: -1, opacity: on ? Math.max(0.06, 0.85 - i * 0.13) : 0, filter: `blur(${i * 0.5}px)` }}>
            &amp; Again
          </div>
        );
      })}
    </div>
  </Paper>
);

export const RememberWhy: React.FC<{ u: number; beat: number }> = ({ u, beat }) => {
  const words = ["remember", "why", "you", "started."];
  return (
    <Black>
      <div style={{ position: "absolute", left: 110, top: 560 }}>
        {words.map((w, i) => {
          const p = ramp(u, i * beat * 0.5, i * beat * 0.5 + 0.08);
          return (
            <div key={i} style={{ font: `400 200px ${HEAVY}`, lineHeight: 0.98, color: "#fff", letterSpacing: -2, opacity: p, transform: `translateY(${(1 - p) * 30}px)` }}>
              {w}
            </div>
          );
        })}
      </div>
    </Black>
  );
};

export const TrustProcess: React.FC<{ u: number }> = ({ u }) => {
  const rows = 11, mid = 5;
  return (
    <Black bg="#000">
      <div style={{ position: "absolute", left: 0, right: 0, top: 960 - (rows / 2) * 78, textAlign: "center" }}>
        {[...Array(rows)].map((_, i) => {
          const d = Math.abs(i - mid);
          const appear = ramp(u, d * 0.05, d * 0.05 + 0.1);
          const bright = i === mid;
          return (
            <div key={i} style={{ font: `${bright ? 700 : 400} 64px ${MONO}`, lineHeight: "78px", letterSpacing: 6, color: bright ? "#fff" : "#9a9a9a", opacity: appear * (bright ? 1 : Math.max(0.05, 0.62 - d * 0.12)), textShadow: bright ? "0 0 24px rgba(255,255,255,.5)" : undefined }}>
              TRUST THE PROCESS
            </div>
          );
        })}
      </div>
    </Black>
  );
};

export const DontStop: React.FC<{ u: number; beat: number }> = ({ u, beat }) => {
  const lines = ["DON’T", "STOP", "UNTIL", "YOU’RE", "PROUD"];
  return (
    <AbsoluteFill style={{ background: "#17181a" }}>
      {/* painted wall: blotchy dark plaster */}
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <filter id="wall">
          <feTurbulence type="fractalNoise" baseFrequency="0.006 0.012" numOctaves={4} seed={21} />
          <feColorMatrix type="matrix" values="0 0 0 0 .3  0 0 0 0 .3  0 0 0 0 .31  0 0 0 .55 0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#wall)" />
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 55% at 45% 48%, rgba(255,250,240,.07), rgba(0,0,0,.6) 100%)" }} />
      <div style={{ position: "absolute", left: 120, top: 470, transform: "rotate(-2deg)" }}>
        {lines.map((w, i) => {
          const on = u >= i * beat * 0.45;
          return (
            <div key={i} style={{ font: `400 186px ${BRUSH}`, lineHeight: 1.0, color: i === 4 ? "#f1ece0" : "#dcd6ca", opacity: on ? 0.93 : 0, transform: `rotate(${(random(`ds${i}`) - 0.5) * 4}deg) translateX(${(random(`dx${i}`) - 0.5) * 40}px)`, textShadow: "0 0 2px rgba(255,255,255,.3)" }}>
              {w}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Dictionary: React.FC<{ u: number }> = ({ u }) => (
  <Black bg="#060606">
    <div style={{ position: "absolute", left: 120, right: 140, top: 700, color: "#f2f0ea" }}>
      <div style={{ font: `400 150px ${SERIF}`, letterSpacing: -2, opacity: ramp(u, 0, 0.12) }}>Obsession.</div>
      <div style={{ font: `italic 400 46px ${SERIF}`, color: "#bdbab2", marginTop: 6, opacity: ramp(u, 0.2, 0.32) }}>/əbˈseʃ.ən/ noun</div>
      <div style={{ height: 3, background: "#f2f0ea", width: `${100 * ease(ramp(u, 0.25, 0.6))}%`, margin: "34px 0" }} />
      <div style={{ font: `400 50px ${SERIF}`, lineHeight: 1.35, color: "#d9d6ce", opacity: ramp(u, 0.45, 0.6) }}>
        refusing to stay down, no matter how many times you fall.
      </div>
    </div>
  </Black>
);

/** white scribble figure pushing a scribbled boulder up a hatched slope */
const scribble = (cx: number, cy: number, r: number, loops: number, seed: string) => {
  let d = "";
  for (let i = 0; i <= loops * 24; i++) {
    const a = (i / 24) * Math.PI * 2 + random(`${seed}a${Math.floor(i / 24)}`) * 3;
    const rr = r * (0.35 + 0.65 * random(`${seed}r${Math.floor(i / 24)}`)) * (0.92 + 0.08 * random(`${seed}j${i}`));
    const ox = (random(`${seed}x${Math.floor(i / 24)}`) - 0.5) * r * 0.5, oy = (random(`${seed}y${Math.floor(i / 24)}`) - 0.5) * r * 0.5;
    d += `${i ? "L" : "M"} ${(cx + ox * (1 - rr / r) + Math.cos(a) * rr).toFixed(1)} ${(cy + oy * (1 - rr / r) + Math.sin(a) * rr).toFixed(1)} `;
  }
  return d;
};
const jitterLine = (pts: [number, number][], seed: string, amt = 4) =>
  pts.map(([x, y], i) => `${i ? "L" : "M"} ${(x + (random(`${seed}${i}x`) - 0.5) * amt).toFixed(1)} ${(y + (random(`${seed}${i}y`) - 0.5) * amt).toFixed(1)}`).join(" ");

export const KeepGoing: React.FC<{ u: number }> = ({ u }) => {
  const push = Math.min(u, 2.4) * 10; // slow progress up the slope
  const ang = -28;
  const body: [number, number][][] = [
    [[-205, 0], [-162, -46], [-112, -96]],           // back leg, driving
    [[-112, -96], [-55, -62], [-78, 0]],             // front leg, bent under
    [[-112, -96], [-18, -150]],                      // torso, leaning hard into it
    [[-18, -150], [30, -150], [82, -158]],           // arms on the boulder
    [[-18, -150], [28, -122], [84, -128]],
  ];
  const draws = ramp(u, 0, 0.5);
  return (
    <Black bg="#000">
      <div style={{ position: "absolute", top: 420, left: 0, right: 0, textAlign: "center", font: `400 46px ${SERIF}`, letterSpacing: 6, color: "#fff", opacity: ramp(u, 0.3, 0.5) }}>JUST KEEP GOING</div>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(470,1260) scale(1.35) rotate(${ang})`} stroke="#fff" fill="none" strokeLinecap="round" strokeLinejoin="round">
          {/* slope with hatching */}
          <path d={jitterLine([[-640, 40], [-200, 38], [300, 41], [700, 39]], "sl", 3)} strokeWidth={4} style={draw(1400, ramp(u, 0, 0.25))} />
          {[...Array(70)].map((_, i) => {
            const x = -620 + i * 19 + random(`h${i}`) * 8;
            return <line key={i} x1={x} y1={44} x2={x - 22 - random(`hl${i}`) * 30} y2={70 + random(`hy${i}`) * 50} strokeWidth={2} opacity={0.75 * ramp(u, 0.1 + i * 0.002, 0.3 + i * 0.002)} />;
          })}
          <g transform={`translate(${push - 60},38)`}>
            {/* boulder */}
            <path d={scribble(250, -170, 170, 14, "bo")} strokeWidth={2.2} opacity={0.95} style={draw(18000, ease(draws))} />
            {/* figure, drawn three times with jitter for a sketchy line */}
            {[0, 1, 2].map((k) => (
              <g key={k} opacity={k ? 0.55 : 1}>
                {body.map((b, i) => <path key={i} d={jitterLine(b, `b${k}${i}`, 9)} strokeWidth={k ? 2 : 5} />)}
                <circle cx={12 + (k - 1) * 2} cy={-178} r={24} strokeWidth={k ? 2 : 4} />
              </g>
            ))}
          </g>
        </g>
      </svg>
    </Black>
  );
};

export const CARDS = [YouVsYou, TryAgain, RememberWhy, TrustProcess, DontStop, Dictionary, KeepGoing] as React.FC<{ u: number; beat: number }>[];
export { clamp, lerp };
