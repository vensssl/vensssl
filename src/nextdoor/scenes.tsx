import React from "react";
import { random } from "remotion";
import { Beam, Contact, Far, FxText, INK, Lights, Sh, Stage, W, ease, easeIO, ell, hit, lerp, poly, ramp, rr, useLook, wob } from "./kit";
import { HeroBody, HeroHead, MomHead, Neighbor, Cop } from "./chars";
import { CallScreen, Hand, Msg, Phone } from "./phone";

/** t = absolute seconds, s = seconds since the scene started */
export type SP = { t: number; s: number };

const MSG1: Msg = { from: "them", text: "Don't open the door when they knock.", at: 5.2 };

// ============ shared sets ============

/** Night bedroom: window, nightstand with clock / Mom's photo / phone, bed. */
export const Bedroom: React.FC<{ t: number; sitting?: boolean; buzzAt: number; face: React.ComponentProps<typeof HeroHead>; clock?: string; screen?: string; jigEvery?: number }> = ({
  t,
  sitting,
  buzzAt,
  face,
  clock,
  screen = "#bfe0ff",
  jigEvery,
}) => {
  const lit = t >= buzzAt ? 1 : 0;
  const jt = jigEvery ? buzzAt + Math.floor(Math.max(0, t - buzzAt) / jigEvery) * jigEvery : buzzAt;
  const jig = hit(t, jt, 5, 0.5) + hit(t, jt + 0.55, 5, 0.4);
  const breathe = Math.sin(t * 1.6) * 4;
  return (
    <g>
      <Far>
        <rect x={-400} y={-400} width={1900} height={1660} fill="#2c3554" />
        <rect x={-400} y={1250} width={1900} height={1200} fill="#1c2033" />
        {/* window */}
        <Sh d={rr(110, 250, 420, 560, 8)} fill="#46527a" />
        <rect x={140} y={280} width={360} height={500} fill="#0d1430" />
        <circle cx={410} cy={380} r={48} fill="#f3ead0" />
        {[...Array(14)].map((_, i) => (
          <circle key={i} cx={160 + random(`sx${i}`) * 320} cy={300 + random(`sy${i}`) * 440} r={2 + random(`sr${i}`) * 3} fill="#fff" opacity={0.5 + 0.5 * Math.sin(t * 3 + i)} />
        ))}
        <path d="M 140 280 V 780 M 320 280 V 780 M 140 520 H 500" stroke="#46527a" strokeWidth={14} />
        <Sh d="M 70 220 Q 120 520 90 860 L 170 860 Q 190 500 170 220 Z" fill="#3b5a96" light="r" />
        <Sh d="M 570 220 Q 520 520 550 860 L 470 860 Q 450 500 470 220 Z" fill="#3b5a96" light="l" />
        <Sh d={rr(40, 200, 600, 30, 10)} fill="#5a4038" />
        {/* poster */}
        <Sh d={rr(760, 320, 220, 300, 6)} fill="#5f4a6e" />
        <path d="M 790 560 L 850 440 L 900 520 L 940 470 L 960 560 Z" fill="#3c2f48" />
        <circle cx={900} cy={400} r={26} fill="#c97c5d" opacity={0.8} />
      </Far>
      <Beam id="moon" pts={[[140, 280], [500, 280], [900, 1500], [300, 1600]]} c="#8fb0ff" o={0.3} />
      {/* bed */}
      <Sh d={rr(330, 820, 760, 330, 30)} fill="#5c4034" light="t" />
      <Sh d="M 330 1120 H 1090 V 1290 H 330 Z" fill="#e6e1d8" />
      {/* hero */}
      <g transform={sitting ? `translate(690 ${840 + breathe * 0.5}) scale(0.8)` : `translate(650 ${1015 + breathe * 0.2}) rotate(-12) scale(0.72)`}>
        {sitting && <HeroBody arm="down" legs={false} />}
        <Sh d={ell(sitting ? 0 : -10, sitting ? 400 : 60, 200, 80)} fill="#ebe6dd" o={sitting ? 0 : 1} />
        <HeroHead {...face} bedhead />
      </g>
      {/* blanket */}
      <Sh
        d={`M 300 ${sitting ? 1160 : 1110} C 520 ${(sitting ? 1120 : 1090) + breathe} 760 ${(sitting ? 1150 : 1100) - breathe} 1100 ${sitting ? 1130 : 1120} L 1100 1700 L 300 1700 Z`}
        fill="#3e6f78"
        light="t"
      />
      <path d={`M 360 ${sitting ? 1240 : 1200} Q 700 ${sitting ? 1210 : 1180} 1080 1230`} stroke={INK} strokeWidth={5} fill="none" opacity={0.35} />
      {/* nightstand */}
      <Sh d={rr(20, 1060, 330, 360, 10)} fill="#6b4a3a" light="t" />
      <Sh d={rr(10, 1040, 350, 40, 8)} fill="#7d5847" />
      <path d="M 50 1200 H 320 M 50 1310 H 320" stroke={INK} strokeWidth={5} />
      <circle cx={185} cy={1255} r={10} fill="#c9a66a" stroke={INK} strokeWidth={4} />
      <circle cx={185} cy={1365} r={10} fill="#c9a66a" stroke={INK} strokeWidth={4} />
      {/* clock */}
      <Sh d={rr(30, 960, 150, 84, 18)} fill="#24252d" />
      <rect x={44} y={974} width={122} height={56} rx={8} fill="#140708" />
      <text x={105} y={1018} textAnchor="middle" fill="#ff3b30" fontFamily="Inter" fontWeight={700} fontSize={42}>
        {clock ?? (sitting ? "11:47" : "2:14")}
      </text>
      {/* Mom's photo */}
      <g transform="translate(250 960) rotate(4)">
        <Sh d={rr(-62, -110, 124, 150, 6)} fill="#8a6a4a" />
        <rect x={-48} y={-96} width={96} height={122} fill="#a9c6d8" />
        <g transform="translate(0 -30) scale(0.3)">
          <MomHead />
        </g>
        <Sh d="M 30 -110 L 62 -110 L 62 -78 Z" fill="#111" k={0} />
      </g>
      {/* phone */}
      <g transform={`translate(${jig} 0)`}>
        <Sh d={poly([[120, 1050], [290, 1050], [306, 1068], [104, 1068]])} fill="#16171d" />
        <path d={poly([[126, 1053], [286, 1053], [298, 1065], [112, 1065]])} fill={lit ? screen : "#0a0a0d"} opacity={lit ? 0.9 + 0.1 * Math.sin(t * 10) : 1} />
      </g>
      <Lights
        id="bed"
        dark={0.61}
        lights={[
          { x: 330, y: 520, r: 560, c: "#7f9cff", i: 0.7, g: 0.35 },
          { x: 640, y: 1080, r: 420, c: "#7f9cff", i: 0.45, g: 0.1 },
          { x: 205, y: 1050, r: 520, c: "#a8d4ff", i: lit, g: 0.7 },
          { x: 105, y: 1000, r: 140, c: "#ff3b30", i: 0.6, g: 0.6 },
        ]}
      />
    </g>
  );
};

