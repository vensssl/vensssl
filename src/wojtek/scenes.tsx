import React from "react";
import {
  Bear, Bubble, Cloud, Crate, H, HAND, K, Ln, M, Palm, Sh, Smoke, Soldier, SkyWash, Stamp, Svg, TM, Tent, Ticks, W,
  clamp, ease, easeIO, ell, lerp, ramp, rnd, rr,
} from "./art";

type P = { t: number };
const C = TM.cuts;

/** slow push-in for a scene, around (cx, cy) */
const Push: React.FC<{ t: number; from: number; to: number; a?: number; b?: number; cx?: number; cy?: number; shake?: number; children: React.ReactNode }> = ({ t, from, to, a = 1, b = 1.06, cx = 540, cy = 900, shake = 0, children }) => {
  const z = lerp(a, b, easeIO(ramp(t, from, to)));
  const sx = shake * Math.sin(t * 70) * 14, sy = shake * Math.cos(t * 55) * 10;
  return <g transform={`translate(${sx} ${sy}) translate(${cx} ${cy}) scale(${z}) translate(${-cx} ${-cy})`}>{children}</g>;
};
const shakeAt = (t: number, at: number, d = 0.35) => (t >= at && t < at + d ? 1 - (t - at) / d : 0);

const Rays: React.FC<{ x: number; y: number; t: number; c?: string; op?: number }> = ({ x, y, t, c = K.yellow, op = 0.55 }) => (
  <g transform={`translate(${x} ${y}) rotate(${t * 8})`} opacity={op}>
    {Array.from({ length: 14 }).map((_, i) => (
      <path key={i} d="M 0 0 L 1200 -110 L 1200 110 Z" transform={`rotate(${(i * 360) / 14})`} fill={c} filter="url(#wash)" />
    ))}
  </g>
);

const Confetti: React.FC<{ t: number; at: number; n?: number }> = ({ t, at, n = 34 }) => {
  if (t < at) return null;
  const lt = t - at;
  const cols = [K.red, K.yellow, K.blue, K.tree];
  return (
    <>
      {Array.from({ length: n }).map((_, i) => {
        const x0 = 540 + (rnd(`cx${i}`) - 0.5) * 300;
        const vx = (rnd(`vx${i}`) - 0.5) * 1500;
        const vy = -900 - rnd(`vy${i}`) * 900;
        const x = x0 + vx * lt;
        const y = 760 + vy * lt + 1300 * lt * lt;
        return <rect key={i} x={x} y={y} width={20} height={12} rx={3} fill={cols[i % 4]} stroke={K.ink} strokeWidth={2.5} transform={`rotate(${lt * 500 + i * 40} ${x + 10} ${y + 6})`} />;
      })}
    </>
  );
};

const Ground: React.FC<{ y: number; c?: string; c2?: string }> = ({ y, c = K.sand, c2 = K.sand2 }) => (
  <>
    <path d={`M -40 ${y} Q 300 ${y - 30} 560 ${y + 6} Q 820 ${y + 30} 1120 ${y - 10} L 1120 ${H + 40} L -40 ${H + 40} Z`} fill={c} opacity={0.75} filter="url(#wash)" />
    <Ln d={`M -40 ${y} Q 300 ${y - 30} 560 ${y + 6} Q 820 ${y + 30} 1120 ${y - 10}`} sw={5} />
    {[[120, y + 220], [760, y + 160], [420, y + 360], [940, y + 300]].map(([x, yy], i) => (
      <path key={i} d={`M ${x} ${yy} q 40 -18 90 0`} stroke={c2} strokeWidth={6} fill="none" opacity={0.8} />
    ))}
  </>
);

