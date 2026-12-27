import React from "react";
import { random } from "remotion";

export const C = {
  paper: "#F3E9D8", paper2: "#E8DAC2", ink: "#1C1A22", yellow: "#FFC531", red: "#E23A3A", blue: "#2E6BD9", green: "#3B9C6B", mute: "#7C7468",
  skin: "#E9B98F", skinSh: "#C98F67", hair: "#1E1A1A", navy: "#23305A", falu: "#9E2B25", brick: "#A4553A", brickD: "#7E3D29", grass: "#7DA84F", grassD: "#5D8A3A",
  sky: "#9CC9E8", sky2: "#E8F2F4", wood: "#8A5A3B", woodD: "#653F27", cream: "#FFF7E6",
};
export const F = { display: "Anton, sans-serif", body: "Montserrat, sans-serif" };

const P = (pts: [number, number][]) => "M" + pts.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" L");

// ---------- side-view runner, origin at the hip, facing right ----------
export const Runner: React.FC<{
  t: number; x: number; y: number; s?: number; speed?: number; phase?: number; old?: boolean; bib?: string;
  shirt?: string; shorts?: string; skin?: string; hairC?: string; tired?: number; flag?: boolean;
}> = ({ t, x, y, s = 1, speed = 9, phase = 0, old, bib, shirt = "#FAFAF5", shorts = C.navy, skin = C.skin, hairC = C.hair, tired = 0, flag = true }) => {
  const ph = t * speed + phase;
  const lean = old ? 6 : 16;
  const leg = (o: number) => {
    const p = ph + o;
    const a = Math.sin(p) * 0.75;
    const b = Math.max(0, -Math.cos(p)) * 1.3 + 0.15;
    const k: [number, number] = [Math.sin(a) * 64, Math.cos(a) * 64];
    const f: [number, number] = [k[0] + Math.sin(a - b) * 62, k[1] + Math.cos(a - b) * 62];
    return { k, f, ang: a - b };
  };
  const arm = (o: number) => {
    const p = ph + o;
    const ua = -Math.sin(p) * 0.85;
    const sh: [number, number] = [lean * 0.9, -112];
    const e: [number, number] = [sh[0] + Math.sin(ua) * 46, sh[1] + Math.cos(ua) * 46];
    const h: [number, number] = [e[0] + Math.sin(ua + 1.5) * 42, e[1] + Math.cos(ua + 1.5) * 42];
    return { sh, e, h };
  };
  const bob = Math.abs(Math.cos(ph)) * -7;
  const back = leg(Math.PI), front = leg(0);
  const aBack = arm(0), aFront = arm(Math.PI);
  const shoe = (l: ReturnType<typeof leg>, c: string) => (
    <g transform={`translate(${l.f[0]} ${l.f[1]}) rotate(${(-l.ang * 180) / Math.PI})`}>
      <path d="M-8 -6 L22 -6 Q30 -2 28 6 L-10 6 Z" fill={c} />
      <rect x={-10} y={4} width={40} height={4} rx={2} fill="#EDE6D6" />
    </g>
  );
  const limb = (pts: [number, number][], w: number, c: string) => <path d={P(pts)} stroke={c} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
  const hx = lean + 8, hy = -152 + tired * 6;
  return (
    <g transform={`translate(${x} ${y + bob}) scale(${s})`}>
      {/* ground shadow */}
      <ellipse cx={10} cy={128 - bob} rx={54} ry={9} fill="#000" opacity={0.14} />
      {/* back limbs, darker */}
      {limb([aBack.sh, aBack.e, aBack.h], 15, C.skinSh)}
      {limb([[0, 0], back.k, back.f], 19, C.skinSh)}
      {shoe(back, "#2A2222")}
      {/* shorts */}
      <path d={`M-22 -16 L26 -16 L32 22 L6 26 L2 12 L-4 26 L-26 22 Z`} fill={shorts} />
      {/* torso / singlet */}
      <path d={`M-20 -10 Q-22 -70 ${lean - 22} -116 L${lean + 22} -118 Q${lean + 30} -60 24 -10 Z`} fill={old ? "#C9B79C" : shirt} stroke="#00000022" strokeWidth={2} />
      {old && <path d={`M${lean - 6} -116 L${lean + 4} -80 L${lean + 12} -116`} fill="#8E2B2B" />}
      {!old && flag && <circle cx={lean * 0.5 + 4} cy={-80} r={12} fill={C.red} />}
      {bib && (
        <g transform={`translate(${lean * 0.4 - 2} -58) rotate(-4)`}>
          <rect x={-22} y={-16} width={44} height={30} rx={3} fill="#fff" stroke="#00000044" strokeWidth={2} />
          <text x={0} y={7} textAnchor="middle" fontFamily={F.display} fontSize={20} fill={C.ink}>{bib}</text>
        </g>
      )}
      {/* neck + head */}
      {limb([[lean, -118], [hx - 2, hy + 22]], 16, skin)}
      <circle cx={hx} cy={hy} r={28} fill={skin} />
      {old ? (
        <>
          <path d={`M${hx - 28} ${hy - 2} Q${hx - 20} ${hy - 34} ${hx + 6} ${hy - 30} Q${hx - 6} ${hy - 22} ${hx - 22} ${hy + 6} Z`} fill="#EDEDED" />
          <circle cx={hx + 15} cy={hy - 4} r={8} fill="none" stroke={C.ink} strokeWidth={3} />
          <path d={`M${hx + 12} ${hy + 12} q8 3 14 -1`} stroke="#EDEDED" strokeWidth={5} fill="none" strokeLinecap="round" />
        </>
      ) : (
        <path d={`M${hx - 29} ${hy + 4} Q${hx - 30} ${hy - 32} ${hx + 2} ${hy - 30} Q${hx + 24} ${hy - 30} ${hx + 26} ${hy - 12} Q${hx + 6} ${hy - 18} ${hx - 14} ${hy - 4} Q${hx - 18} ${hy + 8} ${hx - 29} ${hy + 4} Z`} fill={hairC} />
      )}
      <circle cx={hx - 8} cy={hy + 2} r={6} fill={C.skinSh} />
      <circle cx={hx + 15} cy={hy - 4} r={3.5} fill={C.ink} />
      <path d={`M${hx + 26} ${hy - 2} l6 8 l-6 2`} fill={skin} />
      <path d={`M${hx + 12} ${hy + 14} q6 ${tired ? -3 : 3} 12 0`} stroke={C.ink} strokeWidth={3} fill="none" strokeLinecap="round" />
      {tired > 0 && <path d={`M${hx - 18} ${hy - 30} q-6 12 0 16 q6 -4 0 -16`} fill="#7FC3F0" opacity={tired} />}
      {/* front limbs */}
      {limb([[0, 0], front.k, front.f], 19, skin)}
      {shoe(front, "#3A2E2E")}
      {limb([aFront.sh, aFront.e, aFront.h], 15, skin)}
      <circle cx={aFront.h[0]} cy={aFront.h[1]} r={9} fill={skin} />
    </g>
  );
};

