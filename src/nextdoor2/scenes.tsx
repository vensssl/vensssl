import React from "react";
import { random } from "remotion";
import timing from "../../public/next-door-2/timing.json";
import words from "../../public/next-door-2/words.json";
import { Beam, Contact, Far, FxText, INK, Lights, Sh, Stage, W, back, ease, easeIO, ell, hit, lerp, poly, ramp, rr, useLook, wob } from "../nextdoor/kit";
import { HeroBody, HeroHead, MomHead } from "../nextdoor/chars";
import { CallScreen, Msg, Phone } from "../nextdoor/phone";
import { Bedroom, Corridor, FaceShot, PhoneShot, flick } from "../nextdoor/scenes";
import { Banner, Headstone, LockScreen, PhoneFrame, Rain, Silhouette, Tape, Thumb, Voicemail, Word } from "./props";

export type SP = { t: number; s: number };
const PH = timing.phrases as unknown as Record<string, [number, number]>;
/** start / end of a narration phrase, in seconds */
export const st = (id: string) => PH[id][0];
export const en = (id: string) => PH[id][1];

// ---------- 1. My name is Ethan. ----------
export const S01Name: React.FC<SP> = ({ t, s }) => (
  <Stage cam={{ x: lerp(560, 600, s / 2.4), y: lerp(980, 930, s / 2.4), s: lerp(1.12, 1.32, easeIO(s / 2.4)) }} bg="#2c3554" dir="tl">
    <Bedroom t={t} sitting buzzAt={999} clock="6:38" face={{ lid: 0.35, gaze: [0, 0.2], brow: 0.6, mouth: "flat", blink: t > 1.3 && t < 1.45 ? 1 : 0 }} />
  </Stage>
);

/** A summer lake behind Mom in the photo: hills, water, glints, a dock post. */
const LakePhoto: React.FC = () => (
  <g>
    <rect x={-250} y={-370} width={500} height={700} fill="#bcd8ea" />
    <path d="M -250 -40 Q -150 -120 -40 -60 Q 60 -130 250 -50 V 60 H -250 Z" fill="#6f8f88" />
    <path d="M -250 0 Q -100 -50 40 -10 Q 150 -40 250 0 V 60 H -250 Z" fill="#587a6e" />
    <rect x={-250} y={40} width={500} height={160} fill="#5f93b4" />
    {[...Array(9)].map((_, i) => (
      <path key={i} d={`M ${-230 + i * 55} ${70 + (i % 3) * 38} h 26`} stroke="#d6ecf7" strokeWidth={4} strokeLinecap="round" opacity={0.8} />
    ))}
    <rect x={-250} y={190} width={500} height={140} fill="#8fae7a" />
    <path d="M 190 40 V 200" stroke="#5a4030" strokeWidth={14} />
  </g>
);

// ---------- recap: Two nights ago, I got a text from my own number. From me. Eleven hours in the future. ----------
const R1: Msg = { from: "them", text: "Don't open the door when they knock.", at: 0 };
export const SRecap: React.FC<SP> = ({ t, s }) => (
  <div style={{ position: "absolute", inset: 0, filter: "saturate(.7) sepia(.15)" }}>
    <PhoneShot t={t} s={s} cam={{ s: lerp(1.0, 1.1, s / 6), y: 1080 }}>
      <Phone
        t={t}
        clock="2:14"
        msgs={[{ ...R1, at: st("p03") + 0.1 }, { from: "them", text: "You.", at: st("p04") }, { from: "them", text: "Eleven hours from now.", at: st("p05") + 0.1 }]}
        numberMark={st("p03") + 1.0}
        hl={{ word: "Eleven", at: st("p05") + 0.4 }}
      />
    </PhoneShot>
    <div style={{ position: "absolute", left: 70, top: 530, fontFamily: "Inter", fontWeight: 700, fontSize: 40, letterSpacing: 6, color: "#ffd79a", opacity: 0.85 }}>2 NIGHTS AGO</div>
  </div>
);

