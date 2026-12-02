import React from "react";
import { random } from "remotion";
import { CAP, INK, Sh, UI, back, clamp, ease, ell, poly, ramp, rr, useLook } from "../nextdoor/kit";
import { MomHead } from "../nextdoor/chars";

/** Phone body standing upright (same geometry as Part 1's call screen): screen x 166..914, y 326..1874. */
export const PhoneFrame: React.FC<{ id: string; children: React.ReactNode; bg?: string }> = ({ id, children, bg = "#0b0b10" }) => {
  const film = useLook() === "film";
  return (
    <g>
      <Sh d={rr(140, 300, 800, 1600, 100)} fill="#16171d" k={0.6} />
      <path d={rr(152, 312, 776, 1576, 92)} fill="none" stroke="#3a3c46" strokeWidth={4} />
      {/* side buttons */}
      <Sh d={rr(126, 620, 16, 110, 6)} fill="#22232a" k={0} sw={4} />
      <Sh d={rr(126, 760, 16, 110, 6)} fill="#22232a" k={0} sw={4} />
      <Sh d={rr(938, 700, 16, 170, 6)} fill="#22232a" k={0} sw={4} />
      <clipPath id={`${id}-c`}>
        <path d={rr(166, 326, 748, 1548, 80)} />
      </clipPath>
      <g clipPath={`url(#${id}-c)`}>
        <rect x={166} y={326} width={748} height={1548} fill={bg} />
        {children}
        <rect x={470} y={346} width={140} height={44} rx={22} fill="#000" />
        {film && <path d="M 166 326 L 914 326 L 914 600 L 166 1150 Z" fill="#fff" opacity={0.05} />}
      </g>
    </g>
  );
};

const Avatar: React.FC<{ r: number }> = ({ r }) => (
  <g>
    <clipPath id={`av${r}`}>
      <circle r={r} />
    </clipPath>
    <g clipPath={`url(#av${r})`}>
      <circle r={r} fill="#a9c6d8" />
      <g transform={`translate(0 ${r * 0.24}) scale(${r / 178})`}>
        <MomHead />
      </g>
    </g>
  </g>
);