/* ---------- 1. Hook: "Poland's army once promoted a bear." ---------- */
export const SceneHook: React.FC<P> = ({ t }) => {
  const stamp = M.bear + 0.05;
  const salute = ease(ramp(t, 0.6, 1.0));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={0} to={C[0]} a={1.0} b={1.08}>
        <Rays x={540} y={900} t={t} op={0.35 + 0.25 * ramp(t, stamp, stamp + 0.2)} />
        <Ground y={1470} c={K.grass} c2={K.tree} />
        <Bear x={540} y={1530} s={1.5} hat="cap" chevrons={1} armR={lerp(10, 158, salute)} armL={10} mouth={t > stamp ? "grin" : "smile"} blink={t > 1.6 && t < 1.75} t={t} />
        <Stamp x={540} y={500} text="PROMOTED!" t={t} at={stamp} rot={-8} size={110} />
        <Ticks x={540} y={880} r={250} t={t} on={t > stamp ? 1 : 0} />
      </Push>
      <Confetti t={t} at={stamp + 0.1} />
    </Svg>
  );
};

/* ---------- 2. 1942 camp: soldiers adopt a cub named Wojtek ---------- */
export const SceneCamp: React.FC<P> = ({ t }) => {
  const s0 = C[0];
  const lift = easeIO(ramp(t, s0 + 0.2, s0 + 0.8));
  const hop = Math.abs(Math.sin(t * 5)) * 14 * (t > M.cub ? 1 : 0);
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={s0} to={C[1]} a={1.04} b={1.0}>
        <SkyWash y={330} h={820} />
        <Cloud x={230} y={560} s={0.9} />
        <path d="M -40 1180 Q 260 1060 560 1140 Q 860 1080 1120 1150 L 1120 1300 L -40 1300 Z" fill={K.sand2} opacity={0.6} filter="url(#wash)" />
        <Tent x={150} y={1230} s={0.8} />
        <Tent x={900} y={1210} s={0.65} />
        <Palm x={1000} y={1240} s={1.1} t={t} />
        <Ground y={1250} />
        <Soldier x={800} y={1600} s={1.15} face={t > M.name ? "grin" : "smile"} armL={t > M.name ? 150 + Math.sin(t * 12) * 10 : 8} armR={8} look={-1} />
        <Soldier x={330} y={1580} s={1.2} face="grin" armL={lerp(6, 162, lift)} armR={lerp(6, 162, lift)} hair="#2e241c" />
        {/* cub held up high */}
        <g transform={`translate(0 ${lerp(500, 0, lift) - hop})`}>
          <Bear x={330} y={920} s={0.62} cub armL={t > M.cub ? 120 : 40} armR={t > M.cub ? 120 : 40} mouth={t > M.cub ? "grin" : "o"} t={t} />
        </g>
        {t > M.cub && [0, 1, 2].map((k) => {
          const a = ((t - M.cub) * 0.8 + k * 0.33) % 1;
          return <path key={k} transform={`translate(${250 + k * 80} ${600 - a * 160}) scale(${0.8 + a * 0.4})`} opacity={1 - a} d="M 0 10 C -30 -16 -10 -40 0 -22 C 10 -40 30 -16 0 10 Z" fill={K.red} stroke={K.ink} strokeWidth={3} />;
        })}
        <Stamp x={790} y={560} text="1942" t={t} at={M.year + 0.05} rot={8} size={120} />
        <Bubble x={780} y={770} text="WOJTEK!" t={t} at={M.name} w={380} tx={20} ty={120} size={80} />
      </Push>
    </Svg>
  );
};

