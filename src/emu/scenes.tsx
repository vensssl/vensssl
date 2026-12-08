import React from "react";
import { F } from "../blackout/theme";
import { Cloud, Dust, E, Emu, General, H, M, MachineGun, Sky, Soldier, Svg, TM, W, clamp, ease, easeIO, lerp, ramp, rnd } from "./art";

type P = { t: number };

/* Australia, roughly, as a friendly blob (map art, not to scale) */
const OZ =
  "M 60 120 C 70 70 130 40 170 60 C 190 20 240 10 260 40 C 300 30 330 60 340 100 C 380 120 400 170 380 220 C 370 270 330 300 290 300 C 260 330 210 320 190 300 C 150 310 110 300 90 270 C 40 250 30 200 50 170 C 40 150 45 130 60 120 Z M 300 330 C 310 320 330 325 330 340 C 325 355 305 352 300 340 Z";

/* ---------- 1. General + map + confused emu ---------- */
export const SceneGeneral: React.FC<P> = ({ t }) => {
  const lost = M.stomp_lost; // "lost."
  const peck = ease(ramp(t, lost - 0.55, lost - 0.1)); // emu leans in to the map
  const drop = easeIO(ramp(t, lost + 0.05, lost + 0.35)); // map falls
  const shock = ramp(t, lost + 0.2, lost + 0.3);
  const zoom = lerp(1.0, 1.08, ramp(t, 0, lost));
  const tap = Math.max(0, Math.sin(t * 9)) * (t > 2.5 && t < 4.3 ? 1 : 0);
  return (
    <Svg>
      <g transform={`translate(540 960) scale(${zoom}) translate(-540 -960)`}>
        {/* HQ tent interior */}
        <rect width={W} height={H} fill="#e9d6a8" />
        <path d="M 0 0 L 540 160 L 1080 0 Z" fill="#d8c08a" />
        <path d="M 0 0 L 540 160 L 1080 0" fill="none" stroke={E.ink} strokeWidth={6} />
        {[180, 360, 720, 900].map((x) => <path key={x} d={`M ${x} ${x < 540 ? x * 0.3 : (1080 - x) * 0.3} L ${x} 1500`} stroke="#cdb57d" strokeWidth={8} />)}
        <rect y={1480} width={W} height={440} fill="#9b6b3a" />
        <path d="M 0 1480 L 1080 1480" stroke={E.ink} strokeWidth={7} />
        {/* emu behind (giant), confused */}
        <Emu x={930} y={1500} s={2.6} flip mood="confused" neck={peck * 0.9} tilt={lerp(-18, 10, peck) + Math.sin(t * 2) * 4} look={-0.6} />
        {/* map board */}
        <g transform={`translate(70 ${lerp(380, 1180, drop)}) rotate(${lerp(-3, -24, drop)} 230 200)`}>
          <rect x={-14} y={-14} width={488} height={398} rx={10} fill="#6b4a2b" stroke={E.ink} strokeWidth={7} />
          <rect x={0} y={0} width={460} height={370} fill="#f6ecd0" stroke={E.ink} strokeWidth={5} />
          <g transform="translate(30 10)">
            <path d={OZ} fill="#f2c14e" stroke={E.ink} strokeWidth={6} strokeLinejoin="round" />
            {/* battle arrows */}
            <path d="M 120 250 C 150 190 200 170 250 150" fill="none" stroke={E.red} strokeWidth={10} strokeLinecap="round" strokeDasharray="22 16" />
            <path d="M 250 150 l -34 -2 l 22 26 Z" fill={E.red} />
            {/* little emu-feet marks (target) */}
            {[[110, 230], [140, 250], [100, 260]].map(([x, y], i) => (
              <path key={i} d={`M ${x} ${y} l -10 -14 M ${x} ${y} l 0 -16 M ${x} ${y} l 10 -14`} stroke={E.ink} strokeWidth={4} strokeLinecap="round" />
            ))}
          </g>
          {/* 1932 stamp */}
          <g transform={`translate(360 300) rotate(-12) scale(${lerp(2.2, 1, ease(ramp(t, 0.3, 0.6)))})`} opacity={ramp(t, 0.3, 0.45)}>
            <rect x={-80} y={-34} width={160} height={68} rx={8} fill="none" stroke={E.red} strokeWidth={7} />
            <text x={0} y={22} textAnchor="middle" fontFamily={F.display} fontSize={58} fill={E.red}>1932</text>
          </g>
        </g>
        {/* general, pointing at the map */}
        <General x={500} y={1540} s={1.2} point={1 - drop} puff={tap} shock={shock} t={t} />
      </g>
    </Svg>
  );
};