// ---------- front-view person (standing) ----------
export type PersonKind = "man" | "woman" | "kid" | "old" | "oldwoman";
export const Person: React.FC<{
  x: number; y: number; s?: number; kind?: PersonKind; top?: string; bottom?: string; skin?: string; hairC?: string; wave?: number; t?: number; smile?: boolean; mustache?: boolean; holding?: React.ReactNode;
}> = ({ x, y, s = 1, kind = "man", top = C.blue, bottom = C.navy, skin = C.skin, hairC = C.hair, wave = 0, t = 0, smile = true, mustache, holding }) => {
  const kid = kind === "kid";
  const fem = kind === "woman" || kind === "oldwoman";
  const old = kind === "old" || kind === "oldwoman";
  const H = kid ? 0.68 : 1;
  const hair = old ? "#E4E1DA" : hairC;
  const wv = Math.sin(t * 8) * 0.4 * wave;
  return (
    <g transform={`translate(${x} ${y}) scale(${s * H})`}>
      <ellipse cx={0} cy={2} rx={58} ry={10} fill="#000" opacity={0.12} />
      {/* legs */}
      {!fem && (
        <>
          <rect x={-30} y={-130} width={26} height={126} rx={10} fill={bottom} />
          <rect x={4} y={-130} width={26} height={126} rx={10} fill={bottom} />
        </>
      )}
      {fem && (
        <>
          <rect x={-22} y={-60} width={16} height={58} rx={8} fill={skin} />
          <rect x={6} y={-60} width={16} height={58} rx={8} fill={skin} />
        </>
      )}
      <ellipse cx={-18} cy={-4} rx={20} ry={9} fill="#2A2222" />
      <ellipse cx={18} cy={-4} rx={20} ry={9} fill="#2A2222" />
      {/* body */}
      {fem ? (
        <path d="M-34 -230 Q-40 -150 -62 -58 L62 -58 Q40 -150 34 -230 Z" fill={top} />
      ) : (
        <path d="M-40 -232 Q-46 -180 -38 -124 L38 -124 Q46 -180 40 -232 Z" fill={top} />
      )}
      {fem && <path d="M-36 -130 L36 -130 L40 -112 L-40 -112 Z" fill="#ffffff55" />}
      {!fem && <path d="M-8 -232 L0 -205 L8 -232 Z" fill="#fff" />}
      {/* arms */}
      <path d={`M-40 -222 Q-60 -170 -54 -122`} stroke={top} strokeWidth={22} fill="none" strokeLinecap="round" />
      <circle cx={-54} cy={-118} r={11} fill={skin} />
      <g transform={`rotate(${wave ? -150 + wv * 30 : 0} 40 -220)`}>
        <path d={`M40 -222 Q60 -170 54 -122`} stroke={top} strokeWidth={22} fill="none" strokeLinecap="round" />
        <circle cx={54} cy={-118} r={11} fill={skin} />
        {holding && <g transform="translate(54 -118)">{holding}</g>}
      </g>
      {/* head */}
      <rect x={-12} y={-252} width={24} height={26} fill={C.skinSh} />
      {fem && <path d="M-44 -290 Q-50 -220 -30 -214 L30 -214 Q50 -220 44 -290 Z" fill={hair} />}
      <circle cx={0} cy={-290} r={44} fill={skin} />
      <circle cx={-44} cy={-286} r={9} fill={skin} />
      <circle cx={44} cy={-286} r={9} fill={skin} />
      {kind === "oldwoman" ? (
        <>
          <path d="M-46 -292 Q-44 -340 0 -338 Q44 -340 46 -292 Q24 -316 0 -314 Q-24 -316 -46 -292Z" fill={hair} />
          <circle cx={0} cy={-338} r={20} fill={hair} />
        </>
      ) : fem ? (
        <path d="M-46 -288 Q-44 -340 0 -338 Q44 -340 46 -288 Q20 -322 -10 -312 Q-30 -306 -46 -288Z" fill={hair} />
      ) : old ? (
        <path d="M-46 -282 Q-48 -310 -36 -318 Q-30 -300 -42 -280Z M46 -282 Q48 -310 36 -318 Q30 -300 42 -280Z" fill={hair} />
      ) : (
        <path d="M-45 -290 Q-46 -338 0 -336 Q46 -338 45 -290 Q40 -312 18 -316 Q-10 -306 -45 -290Z" fill={hair} />
      )}
      <circle cx={-16} cy={-292} r={5} fill={C.ink} />
      <circle cx={16} cy={-292} r={5} fill={C.ink} />
      {old && (
        <g stroke={C.ink} strokeWidth={3.5} fill="none">
          <circle cx={-16} cy={-292} r={12} />
          <circle cx={16} cy={-292} r={12} />
          <path d="M-4 -292 L4 -292" />
        </g>
      )}
      <circle cx={-26} cy={-272} r={8} fill={C.red} opacity={0.25} />
      <circle cx={26} cy={-272} r={8} fill={C.red} opacity={0.25} />
      {mustache && <path d="M-18 -266 Q0 -276 18 -266 Q0 -262 -18 -266Z" fill={old ? hair : "#5A3A22"} />}
      <path d={smile ? "M-12 -262 Q0 -250 12 -262" : "M-10 -258 L10 -258"} stroke={C.ink} strokeWidth={4} fill="none" strokeLinecap="round" />
    </g>
  );
};

