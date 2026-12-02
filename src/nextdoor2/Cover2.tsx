import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { CAP, Defs, Far, INK, Lights, LookCtx, Stage, rr } from "../nextdoor/kit";
import { Hand, Phone } from "../nextdoor/phone";
import { Silhouette } from "./props";

/** Part 2 cover, same layout as Part 1's: title on top, the phone in the centre 3:4 band, part tag at the bottom. */
export const Cover2: React.FC = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(["800 10px Montserrat", "500 10px Inter", "600 10px Inter", "700 10px Inter"].map((f) => document.fonts.load(f))).then(() => continueRender(handle));
  }, [handle]);

  return (
    <LookCtx.Provider value="film">
      <AbsoluteFill style={{ background: "#000" }}>
        <Defs />
        <AbsoluteFill style={{ filter: "contrast(1.1) saturate(0.9)" }}>
          <Stage bg="#0e1020" dir="b">
            <Far strong>
              <rect x={-500} y={-500} width={2100} height={3000} fill="#1a2038" />
              {/* the dark doorway behind the phone, with her standing in it */}
              <rect x={700} y={560} width={380} height={1200} fill="#030206" />
              <rect x={700} y={560} width={380} height={1200} fill="url(#cvhall)" />
              <rect x={670} y={530} width={30} height={1230} fill="#5a4a3e" />
              <defs>
                <radialGradient id="cvhall" cx="0.5" cy="0.45" r="0.6">
                  <stop offset="0" stopColor="#5a6a9a" />
                  <stop offset="0.6" stopColor="#1c2238" />
                  <stop offset="1" stopColor="#030206" />
                </radialGradient>
              </defs>
              <g transform="translate(900 860) scale(0.82)">
                <Silhouette o={1} />
              </g>
            </Far>
            <g transform="translate(-40 330) rotate(-5 540 1200) scale(0.76)">
              <Phone t={10} clock="6:44" contact={{ name: "Mom", sub: "mobile", mom: true }} date="Today · 6:44 PM" msgs={[{ from: "them", text: "I'm already inside.", at: 0 }]} hl={{ word: "inside", at: 0 }} />
              <Hand />
            </g>
            <Lights
              id="cv2"
              dark={0.7}
              lights={[
                { x: 380, y: 1150, r: 900, c: "#9fd0ff", i: 1, g: 0.4 },
                { x: 900, y: 1000, r: 620, c: "#8a9ad0", i: 1, g: 0.25 },
              ]}
            />
          </Stage>
        </AbsoluteFill>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(40,70,120,.5), rgba(10,30,60,.55))", mixBlendMode: "soft-light" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, transparent 42%, rgba(0,0,0,.75) 100%)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.8) 0%, rgba(0,0,0,0) 34%)" }} />

        <div style={{ position: "absolute", top: 270, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
          <div style={{ fontFamily: CAP, fontWeight: 800, fontSize: 92, color: "#fff", whiteSpace: "nowrap", WebkitTextStroke: `16px ${INK}`, paintOrder: "stroke", letterSpacing: 1 }}>
            “I'M ALREADY
          </div>
          <div
            style={{
              fontFamily: CAP,
              fontWeight: 800,
              fontSize: 132,
              lineHeight: 1,
              whiteSpace: "nowrap",
              color: "#ff3b4e",
              WebkitTextStroke: `20px ${INK}`,
              paintOrder: "stroke",
              textShadow: "0 0 46px rgba(255,59,78,.55)",
            }}
          >
            INSIDE”
          </div>
        </div>
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <g transform="translate(540 1730)">
            <path d={rr(-130, -44, 260, 88, 20)} fill="#ff3b4e" stroke={INK} strokeWidth={8} />
            <text textAnchor="middle" y={20} fontFamily={CAP} fontWeight={800} fontSize={56} fill="#fff">
              PART 2
            </text>
          </g>
        </svg>
      </AbsoluteFill>
    </LookCtx.Provider>
  );
};
