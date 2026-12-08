import React from "react";
import { AbsoluteFill } from "remotion";
import { A, LogoLockup } from "../brand/archive";
import { M } from "./art";
import { SceneVictory } from "./scenes";

/** 9:16 cover for File #001: victory scene + big headline + brand lockup. */
export const EmuCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#6b3d8f" }}>
    <AbsoluteFill style={{ transform: "translateY(400px)" }}>
      <SceneVictory t={M.won + 1.25} />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(29,20,12,.55) 0%, rgba(29,20,12,0) 42%)" }} />
    <LogoLockup x={150} y={250} s={1.05} />
    <div
      style={{
        position: "absolute",
        top: 420,
        left: 70,
        right: 70,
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
      AUSTRALIA LOST
      <br />A WAR TO <span style={{ color: A.yellow }}>BIRDS</span>
    </div>
    <div style={{ position: "absolute", top: 1660, width: 1080, display: "flex", justifyContent: "center" }}>
      <div style={{ padding: "10px 28px", borderRadius: 12, background: A.red, border: `5px solid ${A.ink}`, fontFamily: "Montserrat, sans-serif", fontWeight: 800, fontSize: 44, letterSpacing: 4, color: "#fff", transform: "rotate(-3deg)" }}>
        FILE #001 · TRUE STORY
      </div>
    </div>
  </AbsoluteFill>
);
