import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { Beam, CAP, Defs, Far, INK, Lights, LookCtx, Stage, rr } from "./kit";
import { HeroBody, HeroHead } from "./chars";
import { Phone } from "./phone";

/** 9:16 cover in the film look. Title + face + phone sit inside the centre 3:4 band (y 240..1680) that profile grids show. */
export const Cover: React.FC = () => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(["800 10px Montserrat", "500 10px Inter", "600 10px Inter"].map((f) => document.fonts.load(f))).then(() => continueRender(handle));
  }, [handle]);

  return (
    <LookCtx.Provider value="film">
      <AbsoluteFill style={{ background: "#000" }}>
        <Defs />
        <AbsoluteFill style={{ filter: "contrast(1.1) saturate(0.88)" }}>
          <Stage bg="#121628" dir="b">
            <Far strong>
              <rect x={-500} y={-500} width={2100} height={3000} fill="#1e2440" />
              {/* the front door behind him, light under it, two feet */}
              <rect x={700} y={420} width={420} height={1000} fill="#4a3426" />
              <rect x={700} y={1408} width={420} height={14} fill="#ffcf7a" />
              <rect x={820} y={1406} width={60} height={18} fill="#0b0810" />
              <rect x={940} y={1406} width={60} height={18} fill="#0b0810" />
              <rect x={-60} y={300} width={360} height={480} fill="#0d1430" />
              <circle cx={190} cy={420} r={40} fill="#f3ead0" />
            </Far>
            <Beam id="cv-under" pts={[[700, 1422], [1120, 1422], [1300, 1700], [560, 1700]]} c="#ffc070" o={0.5} />
            <g transform="translate(500 790) scale(2.0) rotate(-4)">
              <HeroBody arm="down" legs={false} />
              <HeroHead wide={1} gaze={[0.75, 0.25]} brow={1} mouth="O" sweat={1} bedhead />
            </g>
            <g transform="translate(118 700) rotate(-5 540 1300) scale(0.8)">
              <Phone t={10} clock="2:14" msgs={[{ from: "them", text: "Don't open the door when they knock.", at: 0 }]} />
            </g>
            <Lights
              id="cv"
              dark={0.72}
              lights={[
                { x: 500, y: 1250, r: 1050, c: "#9fd0ff", i: 1, g: 0.5 },
                { x: 910, y: 1420, r: 380, c: "#ffb85c", i: 0.9, g: 0.6 },
              ]}
            />
          </Stage>
        </AbsoluteFill>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(40,70,120,.5), rgba(10,30,60,.55))", mixBlendMode: "soft-light" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, transparent 42%, rgba(0,0,0,.75) 100%)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.75) 0%, rgba(0,0,0,0) 34%)" }} />

        {/* title */}
        <div style={{ position: "absolute", top: 270, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
          <div style={{ fontFamily: CAP, fontWeight: 800, fontSize: 84, color: "#fff", whiteSpace: "nowrap", WebkitTextStroke: `16px ${INK}`, paintOrder: "stroke", letterSpacing: 1 }}>
            A TEXT FROM
          </div>
          <div
            style={{
              fontFamily: CAP,
              fontWeight: 800,
              fontSize: 104,
              lineHeight: 1,
              whiteSpace: "nowrap",
              color: "#ff3b4e",
              WebkitTextStroke: `20px ${INK}`,
              paintOrder: "stroke",
              textShadow: "0 0 46px rgba(255,59,78,.55)",
            }}
          >
            MY OWN NUMBER
          </div>
        </div>
        {/* part tag */}
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <g transform="translate(540 1730)">
            <path d={rr(-130, -44, 260, 88, 20)} fill="#ff3b4e" stroke={INK} strokeWidth={8} />
            <text textAnchor="middle" y={20} fontFamily={CAP} fontWeight={800} fontSize={56} fill="#fff">
              PART 1
            </text>
          </g>
        </svg>
      </AbsoluteFill>
    </LookCtx.Provider>
  );
};