/* ---------- 2. Wheat field stampede + panicking farmer ---------- */
export const SceneFarm: React.FC<P> = ({ t }) => {
  const s0 = TM.cuts[0];
  const lt = t - s0;
  const HERD = 13;
  return (
    <Svg>
      <Sky />
      <Cloud x={220} y={300} s={1.1} />
      <Cloud x={860} y={420} s={0.8} />
      {/* far hills + farmhouse */}
      <path d="M 0 760 Q 260 680 540 740 Q 820 800 1080 720 L 1080 900 L 0 900 Z" fill="#8cbf5a" stroke={E.ink} strokeWidth={6} />
      <g transform="translate(820 690)">
        <rect x={-70} y={-60} width={140} height={90} fill="#f6ecd0" stroke={E.ink} strokeWidth={5} />
        <path d="M -90 -60 L 0 -130 L 90 -60 Z" fill={E.red} stroke={E.ink} strokeWidth={5} strokeLinejoin="round" />
        <rect x={-15} y={-10} width={30} height={40} fill="#6b4a2b" stroke={E.ink} strokeWidth={4} />
      </g>
      {/* wheat field */}
      <rect y={860} width={W} height={H - 860} fill={E.wheat} />
      <path d="M 0 860 L 1080 860" stroke={E.ink} strokeWidth={6} />
      {Array.from({ length: 70 }).map((_, i) => {
        const x = (i * 157) % 1100 - 10;
        const y = 900 + ((i * 89) % 900);
        const flattened = y > 1300 && y < 1800 && x < lerp(-100, 1300, ramp(lt, 0.2, 2.6));
        const sway = Math.sin(t * 3 + i) * 6;
        return flattened ? (
          <path key={i} d={`M ${x} ${y} l 60 18`} stroke={E.wheat2} strokeWidth={8} strokeLinecap="round" />
        ) : (
          <g key={i}>
            <path d={`M ${x} ${y} q ${sway} -40 ${sway * 1.6} -80`} stroke={E.wheat2} strokeWidth={6} fill="none" strokeLinecap="round" />
            <ellipse cx={x + sway * 1.6} cy={y - 92} rx={9} ry={18} fill={E.wheat2} stroke={E.ink} strokeWidth={3} />
          </g>
        );
      })}
      {/* the herd, running left -> right in two depth rows */}
      {Array.from({ length: HERD }).map((_, i) => {
        const row = i % 2;
        const speed = 330 + rnd(`sp${i}`) * 120;
        const x = 380 - i * 150 + lt * speed;
        const y = row ? 1480 + rnd(`y${i}`) * 50 : 1720 + rnd(`y${i}`) * 50;
        const s = row ? 0.8 : 1.05;
        if (x < -300 || x > 1400) return null;
        return (
          <g key={i}>
            <Dust x={x - 90 * s} y={y - 10} age={((lt * 2.2 + i * 0.37) % 1)} s={0.6 * s} />
            <Emu x={x} y={y} s={s} run={lt * 13 + i} mood={i % 3 === 0 ? "sneaky" : "plain"} neck={0.35} />
          </g>
        );
      })}
      {/* farmer in the foreground, hands on head, shaking */}
      <g transform={`translate(190 1880) rotate(${Math.sin(t * 22) * 4}) scale(1.35)`}>
        <ellipse cx={0} cy={4} rx={80} ry={12} fill="#000" opacity={0.2} />
        <path d="M -16 -150 L -26 0 M 18 -150 L 28 0" stroke={E.ink} strokeWidth={34} strokeLinecap="round" />
        <path d="M -16 -150 L -26 0 M 18 -150 L 28 0" stroke="#4a6fa5" strokeWidth={20} strokeLinecap="round" />
        <rect x={-55} y={-300} width={110} height={160} rx={24} fill="#c44a3a" stroke={E.ink} strokeWidth={7} />
        <path d="M -40 -300 L -40 -150 M 40 -300 L 40 -150" stroke="#4a6fa5" strokeWidth={14} />
        {/* arms up to head */}
        <path d="M -50 -280 Q -110 -360 -52 -400 M 50 -280 Q 110 -360 52 -400" fill="none" stroke={E.ink} strokeWidth={30} strokeLinecap="round" />
        <path d="M -50 -280 Q -110 -360 -52 -400 M 50 -280 Q 110 -360 52 -400" fill="none" stroke="#c44a3a" strokeWidth={18} strokeLinecap="round" />
        <g transform="translate(0 -370)">
          <ellipse cx={0} cy={0} rx={50} ry={54} fill={E.skin} stroke={E.ink} strokeWidth={7} />
          <circle cx={-18} cy={-8} r={14} fill={E.white} stroke={E.ink} strokeWidth={4} />
          <circle cx={18} cy={-8} r={14} fill={E.white} stroke={E.ink} strokeWidth={4} />
          <circle cx={-18} cy={-8} r={5} fill={E.ink} />
          <circle cx={18} cy={-8} r={5} fill={E.ink} />
          <ellipse cx={0} cy={28} rx={14} ry={18} fill="#5a1a1a" stroke={E.ink} strokeWidth={4} />
          <circle cx={-50} cy={-30} r={14} fill={E.skin} stroke={E.ink} strokeWidth={5} />
          <circle cx={50} cy={-30} r={14} fill={E.skin} stroke={E.ink} strokeWidth={5} />
          {/* wide-brim hat */}
          <ellipse cx={0} cy={-44} rx={92} ry={16} fill="#a8823f" stroke={E.ink} strokeWidth={6} />
          <path d="M -46 -46 Q -40 -100 0 -100 Q 40 -100 46 -46 Z" fill="#a8823f" stroke={E.ink} strokeWidth={6} />
          {/* sweat drops */}
          {[0, 1].map((k) => {
            const a = (t * 1.6 + k * 0.5) % 1;
            return <path key={k} d={`M ${70 + k * 10} ${-20 + a * 60} q -8 14 0 18 q 8 -4 0 -18 Z`} fill="#bfe6fb" stroke={E.ink} strokeWidth={3} opacity={1 - a} />;
          })}
        </g>
      </g>
    </Svg>
  );
};

