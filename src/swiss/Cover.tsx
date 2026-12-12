import React from "react";
import { AbsoluteFill } from "remotion";
import { A, LogoLockup } from "../brand/archive";
import { M } from "./art";
import { SceneBorder } from "./scenes";

/** 9:16 cover for File #003: shocked Swiss soldiers past the Liechtenstein sign + headline + brand lockup. */
export const SwissCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#e8e9e6" }}>
    <AbsoluteFill style={{ transform: "translateY(420px)" }}>
      <SceneBorder t={M.noticed + 0.25} />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(29,20,12,.55) 0%, rgba(29,20,12,0) 42%)" }} />
    <LogoLockup x={150} y={250} s={1.05} />
    <div
      style={{
        position: "absolute", top: 420, left: 50, right: 50, textAlign: "center", fontFamily: "Anton, sans-serif", fontSize: 140, lineHeight: 1.0,
        letterSpacing: 2, color: A.white, WebkitTextStroke: `18px ${A.ink}`, paintOrder: "stroke", transform: "rotate(-2deg)",
      }}
    >
      SWITZERLAND KEEPS
      <br />
      INVADING <span style={{ color: A.yellow }}>BY ACCIDENT</span>
    </div>
    <div style={{ position: "absolute", top: 1660, width: 1080, display: "flex", justifyContent: "center" }}>
      <div style={{ padding: "10px 28px", borderRadius: 12, background: A.red, border: `5px solid ${A.ink}`, fontFamily: "Montserrat, sans-serif", fontWeight: 800, fontSize: 44, letterSpacing: 4, color: "#fff", transform: "rotate(-3deg)" }}>
        FILE #003 · TRUE STORY
      </div>
    </div>
  </AbsoluteFill>
);