/* ---------- 3. One problem: no pets allowed ---------- */
export const SceneNoPets: React.FC<P> = ({ t }) => {
  const s0 = C[1];
  const drop = ease(ramp(t, M.pets - 0.25, M.pets - 0.02));
  const bounce = Math.sin(ramp(t, M.pets, M.pets + 0.4) * Math.PI * 2) * 14 * (1 - ramp(t, M.pets, M.pets + 0.4));
  const buzz = t > M.allowed + 0.2;
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={s0} to={C[2]} a={1.0} b={1.07} shake={shakeAt(t, M.allowed + 0.2)}>
        <SkyWash y={330} h={800} />
        <Tent x={880} y={1220} s={0.7} />
        <Ground y={1250} />
        {/* sign */}
        <g transform={`translate(330 ${lerp(-700, 0, drop) + bounce})`}>
          <Sh d={rr(-16, 760, 32, 760, 8)} fill={K.wood2} />
          <g transform="rotate(-4 0 760)">
            <Sh d={rr(-230, 590, 460, 260, 14)} fill={K.wood} />
            <text x={0} y={700} textAnchor="middle" fontFamily={HAND} fontSize={104} fill={K.red2}>NO PETS!</text>
            <text x={0} y={800} textAnchor="middle" fontFamily={HAND} fontSize={56} fill={K.ink}>by order of HQ</text>
          </g>
        </g>
        {/* cub peeking from behind the post */}
        <g transform={`translate(${buzz ? 300 : 330} 0)`}>
          <Bear x={0} y={1560} s={0.5} cub mouth={buzz ? "o" : "smile"} look={1} sweat={buzz ? 1 : 0} t={t} armL={20} armR={60} />
        </g>
        <Sh d={rr(-16 + 330, 1100, 32, 480, 8)} fill={K.wood2} />
        {/* officer */}
        <Soldier x={760} y={1600} s={1.25} hat="officer" moustache face={buzz ? "shock" : "stern"} armL={lerp(6, 112, ease(ramp(t, M.pets, M.pets + 0.25))) + Math.sin(t * 16) * 4 * (buzz ? 1 : 0)} armR={8} look={-1} />
        <Ticks x={760} y={980} r={110} t={t} on={buzz ? 1 : 0} />
        {buzz && (
          <g transform="translate(330 1450)" opacity={ease(ramp(t, M.allowed + 0.2, M.allowed + 0.35))}>
            <Ln d="M -90 -90 L 90 90 M 90 -90 L -90 90" sw={22} c={K.red2} />
          </g>
        )}
      </Push>
    </Svg>
  );
};

/* ---------- 4. Drafted: Private Wojtek, paybook + serial number ---------- */
const SERIAL = "No. 22 – 0442";
export const SceneDrafted: React.FC<P> = ({ t }) => {
  const s0 = C[2];
  const helmet = easeIO(ramp(t, M.drafted - 0.25, M.drafted + 0.1));
  const salute = ease(ramp(t, M.drafted + 0.25, M.drafted + 0.55));
  const book = ease(ramp(t, M.drafted - 0.55, M.drafted - 0.1));
  const typed = Math.floor(clamp((t - M.serial - 0.05) / 0.1, 0, SERIAL.length));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={s0} to={C[3]} a={1.0} b={1.05}>
        <Rays x={540} y={700} t={t} c={K.sky2} op={0.6} />
        {/* cub, helmet dropping on */}
        <Bear x={540} y={980} s={0.9} cub armR={lerp(20, 150, salute)} armL={20} mouth={salute > 0.5 ? "grin" : "o"} hat="none" t={t} look={t < M.drafted ? -1 : 0} />
        <g transform={`translate(540 ${lerp(-300, 980 - (330 * 0.72 + 70 * 1.3) * 0.9 - 66, helmet)}) rotate(${lerp(-40, -6, helmet)}) scale(${0.9 * 1.3})`}>
          <Sh d="M -160 10 Q 0 40 160 10 Q 150 -6 110 -10 Q 90 -96 0 -98 Q -90 -96 -110 -10 Q -150 -6 -160 10 Z" fill={K.olive} />
          <Ln d="M -110 -10 Q 0 6 110 -10" sw={4} />
        </g>
        {/* paybook */}
        <g transform={`translate(540 ${lerp(2300, 1560, book)}) rotate(${lerp(12, -4, book)})`}>
          <Sh d={rr(-330, -230, 660, 440, 16)} fill="#efe1bd" />
          <Ln d="M 0 -230 L 0 210" sw={4} />
          <text x={-165} y={-150} textAnchor="middle" fontFamily={HAND} fontSize={40} fill={K.ink}>SOLDIER'S</text>
          <text x={-165} y={-105} textAnchor="middle" fontFamily={HAND} fontSize={40} fill={K.ink}>PAY BOOK</text>
          <path d="M -230 -60 L -100 -60" stroke={K.ink} strokeWidth={3} />
          {/* paw print */}
          <g transform="translate(-165 60) scale(1.3)" fill={K.fur} opacity={0.85}>
            <ellipse cx={0} cy={10} rx={34} ry={28} />
            {[-34, -12, 12, 34].map((x, i) => <ellipse key={i} cx={x} cy={i === 0 || i === 3 ? -24 : -38} rx={12} ry={15} />)}
          </g>
          <text x={40} y={-140} fontFamily={HAND} fontSize={46} fill={K.ink}>NAME: <tspan fill={K.red2}>WOJTEK</tspan></text>
          <text x={40} y={-60} fontFamily={HAND} fontSize={46} fill={K.ink}>RANK: <tspan fill={K.red2}>PRIVATE</tspan></text>
          <text x={40} y={20} fontFamily={HAND} fontSize={46} fill={K.ink}>SPECIES: <tspan fill={K.red2}>yes</tspan></text>
          <Stamp x={-165} y={40} text="DRAFTED" t={t} at={M.drafted + 0.15} rot={-14} size={64} />
          <text x={40} y={110} fontFamily="'Courier New', monospace" fontWeight={700} fontSize={40} fill={K.ink}>{SERIAL.slice(0, typed)}{typed < SERIAL.length && t > M.serial && Math.floor(t * 6) % 2 ? "|" : ""}</text>
        </g>
      </Push>
    </Svg>
  );
};