/* ---------- 3. Soldiers + machine gun, very serious ---------- */
export const SceneGun: React.FC<P> = ({ t }) => {
  const s0 = TM.cuts[1];
  const push = lerp(1, 1.14, easeIO(ramp(t, s0, TM.cuts[2])));
  const fire = t > M.guns + 0.05 ? 1 : 0;
  const shake = fire ? Math.sin(t * 90) * 6 : 0;
  const aim = Math.sin((t - s0) * 1.4) * 3;
  return (
    <Svg>
      <g transform={`translate(${540 + shake} ${1100}) scale(${push}) translate(-540 -1100)`}>
        <Sky top="#ffd28a" bottom="#ffe9c2" />
        <circle cx={800} cy={560} r={130} fill="#ffef9e" stroke={E.ink} strokeWidth={6} />
        <path d="M 0 900 Q 300 860 540 880 Q 800 900 1080 870 L 1080 1920 L 0 1920 Z" fill={E.dirt} />
        <path d="M 0 900 Q 300 860 540 880 Q 800 900 1080 870" fill="none" stroke={E.ink} strokeWidth={6} />
        <path d="M 120 880 l 30 -80 l 30 80 M 960 875 l 20 -50 l 20 50" fill="#7a3a1a" stroke={E.ink} strokeWidth={5} />
        {/* spinifex tufts */}
        {[[90, 1200], [880, 1120], [700, 1700], [180, 1650], [980, 1500]].map(([x, y], i) => (
          <path key={i} d={`M ${x} ${y} l -30 -40 M ${x} ${y} l -10 -50 M ${x} ${y} l 10 -50 M ${x} ${y} l 30 -40`} stroke="#6b7a3a" strokeWidth={8} strokeLinecap="round" />
        ))}
        {/* heat shimmer lines */}
        {[0, 1, 2].map((i) => (
          <path key={i} d={`M ${200 + i * 300} ${820 - ((t * 40 + i * 30) % 90)} q 20 -10 40 0 q 20 10 40 0`} fill="none" stroke="#fff" strokeWidth={4} opacity={0.5} />
        ))}
        {/* sandbags */}
        <g transform="translate(0 260)">
          {[[260, 1420], [380, 1420], [500, 1420], [320, 1360], [440, 1360]].map(([x, y], i) => (
            <ellipse key={i} cx={x} cy={y} rx={70} ry={34} fill="#c9b27a" stroke={E.ink} strokeWidth={6} />
          ))}
        </g>
        <MachineGun x={500} y={1550} s={1.05} aim={aim} fire={fire} t={t} />
        <Soldier x={300} y={1710} s={1.1} squint={1} t={t} />
        <Soldier x={150} y={1760} s={1.15} squint={1} t={t} />
        {/* the empty horizon they're aiming at */}
        {fire > 0 && [0, 1, 2, 3].map((i) => {
          const a = ((t - M.guns) * 3 + i * 0.25) % 1;
          return <path key={i} d={`M ${860 + a * 300} ${1265 - a * 40 + i * 6} l 60 -6`} transform="translate(0 260)" stroke="#ffd34d" strokeWidth={6} strokeLinecap="round" />;
        })}
      </g>
    </Svg>
  );
};

