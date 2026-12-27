import React from "react";
import { AbsoluteFill, random } from "remotion";
import timing from "../../public/absurd-01/timing.json";
import { clamp, ease, easeIO, lerp, ramp } from "../blackout/theme";
import { Birch, Birds, C, Cloud, Crowd, Defs, F, Flag, Motes, Person, Pine, Runner, Sun } from "./art";

export const T = timing as unknown as { lines: Record<string, [number, number]>; endCardStart: number; duration: number };
export const L = (id: string) => T.lines[id][0];
export const LE = (id: string) => T.lines[id][1];

// ---------- type helpers ----------
export const Stamp: React.FC<{ t: number; at: number; text: string; x: number; y: number; rot?: number; color?: string; size?: number; solid?: boolean }> = ({ t, at, text, x, y, rot = -12, color = C.red, size = 120, solid }) => {
  if (t < at) return null;
  const k = ease(ramp(t, at, at + 0.12));
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${lerp(2.2, 1, k)})`, opacity: k * 0.93, border: `12px solid ${color}`, borderRadius: 18, padding: "6px 34px", color, background: solid ? C.ink : "transparent", fontFamily: F.display, fontSize: size, letterSpacing: 6, whiteSpace: "nowrap", mixBlendMode: solid ? "normal" : "multiply" }}>
      {text}
    </div>
  );
};

export const Kicker: React.FC<{ t: number; at: number; children: React.ReactNode; y?: number; bg?: string; color?: string; size?: number }> = ({ t, at, children, y = 470, bg = C.ink, color = C.paper, size = 40 }) => {
  const k = ease(ramp(t, at, at + 0.3));
  return (
    <div style={{ position: "absolute", top: y, width: 1080, display: "flex", justifyContent: "center", opacity: k, transform: `translateY(${(1 - k) * 30}px)` }}>
      <div style={{ background: bg, color, fontFamily: F.body, fontWeight: 800, fontSize: size, letterSpacing: 4, padding: "12px 28px", borderRadius: 10, boxShadow: "0 8px 0 rgba(0,0,0,.2)" }}>{children}</div>
    </div>
  );
};

const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
    <Defs />
    {children}
  </svg>
);

// ======================= 1. HOOK =======================
export const SceneHook: React.FC<{ t: number }> = ({ t }) => {
  const years = Math.floor(lerp(0, 54, easeIO(ramp(t, 0.4, 2.6))));
  const sweep = t * 260;
  const shake = t < 2.7 ? Math.sin(t * 60) * 1.2 : 0;
  const k = ease(ramp(t, 0, 0.4));
  return (
    <AbsoluteFill style={{ background: C.yellow }}>
      <Svg>
        <g transform={`rotate(${t * 4} 540 680)`}>
          {Array.from({ length: 24 }).map((_, i) => (
            <path key={i} d="M540 680 L-1400 560 L-1400 800Z" fill="#E8A915" opacity={0.45} transform={`rotate(${i * 15} 540 680)`} />
          ))}
        </g>
        <rect width={1080} height={1920} fill="url(#halftone)" />
        <g transform={`translate(540 700) rotate(${shake}) scale(${lerp(0.7, 0.84, k)})`}>
          {/* motion lines */}
          {[-1, 1].map((d) => [0, 1, 2].map((i) => <path key={`${d}${i}`} d={`M${d * (330 + i * 26)} ${-60 + i * 50} q${d * 20} 30 0 60`} stroke={C.ink} strokeWidth={10} fill="none" strokeLinecap="round" opacity={0.5 + 0.5 * Math.sin(t * 12 + i)} />))}
          {/* crown + side buttons */}
          <rect x={-34} y={-372} width={68} height={50} rx={10} fill="url(#metal)" stroke={C.ink} strokeWidth={8} />
          <rect x={-56} y={-400} width={112} height={36} rx={14} fill="url(#metal)" stroke={C.ink} strokeWidth={8} />
          <rect x={-22} y={-24} width={40} height={36} rx={8} fill="url(#metal)" stroke={C.ink} strokeWidth={8} transform="rotate(-40) translate(0 -330)" />
          <rect x={-22} y={-24} width={40} height={36} rx={8} fill="url(#metal)" stroke={C.ink} strokeWidth={8} transform="rotate(40) translate(0 -330)" />
          {/* case */}
          <circle r={318} fill="url(#metal)" stroke={C.ink} strokeWidth={12} />
          <circle r={286} fill={C.ink} />
          <circle r={272} fill={C.cream} />
          {Array.from({ length: 60 }).map((_, i) => (
            <line key={i} x1={0} y1={-262} x2={0} y2={i % 5 ? -246 : -222} stroke={C.ink} strokeWidth={i % 5 ? 4 : 9} transform={`rotate(${i * 6})`} />
          ))}
          {Array.from({ length: 12 }).map((_, i) => {
            const a = ((i + 1) * 30 * Math.PI) / 180;
            return (
              <text key={i} x={Math.sin(a) * 190} y={-Math.cos(a) * 190 + 16} textAnchor="middle" fontFamily={F.display} fontSize={42} fill={C.ink}>
                {(i + 1) * 5}
              </text>
            );
          })}
          {/* sub-dial */}
          <circle cx={0} cy={90} r={62} fill="#EFE3CB" stroke={C.ink} strokeWidth={5} />
          <line x1={0} y1={90} x2={0} y2={46} stroke={C.ink} strokeWidth={6} strokeLinecap="round" transform={`rotate(${t * 40} 0 90)`} />
          <text x={0} y={-80} textAnchor="middle" fontFamily={F.body} fontWeight={800} fontSize={22} letterSpacing={4} fill={C.mute}>СТОКГОЛЬМ</text>
          {/* hand */}
          <g transform={`rotate(${sweep})`}>
            <path d="M-6 40 L0 -250 L6 40Z" fill={C.red} />
            <circle r={20} fill={C.red} />
          </g>
          <circle r={8} fill={C.ink} />
          {/* glare */}
          <path d="M-230 -110 A250 250 0 0 1 -60 -250 L-40 -210 A210 210 0 0 0 -190 -90Z" fill="#fff" opacity={0.45} />
        </g>
      </Svg>
      <div style={{ position: "absolute", top: 985, width: 1080, display: "flex", justifyContent: "center", alignItems: "baseline", gap: 24, transform: `scale(${t < 2.6 ? 1 : 1 + 0.08 * Math.max(0, 1 - (t - 2.6) * 4)})` }}>
        <span style={{ fontFamily: F.display, fontSize: 200, color: C.ink, lineHeight: 1, fontVariantNumeric: "tabular-nums", textShadow: `8px 8px 0 ${C.red}` }}>{years}</span>
        <span style={{ fontFamily: F.display, fontSize: 110, color: C.ink, lineHeight: 1 }}>{years % 10 === 1 && years !== 11 ? "ГОД" : years % 10 > 1 && years % 10 < 5 && (years < 10 || years > 20) ? "ГОДА" : "ЛЕТ"}</span>
      </div>
      <Kicker t={t} at={2.2} y={1225} bg={C.red} color="#fff">НА ОДИН МАРАФОН</Kicker>
    </AbsoluteFill>
  );
};

// ======================= shared stadium =======================
const Stadium: React.FC<{ t: number; cheer?: number; modern?: boolean }> = ({ t, cheer = 0, modern }) => (
  <>
    <rect width={1080} height={1920} fill="url(#skyDay)" />
    <Cloud x={(200 + t * 18) % 1400 - 160} y={420} s={0.9} />
    <Cloud x={(760 + t * 12) % 1400 - 160} y={340} s={0.7} o={0.9} />
    <Birds t={t} y={300} n={5} seed={modern ? "bm" : "bs"} />
    {/* towers */}
    {[90, 990].map((x, i) => (
      <g key={i} transform={`translate(${x} 0)`}>
        <rect x={-70} y={520} width={140} height={420} fill="url(#bricks)" />
        <path d="M-82 520 L0 420 L82 520Z" fill="#5B6B5E" />
        <rect x={-6} y={380} width={12} height={44} fill={C.ink} />
        <rect x={-30} y={580} width={60} height={90} rx={30} fill="#2B2230" />
        <rect x={-30} y={720} width={60} height={90} rx={30} fill="#2B2230" />
        <circle cx={0} cy={620} r={6} fill={C.yellow} opacity={0.6} />
      </g>
    ))}
    {/* main wall with arches */}
    <rect x={150} y={650} width={780} height={290} fill="url(#bricks)" />
    <rect x={140} y={636} width={800} height={24} fill={C.brickD} />
    {Array.from({ length: 7 }).map((_, i) => (
      <path key={i} d={`M${190 + i * 108} 800 a40 40 0 0 1 80 0 V940 H${190 + i * 108}Z`} fill="#2B2230" />
    ))}
    {/* flags on the wall */}
    {[
      { c: ["#006AA7", "#FECC00"], k: "cross" as const },
      { c: ["#FFFFFF", "#BC002D"], k: "disc" as const },
      { c: ["#BA0C2F", "#FFFFFF"], k: "cross" as const },
      { c: ["#0055A4", "#FFFFFF", "#EF4135"], k: "v" as const },
      { c: ["#FFFFFF", "#003580"], k: "cross" as const },
    ].map((f, i) => (
      <g key={i} transform="scale(0.8)">
        <Flag x={250 + i * 220} y={560} t={t} colors={f.c} kind={f.k} ph={i} />
      </g>
    ))}
    {/* stands + crowd */}
    <path d="M0 900 L1080 900 L1080 1090 L0 1090Z" fill={modern ? "#4C5A6E" : "#6B5446"} />
    {Array.from({ length: 5 }).map((_, r) => <rect key={r} x={0} y={918 + r * 38} width={1080} height={4} fill="#00000030" />)}
    <Crowd x={-10} y={922} w={1110} rows={4} t={t} seed={modern ? "m" : "s"} gap={44} s={0.9} cheer={cheer} />
    <rect x={0} y={1080} width={1080} height={22} fill="#F4EFE4" />
    {/* cinder track */}
    <rect x={0} y={1100} width={1080} height={820} fill={modern ? "#B5583F" : "#B98A5E"} />
    {Array.from({ length: 6 }).map((_, i) => <rect key={i} x={0} y={1130 + i * 70 + i * i * 6} width={1080} height={5 + i} fill="#F6EFE2" opacity={0.75} />)}
    {/* track texture rushing past */}
    {Array.from({ length: 30 }).map((_, i) => {
      const row = i % 6;
      const sp = 180 + row * 70;
      const x = 1200 - ((t * sp + random(`tk${i}`) * 1300) % 1300);
      return <rect key={`k${i}`} x={x} y={1150 + row * 75 + row * row * 6} width={30 + row * 8} height={4 + row} rx={2} fill="#00000022" />;
    })}
    <rect x={0} y={1100} width={1080} height={820} fill="url(#halftone)" />
  </>
);

// ======================= 2. STOCKHOLM 1912 =======================
export const SceneStockholm: React.FC<{ t: number }> = ({ t }) => {
  const s = L("02");
  const tag = ease(ramp(t, s + 0.3, s + 0.6));
  const others = [
    { x: 250, y: 1215, sc: 0.85, shirt: "#F1EBDC", shorts: "#2B2B2B", ph: 1.3, hair: "#B8873B" },
    { x: 830, y: 1225, sc: 0.85, shirt: "#EAD9D0", shorts: "#6B1F1F", ph: 2.2, hair: "#5A3A22" },
    { x: 120, y: 1270, sc: 0.95, shirt: "#F4F4F0", shorts: "#1F3B6B", ph: 0.6, hair: "#D9C9A0" },
  ];
  return (
    <AbsoluteFill>
      <Svg>
        <Stadium t={t} />
        {others.map((o, i) => (
          <Runner key={i} t={t} x={o.x} y={o.y} s={o.sc} phase={o.ph} shirt={o.shirt} shorts={o.shorts} hairC={o.hair} flag={false} bib={String(300 + i * 117)} />
        ))}
        <Runner t={t} x={560} y={1300} s={1.2} bib="822" />
        {/* name tag arrow */}
        <g opacity={tag} transform={`translate(0 ${(1 - tag) * 20})`}>
          <path d="M620 1000 Q700 960 760 990" stroke={C.ink} strokeWidth={8} fill="none" strokeLinecap="round" />
          <path d="M610 1008 l18 -2 l-6 -16Z" fill={C.ink} />
        </g>
      </Svg>
      <div style={{ position: "absolute", left: 600, top: 900, opacity: tag, transform: `rotate(-3deg) translateY(${(1 - tag) * 20}px)` }}>
        <div style={{ background: C.cream, border: `6px solid ${C.ink}`, borderRadius: 12, padding: "8px 18px", fontFamily: F.display, fontSize: 52, color: C.ink, boxShadow: "6px 6px 0 rgba(0,0,0,.25)" }}>
          СИДЗО КАНАКУРИ
          <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 22, letterSpacing: 3, color: C.red }}>ЯПОНИЯ · № 822</div>
        </div>
      </div>
      {/* vintage ticket */}
      {t > s + 2.3 && (
        <div style={{ position: "absolute", top: 395, width: 1080, display: "flex", justifyContent: "center" }}>
          <div style={{ transform: `scale(${lerp(0.5, 1, ease(ramp(t, s + 2.3, s + 2.6)))}) rotate(-2deg)`, background: C.cream, border: `8px solid ${C.ink}`, borderRadius: 16, padding: "10px 40px", textAlign: "center", boxShadow: "10px 10px 0 rgba(0,0,0,.25)" }}>
            <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 24, letterSpacing: 6, color: C.mute }}>ОЛИМПИЙСКИЙ МАРАФОН · 14 ИЮЛЯ</div>
            <div style={{ fontFamily: F.display, fontSize: 110, lineHeight: 1, color: C.ink }}>
              СТОКГОЛЬМ <span style={{ color: C.blue }}>1912</span>
            </div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ======================= 3. HEAT =======================
export const SceneHeat: React.FC<{ t: number }> = ({ t }) => {
  const s = L("03");
  const temp = ease(ramp(t, s, s + 1.4));
  const fallAt = s + 1.6;
  const runners = [
    { x: 170, y: 1330, sc: 0.8, shirt: "#F1EBDC", shorts: "#2B2B2B", fall: true },
    { x: 400, y: 1380, sc: 0.95, shirt: "#FAFAF5", shorts: C.navy, fall: false, me: true },
    { x: 650, y: 1320, sc: 0.78, shirt: "#EAD9D0", shorts: "#6B1F1F", fall: true },
    { x: 880, y: 1360, sc: 0.85, shirt: "#F4F4F0", shorts: "#1F3B6B", fall: false },
  ];
  return (
    <AbsoluteFill>
      <Svg>
        <rect width={1080} height={1920} fill="url(#skyHot)" />
        <Sun x={540} y={560} r={150} t={t} c="#FF7A1A" rays="#FFC15A" />
        {/* hills, trees, fence */}
        <path d="M0 960 Q200 880 420 940 T820 920 T1080 930 V1920 H0Z" fill="#B7A25A" />
        <path d="M0 1010 Q260 960 540 1000 T1080 990 V1920 H0Z" fill="#C9B26A" />
        {[60, 160, 900, 1010].map((x, i) => <Pine key={i} x={x} y={1000 + (i % 2) * 20} s={0.7 + (i % 2) * 0.15} c="#6E7B3A" t={t} />)}
        <Birch x={250} y={1010} s={0.6} t={t} />
        <Birch x={800} y={1000} s={0.55} t={t} />
        {/* dusty road */}
        <path d="M380 1010 L700 1010 L1180 1920 L-100 1920Z" fill="#D9BF87" />
        {Array.from({ length: 8 }).map((_, i) => {
          const u = ((t * 0.6 + i / 8) % 1) ** 2;
          const y = lerp(1030, 1920, u), w = lerp(4, 40, u), h = lerp(10, 110, u);
          return <rect key={`d${i}`} x={540 - w / 2} y={y} width={w} height={h} fill="#C7A86E" />;
        })}
        {Array.from({ length: 9 }).map((_, i) => <rect key={i} x={((i * 140 - t * 90) % 1260 + 1260) % 1260 - 90} y={1060} width={10} height={60} fill={C.woodD} />)}
        <Birds t={t} y={760} n={3} seed="hb" speed={50} />
        <rect x={0} y={1072} width={1080} height={6} fill={C.woodD} />
        {/* heat haze */}
        {Array.from({ length: 6 }).map((_, i) => {
          const y = 1100 + i * 40;
          return <path key={i} d={`M0 ${y} ${Array.from({ length: 12 }, (_, j) => `q45 ${Math.sin(t * 6 + i + j) * 12} 90 0`).join(" ")}`} stroke="#fff" strokeWidth={4} fill="none" opacity={0.25} />;
        })}
        {runners.map((r, i) => {
          const f = r.fall ? ease(ramp(t, fallAt + i * 0.08, fallAt + 0.4 + i * 0.08)) : 0;
          return (
            <g key={i} transform={`rotate(${f * -82} ${r.x} ${r.y + 128 * r.sc})`} opacity={1 - f * 0.25}>
              <Runner t={t} x={r.x} y={r.y} s={r.sc} speed={f > 0 ? 0 : 6} phase={i * 1.7} shirt={r.shirt} shorts={r.shorts} flag={!!r.me} bib={r.me ? "822" : undefined} tired={r.me ? 0.8 : 0.5} />
            </g>
          );
        })}
        {/* thermometer */}
        <g transform="translate(920 360)">
          <rect x={-44} y={-20} width={88} height={460} rx={44} fill={C.cream} stroke={C.ink} strokeWidth={8} />
          {Array.from({ length: 9 }).map((_, i) => <rect key={i} x={14} y={20 + i * 40} width={i % 2 ? 14 : 22} height={5} fill={C.ink} />)}
          <rect x={-14} y={400 - 370 * temp} width={28} height={370 * temp} rx={14} fill={C.red} />
          <circle cx={0} cy={440} r={50} fill={C.red} stroke={C.ink} strokeWidth={8} />
          <text x={0} y={-40} textAnchor="middle" fontFamily={F.display} fontSize={56} fill={C.ink}>{Math.round(lerp(18, 32, temp))}°C</text>
        </g>
      </Svg>
      {t > fallAt && (
        <div style={{ position: "absolute", top: 760, width: 1080, textAlign: "center", transform: `scale(${lerp(0.6, 1, ease(ramp(t, fallAt, fallAt + 0.25)))})` }}>
          <div style={{ display: "inline-block", background: C.ink, color: C.yellow, fontFamily: F.display, fontSize: 96, padding: "6px 30px", borderRadius: 12, transform: "rotate(-3deg)" }}>ПОЛОВИНА СОШЛА</div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ======================= 4. MAP + FARMHOUSE =======================
const SceneMap: React.FC<{ t: number }> = ({ t }) => {
  const s = L("04");
  const prog = easeIO(ramp(t, s, s + 1.9));
  const pts: [number, number][] = [[180, 1300], [260, 1120], [420, 1060], [480, 880], [660, 820], [720, 640], [880, 560]];
  const lens = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = lens.reduce((a, b) => a + b, 0);
  const at = (f: number): [number, number] => {
    let d = f * total;
    for (let i = 0; i < lens.length; i++) {
      if (d <= lens[i]) return [lerp(pts[i][0], pts[i + 1][0], d / lens[i]), lerp(pts[i][1], pts[i + 1][1], d / lens[i])];
      d -= lens[i];
    }
    return pts[pts.length - 1];
  };
  const stopF = 30 / 42.195;
  const me = at(prog * stopF);
  const km = Math.round(prog * 30);
  const path = "M" + pts.map((p) => p.join(" ")).join(" L");
  return (
    <AbsoluteFill>
      <Svg>
        <rect width={1080} height={1920} fill="#EADCB9" />
        <g transform={`translate(${lerp(60, -60, prog)} ${lerp(-40, 60, prog)}) rotate(${lerp(-2, 2, prog)} 540 960)`}>
        <rect x={-200} y={-200} width={1480} height={2320} fill="#EADCB9" />
        {/* water */}
        <path d="M0 300 Q180 420 120 620 Q60 820 260 900 Q120 1000 0 980Z" fill="#9EC3CF" />
        <path d="M1080 900 Q900 980 960 1160 Q1000 1340 820 1420 Q980 1500 1080 1480Z" fill="#9EC3CF" />
        <path d="M560 1180 q60 -30 120 0 q40 60 -20 90 q-80 20 -100 -90Z" fill="#9EC3CF" />
        {Array.from({ length: 10 }).map((_, i) => <path key={i} d={`M${30 + (i % 3) * 50 + Math.sin(t * 2 + i) * 10} ${400 + i * 55} q12 -8 24 0 q12 8 24 0`} stroke="#6E9AAA" strokeWidth={3} fill="none" />)}
        {/* forests */}
        {Array.from({ length: 34 }).map((_, i) => {
          const x = 300 + random(`tx${i}`) * 740, y = 420 + random(`ty${i}`) * 1000;
          if (Math.abs(x - 560) < 120 && Math.abs(y - 900) < 380) return null;
          return <path key={i} d={`M${x} ${y} l-14 26 h28Z`} fill="#6E8B4E" />;
        })}
        {/* other roads */}
        <path d="M0 1200 Q300 1180 560 1000 T1080 700" stroke="#C9B48A" strokeWidth={10} fill="none" />
        <path d="M300 300 Q420 700 380 1500" stroke="#C9B48A" strokeWidth={8} fill="none" />
        {/* route */}
        <path d={path} stroke="#B8A47E" strokeWidth={14} fill="none" strokeDasharray="2 22" strokeLinecap="round" strokeLinejoin="round" />
        <path d={path} stroke={C.red} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={total} strokeDashoffset={total * (1 - prog * stopF)} />
        {[10, 20, 30].map((k) => {
          const p = at(k / 42.195);
          return (
            <g key={k} opacity={km >= k ? 1 : 0.35}>
              <circle cx={p[0]} cy={p[1]} r={26} fill={C.cream} stroke={C.ink} strokeWidth={6} />
              <text x={p[0]} y={p[1] + 9} textAnchor="middle" fontFamily={F.display} fontSize={24} fill={C.ink}>{k}</text>
            </g>
          );
        })}
        {/* start + finish */}
        <g transform="translate(180 1300)"><circle r={30} fill={C.ink} /><text y={70} textAnchor="middle" fontFamily={F.display} fontSize={34} fill={C.ink}>СТАДИОН</text></g>
        <g transform="translate(880 560)"><rect x={-4} y={-90} width={8} height={90} fill={C.ink} /><path d="M4 -90 h60 v36 h-60Z" fill="url(#halftone)" stroke={C.ink} strokeWidth={4} /></g>
        {/* runner pin */}
        <g transform={`translate(${me[0]} ${me[1]})`}>
          <path d="M0 0 C-40 -50 -40 -110 0 -110 C40 -110 40 -50 0 0Z" fill={C.red} stroke={C.ink} strokeWidth={6} />
          <circle cx={0} cy={-74} r={18} fill="#fff" />
          <circle cx={0} cy={-74} r={10} fill={C.red} />
        </g>
        {/* compass */}
        <g transform="translate(900 1280)">
          <circle r={70} fill={C.cream} stroke={C.ink} strokeWidth={5} />
          <path d="M0 -60 L14 0 L0 60 L-14 0Z" fill={C.ink} />
          <path d="M0 -60 L14 0 L-14 0Z" fill={C.red} />
          <text y={-74} textAnchor="middle" fontFamily={F.display} fontSize={30} fill={C.ink}>N</text>
        </g>
        </g>
      </Svg>
      <div style={{ position: "absolute", top: 330, width: 1080, textAlign: "center" }}>
        <span style={{ fontFamily: F.display, fontSize: 170, color: C.ink, fontVariantNumeric: "tabular-nums" }}>{km} КМ</span>
        <span style={{ fontFamily: F.display, fontSize: 60, color: C.mute }}> / 42.2</span>
      </div>
    </AbsoluteFill>
  );
};

const Glass: React.FC<{ fill: number }> = ({ fill }) => (
  <g transform="translate(-4 -60) scale(.9)">
    <clipPath id="gl"><path d="M-26 -50 L26 -50 L20 20 L-20 20Z" /></clipPath>
    <rect x={-30} y={20 - 70 * fill} width={60} height={80} fill="#7FC3F0" clipPath="url(#gl)" />
    <path d="M-26 -50 L26 -50 L20 20 L-20 20Z" fill="#ffffff55" stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
    <path d="M-16 -40 L-12 10" stroke="#fff" strokeWidth={5} strokeLinecap="round" />
  </g>
);

const SceneFarm: React.FC<{ t: number }> = ({ t }) => {
  const s = LE("04") - 0.9;
  const door = ease(ramp(t, s + 0.4, s + 0.8));
  const hand = ease(ramp(t, L("05") + 0.6, L("05") + 1.2));
  return (
    <AbsoluteFill>
      <Svg>
        <rect width={1080} height={1920} fill="url(#skyDay)" />
        <Sun x={900} y={420} r={60} t={t} c="#FFD35A" rays="#FFF0B0" />
        <Cloud x={((200 + t * 25) % 1400) - 160} y={430} s={0.8} />
        <Cloud x={((900 + t * 15) % 1400) - 160} y={330} s={0.55} o={0.9} />
        <Birds t={t} y={520} n={4} seed="fb" />
        <path d="M0 980 Q300 900 640 960 T1080 940 V1920 H0Z" fill={C.grass} />
        <Pine x={70} y={1000} s={0.9} t={t} />
        <Pine x={1010} y={990} s={0.8} t={t} />
        <Birch x={180} y={1020} s={0.7} t={t} />
        {/* falu-red farmhouse */}
        <g transform="translate(560 1080)">
          <rect x={-340} y={-330} width={680} height={330} fill={C.falu} />
          {Array.from({ length: 22 }).map((_, i) => <rect key={i} x={-340 + i * 31} y={-330} width={3} height={330} fill="#00000022" />)}
          <path d="M-390 -320 L0 -560 L390 -320Z" fill="#3D3A3A" />
          <path d="M-390 -320 L0 -560 L390 -320" stroke="#F4F1EA" strokeWidth={16} fill="none" />
          <rect x={160} y={-520} width={60} height={110} fill={C.brickD} />
          {[0, 1, 2].map((i) => <circle key={i} cx={190 + Math.sin(t * 2 + i) * 14} cy={-560 - ((t * 60 + i * 50) % 150)} r={20 + i * 6} fill="#fff" opacity={0.6 - i * 0.15} />)}
          {/* windows */}
          {[-250, 160].map((x) => (
            <g key={x} transform={`translate(${x} -260)`}>
              <rect x={-10} y={-10} width={110} height={130} fill="#F4F1EA" />
              <rect x={0} y={0} width={90} height={110} fill="#6FA4C8" />
              <path d="M0 0 Q30 40 6 110 L0 110Z M90 0 Q60 40 84 110 L90 110Z" fill="#F4F1EA" />
              <path d="M45 0 V110 M0 55 H90" stroke="#F4F1EA" strokeWidth={8} />
              <rect x={-14} y={118} width={118} height={16} fill="#F4F1EA" />
              {[10, 40, 70].map((fx) => <circle key={fx} cx={fx + 8} cy={118} r={11} fill={["#E85D75", "#FFC531", "#E85D75"][fx % 3]} />)}
            </g>
          ))}
          {/* door frame + opening door */}
          <rect x={-90} y={-240} width={150} height={240} fill="#F4F1EA" />
          <rect x={-74} y={-226} width={118} height={226} fill="#2B2230" />
          <g transform={`translate(-74 0) scale(${lerp(1, 0.25, door)} 1)`}>
            <rect x={0} y={-226} width={118} height={226} fill="#3E6B8A" />
            <rect x={14} y={-210} width={90} height={80} fill="none" stroke="#2C4E66" strokeWidth={6} />
            <rect x={14} y={-110} width={90} height={90} fill="none" stroke="#2C4E66" strokeWidth={6} />
            <circle cx={100} cy={-110} r={7} fill={C.yellow} />
          </g>
          <rect x={-120} y={0} width={210} height={26} fill="#8C8C8C" />
        </g>
        {/* fence */}
        {Array.from({ length: 16 }).map((_, i) => <path key={i} d={`M${i * 72 + 6} 1230 l14 -20 l14 20 v110 h-28Z`} fill="#F4F1EA" stroke="#C9C2B4" strokeWidth={3} />)}
        <rect x={0} y={1250} width={1080} height={12} fill="#F4F1EA" />
        <rect x={0} y={1300} width={1080} height={12} fill="#F4F1EA" />
        {/* hosts */}
        {door > 0.5 && (
          <>
            <Person x={470} y={1080} s={0.62} kind="woman" top="#5C7FA8" hairC="#D9B26A" t={t} holding={<g transform={`translate(${lerp(-20, 30, hand)} ${lerp(0, -10, hand)})`}><Glass fill={1} /></g>} wave={0} />
            <Person x={350} y={1080} s={0.66} kind="man" top="#F1EBDC" bottom="#5A4636" hairC="#B8873B" mustache t={t} />
          </>
        )}
        <g transform="translate(780 1240)">
          <Runner t={t} x={0} y={0} s={1.05} speed={0} phase={Math.PI / 2} bib="822" tired={0.9} />
        </g>
      </Svg>
      <Kicker t={t} at={L("05") + 0.2} y={330} bg={C.cream} color={C.ink}>«МОЖНО ВОДИЧКИ?»</Kicker>
    </AbsoluteFill>
  );
};

export const SceneRoute: React.FC<{ t: number }> = ({ t }) => (t < LE("04") - 0.9 ? <SceneMap t={t} /> : <SceneFarm t={t} />);

// ======================= 5. LIVING ROOM =======================
export const SceneCouch: React.FC<{ t: number }> = ({ t }) => {
  const s = L("06");
  const morning = ease(ramp(t, L("08") - 0.2, L("08") + 0.6));
  const spin = clamp((t - L("07")) / (L("08") - L("07")));
  const blanket = ease(ramp(t, s + 0.6, s + 1.1));
  const breathe = Math.sin(t * 2.6) * 5;
  const night = 1 - morning;
  const skyC = `rgb(${lerp(20, 150, morning)},${lerp(26, 205, morning)},${lerp(60, 240, morning)})`;
  return (
    <AbsoluteFill>
      <Svg>
        <rect x={-100} y={-100} width={1280} height={2120} fill="url(#wallpaper)" transform={`translate(${(t * 12) % 90 - 45} ${(t * 8) % 90 - 45})`} />
        <rect x={0} y={1180} width={1080} height={740} fill="url(#planks)" />
        <rect x={0} y={1160} width={1080} height={26} fill={C.woodD} />
        {/* window with curtains */}
        <g transform="translate(300 560)">
          <rect x={-180} y={-190} width={360} height={360} fill={skyC} stroke={C.wood} strokeWidth={22} />
          {night > 0.05 &&
            Array.from({ length: 14 }).map((_, i) => <circle key={i} cx={-160 + random(`st${i}`) * 320} cy={-170 + random(`sy${i}`) * 260} r={2 + random(`sr${i}`) * 3} fill="#fff" opacity={night * (0.6 + 0.4 * Math.sin(t * 4 + i))} />)}
          {night > 0.05 && (
            <g opacity={night}>
              <circle cx={70} cy={-90} r={44} fill="#FFF3C4" />
              <circle cx={88} cy={-104} r={40} fill={skyC} />
            </g>
          )}
          {morning > 0 && <circle cx={-60} cy={lerp(160, 20, morning)} r={56} fill="#FFD35A" />}
          {morning > 0 && <path d="M-180 120 Q-60 70 60 110 T180 90 V170 H-180Z" fill="#7DA84F" opacity={morning} />}
          <path d="M0 -190 V170 M-180 -10 H180" stroke={C.wood} strokeWidth={14} />
          <rect x={-210} y={170} width={420} height={22} fill={C.woodD} />
          <path d={`M-240 -230 Q${-200 + Math.sin(t * 1.5) * 12} -20 -${lerp(170, 210, morning)} 200 L-260 200 L-260 -230Z`} fill="#B5423C" />
          <path d={`M240 -230 Q${200 + Math.sin(t * 1.5 + 1) * 12} -20 ${lerp(170, 210, morning)} 200 L260 200 L260 -230Z`} fill="#B5423C" />
          <rect x={-280} y={-250} width={560} height={26} rx={10} fill={C.woodD} />
        </g>
        {/* sunbeam */}
        {morning > 0 && <path d="M140 420 L480 420 L1080 1500 L560 1500Z" fill="#FFE9A0" opacity={0.28 * morning} />}
        <g opacity={0.3 + 0.7 * morning}><Motes t={t} n={22} c="#FFF3C4" o={0.7} seed="cm" /></g>
        {/* wall clock, hands spin through the night */}
        <g transform="translate(800 470)">
          <rect x={-10} y={-120} width={20} height={20} fill={C.woodD} />
          <circle r={110} fill={C.wood} />
          <circle r={90} fill={C.cream} />
          {Array.from({ length: 12 }).map((_, i) => <rect key={i} x={-3} y={-84} width={6} height={14} fill={C.ink} transform={`rotate(${i * 30})`} />)}
          <line x1={0} y1={0} x2={0} y2={-48} stroke={C.ink} strokeWidth={9} strokeLinecap="round" transform={`rotate(${lerp(300, 300 + 360 * 0.75, spin)})`} />
          <line x1={0} y1={0} x2={0} y2={-74} stroke={C.red} strokeWidth={5} strokeLinecap="round" transform={`rotate(${spin * 360 * 9})`} />
          <circle r={8} fill={C.ink} />
        </g>
        {/* framed pictures */}
        <g transform="translate(700 720) rotate(3)">
          <rect x={-70} y={-55} width={140} height={110} fill="#C49A3C" />
          <rect x={-56} y={-42} width={112} height={84} fill="#9EC3CF" />
          <path d="M-56 42 L-20 -6 L10 26 L30 6 L56 42Z" fill="#5D8A3A" />
        </g>
        <g transform="translate(900 740) rotate(-4)">
          <rect x={-55} y={-70} width={110} height={140} fill="#C49A3C" />
          <ellipse cx={0} cy={0} rx={40} ry={54} fill="#EDE0C4" />
          <circle cx={0} cy={-12} r={18} fill="#8C6A50" />
          <path d="M-26 40 Q0 10 26 40Z" fill="#8C6A50" />
        </g>
        {/* oil lamp on side table */}
        <g transform="translate(980 1120)">
          <rect x={-60} y={-130} width={120} height={20} fill={C.woodD} />
          <rect x={-50} y={-110} width={14} height={150} fill={C.woodD} />
          <rect x={36} y={-110} width={14} height={150} fill={C.woodD} />
          <ellipse cx={0} cy={-150} rx={30} ry={22} fill="#C49A3C" />
          <path d="M-16 -170 Q-22 -230 0 -250 Q22 -230 16 -170Z" fill="#ffffff66" stroke="#C9C2B4" strokeWidth={3} />
          <path d={`M0 -${180 + Math.sin(t * 20) * 3} q-8 -16 0 -30 q8 14 0 30`} fill="#FFB938" opacity={night} />
          <circle cx={0} cy={-200} r={120} fill="#FFD978" opacity={0.18 * night} />
        </g>
        {/* rug + plant */}
        <ellipse cx={540} cy={1440} rx={440} ry={70} fill="#8E3B46" />
        <ellipse cx={540} cy={1440} rx={380} ry={52} fill="none" stroke="#E6C27A" strokeWidth={8} strokeDasharray="20 14" />
        <g transform="translate(90 1180)">
          <path d="M-40 0 L40 0 L30 80 L-30 80Z" fill="#B5583F" />
          {[-60, -30, 0, 30, 60].map((a, i) => <path key={i} d="M0 0 Q-20 -90 0 -170 Q20 -90 0 0" fill="#4F8A4A" transform={`rotate(${a + Math.sin(t + i) * 2})`} />)}
        </g>
        {/* sofa */}
        <g transform="translate(560 1290)">
          <ellipse cx={0} cy={110} rx={440} ry={26} fill="#000" opacity={0.18} />
          <rect x={-380} y={-260} width={760} height={240} rx={60} fill="#3B7D5E" />
          {[-250, -60, 130].map((x) => (
            <g key={x}>
              <rect x={x - 20} y={-240} width={180} height={200} rx={30} fill="#448C6A" />
              {[0, 1].map((r) => [0, 1, 2].map((c) => <circle key={`${r}${c}`} cx={x + 20 + c * 50} cy={-200 + r * 70} r={5} fill="#2E6349" />))}
            </g>
          ))}
          <rect x={-420} y={-60} width={840} height={150} rx={40} fill="#3B7D5E" />
          <rect x={-450} y={-150} width={120} height={240} rx={55} fill="#346F53" />
          <rect x={330} y={-150} width={120} height={240} rx={55} fill="#346F53" />
          {[-360, 360].map((x) => <rect key={x} x={x - 10} y={80} width={20} height={40} fill={C.woodD} />)}
          {/* sleeper's body, lying along the cushions */}
          <g>
            <path d="M-190 -150 Q-200 -110 -186 -78 L10 -74 Q24 -112 10 -152 Z" fill="#FAFAF5" stroke="#00000022" strokeWidth={2} />
            <circle cx={-90} cy={-112} r={14} fill={C.red} />
            <path d="M6 -150 L100 -142 L104 -84 L6 -78 Z" fill={C.navy} />
            <path d="M100 -128 L320 -120" stroke={C.skinSh} strokeWidth={22} strokeLinecap="round" />
            <path d="M100 -98 L318 -100" stroke={C.skin} strokeWidth={22} strokeLinecap="round" />
            <path d="M-170 -84 Q-80 -60 0 -82" stroke={C.skin} strokeWidth={18} fill="none" strokeLinecap="round" />
            <circle cx={4} cy={-82} r={11} fill={C.skin} />
          </g>
          {/* sleeper */}
          <g transform="translate(-250 -110)">
            <ellipse cx={0} cy={10} rx={80} ry={44} fill={C.cream} />
            <circle cx={30} cy={-18} r={44} fill={C.skin} />
            <path d="M-6 -36 Q20 -74 66 -48 Q52 -40 30 -44 Q4 -40 -6 -36Z" fill={C.hair} />
            <path d="M40 -24 q10 6 20 0" stroke={C.ink} strokeWidth={4} fill="none" strokeLinecap="round" />
            <ellipse cx={46} cy={4} rx={8} ry={6 + Math.max(0, Math.sin(t * 2.6)) * 4} fill="#5A2A2A" />
            <circle cx={16} cy={-4} r={8} fill={C.red} opacity={0.25} />
          </g>
          <g transform={`translate(0 ${lerp(-200, 0, blanket)})`} opacity={blanket > 0 ? 1 : 0}>
            <path d={`M-190 ${-150 - breathe} Q60 ${-200 - breathe} 300 -130 L320 -40 L-200 -40Z`} fill="#E6C27A" />
            {Array.from({ length: 6 }).map((_, i) => <path key={i} d={`M${-150 + i * 80} ${-160 - breathe} L${-150 + i * 80} -40`} stroke="#C9A35A" strokeWidth={5} />)}
            <path d={`M-190 ${-110 - breathe * 0.6} L310 -90`} stroke="#C9A35A" strokeWidth={5} />
          </g>
          <g transform="translate(330 -110)">
            <path d="M-8 -6 L26 -6 Q34 -2 32 8 L-10 8Z" fill="#3A2E2E" transform="rotate(-80)" />
            <path d="M14 -6 L48 -6 Q56 -2 54 8 L12 8Z" fill="#2A2222" transform="rotate(-80)" />
          </g>
        </g>
        {/* Zzz */}
        {t > s + 1 &&
          [0, 1, 2].map((i) => {
            const ph = ((t - s) * 0.6 + i / 3) % 1;
            return (
              <text key={i} x={lerp(380, 520, ph) + Math.sin(ph * 8) * 14} y={lerp(1120, 860, ph)} fontFamily={F.display} fontSize={lerp(50, 120, ph)} fill="#3C4A8C" stroke="#fff" strokeWidth={4} paintOrder="stroke" opacity={morning > 0.4 ? 0 : Math.sin(ph * Math.PI)}>
                Z
              </text>
            );
          })}
      </Svg>
      {morning > 0 && <Kicker t={t} at={L("08") + 0.2} y={330} bg={C.yellow} color={C.ink}>☀ НА СЛЕДУЮЩЕЕ УТРО</Kicker>}
    </AbsoluteFill>
  );
};

// ======================= 6. EMBARRASSED + TRIP HOME =======================
export const SceneHome: React.FC<{ t: number }> = ({ t }) => {
  const s = L("09");
  const cut = s + 1.75;
  if (t < cut) {
    const blush = 0.6 + 0.4 * Math.sin(t * 6);
    const look = Math.sin(t * 5) * 10;
    return (
      <AbsoluteFill>
        <Svg>
          <rect width={1080} height={1920} fill="#F6B9B0" />
          <g transform="rotate(0 540 860)">
            {Array.from({ length: 20 }).map((_, i) => <path key={i} d="M540 860 L-900 780 L-900 940Z" fill="#fff" opacity={0.12} transform={`rotate(${i * 18 + t * 6} 540 860)`} />)}
          </g>
          <g transform="translate(540 880) scale(3.4)">
            <path d="M-80 160 Q-80 70 0 70 Q80 70 80 160Z" fill="#FAFAF5" />
            <circle cx={0} cy={105} r={11} fill={C.red} />
            <rect x={-14} y={40} width={28} height={36} fill={C.skinSh} />
            <circle cx={0} cy={0} r={62} fill={C.skin} />
            <circle cx={-62} cy={6} r={12} fill={C.skin} />
            <circle cx={62} cy={6} r={12} fill={C.skin} />
            <path d="M-64 -4 Q-66 -70 0 -68 Q66 -70 64 -4 Q56 -36 26 -42 Q-14 -30 -64 -4Z" fill={C.hair} />
            <ellipse cx={-22 + look * 0.3} cy={-2} rx={9} ry={11} fill={C.ink} />
            <ellipse cx={22 + look * 0.3} cy={-2} rx={9} ry={11} fill={C.ink} />
            <circle cx={-19 + look * 0.3} cy={-6} r={3} fill="#fff" />
            <circle cx={25 + look * 0.3} cy={-6} r={3} fill="#fff" />
            <path d="M-34 -24 l20 6 M34 -24 l-20 6" stroke={C.hair} strokeWidth={5} strokeLinecap="round" />
            <ellipse cx={-36} cy={22} rx={16} ry={9} fill={C.red} opacity={blush * 0.6} />
            <ellipse cx={36} cy={22} rx={16} ry={9} fill={C.red} opacity={blush * 0.6} />
            {[-44, -36, -28, 28, 36, 44].map((x, i) => <path key={i} d={`M${x} 14 l-4 14`} stroke="#B72E2E" strokeWidth={2} opacity={blush * 0.6} />)}
            <path d="M-14 36 q7 -6 14 0 q7 6 14 0" stroke={C.ink} strokeWidth={4} fill="none" strokeLinecap="round" />
            <path d={`M58 ${-46 + ((t * 30) % 20)} q8 16 0 24 q-8 -8 0 -24`} fill="#7FC3F0" />
            <path d={`M-62 ${-30 + ((t * 24) % 16)} q6 12 0 18 q-6 -6 0 -18`} fill="#7FC3F0" />
          </g>
        </Svg>
        <Kicker t={t} at={s + 0.3} y={330} bg={C.ink} color={C.yellow} size={52}>СЛИШКОМ СТЫДНО</Kicker>
      </AbsoluteFill>
    );
  }
  // Trans-Siberian trip: Sweden -> Japan on a vintage map
  const k = easeIO(ramp(t, cut + 0.1, LE("09") + 0.2));
  const a: [number, number] = [210, 760], c: [number, number] = [560, 520], b: [number, number] = [900, 900];
  const bez = (u: number): [number, number] => [(1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u ** 2 * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u ** 2 * b[1]];
  const p = bez(k), q = bez(Math.max(0, k - 0.02));
  const ang = (Math.atan2(p[1] - q[1], p[0] - q[0]) * 180) / Math.PI;
  return (
    <AbsoluteFill>
      <Svg>
        <rect width={1080} height={1920} fill="#9EC3CF" />
        {Array.from({ length: 30 }).map((_, i) => <path key={i} d={`M${(((i * 137) + t * 40) % 1140) - 60} ${300 + ((i * 251) % 1200) + Math.sin(t * 2 + i) * 6} q14 -10 28 0 q14 10 28 0`} stroke="#7FA9B6" strokeWidth={4} fill="none" />)}
        {/* Eurasia blob */}
        <path d="M80 640 Q120 520 260 540 Q340 430 520 450 Q700 400 860 470 Q980 520 990 640 Q960 760 900 820 Q860 900 780 880 Q700 960 560 920 Q420 980 300 900 Q160 900 120 800 Q60 740 80 640Z" fill="#E6D3A8" stroke="#B8A47E" strokeWidth={6} />
        <path d="M150 600 Q200 560 240 610 Q220 700 170 690Z" fill="#D9C38F" />
        {/* Japan islands */}
        <path d="M930 880 q30 -40 60 -20 q-10 50 -50 80 q-30 10 -10 -60Z" fill="#E6D3A8" stroke="#B8A47E" strokeWidth={5} />
        <path d="M980 820 q20 -20 30 0 q-10 20 -30 0Z" fill="#E6D3A8" stroke="#B8A47E" strokeWidth={5} />
        {/* trail */}
        <path d={`M${a[0]} ${a[1]} Q${c[0]} ${c[1]} ${b[0]} ${b[1]}`} stroke={C.ink} strokeWidth={8} strokeDasharray="2 22" strokeLinecap="round" fill="none" />
        <g transform={`translate(${a[0]} ${a[1]})`}>
          <rect x={-40} y={-28} width={80} height={52} fill="#006AA7" stroke={C.ink} strokeWidth={4} />
          <rect x={-18} y={-28} width={12} height={52} fill="#FECC00" />
          <rect x={-40} y={-8} width={80} height={12} fill="#FECC00" />
          <text y={70} textAnchor="middle" fontFamily={F.display} fontSize={44} fill={C.ink}>СТОКГОЛЬМ</text>
        </g>
        <g transform={`translate(${b[0]} ${b[1] + 90})`}>
          <rect x={-40} y={-28} width={80} height={52} fill="#fff" stroke={C.ink} strokeWidth={4} />
          <circle r={15} cy={-2} fill={C.red} />
          <text y={70} textAnchor="middle" fontFamily={F.display} fontSize={44} fill={C.ink}>ТОКИО</text>
        </g>
        {/* steam train */}
        <g transform={`translate(${p[0]} ${p[1]}) rotate(${ang}) scale(.75)`}>
          {[0, 1, 2].map((i) => <circle key={i} cx={30 - i * 10} cy={-70 - i * 26 - ((t * 40) % 20)} r={14 + i * 7} fill="#fff" opacity={0.8 - i * 0.2} />)}
          <rect x={-170} y={-40} width={80} height={46} rx={6} fill="#7E3D29" stroke={C.ink} strokeWidth={4} />
          <rect x={-82} y={-40} width={80} height={46} rx={6} fill="#7E3D29" stroke={C.ink} strokeWidth={4} />
          <rect x={6} y={-44} width={70} height={50} rx={10} fill={C.ink} />
          <rect x={20} y={-70} width={16} height={28} fill={C.ink} />
          <rect x={52} y={-64} width={28} height={30} fill="#333" />
          {[-150, -110, -62, -22, 22, 58].map((x) => <circle key={x} cx={x} cy={10} r={11} fill="#555" stroke={C.ink} strokeWidth={3} />)}
        </g>
      </Svg>
      <Kicker t={t} at={cut + 0.1} y={330} bg={C.cream} color={C.ink} size={44}>ТИХО УЕХАЛ ДОМОЙ</Kicker>
    </AbsoluteFill>
  );
};

// ======================= 7. MISSING =======================
export const SceneMissing: React.FC<{ t: number }> = ({ t }) => {
  const s = L("10");
  const y0 = L("11") + 0.4, y1 = L("11") + 2.2;
  const year = Math.floor(lerp(1912, 1962, easeIO(ramp(t, y0, y1))));
  const showCal = t > L("11");
  const wob = Math.sin(t * 1.3) * 0.8;
  const page = (t * 9) % 1;
  return (
    <AbsoluteFill>
      <Svg>
        <rect x={-50} y={-50} width={1180} height={2020} fill="url(#cork)" transform={`translate(${(t * 6) % 24 - 12} 0)`} />
        <rect x={0} y={0} width={1080} height={1920} fill="none" stroke={C.wood} strokeWidth={60} />
        {/* side papers */}
        <g transform="translate(60 1040) rotate(-8) scale(.8)">
          <rect width={280} height={340} fill="#F4EEDC" />
          <rect x={20} y={20} width={240} height={50} fill={C.ink} />
          {Array.from({ length: 10 }).map((_, i) => <rect key={i} x={20} y={90 + i * 22} width={i % 3 === 2 ? 150 : 240} height={8} fill="#B5AE9E" />)}
          <circle cx={140} cy={8} r={12} fill="#2E6BD9" />
        </g>
        <g transform="translate(130 1180) rotate(6) scale(.7)">
          <rect width={260} height={200} fill="#FFF38A" />
          {Array.from({ length: 5 }).map((_, i) => <path key={i} d={`M20 ${50 + i * 30} q60 -8 120 0 t100 0`} stroke="#6B5A2A" strokeWidth={4} fill="none" />)}
          <circle cx={130} cy={8} r={12} fill={C.green} />
        </g>
        <path d={`M200 1060 Q520 ${980 + Math.sin(t * 2) * 25} 890 1040`} stroke={C.red} strokeWidth={5} fill="none" />
      </Svg>
      {/* police notice */}
      <div style={{ position: "absolute", left: 170, top: 330, width: 740, height: 780, background: "#F7F0E1", boxShadow: "0 20px 0 rgba(0,0,0,.25)", transform: `rotate(${wob - 1.5}deg)`, textAlign: "center", border: "4px solid #D6CBB3" }}>
        <div style={{ position: "absolute", left: 350, top: -18, width: 36, height: 36, borderRadius: 18, background: C.red, boxShadow: "0 4px 0 rgba(0,0,0,.3)" }} />
        <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 24, letterSpacing: 6, color: C.mute, marginTop: 30 }}>ПОЛИЦИЯ СТОКГОЛЬМА · 1912</div>
        <div style={{ fontFamily: F.display, fontSize: 140, color: C.ink, lineHeight: 1, letterSpacing: 4 }}>ПРОПАЛ</div>
        <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 32, color: C.red, letterSpacing: 10 }}>РОЗЫСК</div>
        <svg width={300} height={300} style={{ marginTop: 18, background: "#E9DFC9", border: `6px solid ${C.ink}` }}>
          <g transform="translate(150 400) scale(1.12)" style={{ filter: "grayscale(1) sepia(.6)" }}>
            <Person x={0} y={0} kind="man" top="#FAFAF5" smile={false} />
          </g>
        </svg>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 28, color: C.ink, marginTop: 18, lineHeight: 1.35 }}>
          Японский марафонец, № 822.
          <br />
          Последний раз видели на 30-м км.
        </div>
      </div>
      <Stamp t={t} at={s + 1.15} text="НЕ НАЙДЕН" x={560} y={900} size={110} />
      {showCal && (
        <div style={{ position: "absolute", left: 640, top: 1000, width: 360, transformOrigin: "top left", transform: `rotate(4deg) scale(${0.72 * ease(ramp(t, L("11"), L("11") + 0.25))})` }}>
          <div style={{ background: C.red, height: 70, borderRadius: "16px 16px 0 0", display: "flex", justifyContent: "space-around", alignItems: "center" }}>
            {[0, 1].map((i) => <div key={i} style={{ width: 20, height: 40, borderRadius: 10, background: "#555", marginTop: -40 }} />)}
          </div>
          <div style={{ position: "relative", background: "#fff", height: 250, borderRadius: "0 0 16px 16px", textAlign: "center", boxShadow: "0 12px 0 rgba(0,0,0,.25)", overflow: "visible" }}>
            <div style={{ fontFamily: F.display, fontSize: 150, color: C.ink, lineHeight: "250px", fontVariantNumeric: "tabular-nums" }}>{year}</div>
            {t > y0 && t < y1 && (
              <div style={{ position: "absolute", left: 0, top: 0, width: 360, height: 250, background: "#F4F0E6", transformOrigin: "top", transform: `perspective(600px) rotateX(${page * 120}deg)`, opacity: 1 - page, borderRadius: "0 0 16px 16px" }} />
            )}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};

// ======================= 8. 1967 FINISH =======================
export const SceneFinish: React.FC<{ t: number }> = ({ t }) => {
  const s = L("12");
  const run = ramp(t, L("13"), L("13") + 2.0);
  const x = lerp(-150, 760, run);
  const broke = run >= 1;
  const bt = t - (L("13") + 2.0);
  const cheer = broke ? 1 : 0.3;
  return (
    <AbsoluteFill>
      <Svg>
        <Stadium t={t} cheer={cheer} modern />
        {/* finish arch */}
        <rect x={630} y={880} width={22} height={420} fill="#EDEDED" stroke={C.ink} strokeWidth={4} />
        <rect x={930} y={880} width={22} height={420} fill="#EDEDED" stroke={C.ink} strokeWidth={4} />
        <rect x={600} y={830} width={400} height={74} rx={8} fill={C.ink} />
        <text x={800} y={884} textAnchor="middle" fontFamily={F.display} fontSize={52} fill={C.yellow}>ФИНИШ</text>
        {!broke ? (
          <path d={`M652 1170 Q790 ${1170 + Math.sin(t * 3) * 6} 930 1170`} stroke={C.red} strokeWidth={12} fill="none" />
        ) : (
          <>
            <path d={`M652 1170 Q${610 - bt * 40} 1230 ${600} ${1280}`} stroke={C.red} strokeWidth={12} fill="none" />
            <path d="M930 1170 Q910 1250 900 1290" stroke={C.red} strokeWidth={12} fill="none" />
          </>
        )}
        {/* the 75-year-old finisher */}
        <Runner t={t} x={x} y={1290} s={1.15} speed={5} old bib="822" />
        {/* photographers, backs to us */}
        {[60, 1020].map((px, i) => {
          const flash = random(`fl${i}${Math.floor(t * 4)}`) > 0.6 && t > L("13") + 0.5;
          return (
            <g key={i} transform={`translate(${px} 1560) scale(.9)`}>
              {flash && <circle cx={20} cy={-200} r={90} fill="#fff" opacity={0.75} />}
              {flash && <path d="M20 -290 L34 -214 L110 -200 L34 -186 L20 -110 L6 -186 L-70 -200 L6 -214Z" fill="#FFF7C2" />}
              <path d="M-80 60 Q-80 -110 0 -110 Q80 -110 80 60Z" fill={["#3A3A46", "#5B4636", "#2E4057", "#4A3B52"][i]} />
              <circle cx={0} cy={-150} r={48} fill={["#2A2222", "#5A3A22", "#B8873B", "#1E1A1A"][i]} />
              <path d="M-52 -160 Q0 -220 52 -160 Z" fill="#00000040" />
              <rect x={-4} y={-244} width={50} height={36} rx={6} fill="#222" />
              <rect x={14} y={-262} width={22} height={18} fill="#ccc" />
            </g>
          );
        })}
        {broke &&
          Array.from({ length: 60 }).map((_, i) => {
            const vx = (random(`cx${i}`) - 0.5) * 1100, vy = -500 - random(`cy${i}`) * 800;
            const cxp = 790 + vx * bt, cyp = 1100 + vy * bt + 1000 * bt * bt;
            return <rect key={i} x={cxp} y={cyp} width={20} height={32} fill={[C.red, C.yellow, C.blue, C.green, "#fff"][i % 5]} transform={`rotate(${bt * 500 + i * 30} ${cxp} ${cyp})`} />;
          })}
      </Svg>
      <div style={{ position: "absolute", top: 385, width: 1080, display: "flex", justifyContent: "center", gap: 20, alignItems: "center" }}>
        <div style={{ transform: `scale(${ease(ramp(t, s + 0.1, s + 0.4))}) rotate(-3deg)`, background: C.yellow, border: `8px solid ${C.ink}`, borderRadius: 16, padding: "0 30px", fontFamily: F.display, fontSize: 150, color: C.ink, boxShadow: "10px 10px 0 rgba(0,0,0,.25)" }}>1967</div>
        <div style={{ transform: `scale(${ease(ramp(t, s + 1.6, s + 1.9))}) rotate(4deg)`, background: C.red, borderRadius: 14, padding: "10px 24px", fontFamily: F.display, fontSize: 64, color: "#fff", lineHeight: 1 }}>ЕМУ<br />75</div>
      </div>
    </AbsoluteFill>
  );
};

// ======================= 9. OFFICIAL TIME =======================
export const SceneTime: React.FC<{ t: number }> = ({ t }) => {
  const s = L("15");
  const rows = [["54", "ГОДА"], ["08", "МЕСЯЦЕВ"], ["06", "ДНЕЙ"], ["05", "ЧАСОВ"], ["32", "МИНУТЫ"], ["20.3", "СЕКУНДЫ"]];
  const span = LE("15") - s;
  const at = [0, 0.2, 0.37, 0.5, 0.64, 0.82].map((f) => s + f * span);
  const bulbs = Array.from({ length: 30 });
  return (
    <AbsoluteFill style={{ background: "#121426" }}>
      <Svg>
        {/* stadium night lights */}
        {[120, 960].map((x, i) => (
          <g key={i}>
            <path d={`M${x} 330 L${x + (i ? -700 : 700) + Math.sin(t * 0.9 + i * 2) * 260} 1700 L${x + (i ? -300 : 300) + Math.sin(t * 0.9 + i * 2) * 260} 1700Z`} fill="#FFF7D6" opacity={0.09} />
            <rect x={x - 70} y={290} width={140} height={70} rx={8} fill="#333" />
            {[0, 1, 2].map((c) => [0, 1].map((r) => <circle key={`${c}${r}`} cx={x - 44 + c * 44} cy={310 + r * 30} r={12} fill="#FFF7D6" />))}
          </g>
        ))}
        {/* scoreboard */}
        <rect x={115} y={400} width={850} height={860} rx={28} fill="#2B2E3E" stroke="#4A4F66" strokeWidth={10} />
        {bulbs.map((_, i) => {
          const on = Math.floor(t * 8 + i) % 3 === 0;
          const per = i / bulbs.length;
          const bx = per < 0.5 ? 145 + per * 2 * 790 : 145 + (per - 0.5) * 2 * 790;
          const by = per < 0.5 ? 425 : 1235;
          return <circle key={i} cx={bx} cy={by} r={9} fill={on ? C.yellow : "#6B5A2A"} />;
        })}
      </Svg>
      <div style={{ position: "absolute", top: 450, width: 1080, textAlign: "center", fontFamily: F.body, fontWeight: 800, fontSize: 40, letterSpacing: 8, color: C.yellow, opacity: ease(ramp(t, L("14"), L("14") + 0.3)) }}>ИТОГОВОЕ ВРЕМЯ</div>
      <div style={{ position: "absolute", top: 520, left: 165, right: 165 }}>
        {rows.map(([n, u], i) => {
          const k = ease(ramp(t, at[i], at[i] + 0.2));
          const rolling = t > at[i] - 0.2 && t < at[i] + 0.25;
          const shown = rolling ? n.replace(/\d/g, (_, j) => String(Math.floor(random(`d${i}${j}${Math.floor(t * 24)}`) * 10))) : t >= at[i] ? n : n.replace(/\d/g, "0");
          return (
            <div key={u} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", margin: "4px 0", opacity: lerp(0.35, 1, k) }}>
              <div style={{ display: "flex", gap: 8 }}>
                {shown.split("").map((ch, j) =>
                  ch === "." ? (
                    <span key={j} style={{ fontFamily: F.display, fontSize: 80, color: C.paper, alignSelf: "flex-end" }}>.</span>
                  ) : (
                    <div key={j} style={{ position: "relative", width: 76, height: 104, background: "#15161F", borderRadius: 10, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "inset 0 -4px 0 #000" }}>
                      <span style={{ fontFamily: F.display, fontSize: 84, color: i === 0 ? C.yellow : C.paper }}>{ch}</span>
                      <div style={{ position: "absolute", left: 0, right: 0, top: 50, height: 4, background: "#000" }} />
                    </div>
                  ),
                )}
              </div>
              <span style={{ fontFamily: F.body, fontWeight: 800, fontSize: 40, letterSpacing: 5, color: "#C7C2B8" }}>{u}</span>
            </div>
          );
        })}
      </div>
      <Stamp t={t} at={LE("15") + 0.05} text="САМЫЙ МЕДЛЕННЫЙ" x={540} y={1240} color={C.yellow} size={76} rot={-5} solid />
    </AbsoluteFill>
  );
};

// ======================= 10. FAMILY PORTRAIT =======================
export const SceneFamily: React.FC<{ t: number }> = ({ t }) => {
  const s = L("16");
  const span = LE("16") - s;
  const tops = ["#C0392B", "#2E6BD9", "#E9C46A", "#3B9C6B", "#6C4F8C", "#D97E3A", "#F4F1EA", "#E85D75", "#4AA3A2", "#8B5A2B"];
  type P = { x: number; y: number; s: number; kind: "man" | "woman" | "kid" | "old" | "oldwoman"; at: number; top: string; hair?: string };
  const back: P[] = Array.from({ length: 6 }, (_, i) => ({ x: 210 + i * 132, y: 940, s: 0.56, kind: i % 2 ? "woman" : "man", at: s + 0.5 * span + i * 0.1, top: tops[i] }));
  const mid: P[] = [
    { x: 455, y: 1085, s: 0.62, kind: "old", at: s + 0.05, top: "#3A3A46" },
    { x: 625, y: 1085, s: 0.62, kind: "oldwoman", at: s + 0.35 * span, top: "#8E3B46" },
  ];
  const front: P[] = Array.from({ length: 10 }, (_, i) => ({ x: 200 + i * 76, y: 1225, s: 0.5, kind: "kid", at: s + 0.72 * span + i * 0.06, top: tops[(i + 3) % tops.length], hair: ["#1E1A1A", "#2A1A10", "#3A2A1A"][i % 3] }));
  const draw = (p: P, i: number) => {
    const k = ease(ramp(t, p.at, p.at + 0.25));
    if (k === 0) return null;
    return (
      <g key={i} transform={`translate(${p.x} ${p.y}) scale(${k}) translate(${-p.x} ${-p.y})`}>
        <Person x={p.x} y={p.y} s={p.s} kind={p.kind} top={p.top} hairC={p.hair ?? C.hair} mustache={p.kind === "old"} t={t} wave={p.kind === "kid" && i % 3 === 0 ? 1 : 0} />
      </g>
    );
  };
  const count = (arr: P[]) => arr.filter((p) => t >= p.at).length;
  return (
    <AbsoluteFill>
      <Svg>
        <rect x={-100} y={-100} width={1280} height={2120} fill="url(#wallpaper)" transform={`translate(${(t * 12) % 90 - 45} ${(t * 8) % 90 - 45})`} />
        {/* ornate frame */}
        <rect x={60} y={490} width={960} height={810} rx={20} fill="#B8862E" />
        <rect x={80} y={510} width={920} height={770} rx={12} fill="none" stroke="#E8C46A" strokeWidth={10} />
        {[[80, 510], [1000, 510], [80, 1280], [1000, 1280]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={34} fill="#E8C46A" stroke="#8A6420" strokeWidth={6} />)}
        <rect x={110} y={540} width={860} height={710} fill="#D7C7A6" />
        <path d="M110 1020 Q540 960 970 1020 V1250 H110Z" fill="#B9A47D" />
        <rect x={110} y={540} width={860} height={710} fill="url(#halftone)" />
        <Motes t={t} n={18} c="#E8C46A" o={0.6} seed="fm" />
        {back.map(draw)}
        {mid.map(draw)}
        {front.map(draw)}
      </Svg>
      <div style={{ position: "absolute", top: 320, width: 1080, textAlign: "center", fontFamily: F.display, fontSize: 76, color: C.ink, opacity: ease(ramp(t, s, s + 0.3)), textShadow: `5px 5px 0 ${C.yellow}` }}>«ПУТЬ БЫЛ ДОЛГИЙ»</div>
      <div style={{ position: "absolute", top: 418, width: 1080, display: "flex", justifyContent: "center", gap: 18 }}>
        {[
          ["1", "ЖЕНА", mid.slice(1)],
          [String(count(back)), "ДЕТЕЙ", back],
          [String(count(front)), "ВНУКОВ", front],
        ].map(([n, label, arr], i) => (
          <div key={i} style={{ background: C.ink, color: C.paper, borderRadius: 12, padding: "8px 20px", fontFamily: F.body, fontWeight: 800, fontSize: 30, letterSpacing: 3, opacity: count(arr as P[]) > 0 ? 1 : 0.0 }}>
            <span style={{ color: C.yellow, fontFamily: F.display, fontSize: 40 }}>{n as string}</span> {label as string}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ======================= END CARD =======================
export const EndCard: React.FC<{ t: number }> = ({ t }) => {
  const s = T.endCardStart;
  const k = ease(ramp(t, s, s + 0.4));
  return (
    <AbsoluteFill style={{ background: C.ink, alignItems: "center", justifyContent: "center" }}>
      <Svg>
        {Array.from({ length: 24 }).map((_, i) => (
          <path key={i} d="M540 900 L-1400 800 L-1400 1000Z" fill="#fff" opacity={0.04} transform={`rotate(${i * 15 + t * 5} 540 900)`} />
        ))}
        <g transform="translate(540 1380)">
          <Runner t={t} x={0} y={0} s={0.8} bib="822" />
        </g>
      </Svg>
      <div style={{ transform: `scale(${lerp(0.7, 1, k)}) rotate(-4deg)`, opacity: k, background: C.yellow, padding: "10px 50px", borderRadius: 16, boxShadow: `12px 12px 0 ${C.red}` }}>
        <div style={{ fontFamily: F.display, fontSize: 210, color: C.ink, letterSpacing: 6 }}>АБСУРД</div>
      </div>
      <div style={{ marginTop: 60, fontFamily: F.body, fontWeight: 800, fontSize: 44, letterSpacing: 5, color: C.paper, opacity: ease(ramp(t, s + 0.5, s + 0.9)) }}>ВСЁ БЫЛО НА САМОМ ДЕЛЕ</div>
      <div style={{ marginTop: 26, fontFamily: F.body, fontWeight: 700, fontSize: 38, color: "#B9B2A6", opacity: ease(ramp(t, s + 0.9, s + 1.3)) }}>Подпишись, чтобы не пропустить</div>
    </AbsoluteFill>
  );
};