/** A blurred dark room behind phone close-ups. */
export const PhoneBackdrop: React.FC<{ t: number }> = ({ t }) => (
  <Far strong>
    <rect x={-600} y={-600} width={2300} height={3200} fill="#232a44" />
    <rect x={-500} y={140} width={420} height={560} fill="#0d1430" />
    <circle cx={-170} cy={260} r={50} fill="#f3ead0" opacity={0.8} />
    <rect x={-600} y={1500} width={2300} height={1200} fill="#3e6f78" />
    <rect x={980} y={300} width={300} height={360} fill="#5f4a6e" opacity={0.6 + 0.05 * Math.sin(t)} />
  </Far>
);

export const PhoneShot: React.FC<SP & { cam?: { x?: number; y?: number; s?: number; r?: number }; children: React.ReactNode; dark?: number }> = ({ t, cam, children, dark = 0.6 }) => (
  <Stage cam={{ x: 540, y: 1060, s: 1, r: -2, ...cam, ...{ s: (cam?.s ?? 1) * 1.12, y: (cam?.y ?? 1060) - 130 } }} bg="#141828" dir="b">
    <PhoneBackdrop t={t} />
    <g transform={`translate(${wob(t, 1) * 5} ${wob(t, 2) * 7}) rotate(${wob(t, 3) * 0.6} 540 1200)`}>
      {children}
      <Hand />
    </g>
    <Lights id="ph" dark={dark} lights={[{ x: 540, y: 1150, r: 1100, c: "#9fc8ff", i: 0.95, g: 0.18 }]} />
  </Stage>
);

/** Hero face close-up, lit from below by the phone. */
export const FaceShot: React.FC<SP & { face: React.ComponentProps<typeof HeroHead>; glow: number; zoom?: number; shake?: number }> = ({ t, s, face, glow, zoom = 0, shake = 0 }) => (
  <Stage cam={{ x: 540 + shake * wob(t * 9, 1), y: 1000 + shake * wob(t * 9, 2), s: 1 + zoom }} bg="#1a1f33" dir="b">
    <Far strong>
      <rect x={-500} y={-500} width={2100} height={3000} fill="#262e4a" />
      <rect x={-60} y={180} width={380} height={520} fill="#0d1430" />
      <circle cx={210} cy={300} r={44} fill="#f3ead0" />
      <rect x={760} y={260} width={260} height={340} fill="#5f4a6e" />
    </Far>
    <g transform={`translate(540 ${1000 + Math.sin(s * 1.6) * 6}) scale(2.45)`}>
      <HeroBody arm="down" legs={false} />
      <HeroHead {...face} bedhead />
    </g>
    {/* phone edge in the foreground */}
    <g transform="translate(540 1830) rotate(-8)">
      <Sh d={rr(-300, -40, 600, 400, 50)} fill="#16171d" />
      <rect x={-280} y={-36} width={560} height={30} rx={14} fill="#bfe0ff" opacity={glow} />
    </g>
    <Lights
      id="face"
      dark={0.64}
      lights={[
        { x: 540, y: 1500, r: 1000, c: "#9fd0ff", i: glow, g: 0.45 },
        { x: 120, y: 360, r: 420, c: "#7f9cff", i: 0.5, g: 0.2 },
      ]}
    />
  </Stage>
);

// ============ scenes ============

export const S01Bed: React.FC<SP> = ({ t, s }) => (
  <Stage cam={{ x: lerp(560, 470, easeIO(s / 3.6)), y: lerp(1000, 1030, s / 3.6), s: lerp(1.0, 1.28, easeIO(s / 3.6)) }} bg="#2c3554" dir="tl">
    <Bedroom
      t={t}
      buzzAt={1.82}
      face={{ blink: t < 2.25 ? 1 : t < 2.4 ? 1 - ramp(t, 2.25, 2.4) : 0, lid: 0.35, gaze: [-0.9, 0.4], brow: 0.3, mouth: "flat" }}
    />
  </Stage>
);

export const S02Text: React.FC<SP> = ({ t, s }) => (
  <PhoneShot t={t} s={s} cam={{ s: lerp(1.0, 1.06, s / 4) }}>
    <Phone t={t} clock="2:14" msgs={[MSG1]} numberMark={3.95} />
  </PhoneShot>
);