/* ---------- 4. Emus scatter in every direction, soldiers spin ---------- */
export const SceneScatter: React.FC<P> = ({ t }) => {
  const s0 = TM.cuts[2];
  const ran = M.ran;
  const spin = ramp(t, ran - 0.1, ran + 0.4);
  const RING = 8;
  const cx = 540, cy = 1180;
  const sy = 1560;
  return (
    <Svg>
      <rect width={W} height={H} fill={E.sand} />
      {/* top-ish view: cracked ground */}
      {Array.from({ length: 14 }).map((_, i) => (
        <path key={i} d={`M ${(i * 211) % 1080} ${(i * 397) % 1920} l 40 30 l -10 40 m 10 -40 l 50 -10`} fill="none" stroke="#c98a45" strokeWidth={5} strokeLinecap="round" />
      ))}
      {[[120, 300], [930, 520], [160, 1650], [960, 1750]].map(([x, y], i) => (
        <path key={i} d={`M ${x} ${y} l -30 -40 M ${x} ${y} l -10 -50 M ${x} ${y} l 10 -50 M ${x} ${y} l 30 -40`} stroke="#6b7a3a" strokeWidth={8} strokeLinecap="round" />
      ))}
      {/* phase A: sneaky ring of emus; phase B: they bolt outward */}
      {Array.from({ length: RING }).map((_, i) => {
        const a = (i / RING) * Math.PI * 2 + 0.2;
        const r0 = 400;
        const go = Math.max(0, t - ran - i * 0.05);
        const r = r0 + go * go * 1400 + go * 600;
        const x = cx + Math.cos(a) * r * 1.05;
        const y = cy + Math.sin(a) * r * 0.85;
        if (x < -400 || x > 1500 || y < -400 || y > 2400) return null;
        const flip = Math.cos(a) < 0;
        return (
          <g key={i}>
            {go > 0 && <Dust x={x - Math.cos(a) * 120} y={y + 10 - Math.sin(a) * 60} age={(go * 2.5) % 1} s={0.8} />}
            <Emu x={x} y={y} s={0.85} flip={flip} run={go > 0 ? go * 16 + i : undefined} mood="sneaky" neck={go > 0 ? 0.45 : 0.05} look={flip ? -1 : 1} tilt={go > 0 ? 0 : Math.sin(t * 3 + i) * 8} />
          </g>
        );
      })}
      {/* new emus zipping across in every direction */}
      {[
        [M.every, -300, 520, 1400, 420],
        [M.every + 0.35, 1400, 1650, -300, 1550],
        [M.every + 0.7, -300, 1850, 1400, 1700],
        [M.faster - 0.1, 1400, 700, -300, 820],
        [M.faster + 0.4, -300, 1350, 1400, 1250],
        [M.faster + 0.9, 1400, 420, -300, 330],
        [M.faster + 0.15, -300, 600, 1400, 520],
        [M.faster + 0.6, 1400, 1800, -300, 1720],
        [M.faster + 1.1, -300, 1500, 1400, 1420],
      ].map(([st, x0, y0, x1, y1], i) => {
        const k = ramp(t, st, st + 0.75);
        if (k <= 0 || k >= 1) return null;
        const x = lerp(x0, x1, k), y = lerp(y0, y1, k);
        // tracers chase but lag behind
        const tracerOn = t > M.faster - 0.2;
        return (
          <g key={i}>
            <Dust x={x - Math.sign(x1 - x0) * 140} y={y} age={(k * 4) % 1} s={0.7} />
            <Emu x={x} y={y} s={0.9} flip={x1 < x0} run={k * 30} mood="sneaky" neck={0.5} />
            {tracerOn && (
              <path d={`M ${x - Math.sign(x1 - x0) * 420} ${y - 150} l ${Math.sign(x1 - x0) * 260} 0`} stroke="#ffd34d" strokeWidth={12} strokeLinecap="round" opacity={0.9} />
            )}
          </g>
        );
      })}
      {/* soldiers in the middle, spinning in confusion */}
      {[[-90, 0], [90, 20]].map(([dx, dy], i) => {
        const rot = spin * (t - ran) * (i ? -420 : 380);
        const flip = Math.floor((rot + 3600) / 180) % 2 === 1;
        return (
          <g key={i} transform={`translate(${cx + dx} ${sy + dy})`}>
            <g transform={`scale(${Math.cos((rot * Math.PI) / 180) || 0.01} 1)`}>
              <Soldier x={0} y={0} s={0.95} flip={flip} dizzy={spin} t={t} />
            </g>
          </g>
        );
      })}
      {/* swirl marks above soldiers */}
      {spin > 0 && (
        <g transform={`translate(${cx} ${sy - 400}) rotate(${t * 300})`} opacity={spin}>
          <path d="M -120 0 A 120 40 0 1 1 120 0" fill="none" stroke={E.ink} strokeWidth={6} strokeDasharray="30 20" />
          {[0, 1, 2].map((k) => (
            <path key={k} transform={`rotate(${k * 120}) translate(120 0)`} d="M 0 -16 L 5 -5 L 16 -4 L 7 4 L 10 16 L 0 9 L -10 16 L -7 4 L -16 -4 L -5 -5 Z" fill="#ffd34d" stroke={E.ink} strokeWidth={3} />
          ))}
        </g>
      )}
    </Svg>
  );
};