// ---------- It said: don't answer when Mom calls. ----------
export const SWarn: React.FC<SP> = ({ t, s }) => (
  <PhoneShot t={t} s={s} cam={{ s: lerp(1.0, 1.16, easeIO(s / 2.4)), y: lerp(1080, 1000, s / 2.4) }}>
    <Phone
      t={t}
      clock="11:52"
      msgs={[{ from: "them", text: "Eleven hours from now.", at: 0 }, { from: "them", text: "Tomorrow, whatever happens, don't answer when Mom calls.", at: 0 }]}
      hl={{ word: "Mom", at: st("p07") + 0.5 }}
    />
  </PhoneShot>
);

// ---------- At 6:40 p.m., my phone lit up. ----------
export const SLit: React.FC<SP> = ({ t, s }) => {
  const on = st("p09") + 1.25;
  return (
    <Stage cam={{ x: lerp(560, 420, easeIO(s / 2.6)), y: lerp(980, 1030, s / 2.6), s: lerp(1.05, 1.3, easeIO(s / 2.6)) }} bg="#2c3554" dir="tl">
      <Bedroom
        t={t}
        sitting
        buzzAt={on}
        jigEvery={1.15}
        clock={t >= st("p09") + 0.5 ? "6:40" : "6:39"}
        screen="#d8c0ff"
        face={{ lid: t >= on ? 0 : 0.35, wide: t >= on ? 0.6 : 0, gaze: t >= on + 0.15 ? [-0.9, 0.7] : [0, 0.2], brow: t >= on ? 0.9 : 0.5, mouth: t >= on ? "tight" : "flat" }}
      />
    </Stage>
  );
};

// ---------- 2. Mom. (the call) ----------
export const S02Call: React.FC<SP> = ({ t, s }) => {
  const k = t % 1.15;
  const vib = k < 0.38 ? Math.sin(t * 90) * 7 : 0;
  return (
    <Stage cam={{ x: 540, y: 1000, s: lerp(1.05, 1.2, s / 2), r: 2 }} bg="#3a2a22" dir="t">
      <rect x={-500} y={-500} width={2100} height={3000} fill="#6b4a3a" />
      {[...Array(8)].map((_, i) => (
        <path key={i} d={`M -400 ${-200 + i * 330} Q 540 ${-140 + i * 330} 1500 ${-210 + i * 330}`} stroke="#5a3d30" strokeWidth={10} fill="none" />
      ))}
      <Contact x={560} y={1150} rx={460} ry={760} o={0.8} />
      <g transform={`translate(${vib} 0)`}>
        <CallScreen t={t} />
      </g>
      <Lights id="call2" dark={0.64} lights={[{ x: 540, y: 1100, r: 1100, c: "#d8c0ff", i: 0.95, g: 0.3 }]} />
    </Stage>
  );
};