export const S03Glitch: React.FC<SP> = ({ t, s }) => (
  <FaceShot t={t} s={s} glow={1} zoom={0.04 * s} face={{ gaze: [0, 0.75], lid: 0.45, browL: 1, brow: -0.2, mouth: "frown", blink: t > 8.3 && t < 8.45 ? 1 : 0 }} />
);

export const S04Date: React.FC<SP> = ({ t, s }) => {
  const k = easeIO(ramp(s, 0, 0.9));
  const ring = ease(ramp(t, 9.85, 10.35));
  return (
    <PhoneShot t={t} s={s} cam={{ x: 540, y: lerp(1060, 870, k), s: lerp(1, 1.8, k), r: 0 }} dark={0.42}>
      <Phone t={t} clock="2:14" msgs={[MSG1]} />
      <ellipse
        cx={540}
        cy={895}
        rx={200}
        ry={42}
        fill="none"
        stroke="#ff3b4e"
        strokeWidth={7}
        strokeLinecap="round"
        strokeDasharray={1000}
        strokeDashoffset={1000 * (1 - ring)}
        transform="rotate(-3 540 895)"
      />
      {t >= 11.0 && <FxText x={540} y={1000} size={56} text="TOMORROW?" fill="#ff3b4e" s={0.6 + 0.4 * ease(ramp(t, 11.0, 11.2))} rot={-4} />}
    </PhoneShot>
  );
};

export const S05Clock: React.FC<SP> = ({ t, s }) => {
  const flip = t >= 12.3;
  const flash = flip ? 1 - ramp(t, 12.3, 12.6) : 0;
  return (
    <Stage cam={{ s: lerp(1, 1.12, s / 2), y: 960 }} bg="#141420" dir="t">
      <Far strong>
        <rect x={-500} y={-500} width={2100} height={3000} fill="#1f2438" />
        <rect x={-500} y={1260} width={2100} height={900} fill="#5a3e31" />
        <g transform="translate(860 700) scale(1.6)">
          <rect x={-62} y={-110} width={124} height={150} fill="#8a6a4a" />
        </g>
      </Far>
      <Contact x={540} y={1250} rx={420} o={0.7} />
      <Sh d={rr(120, 700, 840, 540, 80)} fill="#24252d" light="t" />
      <rect x={180} y={770} width={720} height={330} rx={30} fill="#120607" />
      <text x={540} y={1015} textAnchor="middle" fill="#ff3b30" fontFamily="Inter" fontWeight={700} fontSize={240} letterSpacing={6} opacity={0.97}>
        {flip ? "3:00" : "2:59"}
      </text>
      <text x={540} y={1015} textAnchor="middle" fill="#ff3b30" fontFamily="Inter" fontWeight={700} fontSize={240} letterSpacing={6} opacity={0.08}>
        8:88
      </text>
      <circle cx={232} cy={1160} r={14} fill="#ff3b30" opacity={0.4 + flash * 0.6} />
      <text x={262} y={1170} fill="#8d8d96" fontFamily="Inter" fontWeight={600} fontSize={28}>
        AM
      </text>
      <Sh d={rr(200, 1220, 120, 40, 10)} fill="#16171d" />
      <Sh d={rr(760, 1220, 120, 40, 10)} fill="#16171d" />
      <Lights id="clk" dark={0.68} lights={[{ x: 540, y: 930, r: 760, c: "#ff2a2a", i: 0.9 + flash * 0.3, g: 0.45 }]} tint="#06020a" />
    </Stage>
  );
};

const KNOCKS = [14.22, 15.0, 15.82];
export const S06Door: React.FC<SP> = ({ t, s }) => {
  const flat = useLook() === "flat";
  const shake = KNOCKS.reduce((a, k) => a + hit(t, k, 10, 0.3), 0);
  const feet = t >= 13.3;
  return (
    <Stage cam={{ s: lerp(1, 1.16, easeIO(s / 2.3)), y: lerp(1000, 960, s / 2.3), x: 540 + shake * 0.4 }} bg="#2f2a3d" dir="b">
      <Far>
        <rect x={-500} y={-500} width={2100} height={2120} fill="#3b3448" />
        <rect x={-500} y={1620} width={2100} height={900} fill="#2a2230" />
        <Sh d={rr(840, 700, 30, 30, 15)} fill="#c9a66a" />
        <path d="M 855 730 Q 880 860 860 980" stroke="#5a4b6e" strokeWidth={46} strokeLinecap="round" fill="none" />
      </Far>
      <g transform={`translate(${shake} 0)`}>
        <Sh d={rr(240, 490, 600, 1140, 6)} fill="#4e3a2e" light="b" />
        <Sh d={rr(270, 520, 540, 1100, 4)} fill="#6e4a34" light="b" />
        <Sh d={rr(320, 580, 440, 380, 6)} fill="#664330" k={0.5} />
        <Sh d={rr(320, 1020, 440, 520, 6)} fill="#664330" k={0.5} />
        <circle cx={540} cy={760} r={16} fill="#c9a66a" stroke={INK} strokeWidth={5} />
        <circle cx={540} cy={760} r={6} fill="#111" />
        <Sh d={ell(750, 1110, 30)} fill="#c9a66a" />
        <Sh d={rr(728, 1000, 44, 60, 10)} fill="#c9a66a" />
        <path d="M 735 920 Q 700 980 720 1010" stroke="#bfb6a8" strokeWidth={8} strokeDasharray="10 6" fill="none" />
      </g>
      {/* light under the door, broken by two feet */}
      <rect x={270} y={1614} width={540} height={12} fill="#ffcf7a" />
      {feet && (
        <g fill="#0b0810" opacity={ramp(t, 13.3, 13.6)}>
          <rect x={430} y={1612} width={70} height={16} />
          <rect x={580} y={1612} width={70} height={16} />
        </g>
      )}
      <Beam id="under" pts={[[270, 1626], [810, 1626], [1000, 1900], [80, 1900]]} c="#ffc070" o={0.55} />
      {KNOCKS.map((k, i) => {
        const p = ramp(t, k, k + 0.5);
        if (t < k || p >= 1) return null;
        return (
          <g key={k}>
            {flat && <FxText x={[380, 700, 520][i]} y={[680, 900, 600][i]} size={90} text="KNOCK" rot={[-12, 10, -4][i]} s={0.7 + 0.3 * ease(p * 3)} o={1 - p} />}
            {[...Array(8)].map((_, j) => (
              <circle key={j} cx={300 + random(`d${i}${j}`) * 480} cy={520 + p * 260 + random(`e${i}${j}`) * 80} r={3} fill="#d9c9a8" opacity={(1 - p) * 0.8} />
            ))}
          </g>
        );
      })}
      <Lights
        id="door"
        dark={0.7}
        lights={[
          { x: 540, y: 1650, r: 520, c: "#ffb85c", i: 1, g: 0.6 },
          { x: 540, y: 1000, r: 700, c: "#6070a0", i: 0.35, g: 0.05 },
        ]}
      />
    </Stage>
  );
};

