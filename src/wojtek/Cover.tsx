import React from "react";
import { AbsoluteFill } from "remotion";
import { A, LogoLockup } from "../brand/archive";
import { M } from "./art";
import { SceneCorporal } from "./scenes";

/** 9:16 cover for File #002: saluting corporal Wojtek + big headline + brand lockup. */
export const WojtekCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#fbf8f0" }}>
    <AbsoluteFill style={{ transform: "translateY(260px)" }}>
      <SceneCorporal t={M.corporal + 0.33} />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(29,20,12,.5) 0%, rgba(29,20,12,0) 40%)" }} />
    <LogoLockup x={150} y={250} s={1.05} />
    <div
      style={{
        position: "absolute",
        top: 420,
        left: 60,
        right: 60,
        textAlign: "center",
        fontFamily: "Anton, sans-serif",
        fontSize: 150,
        lineHeight: 1.0,
        letterSpacing: 2,
        color: A.white,
        WebkitTextStroke: `18px ${A.ink}`,
        paintOrder: "stroke",
        transform: "rotate(-2deg)",
      }}
    >
      POLAND'S ARMY
      <br />
      PROMOTED A <span style={{ color: A.yellow }}>BEAR</span>
    </div>
    <div style={{ position: "absolute", top: 1660, width: 1080, display: "flex", justifyContent: "center" }}>
      <div style={{ padding: "10px 28px", borderRadius: 12, background: A.red, border: `5px solid ${A.ink}`, fontFamily: "Montserrat, sans-serif", fontWeight: 800, fontSize: 44, letterSpacing: 4, color: "#fff", transform: "rotate(-3deg)" }}>
        FILE #002 · TRUE STORY
      </div>
    </div>
  </AbsoluteFill>
);