/** Lock screen with notifications that drop in. */
export const LockScreen: React.FC<{ t: number; clock: string; date: string; notes: { at: number; icon: "call" | "vm" | "msg"; title: string; body: string; when: string }[] }> = ({
  t,
  clock,
  date,
  notes,
}) => (
  <g>
    <defs>
      <linearGradient id="wall" x1={0} y1={0} x2={0.4} y2={1}>
        <stop offset="0" stopColor="#1b2a4a" />
        <stop offset="0.6" stopColor="#0d1020" />
        <stop offset="1" stopColor="#07070c" />
      </linearGradient>
    </defs>
    <rect x={166} y={326} width={748} height={1548} fill="url(#wall)" />
    {/* wallpaper: faint mountains under stars */}
    <path d="M 166 1500 L 330 1330 L 430 1420 L 600 1220 L 760 1400 L 914 1300 V 1874 H 166 Z" fill="#0a0d18" opacity={0.9} />
    {[...Array(22)].map((_, i) => (
      <circle key={i} cx={180 + random(`ls${i}`) * 720} cy={420 + random(`lt${i}`) * 700} r={1.5 + random(`lr${i}`) * 2} fill="#fff" opacity={0.35} />
    ))}
    <text x={540} y={500} textAnchor="middle" fill="#e6e8f0" fontFamily={UI} fontWeight={600} fontSize={36}>
      {date}
    </text>
    <text x={540} y={680} textAnchor="middle" fill="#f4f5fa" fontFamily={UI} fontWeight={700} fontSize={190} letterSpacing={-4}>
      {clock}
    </text>
    {notes
      .filter((n) => t >= n.at)
      .map((n, i, arr) => {
        const p = back(ramp(t, n.at, n.at + 0.35));
        const y = 880 + (arr.length - 1 - i) * 190;
        return (
          <g key={n.title} transform={`translate(0 ${(1 - clamp(p)) * -60})`} opacity={clamp(p * 2)}>
            <path d={rr(196, y, 688, 166, 40)} fill="#2a2c36" opacity={0.86} />
            <path d={rr(196, y, 688, 166, 40)} fill="none" stroke="#fff" strokeOpacity={0.06} strokeWidth={2} />
            <rect x={226} y={y + 34} width={96} height={96} rx={24} fill={n.icon === "msg" ? "#34c759" : n.icon === "vm" ? "#3a3d48" : "#34c759"} />
            {n.icon === "vm" ? (
              <g stroke="#fff" strokeWidth={8} fill="none">
                <circle cx={254} cy={y + 86} r={16} />
                <circle cx={294} cy={y + 86} r={16} />
                <path d={`M 254 ${y + 102} H 294`} />
              </g>
            ) : n.icon === "call" ? (
              <path d={`M 248 ${y + 70} q 26 -22 52 0 l -4 12 l -13 -4 l -1 -9 q -16 -5 -16 0 l -1 9 l -13 4 z`} fill="#fff" transform={`rotate(135 274 ${y + 82})`} />
            ) : (
              <path d={`M 244 ${y + 60} h 60 a 10 10 0 0 1 10 10 v 30 a 10 10 0 0 1 -10 10 h -34 l -18 14 v -14 h -8 a 10 10 0 0 1 -10 -10 v -30 a 10 10 0 0 1 10 -10 z`} fill="#fff" />
            )}
            <text x={350} y={y + 72} fill="#fff" fontFamily={UI} fontWeight={700} fontSize={36}>
              {n.title}
            </text>
            <text x={350} y={y + 120} fill="#d4d6de" fontFamily={UI} fontWeight={500} fontSize={34}>
              {n.body}
            </text>
            <text x={856} y={y + 70} textAnchor="end" fill="#9a9ca6" fontFamily={UI} fontWeight={500} fontSize={26}>
              {n.when}
            </text>
          </g>
        );
      })}
    <rect x={440} y={1832} width={200} height={10} rx={5} fill="#fff" opacity={0.7} />
  </g>
);

export type Word = { text: string; start: number; end: number; line: string };