/* ---------- 5. Monte Cassino: carrying 45 kg shell crates, never dropped one ---------- */
const Monastery: React.FC = () => (
  <g transform="translate(560 640)">
    <Sh d="M -260 0 L -260 -90 L 260 -90 L 260 0 Z" fill={K.stone} />
    <Sh d="M -280 -90 L -240 -130 L 240 -130 L 280 -90 Z" fill={K.roof} sw={4} />
    <Sh d="M -60 -90 L -60 -200 L 60 -200 L 60 -90 Z" fill={K.stone} />
    <Sh d="M -80 -200 L 0 -250 L 80 -200 Z" fill={K.roof} sw={4} />
    <Ln d={Array.from({ length: 9 }).map((_, i) => `M ${-220 + i * 55} -60 v 26`).join(" ")} sw={6} />
    <Ln d="M -20 -170 v 30 M 20 -170 v 30" sw={5} />
  </g>
);
export const SceneCassino: React.FC<P> = ({ t }) => {
  const s0 = C[3];
  const walkIn = clamp(ramp(t, s0 + 0.3, M.kilos + 0.3));
  const bx = lerp(-180, 540, easeIO(walkIn));
  const walking = walkIn < 1;
  const proud = t > M.never;
  const stackN = 1 + (t > M.carried + 1.2 ? 1 : 0) + (t > M.kilos ? 1 : 0) + (t > M.never ? 1 : 0);
  const booms = [0.1, 1.3, 3.2, 5.0].map((d) => M.monte + d);
  const ding = ease(ramp(t, M.dropped + 0.3, M.dropped + 0.5));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={s0} to={C[4]} a={1.0} b={1.06} cy={1000} shake={booms.reduce((a, b) => Math.max(a, shakeAt(t, b, 0.3) * 0.5), 0)}>
        <SkyWash y={330} h={700} c="#e3e0d8" />
        {/* hills */}
        <path d="M -40 760 Q 200 560 420 620 Q 560 520 720 600 Q 900 640 1120 720 L 1120 1300 L -40 1300 Z" fill="#b9c39a" opacity={0.75} filter="url(#wash)" />
        <Ln d="M -40 760 Q 200 560 420 620 Q 560 520 720 600 Q 900 640 1120 720" sw={5} />
        <Monastery />
        {booms.map((b, i) => (
          <Smoke key={i} x={[180, 880, 330, 760][i]} y={[820, 860, 900, 800][i]} age={(t - b) / 2.4} s={0.9} />
        ))}
        <path d="M -40 1140 Q 300 1080 600 1130 Q 860 1170 1120 1110 L 1120 1300 L -40 1300 Z" fill={K.tree} opacity={0.45} filter="url(#wash)" />
        <Ground y={1250} c="#d9c39a" c2="#bfa577" />
        {/* crate stack on the right */}
        {Array.from({ length: stackN }).map((_, i) => (
          <Crate key={i} x={900 + (i % 2) * 16} y={1420 - i * 108} s={0.7} rot={(i % 2 ? 2 : -2)} label={false} />
        ))}
        {/* Wojtek with a crate on his head */}
        <g>
          <Bear x={bx} y={1330} s={0.95} armL={165} armR={165} walk={walking ? t * 9 : undefined} mouth={proud ? "grin" : "strain"} hat="cap" sweat={proud ? 0 : 1} t={t} />
          <Crate x={bx + (walking ? Math.sin(t * 9) * 4 : 0)} y={1330 - 555 * 0.95} s={0.95} rot={walking ? Math.sin(t * 9) * 3 : 0} />
        </g>
        {/* soldiers watching, jaws dropped */}
        <Soldier x={130} y={1860} s={0.95} face="shock" armL={6} armR={6} look={1} hat="helmet" />
        <Soldier x={330} y={1900} s={0.9} face={proud ? "grin" : "shock"} armL={proud ? 150 : 6} armR={proud ? 150 : 6} look={1} hair="#2e241c" />
        {/* tally */}
        {t > M.dropped + 0.3 && (
          <g transform={`translate(800 1760) rotate(-6) scale(${0.6 + 0.4 * ding})`} opacity={ding}>
            <Sh d={rr(-170, -70, 340, 120, 12)} fill={K.white} op={1} />
            <text x={0} y={18} textAnchor="middle" fontFamily={HAND} fontSize={62} fill={K.ink}>DROPPED: <tspan fill={K.red2}>0</tspan></text>
          </g>
        )}
      </Push>
    </Svg>
  );
};