export const S07Frozen: React.FC<SP> = ({ t, s }) => (
  <Stage cam={{ x: 540, y: lerp(1000, 820, easeIO(s / 1.5)), s: lerp(1.0, 1.25, easeIO(s / 1.5)) }} bg="#2a2438" dir="r">
    <Far strong>
      <rect x={-500} y={-500} width={2100} height={2160} fill="#352f45" />
      <rect x={-500} y={1660} width={2100} height={900} fill="#241e2c" />
      <Sh d={rr(820, 700, 300, 940, 4)} fill="#6e4a34" />
      <rect x={820} y={1630} width={300} height={10} fill="#ffcf7a" />
      <Sh d={rr(60, 600, 200, 260, 6)} fill="#4a4060" />
    </Far>
    <Contact x={540} y={1660} rx={220} />
    <g transform={`translate(${540 + wob(t * 12, 1) * 1.5} 760) scale(1.05)`}>
      <HeroBody arm="stiff" />
      <HeroHead wide={1} mouth="tight" sweat={ramp(s, 0.2, 0.8)} gaze={[0.55, 0]} brow={0.8} />
    </g>
    <Beam id="rim" pts={[[1100, 1640], [820, 1640], [500, 1200], [700, 1200]]} c="#ffc070" o={0.25} />
    <Lights
      id="frz"
      dark={0.66}
      lights={[
        { x: 980, y: 1640, r: 620, c: "#ffb85c", i: 0.9, g: 0.5 },
        { x: 560, y: 800, r: 420, c: "#7380b0", i: 0.45, g: 0.1 },
      ]}
    />
  </Stage>
);

/** Hall flicker: 1 = on. Stutters harder over "Just the hallway light, flickering." */
export const flick = (t: number) => {
  const k = Math.floor(t * 16);
  const hard = t > 19.9 ? 0.55 : 0.12;
  return random(`fl${k}`) < hard ? 0.15 + 0.3 * random(`fv${k}`) : 1;
};

/** Hallway seen straight across from the hero's door: opposite door 4B, lamp above. */
export const Corridor: React.FC<{ t: number; day?: boolean; open?: number; lamp?: number; inside?: React.ReactNode }> = ({ t, day, open = 0, lamp = 1, inside }) => {
  const wall = day ? "#d9c8a2" : "#b6a581";
  const carpet = day ? "#8a3b36" : "#6d2c2c";
  return (
    <g>
      <rect x={-600} y={-400} width={2300} height={2700} fill={wall} />
      {/* ceiling + floor in perspective (left/right hall vanishing) */}
      <path d="M -600 -400 H 1700 V 380 Q 540 300 -600 380 Z" fill={day ? "#efe6d2" : "#9c927a"} stroke={INK} strokeWidth={6} />
      <path d="M -600 1500 Q 540 1420 1700 1500 V 2400 H -600 Z" fill={carpet} stroke={INK} strokeWidth={6} />
      {[...Array(9)].map((_, i) => (
        <path key={i} d={`M ${-400 + i * 240} 1530 l 60 40 l -60 40 l -60 -40 Z`} fill="none" stroke={day ? "#a85a4a" : "#833a36"} strokeWidth={6} opacity={0.7} />
      ))}
      <rect x={-600} y={1440} width={2300} height={40} fill={day ? "#b59f7a" : "#8f7f62"} stroke={INK} strokeWidth={5} />
      {/* wall sconces */}
      {[-260, 1340].map((x) => (
        <g key={x}>
          <Sh d={rr(x - 26, 660, 52, 80, 18)} fill={day ? "#e8dcc0" : lamp > 0.5 ? "#ffe3a8" : "#7a7060"} />
        </g>
      ))}
      {/* door 4B */}
      <Sh d={rr(300, 560, 480, 900, 6)} fill="#5b3f2e" />
      <rect x={326} y={586} width={428} height={874} fill={day ? "#1b1512" : "#2a201a"} />
      {open > 0 && inside}
      {open > 0 ? (
        <Sh d={poly([[326, 586], [326 + 428 * (1 - open * 0.82), 586 + 40 * open], [326 + 428 * (1 - open * 0.82), 1460 - 30 * open], [326, 1460]])} fill="#7a5038" />
      ) : (
        <g>
          <Sh d={rr(326, 586, 428, 874, 4)} fill="#7a5038" />
          <Sh d={rr(370, 640, 340, 300, 6)} fill="#6e4730" k={0.4} />
          <Sh d={rr(370, 1000, 340, 400, 6)} fill="#6e4730" k={0.4} />
          <Sh d={ell(700, 1040, 22)} fill="#c9a66a" />
        </g>
      )}
      <Sh d={rr(470, 470, 140, 66, 8)} fill="#c9a66a" />
      <text x={540} y={518} textAnchor="middle" fill={INK} fontFamily="Inter" fontWeight={700} fontSize={44}>
        4B
      </text>
      {/* ceiling lamp */}
      <path d="M 540 -400 V 300" stroke={INK} strokeWidth={6} />
      <Sh d="M 470 300 H 610 L 640 360 H 440 Z" fill="#8f8a80" />
      <Sh d={ell(540, 372, 64, 22)} fill={day ? "#f4efe2" : lamp > 0.5 ? "#fff1c4" : "#6a6458"} />
      <Contact x={540} y={1500} rx={300} o={0.4} />
    </g>
  );
};