/** Voicemail player: Mom's entry, waveform with progress, live transcript of the lines being heard. */
export const Voicemail: React.FC<{ t: number; playAt: number; len: number; words: Word[]; pressed: boolean }> = ({ t, playAt, len, words, pressed }) => {
  const prog = clamp((t - playAt) / len);
  const sec = Math.floor(prog * len);
  const bars = 46;
  // transcript: words already spoken, wrapped
  const said = words.filter((w) => t >= w.start).map((w) => w.text);
  const lines: string[] = [];
  let cur = "";
  for (const w of said) {
    if (cur && (cur + " " + w).length > 24) {
      lines.push(cur);
      cur = w;
    } else cur = cur ? cur + " " + w : w;
  }
  if (cur) lines.push(cur);
  return (
    <g>
      <rect x={166} y={326} width={748} height={1548} fill="#0b0b10" />
      <text x={250} y={426} fill="#fff" fontFamily={UI} fontWeight={600} fontSize={32}>
        6:41
      </text>
      <text x={210} y={540} fill="#fff" fontFamily={UI} fontWeight={700} fontSize={64}>
        Voicemail
      </text>
      <path d="M 196 580 H 884" stroke="#24242a" strokeWidth={2} />
      <g transform="translate(270 680)">
        <Avatar r={64} />
      </g>
      <text x={360} y={668} fill="#fff" fontFamily={UI} fontWeight={700} fontSize={46}>
        Mom
      </text>
      <text x={360} y={716} fill="#8e8e96" fontFamily={UI} fontWeight={500} fontSize={28}>
        mobile · Today, 6:40 PM
      </text>
      <circle cx={858} cy={660} r={10} fill="#2f7cf6" opacity={prog > 0 ? 0 : 1} />
      {/* waveform */}
      {[...Array(bars)].map((_, i) => {
        const x = 210 + i * 14.4;
        const h = 14 + 70 * Math.abs(Math.sin(i * 1.7) * Math.sin(i * 0.43 + 1)) * (0.55 + 0.45 * random(`wb${i}`));
        const live = prog > i / bars;
        const bounce = live && prog < 1 && Math.abs(prog * bars - i) < 3 ? 1 + 0.25 * Math.sin(t * 30 + i) : 1;
        return <rect key={i} x={x} y={880 - (h * bounce) / 2} width={8} height={h * bounce} rx={4} fill={live ? "#2f7cf6" : "#3a3a44"} />;
      })}
      <text x={210} y={980} fill="#8e8e96" fontFamily={UI} fontWeight={500} fontSize={28}>
        0:{String(sec).padStart(2, "0")}
      </text>
      <text x={870} y={980} textAnchor="end" fill="#8e8e96" fontFamily={UI} fontWeight={500} fontSize={28}>
        -0:{String(Math.max(0, Math.ceil(len) - sec)).padStart(2, "0")}
      </text>
      {/* controls */}
      <g transform={`translate(540 1100) scale(${pressed && t < playAt + 0.25 ? 0.9 : 1})`}>
        <circle r={72} fill={prog > 0 ? "#1d1d24" : "#2f7cf6"} />
        {prog > 0 && prog < 1 ? (
          <g fill="#fff">
            <rect x={-24} y={-30} width={16} height={60} rx={4} />
            <rect x={8} y={-30} width={16} height={60} rx={4} />
          </g>
        ) : (
          <path d="M -20 -34 L 34 0 L -20 34 Z" fill="#fff" />
        )}
      </g>
      <text x={290} y={1112} textAnchor="middle" fill="#8e8e96" fontFamily={UI} fontWeight={600} fontSize={30}>
        Speaker
      </text>
      <text x={790} y={1112} textAnchor="middle" fill="#ff453a" fontFamily={UI} fontWeight={600} fontSize={30}>
        Delete
      </text>
      {/* transcript */}
      <path d={rr(196, 1220, 688, 470, 34)} fill="#1a1a20" />
      <text x={232} y={1286} fill="#8e8e96" fontFamily={UI} fontWeight={600} fontSize={26} letterSpacing={2}>
        TRANSCRIPT
      </text>
      {lines.map((l, i) => (
        <text key={i} x={232} y={1366 + i * 64} fill="#f2f2f6" fontFamily={UI} fontWeight={500} fontSize={44}>
          {l}
        </text>
      ))}
    </g>
  );
};