// ---------- scenery ----------
export const Cloud: React.FC<{ x: number; y: number; s?: number; o?: number }> = ({ x, y, s = 1, o = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
    <ellipse cx={0} cy={20} rx={120} ry={34} fill="#fff" />
    <circle cx={-50} cy={0} r={44} fill="#fff" />
    <circle cx={10} cy={-20} r={58} fill="#fff" />
    <circle cx={70} cy={6} r={38} fill="#fff" />
    <ellipse cx={0} cy={44} rx={110} ry={10} fill="#00000010" />
  </g>
);

export const Pine: React.FC<{ x: number; y: number; s?: number; c?: string; t?: number }> = ({ x, y, s = 1, c = "#3E6B3A", t = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s}) skewX(${Math.sin(t * 1.4 + x * 0.01) * 3})`}>
    <rect x={-8} y={-30} width={16} height={34} fill={C.woodD} />
    <path d="M0 -230 L-60 -110 L60 -110Z" fill={c} />
    <path d="M0 -180 L-76 -60 L76 -60Z" fill={c} />
    <path d="M0 -130 L-92 -24 L92 -24Z" fill={c} />
    <path d="M0 -230 L-60 -110 L0 -110Z M0 -180 L-76 -60 L0 -60Z M0 -130 L-92 -24 L0 -24Z" fill="#00000018" />
  </g>
);

export const Birch: React.FC<{ x: number; y: number; s?: number; t?: number }> = ({ x, y, s = 1, t = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s}) skewX(${Math.sin(t * 1.2 + x * 0.02) * 4})`}>
    <rect x={-10} y={-200} width={20} height={204} fill="#F2EEE6" />
    {[-180, -140, -96, -60, -24].map((yy, i) => <rect key={i} x={i % 2 ? -10 : -2} y={yy} width={12} height={5} fill="#333" />)}
    <circle cx={-40} cy={-220} r={58} fill="#8DBA5A" />
    <circle cx={40} cy={-230} r={62} fill="#7DAE4D" />
    <circle cx={0} cy={-280} r={64} fill="#94C463" />
  </g>
);