export const S08Peep: React.FC<SP> = ({ t, s }) => {
  const fl = flick(t);
  const r = lerp(140, 470, ease(ramp(s, 0, 0.6)));
  const film = useLook() === "film";
  return (
    <div style={{ position: "absolute", inset: 0, background: "#000" }}>
      <Stage cam={{ x: 540 + wob(t * 2, 4) * 6, y: 900, s: 0.86 + 0.03 * s }} bg="#000" dir="t">
        <Corridor t={t} lamp={fl} />
        <rect x={-600} y={-400} width={2300} height={2700} fill="#000" opacity={(1 - fl) * 0.62} />
        <Beam id="lamp" pts={[[470, 380], [610, 380], [1100, 1500], [-20, 1500]]} c="#ffe1a0" o={0.35 * fl} />
        <Lights id="peep" dark={0.72} lights={[{ x: 540, y: 380, r: 900, c: "#ffdf9c", i: fl, g: 0.55 }]} />
      </Stage>
      {/* fisheye mask */}
      <svg width={W} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="fe">
            <stop offset="0.55" stopColor="#000" stopOpacity={0} />
            <stop offset="0.93" stopColor="#000" stopOpacity={film ? 0.85 : 0.5} />
            <stop offset="1" stopColor="#000" stopOpacity={1} />
          </radialGradient>
          <mask id="pm">
            <rect width={W} height={1920} fill="#fff" />
            <circle cx={540} cy={960} r={r} fill="#000" />
          </mask>
        </defs>
        <circle cx={540} cy={960} r={r} fill="url(#fe)" />
        <rect width={W} height={1920} fill="#000" mask="url(#pm)" />
        <circle cx={540} cy={960} r={r} fill="none" stroke="#1a1a1a" strokeWidth={10} />
        {film && <ellipse cx={420} cy={790} rx={r * 0.35} ry={r * 0.12} fill="#fff" opacity={0.06} transform="rotate(-30 420 790)" />}
      </svg>
    </div>
  );
};

export const S09Buzz: React.FC<SP> = ({ t, s }) => (
  <FaceShot
    t={t}
    s={s}
    glow={t >= 22.95 ? 1 : 0.15}
    zoom={0.05 * s}
    shake={0}
    face={{ gaze: t >= 23.1 ? [0, 0.8] : [0.6, -0.1], wide: 0.5, brow: 0.7, mouth: "tight", sweat: 0.7 }}
  />
);

const MSG2: Msg = { from: "them", text: "Good. You listened.", at: 24.3 };
export const S10Good: React.FC<SP> = ({ t, s }) => (
  <PhoneShot t={t} s={s} cam={{ s: lerp(1.0, 1.08, s / 2), y: 1080 }}>
    <Phone t={t} clock="3:01" msgs={[{ ...MSG1, at: 0 }, MSG2]} />
  </PhoneShot>
);

const MSG3: Msg = { from: "me", text: "Who is this?", at: 28.4 };
export const S11Type: React.FC<SP> = ({ t, s }) => (
  <PhoneShot t={t} s={s} cam={{ s: 1.02, y: 1100 }}>
    <Phone t={t} clock="3:01" keyboard msgs={[{ ...MSG1, at: 0 }, { ...MSG2, at: 0 }, MSG3]} typed={{ text: "Who is this?", t0: 26.6, t1: 27.8, sendAt: 28.4 }} />
  </PhoneShot>
);

const MSG4: Msg = { from: "them", text: "You.", at: 30.88 };
const MSG5: Msg = { from: "them", text: "Eleven hours from now.", at: 31.75 };
export const S12Answer: React.FC<SP> = ({ t, s }) => {
  const punch = t >= 30.88 ? 0.12 * Math.exp(-(t - 30.88) * 3) + 0.08 : 0;
  return (
    <PhoneShot t={t} s={s} cam={{ s: 1 + punch, y: 1120, x: 540 + hit(t, 30.88, 12, 0.4) }}>
      <Phone t={t} clock="3:01" msgs={[{ ...MSG1, at: 0 }, { ...MSG2, at: 0 }, { ...MSG3, at: 0 }, MSG4, MSG5]} dots={[29.0, 30.88]} />
    </PhoneShot>
  );
};

export const S13Shock: React.FC<SP> = ({ t, s }) => (
  <FaceShot t={t} s={s} glow={1} zoom={0.25 * ease(ramp(s, 0, 0.9))} shake={4} face={{ wide: 1, gaze: [0, 0.1], brow: 1, mouth: "O", sweat: 1 }} />
);