/** A thumb coming in from the bottom right; tip at (x, y). */
export const Thumb: React.FC<{ x: number; y: number; press?: number }> = ({ x, y, press = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(-28) scale(${1 - 0.04 * press})`}>
    <Sh d="M -62 10 C -66 -60 -30 -96 0 -96 C 30 -96 66 -60 62 10 L 80 700 L -80 700 Z" fill="#f1c29a" light="l" />
    <Sh d="M -36 -40 C -36 -76 -14 -84 0 -84 C 14 -84 36 -76 36 -40 C 36 -6 18 2 0 2 C -18 2 -36 -6 -36 -40 Z" fill="#f6d4b4" k={0.3} sw={4} />
  </g>
);

/** Incoming message banner over the top of the screen (screen y starts at 496 in the Messages phone). */
export const Banner: React.FC<{ t: number; at: number; title: string; body: string; y?: number }> = ({ t, at, title, body, y = 520 }) => {
  if (t < at) return null;
  const p = back(ramp(t, at, at + 0.4));
  return (
    <g transform={`translate(0 ${(1 - clamp(p)) * -240})`}>
      <path d={rr(186, y, 708, 170, 44)} fill="#2a2c36" />
      <path d={rr(186, y, 708, 170, 44)} fill="none" stroke="#fff" strokeOpacity={0.08} strokeWidth={2} />
      <g transform={`translate(270 ${y + 85})`}>
        <Avatar r={52} />
      </g>
      <text x={346} y={y + 74} fill="#fff" fontFamily={UI} fontWeight={700} fontSize={38}>
        {title}
      </text>
      <text x={346} y={y + 124} fill="#d4d6de" fontFamily={UI} fontWeight={500} fontSize={34}>
        {body}
      </text>
      <text x={860} y={y + 70} textAnchor="end" fill="#9a9ca6" fontFamily={UI} fontWeight={500} fontSize={26}>
        now
      </text>
    </g>
  );
};

/** Rain streaks, world coordinates. */
export const Rain: React.FC<{ t: number; n?: number; o?: number }> = ({ t, n = 90, o = 0.45 }) => (
  <g stroke="#c8d6ff" strokeLinecap="round" opacity={o}>
    {[...Array(n)].map((_, i) => {
      const sp = 1700 + random(`rs${i}`) * 900;
      const x0 = -300 + random(`rx${i}`) * 1700;
      const y = ((random(`ry${i}`) * 2600 + t * sp) % 2600) - 400;
      const len = 40 + random(`rl${i}`) * 60;
      return <path key={i} d={`M ${x0 + y * 0.12} ${y} l ${len * 0.12} ${len}`} strokeWidth={2 + random(`rw${i}`) * 2} />;
    })}
  </g>
);

/** Engraved text: dark cut with a light lower edge, so it reads as carved into stone. */
export const Carved: React.FC<{ x: number; y: number; size: number; text: string; font?: string; weight?: number; ls?: number }> = ({ x, y, size, text, font = "Georgia, 'Times New Roman', serif", weight = 700, ls = 4 }) => (
  <g fontFamily={font} fontWeight={weight} fontSize={size} textAnchor="middle" letterSpacing={ls}>
    <text x={x} y={y + 3} fill="#d9d6cf" opacity={0.35}>
      {text}
    </text>
    <text x={x} y={y} fill="#3d3c40">
      {text}
    </text>
  </g>
);

/** Granite headstone with moss and chips. Centre bottom at (0, 0). */
export const Headstone: React.FC = () => (
  <g>
    <Sh d="M -330 0 L -330 -620 C -330 -820 330 -820 330 -620 L 330 0 Z" fill="#8a8a90" light="tl" />
    <path d="M -300 -40 L -300 -610 C -300 -780 300 -780 300 -610 L 300 -40 Z" fill="none" stroke="#6c6c74" strokeWidth={6} />
    {/* speckle */}
    {[...Array(120)].map((_, i) => (
      <circle key={i} cx={-310 + random(`gx${i}`) * 620} cy={-30 - random(`gy${i}`) * 700} r={1.5 + random(`gr${i}`) * 3} fill={random(`gc${i}`) > 0.5 ? "#a2a2a8" : "#6a6a72"} opacity={0.6} />
    ))}
    {/* moss at the base and a chipped corner */}
    <path d="M -330 0 Q -300 -70 -240 -40 Q -200 -90 -150 -30 Q -120 -60 -80 0 Z" fill="#4d6a3a" stroke={INK} strokeWidth={4} />
    <path d="M 330 0 Q 300 -50 250 -26 Q 220 -60 190 0 Z" fill="#4d6a3a" stroke={INK} strokeWidth={4} />
    <path d="M 270 -760 L 330 -700 L 330 -650 L 300 -690 Z" fill="#6c6c74" />
    <Carved x={0} y={-520} size={74} text="MARGARET" />
    <Carved x={0} y={-430} size={74} text="COLE" />
    <Carved x={0} y={-340} size={44} text="1971 — 2022" ls={6} />
    <Carved x={0} y={-230} size={46} text="Beloved Mom" font="'Reenie Beanie', cursive" weight={400} ls={1} />
    <path d="M -60 -290 H 60" stroke="#3d3c40" strokeWidth={4} opacity={0.6} />
  </g>
);

/** Yellow police tape across a band from (x1, y1) to (x2, y2). */
export const Tape: React.FC<{ x1: number; y1: number; x2: number; y2: number; w?: number; sag?: number; o?: number }> = ({ x1, y1, x2, y2, w = 70, sag = 20, o = 1 }) => {
  const len = Math.hypot(x2 - x1, y2 - y1);
  const ang = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI;
  return (
    <g transform={`translate(${x1} ${y1}) rotate(${ang})`} opacity={o}>
      <path d={`M 0 ${-w / 2} Q ${len / 2} ${-w / 2 + sag} ${len} ${-w / 2} V ${w / 2} Q ${len / 2} ${w / 2 + sag} 0 ${w / 2} Z`} fill="#f2c514" stroke={INK} strokeWidth={4} />
      <clipPath id={`tp${Math.round(x1)}${Math.round(y1)}`}>
        <path d={`M 0 ${-w / 2} Q ${len / 2} ${-w / 2 + sag} ${len} ${-w / 2} V ${w / 2} Q ${len / 2} ${w / 2 + sag} 0 ${w / 2} Z`} />
      </clipPath>
      <g clipPath={`url(#tp${Math.round(x1)}${Math.round(y1)})`}>
        <text y={w * 0.18 + sag * 0.5} fontFamily={CAP} fontWeight={800} fontSize={w * 0.46} fill="#111" letterSpacing={2}>
          {Array(8).fill("POLICE LINE  DO NOT CROSS  ").join("")}
        </text>
      </g>
    </g>
  );
};

/** The narrator's name, a quiet lower-third. */
export const NameCard: React.FC<{ t: number; at: number; out: number }> = ({ t, at, out }) => {
  const k = ease(ramp(t, at, at + 0.5)) * (1 - ease(ramp(t, out, out + 0.4)));
  if (k <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 90, bottom: 330, opacity: k, transform: `translateX(${(1 - k) * -30}px)` }}>
      <div style={{ width: 260 * k, height: 6, background: "#ff3b4e", marginBottom: 18 }} />
      <div style={{ fontFamily: CAP, fontWeight: 800, fontSize: 92, color: "#fff", letterSpacing: 6, textShadow: "0 4px 18px rgba(0,0,0,.8)" }}>ETHAN COLE</div>
      <div style={{ fontFamily: UI, fontWeight: 600, fontSize: 38, color: "#cfd3e0", letterSpacing: 8, marginTop: 6, textShadow: "0 3px 12px rgba(0,0,0,.8)" }}>APARTMENT 4A</div>
    </div>
  );
};