// ---------- 3. Four years after her funeral. ----------
export const S03Grave: React.FC<SP> = ({ t, s }) => {
  const flash = random(`lt${Math.floor(t * 12)}`) > 0.93 && s > 0.6 && s < 1.6 ? 1 : 0;
  return (
    <div style={{ position: "absolute", inset: 0, filter: "saturate(.55)" }}>
      <Stage cam={{ x: 540, y: lerp(1060, 1000, s / 2.5), s: lerp(1.0, 1.12, easeIO(s / 2.5)) }} bg="#141a26" dir="tl">
        <Far strong>
          <rect x={-500} y={-500} width={2100} height={1800} fill="#1d2536" />
          {/* far trees + other stones */}
          {[...Array(7)].map((_, i) => (
            <path key={i} d={`M ${-300 + i * 260} 1250 Q ${-260 + i * 260} ${700 + random(`tr${i}`) * 200} ${-200 + i * 260} 1250 Z`} fill="#121826" />
          ))}
          {[-250, 120, 860, 1180].map((x, i) => (
            <path key={x} d={rr(x, 1080 - i * 10, 130, 200, 50)} fill="#3a3e48" />
          ))}
          <rect x={-500} y={1250} width={2100} height={1300} fill="#243020" />
        </Far>
        {/* grave mound + flowers */}
        <Contact x={540} y={1540} rx={520} o={0.8} />
        <path d="M -100 1700 Q 540 1460 1180 1700 V 2400 H -100 Z" fill="#2e3a24" stroke={INK} strokeWidth={6} />
        {[...Array(40)].map((_, i) => (
          <path key={i} d={`M ${-60 + i * 30} ${1640 + random(`gg${i}`) * 80} l ${-6 + random(`gh${i}`) * 12} -34`} stroke="#43552f" strokeWidth={5} strokeLinecap="round" />
        ))}
        <g transform="translate(540 1520)">
          <Headstone />
        </g>
        {/* wilted bouquet */}
        <g transform="translate(330 1580) rotate(-14)">
          <path d="M 0 0 L 120 -20" stroke="#4d5a32" strokeWidth={10} strokeLinecap="round" />
          <path d="M 0 0 L 110 30" stroke="#4d5a32" strokeWidth={10} strokeLinecap="round" />
          {[[120, -20], [110, 30], [140, 6]].map(([x, y], i) => (
            <g key={i}>
              <Sh d={ell(x, y, 26, 20)} fill={["#7a3a46", "#8a4a52", "#6e3440"][i]} k={0.5} sw={4} />
            </g>
          ))}
        </g>
        <Rain t={t} n={110} o={0.35} />
        <rect x={-500} y={-500} width={2100} height={3000} fill="#dfe8ff" opacity={flash * 0.25} />
        <Beam id="gr" pts={[[-200, -200], [400, -200], [800, 1700], [200, 1800]]} c="#9fb4e0" o={0.22} />
        <Lights id="grave" dark={0.6} lights={[{ x: 540, y: 1050, r: 800, c: "#9fb4e0", i: 0.8 + flash * 0.4, g: 0.25 }]} />
      </Stage>
    </div>
  );
};

// ---------- 4. Same photo. Same name. ----------
export const S04Same: React.FC<SP> = ({ t, s }) => {
  const second = t >= st("p12") - 0.1; // "Her, smiling at the lake."
  return (
    <Stage cam={{ x: second ? 720 : 360, y: 980, s: 1.0 + 0.04 * s }} bg="#1f2438" dir="tl">
      <Far strong>
        <rect x={-500} y={-500} width={2100} height={3000} fill="#262e4a" />
        <rect x={-500} y={1420} width={2100} height={900} fill="#6b4a3a" />
      </Far>
      {/* framed photo on the nightstand */}
      <Contact x={330} y={1440} rx={250} o={0.7} />
      <g transform="translate(330 1000) rotate(-3) scale(0.62)">
        <Sh d={rr(-300, -420, 600, 800, 14)} fill="#8a6a4a" light="tl" />
        <Sh d={rr(-250, -370, 500, 700, 4)} fill="#a9c6d8" k={0.3} />
        <LakePhoto />
        <g transform="translate(0 -20) scale(1.25)">
          <MomHead />
        </g>
        <Sh d="M 150 -420 L 300 -420 L 300 -270 Z" fill="#101014" />
      </g>
      {/* the phone, ringing beside it */}
      <g transform={`translate(${760 + (t % 1.15 < 0.38 ? Math.sin(t * 90) * 4 : 0)} 980) scale(0.5) translate(-540 -1100)`}>
        <CallScreen t={t} />
      </g>
      <Lights
        id="same"
        dark={0.58}
        lights={[
          { x: 330, y: 900, r: 520, c: "#8fb0ff", i: 0.8, g: 0.3 },
          { x: 760, y: 980, r: 520, c: "#d8c0ff", i: 0.95, g: 0.35 },
        ]}
      />
    </Stage>
  );
};