/* ---------- 5. Sad retreat + emu victory on the hill ---------- */
export const SceneVictory: React.FC<P> = ({ t }) => {
  const s0 = TM.cuts[3];
  const lt = t - s0;
  const gave = M.gave;
  const won = M.won;
  const flagUp = ease(ramp(t, won - 0.25, won + 0.25));
  const party = ramp(t, won + 0.75, won + 0.9);
  const pull = lerp(1.12, 1, easeIO(ramp(t, s0, s0 + 3)));
  return (
    <Svg>
      <defs>
        <linearGradient id="sunset" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={E.sunset3} />
          <stop offset="0.45" stopColor={E.sunset2} />
          <stop offset="0.8" stopColor={E.sunset1} />
        </linearGradient>
      </defs>
      <g transform={`translate(540 1000) scale(${pull}) translate(-540 -1000)`}>
        <rect width={W} height={H} fill="url(#sunset)" />
        <circle cx={540} cy={1000} r={260} fill="#ffcf5c" opacity={0.9} />
        <path d="M 0 1180 Q 540 600 1080 1180 L 1080 1920 L 0 1920 Z" fill={E.dirt2} stroke={E.ink} strokeWidth={7} />
        <rect y={1500} width={W} height={420} fill={E.dirt} />
        <path d="M 0 1500 Q 540 1460 1080 1500" fill="none" stroke={E.ink} strokeWidth={6} />
        {/* proud emu on the hilltop */}
        <Emu x={540} y={905} s={1.25} mood="proud" tilt={-8 + flagUp * -6} neck={0} flag={flagUp} t={t} />
        {/* confetti feathers */}
        {party > 0 &&
          Array.from({ length: 26 }).map((_, i) => {
            const a = t - (won + 0.75);
            const x = 540 + (rnd(`cx${i}`) - 0.5) * 900 + Math.sin(a * 3 + i) * 30;
            const y = 300 + rnd(`cy${i}`) * 200 + a * (220 + rnd(`cv${i}`) * 200);
            const c = [E.red, "#ffd34d", "#3a6fd8", E.white][i % 4];
            return <rect key={i} x={x} y={y} width={18} height={30} rx={4} fill={c} stroke={E.ink} strokeWidth={3} transform={`rotate(${a * 300 + i * 40} ${x} ${y})`} />;
          })}
        {/* soldiers trudging away, getting smaller */}
        {[2, 1, 0].map((i) => {
          const walkT = lt - i * 0.25;
          const x = 560 + walkT * 60 + i * 95;
          const y = 1720 - walkT * 40 - i * 20;
          const s = clamp(0.95 - walkT * 0.07 - i * 0.05, 0.4, 1);
          return (
            <Soldier key={i} x={x} y={y} s={s} walk={walkT * 5} sad={1} t={t} whiteFlag={i === 0 ? ease(ramp(t, gave - 0.1, gave + 0.3)) : 0} />
          );
        })}
      </g>
    </Svg>
  );
};