/** Mom's silhouette in a dark doorway: curls and shoulders, barely there. Head at (0, 0). */
export const Silhouette: React.FC<{ o: number }> = ({ o }) => {
  const curls = Array.from({ length: 13 }, (_, i) => {
    const a = Math.PI * (0.95 + (i / 12) * 1.1);
    return [Math.cos(a) * 128, Math.sin(a) * 136 + 20];
  });
  return (
    <g opacity={o} fill="#05040a">
      {/* legs + feet, standing on the floor at y ~1060 */}
      <path d="M -92 760 L -100 1036 Q -104 1060 -150 1062 L -150 1074 L -52 1074 L -50 1040 L -34 760 Z" />
      <path d="M 92 760 L 100 1036 Q 104 1060 150 1062 L 150 1074 L 52 1074 L 50 1040 L 34 760 Z" />
      {/* long dress, arms hanging at her sides */}
      <path d="M -190 300 Q -200 560 -220 840 Q 0 880 220 840 Q 200 560 190 300 Z" />
      <path d="M -200 260 Q -250 480 -240 720 Q -228 760 -204 730 Q -200 500 -160 300 Z" />
      <path d="M 200 260 Q 250 480 240 720 Q 228 760 204 730 Q 200 500 160 300 Z" />
      <path d="M -260 600 Q -250 230 -110 190 Q 0 170 110 190 Q 250 230 260 600 Z" />
      <path d="M -170 120 H 170 V 330 H -170 Z" />
      <path d={ell(0, 10, 104, 122)} />
      {curls.map(([x, y], i) => (
        <path key={i} d={ell(x, y, 44)} />
      ))}
      <path d="M -150 40 Q -170 200 -110 230 H 110 Q 170 200 150 40 Z" />
    </g>
  );
};

export { poly };