/* ---------- 6. So they made him a corporal ---------- */
export const SceneCorporal: React.FC<P> = ({ t }) => {
  const s0 = C[4];
  const stripes = ramp(t, M.corporal - 0.05, M.corporal + 0.15);
  const salute = ease(ramp(t, M.corporal + 0.2, M.corporal + 0.45));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={s0} to={C[5]} a={1.08} b={1.0}>
        <Rays x={540} y={860} t={t} op={0.5} />
        <Ground y={1480} c={K.grass} c2={K.tree} />
        <Bear x={540} y={1560} s={1.5} hat="cap" chevrons={stripes} armL={lerp(8, 30, stripes)} armR={lerp(10, 158, salute)} mouth={salute > 0.5 ? "grin" : "o"} t={t} />
        <Stamp x={540} y={520} text="CORPORAL" t={t} at={M.corporal + 0.35} rot={-7} size={110} />
      </Push>
      <Confetti t={t} at={M.corporal + 0.4} />
    </Svg>
  );
};

/* ---------- 7. Cigarettes, beer, arm wrestling. He usually won. ---------- */
export const SceneArm: React.FC<P> = ({ t }) => {
  const s0 = C[5];
  const win = easeIO(ramp(t, M.won, M.won + 0.22));
  const fly = ease(ramp(t, M.won + 0.05, M.won + 0.6));
  const strain = t > M.arm && t < M.won;
  const theta = strain ? Math.sin(t * 7) * 10 + Math.sin(t * 17) * 3 : 0;
  const ang = ((theta - 80 * win) * Math.PI) / 180;
  const pv = { x: 540, y: 1270 };
  const cx = pv.x + Math.sin(ang) * 175, cy = pv.y - Math.cos(ang) * 175;
  const mug = ease(ramp(t, M.beer - 0.1, M.beer + 0.15));
  const cig = ease(ramp(t, M.cigs - 0.1, M.cigs + 0.15));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={s0} to={TM.endCardStart} a={1.0} b={1.06} cy={900} shake={shakeAt(t, M.won + 0.08, 0.4)}>
        {/* mess tent interior */}
        <path d="M -40 330 L 540 520 L 1120 330 L 1120 1300 L -40 1300 Z" fill={K.khaki} opacity={0.35} filter="url(#wash)" />
        <Ln d="M -40 330 L 540 520 L 1120 330 M 200 420 L 200 1300 M 880 420 L 880 1300" sw={4} />
        <path d="M -40 1300 L 1120 1300 L 1120 2100 L -40 2100 Z" fill={K.wood2} opacity={0.35} filter="url(#wash)" />
        <Ln d="M -40 1300 L 1120 1300 M -40 1520 L 1120 1520 M -40 1780 L 1120 1780" sw={4} />
        <g transform="translate(0 -300)">
        {/* cheering soldiers in the back */}
        {[[160, 1280, 0.75], [920, 1290, 0.72]].map(([x, y, s], i) => (
          <Soldier key={i} x={x} y={y} s={s} face={t > M.won ? "cheer" : "smile"} armL={t > M.won ? 160 + Math.sin(t * 14 + i) * 10 : 8} armR={t > M.won ? 160 + Math.sin(t * 13 + i) * 10 : 8} hair={i ? "#2e241c" : "#7a4a2a"} look={i ? -1 : 1} />
        ))}
        {/* challenger */}
        <g transform={`translate(${330 - fly * 420} ${-fly * 380 + fly * fly * 300}) rotate(${-fly * 120} 330 1420)`}>
          <Soldier x={330} y={1560} s={1.05} face={t > M.won ? "shock" : strain ? "strain" : "smile"} armL={8} armR={-20} sweat={strain ? 1 : 0} t={t} look={1} />
        </g>
        {/* Wojtek */}
        <Bear x={760} y={1540} s={1.0} hat="cap" chevrons={1} armL={-20} armR={20} mouth={t > M.won ? "grin" : strain ? "strain" : "smile"} cig={cig} t={t} look={-1} />
        {/* the two forearms + clasped hands */}
        {fly < 0.3 && <Ln d={`M 440 1290 L ${cx - 14} ${cy + 10}`} sw={44} c={K.ink} />}
        {fly < 0.3 && <Ln d={`M 440 1290 L ${cx - 14} ${cy + 10}`} sw={34} c={K.khaki} />}
        <Ln d={`M 650 1290 L ${cx + 14} ${cy + 10}`} sw={60} c={K.ink} />
        <Ln d={`M 650 1290 L ${cx + 14} ${cy + 10}`} sw={50} c={K.fur} />
        <Sh d={ell(cx, cy, 40, 40)} fill={K.fur2} />
        {fly < 0.3 && <Sh d={ell(cx - 18, cy + 12, 22, 22)} fill={K.skin} sw={4} />}
        {/* table */}
        <Sh d={rr(120, 1290, 840, 44, 10)} fill={K.wood} />
        <Sh d="M 160 1334 L 920 1334 L 900 2000 L 180 2000 Z" fill={K.wood2} op={0.85} />
        <Ln d="M 300 2000 L 300 2200 M 780 2000 L 780 2200" sw={5} />
        <Ln d="M 300 1334 L 300 2000 M 780 1334 L 780 2000" sw={5} />
        {/* beer mug */}
        {mug > 0 && (
          <g transform={`translate(880 1290) scale(${mug})`}>
            <Sh d={rr(-40, -120, 80, 120, 10)} fill={K.yellow} op={0.85} />
            <Sh d="M -46 -122 Q -40 -160 -10 -146 Q 10 -170 30 -146 Q 54 -156 46 -122 Z" fill={K.white} sw={4} op={1} />
            <Sh d="M 40 -96 Q 76 -96 76 -60 Q 76 -26 40 -26" fill={undefined} sw={6} />
          </g>
        )}
        <Ticks x={cx} y={cy} r={70} t={t} on={strain ? 1 : 0} />
        </g>
        <Stamp x={540} y={560} text="UNDEFEATED" t={t} at={M.won + 0.35} rot={-6} size={100} />
      </Push>
    </Svg>
  );
};