/* ---------- End card ---------- */
export const EndCard: React.FC<P> = ({ t }) => {
  const s = TM.endCardStart;
  const k = ease(ramp(t, s, s + 0.5));
  const k2 = ease(ramp(t, s + 0.45, s + 1.0));
  return (
    <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 50% 40%, ${E.sunset1} 0%, ${E.dirt2} 70%)` }}>
      <Svg style={{ opacity: k, transform: `translateY(${lerp(30, 0, k)}px)` }}>
        <Emu x={540} y={830} s={1.35} mood="sneaky" flag={1} t={t} tilt={Math.sin(t * 2) * 5} />
      </Svg>
      <div style={{ position: "absolute", top: 880, width: W, textAlign: "center", fontFamily: F.display, fontSize: 124, lineHeight: 1.02, letterSpacing: 4, color: E.white, WebkitTextStroke: `12px ${E.ink}`, paintOrder: "stroke", opacity: k }}>
        THE GREAT
        <br />
        EMU WAR
      </div>
      <div style={{ position: "absolute", top: 1160, width: W, display: "flex", justifyContent: "center", opacity: k2 }}>
        <div style={{ padding: "14px 34px", borderRadius: 14, background: E.red, border: `5px solid ${E.ink}`, fontFamily: F.body, fontWeight: 800, fontSize: 44, letterSpacing: 4, color: "#fff" }}>
          1932 · TRUE STORY
        </div>
      </div>
      <div style={{ position: "absolute", top: 1270, width: W, textAlign: "center", fontFamily: F.body, fontWeight: 800, fontSize: 36, letterSpacing: 6, color: E.white, WebkitTextStroke: `6px ${E.ink}`, paintOrder: "stroke", opacity: k2 }}>
        FOLLOW FOR MORE WEIRD HISTORY
      </div>
    </div>
  );
};
