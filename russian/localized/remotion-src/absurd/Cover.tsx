import "@fontsource/anton/400.css";
import "@fontsource/montserrat/700.css";
import "@fontsource/montserrat/800.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { C, Defs, F } from "./art";

// Thumbnail / cover for ABSURD #1. Text stays in the centre band TikTok and Shorts never cover.
export const Absurd01Cover: React.FC = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(["400 10px Anton", "800 10px Montserrat"].map((f) => document.fonts.load(f, "Aa1 АаЁё"))).then(() => continueRender(handle));
  }, [handle]);
  return (
    <AbsoluteFill style={{ background: C.yellow }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <Defs />
        {/* sunburst */}
        {Array.from({ length: 24 }).map((_, i) => (
          <path key={i} d="M540 1180 L-1600 1060 L-1600 1300Z" fill="#E8A915" opacity={0.5} transform={`rotate(${i * 15} 540 1180)`} />
        ))}
        <rect width={1080} height={1920} fill="url(#halftone)" />

        {/* stopwatch, top right, tilted */}
        <g transform="translate(860 640) rotate(14) scale(.42)">
          <rect x={-34} y={-372} width={68} height={50} rx={10} fill="url(#metal)" stroke={C.ink} strokeWidth={10} />
          <rect x={-56} y={-400} width={112} height={36} rx={14} fill="url(#metal)" stroke={C.ink} strokeWidth={10} />
          <circle r={318} fill="url(#metal)" stroke={C.ink} strokeWidth={14} />
          <circle r={286} fill={C.ink} />
          <circle r={272} fill={C.cream} />
          {Array.from({ length: 60 }).map((_, i) => (
            <line key={i} x1={0} y1={-262} x2={0} y2={i % 5 ? -246 : -222} stroke={C.ink} strokeWidth={i % 5 ? 5 : 11} transform={`rotate(${i * 6})`} />
          ))}
          <path d="M-8 40 L0 -250 L8 40Z" fill={C.red} transform="rotate(130)" />
          <circle r={22} fill={C.red} />
          <path d="M-230 -110 A250 250 0 0 1 -60 -250 L-40 -210 A210 210 0 0 0 -190 -90Z" fill="#fff" opacity={0.45} />
        </g>

        {/* couch + sleeper */}
        <g transform="translate(540 1300) scale(1.08)">
          <ellipse cx={0} cy={120} rx={460} ry={30} fill="#000" opacity={0.2} />
          <rect x={-380} y={-260} width={760} height={240} rx={60} fill="#3B7D5E" stroke={C.ink} strokeWidth={10} />
          {[-250, -60, 130].map((x) => (
            <g key={x}>
              <rect x={x - 20} y={-240} width={180} height={200} rx={30} fill="#448C6A" />
              {[0, 1].map((r) => [0, 1, 2].map((c) => <circle key={`${r}${c}`} cx={x + 20 + c * 50} cy={-200 + r * 70} r={5} fill="#2E6349" />))}
            </g>
          ))}
          <rect x={-420} y={-60} width={840} height={150} rx={40} fill="#3B7D5E" stroke={C.ink} strokeWidth={10} />
          <rect x={-450} y={-150} width={120} height={240} rx={55} fill="#346F53" stroke={C.ink} strokeWidth={10} />
          <rect x={330} y={-150} width={120} height={240} rx={55} fill="#346F53" stroke={C.ink} strokeWidth={10} />
          {[-360, 360].map((x) => <rect key={x} x={x - 10} y={90} width={20} height={40} fill={C.woodD} />)}
          {/* body */}
          <path d="M-190 -150 Q-200 -110 -186 -78 L10 -74 Q24 -112 10 -152 Z" fill="#FAFAF5" stroke={C.ink} strokeWidth={4} />
          <g transform="translate(-92 -114) rotate(-3)">
            <rect x={-38} y={-24} width={76} height={46} rx={4} fill="#fff" stroke={C.ink} strokeWidth={4} />
            <text x={0} y={14} textAnchor="middle" fontFamily={F.display} fontSize={34} fill={C.ink}>822</text>
          </g>
          <path d="M6 -150 L100 -142 L104 -84 L6 -78 Z" fill={C.navy} />
          <path d="M100 -128 L320 -120" stroke={C.skinSh} strokeWidth={22} strokeLinecap="round" />
          <path d="M100 -98 L318 -100" stroke={C.skin} strokeWidth={22} strokeLinecap="round" />
          <g transform="translate(330 -110)">
            <path d="M-8 -6 L26 -6 Q34 -2 32 8 L-10 8Z" fill="#3A2E2E" transform="rotate(-80)" />
            <path d="M14 -6 L48 -6 Q56 -2 54 8 L12 8Z" fill="#2A2222" transform="rotate(-80)" />
          </g>
          <path d="M-170 -84 Q-80 -60 0 -82" stroke={C.skin} strokeWidth={18} fill="none" strokeLinecap="round" />
          {/* head on pillow */}
          <g transform="translate(-250 -110)">
            <ellipse cx={0} cy={10} rx={80} ry={44} fill={C.cream} stroke={C.ink} strokeWidth={4} />
            <circle cx={30} cy={-18} r={44} fill={C.skin} />
            <path d="M-6 -36 Q20 -74 66 -48 Q52 -40 30 -44 Q4 -40 -6 -36Z" fill={C.hair} />
            <path d="M40 -24 q10 6 20 0" stroke={C.ink} strokeWidth={4} fill="none" strokeLinecap="round" />
            <ellipse cx={46} cy={6} rx={9} ry={9} fill="#5A2A2A" />
            <circle cx={16} cy={-4} r={9} fill={C.red} opacity={0.3} />
            {/* drool bubble */}
            <circle cx={66} cy={0} r={14} fill="#BFE3F8" stroke="#7FC3F0" strokeWidth={3} opacity={0.9} />
          </g>
        </g>
        {/* Zzz */}
        {[
          [330, 1010, 70],
          [400, 900, 100],
          [490, 760, 140],
        ].map(([x, y, s], i) => (
          <text key={i} x={x} y={y} fontFamily={F.display} fontSize={s} fill="#3C4A8C" stroke="#fff" strokeWidth={8} paintOrder="stroke" transform={`rotate(-12 ${x} ${y})`}>
            Z
          </text>
        ))}
      </svg>

      {/* series tag */}
      <div style={{ position: "absolute", top: 250, width: 1080, display: "flex", justifyContent: "center", gap: 14, alignItems: "center" }}>
        <div style={{ padding: "6px 20px", borderRadius: 8, background: C.ink, fontFamily: F.display, fontSize: 48, letterSpacing: 5, color: C.yellow, transform: "rotate(-3deg)" }}>ABSURD</div>
        <div style={{ fontFamily: F.body, fontWeight: 800, fontSize: 32, letterSpacing: 4, color: C.ink }}>HISTORY</div>
      </div>

      {/* headline */}
      <div style={{ position: "absolute", top: 350, left: 70, right: 70, textAlign: "left", transform: "rotate(-3deg)" }}>
        <div style={{ fontFamily: F.display, fontSize: 250, lineHeight: 0.92, color: C.ink, textShadow: `10px 10px 0 ${C.red}` }}>54 YEARS</div>
        <div style={{ display: "inline-block", marginTop: 26, background: C.ink, color: "#fff", fontFamily: F.display, fontSize: 112, lineHeight: 1, padding: "8px 26px 12px", borderRadius: 14 }}>
          FOR <span style={{ color: C.yellow }}>1</span> MARATHON
        </div>
      </div>

      {/* punchline under the couch */}
      <div style={{ position: "absolute", top: 1500, width: 1080, display: "flex", justifyContent: "center" }}>
        <div style={{ background: C.red, color: "#fff", fontFamily: F.display, fontSize: 92, padding: "6px 34px 10px", borderRadius: 14, transform: "rotate(2deg)", boxShadow: `8px 8px 0 ${C.ink}` }}>
          HE TOOK A NAP.
        </div>
      </div>
    </AbsoluteFill>
  );
};