export const Flag: React.FC<{ x: number; y: number; t: number; colors: string[]; kind?: "h" | "v" | "cross" | "disc"; ph?: number }> = ({ x, y, t, colors, kind = "h", ph = 0 }) => {
  const w = 120, h = 78;
  const wave = (u: number) => Math.sin(t * 5 + u * 5 + ph) * 6 * u;
  const pts = (fn: (u: number) => number) => Array.from({ length: 11 }, (_, i) => i / 10).map((u) => `${u * w},${fn(u) + wave(u)}`);
  const clip = `M${pts(() => 0).join(" L")} L${pts(() => h).reverse().join(" L")} Z`;
  const id = `fl${x}${y}`;
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect x={-5} y={-10} width={8} height={300} fill="#6B6B6B" />
      <circle cx={-1} cy={-12} r={8} fill={C.yellow} />
      <clipPath id={id}><path d={clip} /></clipPath>
      <g clipPath={`url(#${id})`}>
        <rect x={0} y={-20} width={w} height={h + 40} fill={colors[0]} />
        {kind === "h" && colors.slice(1).map((c, i) => <rect key={i} x={0} y={-20 + ((i + 1) * (h + 40)) / colors.length} width={w} height={h + 40} fill={c} />)}
        {kind === "v" && colors.slice(1).map((c, i) => <rect key={i} x={((i + 1) * w) / colors.length} y={-20} width={w} height={h + 40} fill={c} />)}
        {kind === "cross" && (
          <>
            <rect x={34} y={-20} width={18} height={h + 40} fill={colors[1]} />
            <rect x={0} y={30} width={w} height={18} fill={colors[1]} />
          </>
        )}
        {kind === "disc" && <circle cx={w / 2} cy={h / 2 + wave(0.5)} r={20} fill={colors[1]} />}
      </g>
    </g>
  );
};