// ---------- 5. I let it ring. Seven times. ----------
export const S05Ring: React.FC<SP> = ({ t, s }) => {
  const c0 = st("p14");
  const c1 = en("p15");
  const count = Math.min(7, 1 + Math.floor(((t - c0) / (c1 - c0)) * 7));
  const sinceTick = ((t - c0) / (c1 - c0)) * 7 - (count - 1);
  return (
    <>
      <Stage cam={{ x: lerp(540, 420, easeIO(s / 2.6)), y: lerp(1000, 1040, s / 2.6), s: lerp(1.0, 1.25, easeIO(s / 2.6)) }} bg="#2c3554" dir="tl">
        <Bedroom t={t} sitting buzzAt={0} jigEvery={0.36} clock="6:40" screen="#d8c0ff" face={{ lid: 0.2, gaze: [-0.9, 0.7], brow: 0.9, mouth: "tight", sweat: 0.6 }} />
        {t >= c0 && <FxText x={170} y={880} size={120} text={String(count)} fill="#ff3b4e" s={0.7 + 0.3 * ease(Math.min(1, sinceTick * 3))} rot={-6} />}
      </Stage>
    </>
  );
};

// ---------- 6. Then it stopped. One new voicemail. ----------
export const S06Missed: React.FC<SP> = ({ t, s }) => {
  const off = ramp(t, st("p16") + 0.1, st("p16") + 0.25);
  return (
    <Stage cam={{ x: 540, y: lerp(880, 900, s / 3), s: lerp(1.04, 1.1, s / 3) }} bg="#0d0f18" dir="b">
      <Far strong>
        <rect x={-500} y={-500} width={2100} height={3000} fill="#141828" />
      </Far>
      <PhoneFrame id="ms">
        <g opacity={1 - off}>
          <CallScreen t={t} />
        </g>
        <g opacity={off}>
          <LockScreen
            t={t}
            clock="6:41"
            date="Monday, December 2"
            notes={[
              { at: st("p16") + 0.55, icon: "call", title: "Missed Call", body: "Mom", when: "now" },
              { at: st("p17") - 0.1, icon: "vm", title: "Voicemail · 0:06", body: "Mom", when: "now" },
            ]}
          />
        </g>
      </PhoneFrame>
      <Lights id="ms" dark={0.6} lights={[{ x: 540, y: 1000, r: 1000, c: "#9fc8ff", i: 0.9 - 0.4 * off * (1 - ramp(t, st("p16") + 0.5, st("p16") + 0.8)), g: 0.2 }]} />
    </Stage>
  );
};

// ---------- 7. I shouldn't have played it. I did. + the voicemail ----------
const VMW = (words as Word[]).filter((w) => ["p20", "p21", "p22", "p23"].includes(w.line));
export const S07Voicemail: React.FC<SP> = ({ t, s }) => {
  const press = st("p19");
  const playAt = st("p20") - 0.7;
  const thumbIn = ease(ramp(s, 0.1, 0.9));
  const tap = ramp(t, press - 0.15, press) * (1 - ramp(t, press + 0.05, press + 0.35));
  const thumbOut = ease(ramp(t, press + 0.3, press + 0.9));
  const zoomT = easeIO(ramp(t, st("p20") - 0.2, st("p20") + 1.0));
  return (
    <Stage cam={{ x: 540, y: lerp(900, 1330, zoomT), s: lerp(1.02, 1.5, zoomT) + 0.01 * s }} bg="#0d0f18" dir="b">
      <Far strong>
        <rect x={-500} y={-500} width={2100} height={3000} fill="#141828" />
      </Far>
      <g transform={`translate(${wob(t, 1) * 4} ${wob(t, 2) * 5})`}>
        <PhoneFrame id="vm">
          <Voicemail t={t} playAt={playAt} len={6} words={VMW} pressed={t >= press} />
        </PhoneFrame>
        {/* thumb hesitates over play, then presses */}
        <Thumb x={lerp(900, 560, thumbIn) + lerp(0, 500, thumbOut) + wob(t * 3, 5) * 6} y={lerp(1700, 1125, thumbIn) + 30 * (1 - tap) * (t < press ? 1 : 0) - 10 * tap + lerp(0, 700, thumbOut)} press={tap} />
      </g>
      <Lights id="vm" dark={0.56} lights={[{ x: 540, y: 1100, r: 1100, c: "#9fc8ff", i: 0.95, g: 0.18 }]} />
    </Stage>
  );
};

