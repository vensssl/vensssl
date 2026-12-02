import React from "react";
import { AbsoluteFill } from "remotion";
import { Defs, Spotlight } from "../dayone/kit";
import { MONO, RED } from "./Cards";
import { useGetUpFonts } from "./GetUp";
import { KNEEL, SIT, STAND, Stick, mix } from "./Stick";

const FLOOR = 1420;

/** Cover for Get Up (1080x1920 still): three runners down, one getting back up under the light. */
export const GetUpCover: React.FC = () => {
  useGetUpFonts();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 60% 30% at 70% 64%, #1d0b0b 0%, #070505 55%, #000 85%)" }} />
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <Defs />
        {[170, 390, 610].map((x) => <Spotlight key={x} x={x} floor={FLOOR} top={930} spread={110} on={0.22} />)}
        <Spotlight x={790} floor={FLOOR} top={900} spread={190} on={1.15} />
        <rect x={40} y={FLOOR} width={1000} height={3} fill="url(#floorFade)" />
        {[170, 390, 610].map((x, i) => (
          <g key={x}>
            <Stick pose={SIT} x={x - 20} y={FLOOR} s={0.92} color="#6e6e6e" glow={0.2} opacity={0.7} />
            <text x={x} y={FLOOR - 170} textAnchor="middle" fill="#4a4a4a" style={{ font: `700 21px ${MONO}`, letterSpacing: 3 }}>{["TALENT", "LUCK", "MOTIVATION"][i]}</text>
          </g>
        ))}
        <Stick pose={mix(KNEEL, STAND, 0.4)} x={770} y={FLOOR} s={1.25} accent={RED} glow={1.6} />
        <text x={800} y={FLOOR - 275} textAnchor="middle" fill={RED} style={{ font: `700 24px ${MONO}`, letterSpacing: 4, filter: `drop-shadow(0 0 10px ${RED})` }}>YOU</text>
      </svg>

      <div style={{ position: "absolute", top: 260, left: 0, right: 0, textAlign: "center" }}>
        <div style={{ font: `700 30px ${MONO}`, letterSpacing: 8, color: "#bdbdbd" }}>HOW MANY TIMES DO YOU</div>
        <div style={{ font: "400 250px Anton, sans-serif", lineHeight: 0.95, color: "#fff", marginTop: 20, letterSpacing: 2, textShadow: "0 0 40px rgba(255,255,255,.25)" }}>GET BACK</div>
        <div style={{ font: "400 330px Anton, sans-serif", lineHeight: 0.9, color: RED, letterSpacing: 4, textShadow: `0 0 34px ${RED}99, 0 0 90px ${RED}55` }}>UP?</div>
      </div>
      <div style={{ position: "absolute", top: 1510, left: 0, right: 0, textAlign: "center", font: `700 34px ${MONO}`, letterSpacing: 5, color: "#e8e8e8" }}>
        EVERYONE FALLS. <span style={{ color: RED }}>NOT EVERYONE</span> GETS UP.
      </div>

      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 65% at 50% 50%, transparent 50%, rgba(0,0,0,.75) 100%)" }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.18 }}>
        <filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={4} /><feColorMatrix type="saturate" values="0" /></filter>
        <rect width="100%" height="100%" filter="url(#g)" />
      </svg>
    </AbsoluteFill>
  );
};