/** rows of spectators: heads + shoulders with a little bounce */
export const Crowd: React.FC<{ x: number; y: number; w: number; rows: number; t: number; seed: string; gap?: number; s?: number; cheer?: number }> = ({ x, y, w, rows, t, seed, gap = 46, s = 1, cheer = 0 }) => {
  const shirts = ["#C0392B", "#2E6BD9", "#E9C46A", "#3B9C6B", "#F4F1EA", "#6C4F8C", "#D97E3A", "#1C1A22"];
  const hairs = ["#1E1A1A", "#5A3A22", "#B8873B", "#D9C9A0", "#3A2A1A"];
  const hats = [null, null, "#1C1A22", "#F4F1EA", null, "#8B5A2B"];
  const out: React.ReactNode[] = [];
  for (let r = 0; r < rows; r++) {
    const n = Math.floor(w / gap);
    for (let i = 0; i < n; i++) {
      const k = `${seed}${r}-${i}`;
      const px = x + i * gap + (r % 2) * (gap / 2) + (random(k) - 0.5) * 10;
      const py = y + r * gap * 0.9 - (cheer ? Math.abs(Math.sin(t * 9 + random(k + "p") * 6)) * 10 * cheer : Math.sin(t * 2 + random(k + "p") * 6) * 1.5);
      const sh = shirts[Math.floor(random(k + "s") * shirts.length)];
      const hc = hairs[Math.floor(random(k + "h") * hairs.length)];
      const hat = hats[Math.floor(random(k + "t") * hats.length)];
      const arms = cheer > 0 && random(k + "a") > 0.55;
      out.push(
        <g key={k} transform={`translate(${px} ${py}) scale(${s})`}>
          {arms && <path d="M-16 4 L-24 -34 M16 4 L24 -34" stroke={C.skin} strokeWidth={7} strokeLinecap="round" />}
          <path d="M-22 30 Q-22 2 0 2 Q22 2 22 30Z" fill={sh} />
          <circle cx={0} cy={-10} r={13} fill={C.skin} />
          {hat ? <path d="M-18 -14 L18 -14 L12 -30 L-12 -30Z M-22 -14 L22 -14" stroke={hat} strokeWidth={4} fill={hat} /> : <path d="M-13 -12 Q-13 -26 0 -26 Q13 -26 13 -12 Q6 -18 -13 -12Z" fill={hc} />}
        </g>,
      );
    }
  }
  return <g>{out}</g>;
};

export const Sun: React.FC<{ x: number; y: number; r: number; t: number; c?: string; rays?: string }> = ({ x, y, r, t, c = "#FFB938", rays = "#FFD978" }) => (
  <g transform={`translate(${x} ${y})`}>
    <g transform={`rotate(${t * 10})`}>
      {Array.from({ length: 16 }).map((_, i) => (
        <path key={i} d={`M-${r * 0.16} -${r * 1.15} L0 -${r * 1.75} L${r * 0.16} -${r * 1.15}Z`} fill={rays} transform={`rotate(${i * 22.5})`} />
      ))}
    </g>
    <circle r={r * 1.1} fill={c} opacity={0.35} />
    <circle r={r} fill={c} />
    <circle cx={-r * 0.3} cy={-r * 0.3} r={r * 0.45} fill="#fff" opacity={0.25} />
  </g>
);