/** Neighbour's kitchen glimpsed through the open door. */
const Inside: React.FC = () => (
  <g>
    <rect x={326} y={586} width={428} height={874} fill="#cdbb95" />
    <rect x={326} y={1240} width={428} height={220} fill="#7a5a40" />
    <rect x={520} y={700} width={180} height={240} fill="#fff6d8" stroke={INK} strokeWidth={5} />
    <Sh d={rr(400, 1110, 300, 30, 6)} fill="#8b5e3c" />
    <path d="M 430 1140 V 1300 M 670 1140 V 1300" stroke={INK} strokeWidth={10} />
    <Sh d={rr(540, 1072, 36, 40, 6)} fill="#f2f2f2" />
  </g>
);

export const S14Morning: React.FC<SP> = ({ t, s }) => {
  const push = easeIO(ramp(t, 36.9, 38.6));
  const open = 0.78 + 0.12 * ease(ramp(t, 36.95, 38.2));
  return (
    <Stage cam={{ x: 540, y: lerp(1000, 960, push), s: lerp(0.78, 1.25, push) + 0.02 * s }} bg="#d9c8a2" dir="tl">
      <Corridor t={t} day open={open} inside={<Inside />} />
      <Beam id="sun" pts={[[-600, 380], [-200, 380], [800, 1600], [-600, 1700]]} c="#fff0c8" o={0.4} />
      <Lights
        id="morn"
        dark={0.26}
        tint="#2a1a10"
        lights={[
          { x: 600, y: 820, r: 700, c: "#fff2d0", i: 0.9, g: 0.35 },
          { x: -200, y: 600, r: 900, c: "#fff0c8", i: 1, g: 0.4 },
        ]}
      />
    </Stage>
  );
};

export const Steam: React.FC<{ t: number; x: number; y: number }> = ({ t, x, y }) => (
  <g fill="none" strokeLinecap="round">
    {[0, 1, 2].map((i) => {
      const ph = (t * 0.5 + i / 3) % 1;
      const yy = y - ph * 260;
      return (
        <path
          key={i}
          d={`M ${x - 20 + i * 20} ${yy} q ${24 * Math.sin(t * 2 + i)} -40 0 -80 q ${-24 * Math.sin(t * 2 + i)} -40 0 -80`}
          stroke="#fff"
          strokeWidth={10}
          opacity={0.55 * Math.sin(ph * Math.PI)}
        />
      );
    })}
  </g>
);

export const S15Coffee: React.FC<SP> = ({ t, s }) => (
  <Stage cam={{ x: lerp(560, 540, s / 2.4), y: 1080, s: lerp(1.05, 1.22, easeIO(s / 2.4)) }} bg="#cdbb95" dir="tl">
    <Far strong>
      <rect x={-500} y={-500} width={2100} height={3000} fill="#cdbb95" />
      <rect x={140} y={260} width={520} height={560} fill="#fff6d8" />
      <path d="M 400 260 V 820 M 140 540 H 660" stroke="#a89470" strokeWidth={16} />
      <Sh d={rr(780, 400, 240, 400, 10)} fill="#8aa07a" />
    </Far>
    <Beam id="win" pts={[[140, 260], [660, 260], [1100, 1500], [400, 1600]]} c="#fff2cc" o={0.45} />
    {/* chair pushed back */}
    <g transform="rotate(-8 880 1300)">
      <Sh d={rr(780, 820, 34, 520, 8)} fill="#6e4a30" />
      <Sh d={rr(960, 820, 34, 520, 8)} fill="#6e4a30" />
      <Sh d={rr(770, 840, 240, 50, 10)} fill="#7d5636" />
      <Sh d={rr(770, 960, 240, 40, 10)} fill="#7d5636" />
    </g>
    {/* table */}
    <Sh d="M 20 1180 L 1060 1180 L 1180 1520 L -100 1520 Z" fill="#9a6a44" light="t" />
    <Sh d={rr(-100, 1520, 1280, 60, 4)} fill="#6e4a30" />
    {/* newspaper */}
    <Sh d={poly([[90, 1250], [430, 1230], [470, 1420], [110, 1450]])} fill="#ece7da" k={0.5} />
    {[0, 1, 2, 3, 4].map((i) => (
      <path key={i} d={`M ${130 + i * 4} ${1290 + i * 28} L ${400 + i * 6} ${1276 + i * 28}`} stroke="#9a968c" strokeWidth={8} />
    ))}
    {/* glasses */}
    <g fill="none" stroke={INK} strokeWidth={7}>
      <ellipse cx={720} cy={1420} rx={46} ry={26} />
      <ellipse cx={830} cy={1420} rx={46} ry={26} />
      <path d="M 766 1416 Q 775 1404 784 1416 M 674 1414 L 620 1390 M 876 1414 L 930 1392" />
    </g>
    {/* mug */}
    <Contact x={600} y={1350} rx={130} o={0.5} />
    <Sh d="M 470 1130 L 730 1130 L 712 1340 Q 600 1372 488 1340 Z" fill="#f4f1ea" light="l" />
    <path d="M 478 1210 Q 600 1228 722 1210" stroke="#3d6fa8" strokeWidth={24} fill="none" />
    <path d="M 728 1180 q 90 10 70 90 q -16 50 -80 46" fill="none" stroke={INK} strokeWidth={34} />
    <path d="M 728 1180 q 90 10 70 90 q -16 50 -80 46" fill="none" stroke="#f4f1ea" strokeWidth={18} />
    <Sh d={ell(600, 1130, 130, 30)} fill="#f4f1ea" k={0} />
    <path d={ell(600, 1134, 108, 20)} fill="#4a2a18" />
    <Steam t={t} x={600} y={1110} />
    <Lights id="cof" dark={0.27} tint="#2a1a10" lights={[{ x: 420, y: 560, r: 900, c: "#fff2cc", i: 1, g: 0.45 }, { x: 600, y: 1200, r: 500, c: "#fff2cc", i: 0.7, g: 0.2 }]} />
  </Stage>
);