// ---------- 8. Why won't you open the door? ----------
export const S08Ear: React.FC<SP> = ({ t, s }) => (
  <FaceShot t={t} s={s} glow={0.9} zoom={0.04 + 0.08 * ease(ramp(s, 0, 1.2))} shake={2} face={{ wide: 1, gaze: [0.7, 0], brow: 1, mouth: "O", sweat: 0.9 }} />
);

// ---------- 9. Then... three slow knocks. ----------
const KN = [0.15, 0.9, 1.65].map((d) => en("p24") + d);
export const S09Door: React.FC<SP> = ({ t, s }) => {
  const flat = useLook() === "flat";
  const shake = KN.reduce((a, k) => a + hit(t, k, 10, 0.3), 0);
  const feet = t >= st("p24") + 0.2;
  return (
    <Stage cam={{ s: lerp(1, 1.18, easeIO(s / 3.5)), y: lerp(1000, 960, s / 3.5), x: 540 + shake * 0.4 }} bg="#2f2a3d" dir="b">
      <Far>
        <rect x={-500} y={-500} width={2100} height={2120} fill="#3b3448" />
        <rect x={-500} y={1620} width={2100} height={900} fill="#2a2230" />
        {/* coat hook with a scarf */}
        <Sh d={rr(840, 700, 30, 30, 15)} fill="#c9a66a" />
        <path d="M 855 730 Q 880 860 860 980" stroke="#5a4b6e" strokeWidth={46} strokeLinecap="round" fill="none" />
      </Far>
      <g transform={`translate(${shake} 0)`}>
        <Sh d={rr(240, 490, 600, 1140, 6)} fill="#4e3a2e" light="b" />
        <Sh d={rr(270, 520, 540, 1100, 4)} fill="#6e4a34" light="b" />
        {/* wood grain */}
        {[...Array(14)].map((_, i) => (
          <path key={i} d={`M ${290 + i * 38} 530 Q ${300 + i * 38 + wob(i, 2) * 14} 1060 ${288 + i * 38} 1610`} stroke="#5a3a28" strokeWidth={3} fill="none" opacity={0.45} />
        ))}
        <Sh d={rr(320, 580, 440, 380, 6)} fill="#664330" k={0.5} />
        <Sh d={rr(320, 1020, 440, 520, 6)} fill="#664330" k={0.5} />
        <circle cx={540} cy={760} r={16} fill="#c9a66a" stroke={INK} strokeWidth={5} />
        <circle cx={540} cy={760} r={6} fill="#111" />
        {/* deadbolt + chain + handle */}
        <Sh d={ell(750, 1010, 24)} fill="#c9a66a" />
        <Sh d={ell(750, 1110, 30)} fill="#c9a66a" />
        <Sh d={rr(728, 1100, 70, 22, 10)} fill="#c9a66a" />
        <path d="M 735 900 Q 690 960 712 1000" stroke="#bfb6a8" strokeWidth={8} strokeDasharray="10 6" fill="none" />
        <Sh d={rr(500, 1460, 80, 18, 6)} fill="#b0a69a" k={0} sw={3} />
      </g>
      <rect x={270} y={1614} width={540} height={12} fill="#ffcf7a" />
      {feet && (
        <g fill="#0b0810" opacity={ramp(t, st("p24") + 0.2, st("p24") + 0.6)}>
          <rect x={430} y={1612} width={70} height={16} />
          <rect x={580} y={1612} width={70} height={16} />
        </g>
      )}
      <Beam id="under2" pts={[[270, 1626], [810, 1626], [1000, 1900], [80, 1900]]} c="#ffc070" o={0.55} />
      {KN.map((k, i) => {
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
        id="door2"
        dark={0.7}
        lights={[
          { x: 540, y: 1650, r: 520, c: "#ffb85c", i: 1, g: 0.6 },
          { x: 540, y: 1000, r: 700, c: "#6070a0", i: 0.35, g: 0.05 },
        ]}
      />
    </Stage>
  );
};

// ---------- 10. I texted my own number. "What do I do?" ----------
const OLD: Msg[] = [
  { from: "them", text: "You.", at: 0 },
  { from: "them", text: "Eleven hours from now.", at: 0 },
  { from: "them", text: "Tomorrow, whatever happens, don't answer when Mom calls.", at: 0 },
];
const ASK: Msg = { from: "me", text: "What do I do?", at: en("p26") + 0.05 };
export const S10Type: React.FC<SP> = ({ t, s }) => (
  <PhoneShot t={t} s={s} cam={{ s: 1.02, y: 1100 }}>
    <Phone t={t} clock="6:43" keyboard msgs={[...OLD, ASK]} typed={{ text: "What do I do?", t0: st("p25") + 0.2, t1: en("p26") - 0.15, sendAt: ASK.at }} />
  </PhoneShot>
);

// ---------- 11. Nothing. For the first time... no answer. ----------
export const S11Nothing: React.FC<SP> = ({ t, s }) => (
  <PhoneShot t={t} s={s} cam={{ s: lerp(1.04, 1.22, easeIO(s / 3.2)), y: lerp(1080, 1180, s / 3.2) }} dark={0.66}>
    <Phone t={t} clock="6:43" msgs={[{ ...OLD[1] }, { ...OLD[2] }, { ...ASK, at: 0 }]} status={{ text: "Delivered", at: 0 }} dots={[st("p28") + 0.2, st("p28") + 1.05]} />
  </PhoneShot>
);

// ---------- 12. Across the hall, my neighbor's door creaked open. ----------
const Dark: React.FC = () => <rect x={326} y={586} width={428} height={874} fill="#030205" />;
const Sealed: React.FC<{ o?: number }> = ({ o = 1 }) => (
  <g opacity={o}>
    <Tape x1={250} y1={700} x2={830} y2={1300} w={60} sag={14} />
    <Tape x1={830} y1={700} x2={250} y2={1300} w={60} sag={14} />
  </g>
);
export const S12Peep: React.FC<SP> = ({ t, s }) => {
  const fl = 0.55 + 0.45 * flick(t * 0.8 + 3);
  const r = lerp(150, 470, ease(ramp(s, 0, 0.6)));
  const film = useLook() === "film";
  const open = 0.45 * easeIO(ramp(t, st("p31") + 0.1, st("p31") + 1.9));
  return (
    <div style={{ position: "absolute", inset: 0, background: "#000" }}>
      <Stage cam={{ x: 540 + wob(t * 2, 4) * 6, y: 900, s: 0.86 + 0.05 * s }} bg="#000" dir="t">
        <Corridor t={t} lamp={fl} open={open > 0.001 ? open : 0} inside={<Dark />} />
        <Sealed />
        <rect x={-600} y={-400} width={2300} height={2700} fill="#000" opacity={(1 - fl) * 0.62} />
        <Beam id="lamp2" pts={[[470, 380], [610, 380], [1100, 1500], [-20, 1500]]} c="#ffe1a0" o={0.35 * fl} />
        <Lights id="peep2" dark={0.5} lights={[{ x: 540, y: 380, r: 900, c: "#ffdf9c", i: fl, g: 0.55 }]} />
      </Stage>
      <svg width={W} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="fe2">
            <stop offset="0.55" stopColor="#000" stopOpacity={0} />
            <stop offset="0.93" stopColor="#000" stopOpacity={film ? 0.85 : 0.5} />
            <stop offset="1" stopColor="#000" stopOpacity={1} />
          </radialGradient>
          <mask id="pm2">
            <rect width={W} height={1920} fill="#fff" />
            <circle cx={540} cy={960} r={r} fill="#000" />
          </mask>
        </defs>
        <circle cx={540} cy={960} r={r} fill="url(#fe2)" />
        <rect width={W} height={1920} fill="#000" mask="url(#pm2)" />
        <circle cx={540} cy={960} r={r} fill="none" stroke="#1a1a1a" strokeWidth={10} />
        {film && <ellipse cx={420} cy={790} rx={r * 0.35} ry={r * 0.12} fill="#fff" opacity={0.06} transform="rotate(-30 420 790)" />}
      </svg>
    </div>
  );
};

// ---------- 13. The one the police had sealed. ----------
export const S13Seal: React.FC<SP> = ({ t, s }) => {
  const fl = flick(t * 1.3 + 3);
  return (
    <Stage cam={{ x: lerp(600, 640, s / 1.6), y: lerp(1000, 960, s / 1.6), s: lerp(1.5, 1.7, easeIO(s / 1.6)) }} bg="#1a140f" dir="t">
      <rect x={-400} y={-400} width={1900} height={2700} fill="#8f8066" />
      {/* frame + door ajar, black gap */}
      <Sh d={rr(300, 560, 480, 900, 6)} fill="#5b3f2e" />
      <rect x={326} y={586} width={428} height={874} fill="#030205" />
      <Sh d={poly([[326, 586], [680, 606], [680, 1440], [326, 1460]])} fill="#7a5038" />
      {[...Array(9)].map((_, i) => (
        <path key={i} d={`M ${340 + i * 38} 600 Q ${348 + i * 38} 1020 ${340 + i * 38} 1450`} stroke="#5a3a28" strokeWidth={3} fill="none" opacity={0.45} />
      ))}
      <Sh d={ell(640, 1040, 22)} fill="#c9a66a" />
      {/* torn evidence seal across the gap */}
      <g transform="translate(600 900) rotate(-4)">
        <Sh d={poly([[0, -40], [78, -40], [70, -20], [82, 0], [66, 20], [78, 40], [0, 40]])} fill="#f4f1ea" sw={4} />
        <text x={10} y={-8} fontFamily="Inter" fontWeight={800} fontSize={20} fill="#c0242f">
          EVIDEN
        </text>
        <text x={10} y={20} fontFamily="Inter" fontWeight={700} fontSize={14} fill="#333">
          DO NOT B
        </text>
      </g>
      <g transform="translate(700 912) rotate(18)">
        <Sh d={poly([[0, -40], [-10, -20], [4, 0], [-12, 20], [0, 40], [96, 40], [96, -40]])} fill="#f4f1ea" sw={4} />
        <text x={8} y={-8} fontFamily="Inter" fontWeight={800} fontSize={20} fill="#c0242f">
          CE SEAL
        </text>
        <text x={8} y={20} fontFamily="Inter" fontWeight={700} fontSize={14} fill="#333">
          REAK
        </text>
      </g>
      {/* tape: one strip cut and hanging */}
      <Tape x1={250} y1={700} x2={830} y2={1300} w={60} sag={14} />
      <g transform={`rotate(${6 + Math.sin(t * 1.8) * 3} 830 700)`}>
        <Tape x1={830} y1={700} x2={560} y2={1080} w={60} sag={10} />
      </g>
      <rect x={-400} y={-400} width={1900} height={2700} fill="#000" opacity={(1 - fl) * 0.5} />
      <Lights id="seal" dark={0.62} lights={[{ x: 540, y: 300, r: 1000, c: "#ffdf9c", i: fl, g: 0.4 }]} />
    </Stage>
  );
};

// ---------- 14. My phone buzzed. ----------
export const S14Buzz: React.FC<SP> = ({ t, s }) => (
  <FaceShot t={t} s={s} glow={t >= st("p33") ? 1 : 0.15} zoom={0.05 * s} face={{ gaze: t >= st("p33") + 0.15 ? [0, 0.8] : [0.7, -0.1], wide: 0.6, brow: 0.8, mouth: "tight", sweat: 0.8 }} />
);

// ---------- 15. It wasn't from me. It was from Mom. ----------
export const S15Banner: React.FC<SP> = ({ t, s }) => (
  <PhoneShot t={t} s={s} cam={{ s: lerp(1.02, 1.1, s / 2.6), y: lerp(1060, 940, ease(ramp(t, st("p35"), st("p35") + 0.6))) }}>
    <Phone t={t} clock="6:44" msgs={[{ ...OLD[1] }, { ...OLD[2] }, { ...ASK, at: 0 }]} status={{ text: "Delivered", at: 0 }} />
    <Banner t={t} at={st("p34") + 0.05} title={t >= st("p35") + 0.45 ? "Mom" : "Unknown"} body="1 new message" />
    {t >= st("p35") + 0.45 && (
      <path d={rr(178, 512, 724, 186, 50)} fill="none" stroke="#ff3b4e" strokeWidth={6} opacity={ease(ramp(t, st("p35") + 0.45, st("p35") + 0.7))} />
    )}
  </PhoneShot>
);

// ---------- 16. "I'm already inside." ----------
export const S16Inside: React.FC<SP> = ({ t, s }) => {
  const at = st("p36");
  const punch = t >= at ? 0.12 * Math.exp(-(t - at) * 3) + 0.08 : 0;
  return (
    <PhoneShot t={t} s={s} cam={{ s: 1 + punch, y: 1000, x: 540 + hit(t, at, 12, 0.4) }} dark={0.66}>
      <Phone t={t} clock="6:44" contact={{ name: "Mom", sub: "mobile", mom: true }} date="Today · 6:44 PM" msgs={[{ from: "them", text: "I'm already inside.", at }]} hl={{ word: "inside", at: at + 0.6 }} />
    </PhoneShot>
  );
};

// ---------- 17. Behind him. ----------
export const S17Behind: React.FC<SP> = ({ t, s }) => {
  const appear = ease(ramp(s, 0.5, 1.8));
  const dolly = easeIO(ramp(s, 0, 2.2));
  return (
    <Stage cam={{ x: lerp(540, 600, dolly), y: lerp(1000, 900, dolly), s: lerp(1.0, 1.15, dolly) }} bg="#0e1020" dir="b">
      <Far>
        <rect x={-500} y={-500} width={2100} height={3000} fill="#1e2540" />
        {/* his own bedroom door, open onto a black hallway */}
        <Sh d={rr(620, 260, 400, 1100, 4)} fill="#3d3550" />
        <rect x={650} y={290} width={340} height={1070} fill="#030206" />
        <defs>
          <radialGradient id="hallglow" cx="0.5" cy="0.45" r="0.6">
            <stop offset="0" stopColor="#5a6a9a" />
            <stop offset="0.6" stopColor="#1c2238" />
            <stop offset="1" stopColor="#030206" />
          </radialGradient>
        </defs>
        <rect x={650} y={290} width={340} height={1070} fill="url(#hallglow)" />
        {/* light spilling on the hallway floor behind her, so her legs and feet show against it */}
        <defs>
          <linearGradient id="hallfloor" x1={0} y1={0} x2={0} y2={1}>
            <stop offset="0" stopColor="#3a4670" stopOpacity={0} />
            <stop offset="1" stopColor="#6878b0" stopOpacity={0.9} />
          </linearGradient>
        </defs>
        <rect x={650} y={1060} width={340} height={300} fill="url(#hallfloor)" />
        <g transform={`translate(820 ${620 + 8 * Math.sin(t)}) scale(0.7)`}>
          <Silhouette o={appear} />
        </g>
        <Sh d={poly([[650, 290], [600, 250], [600, 1400], [650, 1360]])} fill="#5a4a3e" />
        <rect x={-500} y={1360} width={2100} height={900} fill="#2a2230" />
      </Far>
      <g transform={`translate(${380 + wob(t * 8, 1) * 1.5} 1020) scale(1.9)`}>
        <HeroBody arm="down" legs={false} />
        <HeroHead wide={0.7} gaze={[0, 0.85]} brow={0.9} mouth="tight" sweat={0.8} />
      </g>
      <g transform="translate(380 1860) rotate(-6)">
        <Sh d={rr(-260, -40, 520, 360, 50)} fill="#16171d" />
        <rect x={-240} y={-36} width={480} height={28} rx={12} fill="#bfe0ff" />
      </g>
      <Lights
        id="behind"
        dark={0.7}
        lights={[
          { x: 380, y: 1500, r: 900, c: "#9fd0ff", i: 1, g: 0.45 },
          { x: 820, y: 640, r: 520, c: "#7d8cc0", i: 0.85, g: 0.15 },
          { x: 820, y: 1300, r: 380, c: "#7d8cc0", i: 0.8, g: 0.12 },
        ]}
      />
    </Stage>
  );
};

export { back, MomHead };