export const Defs: React.FC = () => (
  <defs>
    <linearGradient id="skyDay" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#7DB6E0" />
      <stop offset="1" stopColor="#EAF2EE" />
    </linearGradient>
    <linearGradient id="skyHot" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#F59E3D" />
      <stop offset="1" stopColor="#FCE6A4" />
    </linearGradient>
    <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stopColor="#F4F4F4" />
      <stop offset="0.5" stopColor="#9A9A9A" />
      <stop offset="1" stopColor="#DADADA" />
    </linearGradient>
    <pattern id="bricks" width="60" height="30" patternUnits="userSpaceOnUse">
      <rect width="60" height="30" fill={C.brick} />
      <path d="M0 15 H60 M0 30 H60 M30 0 V15 M0 15 V30 M60 15 V30" stroke={C.brickD} strokeWidth="3" />
    </pattern>
    <pattern id="wallpaper" width="90" height="90" patternUnits="userSpaceOnUse">
      <rect width="90" height="90" fill="#E7D7B6" />
      <path d="M45 10 q10 15 0 30 q-10 -15 0 -30 M0 55 q10 15 0 30 M90 55 q-10 15 0 30" fill="#CDB48A" />
      <circle cx="45" cy="70" r="5" fill="#C27A5A" />
      <circle cx="0" cy="25" r="5" fill="#C27A5A" />
      <circle cx="90" cy="25" r="5" fill="#C27A5A" />
    </pattern>
    <pattern id="planks" width="140" height="40" patternUnits="userSpaceOnUse">
      <rect width="140" height="40" fill="#A8744B" />
      <path d="M0 40 H140 M70 0 V40" stroke="#875A37" strokeWidth="3" />
    </pattern>
    <pattern id="cork" width="24" height="24" patternUnits="userSpaceOnUse">
      <rect width="24" height="24" fill="#C49A6C" />
      <circle cx="6" cy="7" r="2" fill="#A97E52" />
      <circle cx="17" cy="15" r="2.5" fill="#D8B386" />
      <circle cx="10" cy="20" r="1.5" fill="#9C7046" />
    </pattern>
    <pattern id="halftone" width="14" height="14" patternUnits="userSpaceOnUse">
      <circle cx="7" cy="7" r="2.2" fill="#000" opacity="0.12" />
    </pattern>
    <pattern id="sunburst" width="1080" height="1920" patternUnits="userSpaceOnUse">
      {Array.from({ length: 24 }).map((_, i) => (
        <path key={i} d="M540 880 L-1600 -200 L-1600 400Z" fill="#000" opacity="0.06" transform={`rotate(${i * 15} 540 880)`} />
      ))}
    </pattern>
  </defs>
);

/** a small flock crossing the sky */
export const Birds: React.FC<{ t: number; y: number; n?: number; speed?: number; seed?: string; c?: string }> = ({ t, y, n = 4, speed = 70, seed = "b", c = "#2B2B33" }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const x = ((t * speed + random(seed + i) * 1400) % 1400) - 160;
      const yy = y + random(seed + "y" + i) * 160 + Math.sin(t * 2 + i) * 10;
      const f = Math.sin(t * 12 + i * 2) * 12;
      return <path key={i} d={`M${x - 22} ${yy - f} Q${x - 10} ${yy - 8} ${x} ${yy} Q${x + 10} ${yy - 8} ${x + 22} ${yy - f}`} stroke={c} strokeWidth={5} fill="none" strokeLinecap="round" />;
    })}
  </g>
);

/** floating dust / sparkle motes, drifting up with a little wobble */
export const Motes: React.FC<{ t: number; n?: number; c?: string; o?: number; seed?: string }> = ({ t, n = 26, c = "#fff", o = 0.5, seed = "m" }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const sp = 20 + random(seed + "s" + i) * 50;
      const x = random(seed + "x" + i) * 1080 + Math.sin(t * 0.8 + i) * 30;
      const y = 1920 - ((t * sp + random(seed + "y" + i) * 1920) % 1920);
      const r = 2 + random(seed + "r" + i) * 5;
      return <circle key={i} cx={x} cy={y} r={r} fill={c} opacity={o * (0.4 + 0.6 * Math.abs(Math.sin(t * 1.5 + i)))} />;
    })}
  </g>
);