const talk = (t: number) => (Math.floor(t * 9) % 3 === 0 ? "o" : Math.floor(t * 9) % 3 === 1 ? "flat" : "tight");
export const S16Cop: React.FC<SP> = ({ t, s }) => (
  <Stage cam={{ x: lerp(520, 560, s / 1.5), y: 1240, s: 1.12 }} bg="#d9c8a2" dir="tr">
    <Far strong>
      <Corridor t={t} day open={0.9} inside={<Inside />} />
    </Far>
    <Contact x={330} y={1810} rx={190} o={0.6} />
    <Contact x={800} y={1790} rx={170} o={0.6} />
    {/* flat: simple floor shadows so they stand on the carpet */}
    {useLook() === "flat" && (
      <g fill="#000" opacity={0.18}>
        <ellipse cx={330} cy={1812} rx={170} ry={22} />
        <ellipse cx={800} cy={1792} rx={150} ry={20} />
      </g>
    )}
    <g transform="translate(330 1090)">
      <Cop face={{ mouth: t < 44.67 ? talk(t) : "tight", gaze: [0.6, 0] }} write={s / 1.5} />
    </g>
    <g transform="translate(800 1118)">
      <HeroBody arm="down" />
      <HeroHead gaze={[-0.8, 0]} brow={0.9} mouth="frown" lid={0.15} />
    </g>
    <Lights id="cop" dark={0.26} tint="#2a1a10" lights={[{ x: 540, y: 700, r: 1100, c: "#fff2d0", i: 0.9, g: 0.3 }]} />
  </Stage>
);

/** CCTV: grey, high-angle hallway. Neighbour opens 4B at "3 a.m.", glitch, then nobody. */
export const S17Cctv: React.FC<SP> = ({ t, s }) => {
  const film = useLook() === "film";
  const doorOpen = ease(ramp(t, 42.6, 43.1));
  const walk = ramp(t, 43.1, 44.1);
  const gone = t >= 45.6;
  const glitch = t >= 45.1 && t < 45.9;
  const sec = Math.floor(12 + (t - 41.0) * 1);
  const ts = `12-01-2026  03:00:${String(sec).padStart(2, "0")}`;
  const rows = glitch ? [...Array(10)].map((_, i) => (random(`g${Math.floor(t * 20)}${i}`) - 0.5) * 120) : [];
  return (
    <div style={{ position: "absolute", inset: 0, background: "#000" }}>
      <div style={{ position: "absolute", inset: 0, filter: `grayscale(1) contrast(${film ? 1.25 : 1.1}) brightness(${film ? 0.9 : 1})` }}>
        <Stage cam={{ x: 540, y: 1000, s: lerp(1.0, 1.1, s / 5.4) }} bg="#555" dir="t">
          {/* high-angle corridor: vanishing to the far end */}
          <rect x={-200} y={-200} width={1500} height={2400} fill="#a8a294" />
          <path d={poly([[-200, 1900], [1300, 1900], [700, 720], [380, 720]])} fill="#6d5c58" stroke={INK} strokeWidth={6} />
          <path d={poly([[-200, -200], [380, 720], [380, 300], [-200, -200]])} fill="#8f897c" />
          <path d={poly([[1300, -200], [700, 720], [700, 300]])} fill="#8f897c" />
          <path d={poly([[-200, -200], [1300, -200], [700, 300], [380, 300]])} fill="#c8c2b4" stroke={INK} strokeWidth={6} />
          <path d={poly([[-200, 1900], [380, 720], [380, 300], [-200, -200]])} fill="#b2ab9c" stroke={INK} strokeWidth={6} />
          <path d={poly([[1300, 1900], [700, 720], [700, 300], [1300, -200]])} fill="#a39d8f" stroke={INK} strokeWidth={6} />
          <rect x={380} y={300} width={320} height={420} fill="#7c766a" stroke={INK} strokeWidth={6} />
          {/* doors on the right wall; 4B nearest */}
          <path d={poly([[1000, 680], [1150, 520], [1150, 1500], [1000, 1180]])} fill="#3c3a36" stroke={INK} strokeWidth={6} />
          <path
            d={poly([
              [1000, 680],
              [lerp(1150, 1010, doorOpen), lerp(520, 640, doorOpen)],
              [lerp(1150, 1010, doorOpen), lerp(1500, 1230, doorOpen)],
              [1000, 1180],
            ])}
            fill="#5e5a52"
            stroke={INK}
            strokeWidth={6}
          />
          <path d={poly([[760, 640], [830, 560], [830, 1000], [760, 900]])} fill="#5e5a52" stroke={INK} strokeWidth={5} />
          <path d={poly([[260, 560], [330, 640], [330, 900], [260, 1000]])} fill="#5e5a52" stroke={INK} strokeWidth={5} />
          {/* neighbour */}
          {!gone && doorOpen > 0.3 && (
            <g transform={`translate(${lerp(1080, 720, ease(walk))} ${lerp(860, 960, ease(walk))}) scale(${lerp(0.55, 0.6, walk)})`}>
              <Neighbor walk={walk < 1 ? walk * 2 : 0} face={{ gaze: t > 44.2 ? [0, -1] : [-0.6, 0], mouth: "flat", brow: 0 }} />
            </g>
          )}
          <rect x={-200} y={-200} width={1500} height={2400} fill="#000" opacity={0.08 + 0.04 * Math.sin(t * 50)} />
        </Stage>
      </div>
      {/* overlay UI */}
      <svg width={W} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <pattern id="scan" width={4} height={6} patternUnits="userSpaceOnUse">
            <rect width={4} height={3} fill="#000" opacity={0.22} />
          </pattern>
          <radialGradient id="cv">
            <stop offset="0.6" stopColor="#000" stopOpacity={0} />
            <stop offset="1" stopColor="#000" stopOpacity={0.75} />
          </radialGradient>
        </defs>
        <rect width={W} height={1920} fill="url(#scan)" />
        <rect width={W} height={1920} fill="url(#cv)" />
        {rows.map((dx, i) => (
          <rect key={i} x={dx} y={i * 192 + random(`gy${i}${Math.floor(t * 20)}`) * 120} width={W} height={20 + random(`gh${i}`) * 60} fill="#fff" opacity={0.25} />
        ))}
        {glitch && <rect width={W} height={1920} fill="#888" opacity={0.25 + 0.25 * random(`gf${Math.floor(t * 20)}`)} style={{ mixBlendMode: "screen" }} />}
        <g fontFamily="'Courier New', monospace" fontWeight={700} fill="#f2f2f2">
          <text x={90} y={560} fontSize={40}>
            CAM 04 · HALL 4F
          </text>
          <text x={90} y={1650} fontSize={40}>
            {ts}
          </text>
          {Math.floor(t * 2) % 2 === 0 && <circle cx={850} cy={546} r={16} fill="#ff3b30" />}
          <text x={880} y={560} fontSize={40}>
            REC
          </text>
        </g>
      </svg>
    </div>
  );
};

