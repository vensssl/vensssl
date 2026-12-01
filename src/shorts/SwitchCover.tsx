import "@fontsource/anton/400.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { C, Defs, Figure, FONT, Spotlight, neon } from "../dayone/kit";
import { Rain, Toggle } from "./Switch";

const CYAN = "#3FE6D6";
const FLOOR = 1150;

/** Movie-poster cover for The Switch (1080x1920 still). */
export const SwitchCover: React.FC = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(["400 10px Anton", "800 10px Montserrat", "700 10px Montserrat"].map((f) => document.fonts.load(f))).then(() => continueRender(handle));
  }, [handle]);

  return (
    <AbsoluteFill style={{ background: "#04060a" }}>
      {/* cold key light behind the switch */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 55% 32% at 62% 47%, #0f3a3a 0%, #071214 55%, #04060a 85%)" }} />
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <Defs />
        <radialGradient id="flare">
          <stop offset="0" stopColor="#ffffff" stopOpacity={0.9} />
          <stop offset="0.25" stopColor={CYAN} stopOpacity={0.55} />
          <stop offset="1" stopColor={CYAN} stopOpacity={0} />
        </radialGradient>
        <Spotlight x={470} floor={FLOOR} on={1} spread={200} top={170} />
        <rect x={60} y={FLOOR} width={960} height={2} fill="url(#floorFade)" />
        {/* reflection of the switch on the wet floor */}
        <ellipse cx={700} cy={FLOOR + 30} rx={170} ry={22} fill={CYAN} opacity={0.16} />
        <Toggle x={700} y={900} s={1.3} on={1} />
        {/* anamorphic flare across the switch */}
        <ellipse cx={700} cy={846} rx={520} ry={5} fill="url(#flare)" opacity={0.9} />
        <ellipse cx={700} cy={846} rx={90} ry={40} fill="url(#flare)" opacity={0.5} />
        <Figure x={470} y={FLOOR} s={1.5} t={1.3} seed={3} arm={-97} glow={1.1} />
        <Rain t={3.3} amt={0.9} />
      </svg>

      {/* title block */}
      <div style={{ position: "absolute", top: 300, left: 0, right: 0, textAlign: "center" }}>
        <div style={{ font: `700 26px ${FONT}`, letterSpacing: 12, color: C.dim }}>A STORY ABOUT DISCIPLINE</div>
        <div style={{ font: "400 168px Anton, sans-serif", lineHeight: 0.92, color: C.ink, marginTop: 18, letterSpacing: 4, textShadow: "0 6px 30px rgba(0,0,0,.8)" }}>FLIP THE</div>
        <div style={{ font: "400 236px Anton, sans-serif", lineHeight: 0.9, color: CYAN, letterSpacing: 6, textShadow: `0 0 30px ${CYAN}99, 0 0 80px ${CYAN}55` }}>SWITCH</div>
      </div>

      {/* hook line */}
      <div style={{ position: "absolute", top: 1180, left: 0, right: 0, textAlign: "center" }}>
        <div style={{ font: `800 46px ${FONT}`, color: C.ink, letterSpacing: 2, textShadow: "0 4px 18px rgba(0,0,0,.9)" }}>
          MOTIVATION DIES ON <span style={{ color: C.red, textShadow: `0 0 20px ${C.red}88` }}>FRIDAY</span>
        </div>
        <div style={{ font: `700 22px ${FONT}`, color: C.dim, letterSpacing: 9, marginTop: 34 }}>PART 3 · THE DISCIPLINE SERIES</div>
      </div>

      {/* film finish: vignette and letterbox edges */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 65% at 50% 50%, transparent 50%, rgba(0,0,0,.75) 100%)" }} />
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 90, background: "#000" }} />
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: 90, background: "#000" }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.2 }}>
        <filter id="g">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={4} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#g)" />
      </svg>
      <span style={{ display: "none" }}>{neon(CYAN)}</span>
    </AbsoluteFill>
  );
};