export const S18Night: React.FC<SP> = ({ t, s }) => (
  <Stage cam={{ x: lerp(520, 470, s / 2.4), y: 1000, s: lerp(1.05, 1.25, easeIO(s / 2.4)) }} bg="#2c3554" dir="tl">
    <Bedroom t={t} sitting buzzAt={49.85} face={{ lid: 0.45, gaze: t >= 49.95 ? [-0.9, 0.7] : [0, 0.2], brow: 0.6, mouth: "flat" }} />
  </Stage>
);

const MSG6: Msg = { from: "them", text: "Tomorrow, whatever happens, don't answer when Mom calls.", at: 50.2 };
export const S19Mom: React.FC<SP> = ({ t, s }) => (
  <PhoneShot t={t} s={s} cam={{ s: lerp(1.0, 1.16, easeIO(s / 4)), y: lerp(1080, 1000, s / 4) }}>
    <Phone t={t} clock="11:52" msgs={[{ ...MSG4, at: 0 }, { ...MSG5, at: 0 }, MSG6]} hl={{ word: "Mom", at: 52.85 }} />
  </PhoneShot>
);

export const S20Photo: React.FC<SP> = ({ t, s }) => (
  <Stage cam={{ x: 540, y: lerp(980, 900, s / 2.3), s: lerp(1.0, 1.3, easeIO(s / 2.3)) }} bg="#1f2438" dir="tl">
    <Far strong>
      <rect x={-500} y={-500} width={2100} height={3000} fill="#262e4a" />
      <rect x={-500} y={1380} width={2100} height={900} fill="#6b4a3a" />
    </Far>
    <Contact x={540} y={1400} rx={360} o={0.7} />
    <g transform="translate(540 900) rotate(-3)">
      <Sh d={rr(-300, -420, 600, 800, 14)} fill="#8a6a4a" light="tl" />
      <Sh d={rr(-250, -370, 500, 700, 4)} fill="#a9c6d8" k={0.3} />
      <rect x={-250} y={120} width={500} height={210} fill="#8fae7a" />
      <g transform="translate(0 -20) scale(1.25)">
        <MomHead />
      </g>
      <Sh d="M 150 -420 L 300 -420 L 300 -270 Z" fill="#101014" />
      <Sh d="M 210 -420 L 300 -330 L 300 -290 L 170 -420 Z" fill="#26262b" k={0} />
      <text x={0} y={300} textAnchor="middle" fill="#fff" fontFamily="'Reenie Beanie', cursive" fontSize={64} opacity={0.9}>
        love you, kiddo
      </text>
    </g>
    <Beam id="mn" pts={[[-300, -200], [100, -200], [900, 1400], [300, 1500]]} c="#8fb0ff" o={0.3} />
    <Lights id="pho" dark={0.61} lights={[{ x: 520, y: 820, r: 700, c: "#8fb0ff", i: 0.85, g: 0.3 }]} />
  </Stage>
);

export const S21Call: React.FC<SP> = ({ t, s }) => {
  const k = (t - 56.45) % 1.15;
  const vib = k < 0.38 ? Math.sin(t * 90) * 7 : 0;
  return (
    <Stage cam={{ x: 540, y: 1000, s: lerp(1.0, 1.12, s / 3.8), r: 2 }} bg="#3a2a22" dir="t">
      <rect x={-500} y={-500} width={2100} height={3000} fill="#6b4a3a" />
      {[...Array(8)].map((_, i) => (
        <path key={i} d={`M -400 ${-200 + i * 330} Q 540 ${-140 + i * 330} 1500 ${-210 + i * 330}`} stroke="#5a3d30" strokeWidth={10} fill="none" />
      ))}
      <Contact x={560} y={1150} rx={460} ry={760} o={0.8} />
      <g transform={`translate(${vib} 0)`}>
        <CallScreen t={t} />
      </g>
      <Lights id="call" dark={0.64} lights={[{ x: 540, y: 1100, r: 1100, c: "#d8c0ff", i: 0.95, g: 0.3 }]} />
    </Stage>
  );
};

