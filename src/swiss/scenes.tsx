import React from "react";
import { Cloud, H, K, Ln, Sh, SkyWash, Smoke, Stamp, Svg, Ticks, W, clamp, ease, easeIO, ell, lerp, ramp, rnd, rr } from "../wojtek/art";
import { Flames, Hand, LieFlag, M, Pine, PoleFlag, Rain, S, Suit, SwissFlag, TM, Trooper } from "./art";

type P = { t: number };
const C = TM.cuts;

const Push: React.FC<{ t: number; from: number; to: number; a?: number; b?: number; cx?: number; cy?: number; shake?: number; children: React.ReactNode }> = ({ t, from, to, a = 1, b = 1.06, cx = 540, cy = 800, shake = 0, children }) => {
  const z = lerp(a, b, easeIO(ramp(t, from, to)));
  const sx = shake * Math.sin(t * 70) * 14, sy = shake * Math.cos(t * 55) * 10;
  return <g transform={`translate(${sx} ${sy}) translate(${cx} ${cy}) scale(${z}) translate(${-cx} ${-cy})`}>{children}</g>;
};
const shakeAt = (t: number, at: number, d = 0.35) => (t >= at && t < at + d ? 1 - (t - at) / d : 0);

const Ground: React.FC<{ y: number; c?: string; c2?: string }> = ({ y, c = K.grass, c2 = K.tree }) => (
  <>
    <path d={`M -40 ${y} Q 300 ${y - 24} 560 ${y + 6} Q 820 ${y + 26} 1120 ${y - 10} L 1120 ${H + 40} L -40 ${H + 40} Z`} fill={c} opacity={0.75} filter="url(#wash)" />
    <Ln d={`M -40 ${y} Q 300 ${y - 24} 560 ${y + 6} Q 820 ${y + 26} 1120 ${y - 10}`} sw={5} />
    {[[120, y + 420], [760, y + 360], [420, y + 560], [940, y + 500]].map(([x, yy], i) => (
      <path key={i} d={`M ${x} ${yy} q 40 -18 90 0`} stroke={c2} strokeWidth={6} fill="none" opacity={0.8} />
    ))}
  </>
);

const Mountains: React.FC<{ y: number; c?: string; op?: number }> = ({ y, c = S.mtn, op = 0.9 }) => (
  <g opacity={op}>
    <Sh d={`M -60 ${y} L 140 ${y - 300} L 260 ${y - 190} L 420 ${y - 380} L 600 ${y - 160} L 760 ${y - 330} L 940 ${y - 140} L 1140 ${y - 280} L 1140 ${y} Z`} fill={c} sw={4} />
    <Sh d={`M 92 ${y - 252} L 140 ${y - 300} L 188 ${y - 252} L 160 ${y - 240} L 140 ${y - 262} L 116 ${y - 238} Z`} fill={S.snow} sw={3} op={1} />
    <Sh d={`M 364 ${y - 314} L 420 ${y - 380} L 476 ${y - 314} L 446 ${y - 300} L 420 ${y - 330} L 392 ${y - 298} Z`} fill={S.snow} sw={3} op={1} />
    <Sh d={`M 708 ${y - 274} L 760 ${y - 330} L 812 ${y - 274} L 784 ${y - 262} L 760 ${y - 288} L 734 ${y - 260} Z`} fill={S.snow} sw={3} op={1} />
  </g>
);

/* ---------- 1. Hook: map — neutral Switzerland "invades" tiny Liechtenstein ---------- */
const CH = "M 130 760 L 220 680 L 320 690 L 390 640 L 510 650 L 590 610 L 710 640 L 790 620 L 850 680 L 880 690 L 900 760 L 870 820 L 800 830 L 760 890 L 690 870 L 630 930 L 550 910 L 490 970 L 410 930 L 350 950 L 290 900 L 210 910 L 140 860 Z";
const LI = "M 884 660 L 902 650 L 912 690 L 904 740 L 888 730 Z";
export const SceneHook: React.FC<P> = ({ t }) => {
  const arrow = ease(ramp(t, M.invaded, M.invaded + 0.5));
  const lens = ease(ramp(t, 0.2, 0.7));
  const halo = 1 - ramp(t, M.invaded, M.invaded + 0.3);
  const len = 420;
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={0} to={C[0]} a={1} b={1.07} cy={760} shake={shakeAt(t, M.invaded + 0.05)}>
        {/* neighbours, just paper with dotted borders */}
        <Ln d="M 900 760 L 1100 780 M 880 690 L 1100 600 M 140 860 L -40 900 M 220 680 L 160 520" sw={3} c="#b9ae96" />
        <Hand x={1000} y={700} size={40} fill="#9c917a" rot={-6}>AUSTRIA</Hand>
        <Hand x={120} y={560} size={40} fill="#9c917a" rot={-4}>FRANCE</Hand>
        <Hand x={700} y={1000} size={40} fill="#9c917a" rot={3}>ITALY</Hand>
        <Sh d={CH} fill={S.swiss} op={0.85} />
        <SwissFlag x={500} y={790} a={130} />
        <Hand x={500} y={720} size={54} rot={-3}>SWITZERLAND</Hand>
        {/* halo: neutral */}
        <g opacity={halo}>
          <ellipse cx={500} cy={590} rx={120} ry={26} fill="none" stroke={K.yellow} strokeWidth={14} filter="url(#ink)" />
          <Hand x={500} y={540} size={52} fill={K.blue} rot={-4}>neutral!</Hand>
        </g>
        <Sh d={LI} fill={S.lieBlue} op={1} sw={4} />
        {/* magnifier on Liechtenstein */}
        <g opacity={lens} transform={`translate(890 460) scale(${0.6 + 0.4 * lens})`}>
          <Ln d="M 0 120 L 6 200" sw={5} />
          <Sh d={ell(0, 0, 120, 120)} fill={K.white} op={1} />
          <LieFlag x={-80} y={-60} w={160} wave={Math.sin(t * 4)} />
          <Hand x={0} y={92} size={34}>LIECHTENSTEIN</Hand>
          <Hand x={0} y={-80} size={30} fill="#8a7f68">(tiny)</Hand>
        </g>
        {/* invasion arrow */}
        <path
          d="M 560 760 Q 760 640 870 690"
          fill="none" stroke={K.ink} strokeWidth={22} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - arrow)} filter="url(#ink)"
        />
        {arrow > 0.95 && <path d="M 840 650 L 892 694 L 828 712 Z" fill={K.ink} filter="url(#ink)" />}
        <Stamp x={540} y={1430} text="INVADED" t={t} at={M.invaded + 0.05} rot={-8} size={120} />
        <Stamp x={240} y={500} text="x2" t={t} at={M.once + 0.05} rot={10} size={110} />
        <Ticks x={890} y={700} r={60} t={t} on={t > M.invaded + 0.4 ? 1 : 0} />
      </Push>
    </Svg>
  );
};

/* ---------- 2. 2007: 170 soldiers march in the rain and get lost ---------- */
const Counter: React.FC<{ t: number; at: number; to: number; x: number; y: number }> = ({ t, at, to, x, y }) => {
  if (t < at - 0.05) return null;
  const k = ease(ramp(t, at, at + 0.8));
  const pop = ease(ramp(t, at - 0.05, at + 0.1));
  return (
    <g transform={`translate(${x} ${y}) scale(${0.7 + 0.3 * pop}) rotate(-4)`} opacity={pop}>
      <Sh d={rr(-190, -80, 380, 130, 18)} fill={K.white} op={1} />
      <text x={0} y={22} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={96} fill={K.ink}>
        ×{Math.round(to * k)}
      </text>
      <g transform="translate(-130 -14) scale(0.5)">
        <Sh d="M -76 -20 Q 0 0 76 -20 Q 68 -34 52 -36 Q 42 -92 0 -94 Q -42 -92 -52 -36 Q -68 -34 -76 -20 Z" fill={K.olive} />
      </g>
    </g>
  );
};

export const SceneMarch: React.FC<P> = ({ t }) => {
  const s0 = C[0];
  const lost = t > M.lost;
  const q = ease(ramp(t, M.lost, M.lost + 0.25));
  const pan = (t - s0) * 40;
  return (
    <Svg>
      <rect width={W} height={H} fill="#e8e9e6" />
      <SkyWash y={80} h={900} c={S.storm} />
      <Cloud x={220 - pan * 0.3} y={460} s={1.6} />
      <Cloud x={820 - pan * 0.3} y={420} s={1.3} />
      <Push t={t} from={s0} to={C[1]} a={1} b={1.06} cy={800}>
        <Mountains y={900} c="#b4bccb" />
        <Ground y={980} c={K.grass} />
        {/* back row (smaller), then front row */}
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <Trooper key={`b${i}`} x={((80 + i * 190 + pan) % 1260) - 90} y={920} s={0.45} t={t} phase={i * 1.3 + 0.5} face={lost ? "lost" : "calm"} />
        ))}
        {[0, 1, 2, 3].map((i) => (
          <Trooper key={i} x={160 + i * 250} y={1010} s={0.62} t={t} phase={i * 1.7} face={lost ? (i === 3 ? "shock" : "lost") : "calm"} map={i === 3} />
        ))}
        {/* question marks */}
        {[0, 1, 2, 3].map((i) => (
          <g key={i} opacity={q} transform={`translate(${160 + i * 250} ${620 - Math.abs(Math.sin(t * 4 + i)) * 20}) scale(${q})`}>
            <Hand x={0} y={0} size={90} fill={K.red2}>?</Hand>
          </g>
        ))}
        <Puddles />
      </Push>
      <Rain t={t} />
      <Stamp x={800} y={470} text="2007" t={t} at={M.y2007 + 0.05} rot={8} size={100} />
      <Counter t={t} at={M.n170} to={170} x={300} y={480} />
    </Svg>
  );
};
const Puddles: React.FC = () => (
  <>
    {[[200, 1400, 140], [720, 1500, 180], [460, 1700, 120]].map(([x, y, r], i) => (
      <Sh key={i} d={ell(x, y, r, r * 0.22)} fill={S.rain} op={0.6} sw={3} />
    ))}
  </>
);

/* ---------- 3. Over the (unmarked) border: a mile in before they noticed ---------- */
export const SceneBorder: React.FC<P> = ({ t }) => {
  const s0 = C[1];
  const stop = M.noticed;
  const walking = t < stop;
  // the world scrolls left while they march, then stops
  const tw = Math.min(t, stop) - s0;
  const scroll = tw * 260;
  const miles = clamp((Math.min(t, stop) - s0) / (stop - s0 - 0.1));
  const shocked = t > stop;
  return (
    <Svg>
      <rect width={W} height={H} fill="#e8e9e6" />
      <SkyWash y={80} h={900} c={S.storm} />
      <Mountains y={900} c="#b4bccb" />
      <Ground y={980} c={K.grass} />
      <g transform={`translate(${-scroll} 0)`}>
        {/* border stone (unmarked line in the grass) */}
        <Ln d="M 700 960 L 700 1250" sw={4} c="#8a7f68" />
        <Sh d={rr(670, 880, 60, 90, 10)} fill={K.stone} sw={4} />
        <Hand x={700} y={940} size={30}>CH|FL</Hand>
        {/* welcome sign */}
        <g transform="translate(1150 980)">
          <Ln d="M -80 0 L -80 -260 M 80 0 L 80 -260" sw={6} />
          <Sh d={rr(-190, -380, 380, 150, 10)} fill={K.white} op={1} />
          <Hand x={0} y={-320} size={44}>WILLKOMMEN IN</Hand>
          <Hand x={0} y={-262} size={52} fill={S.lieBlue}>LIECHTENSTEIN</Hand>
        </g>
        <PoleFlag x={1580} y={980} h={330} w={170} t={t} />
        {[1800, 2050, 2350].map((x, i) => <Pine key={i} x={x} y={985} s={0.9} />)}
      </g>
      {[0, 1, 2, 3].map((i) => (
        <Trooper key={i} x={150 + i * 240} y={1010} s={0.62} t={t} phase={i * 1.7} marching={walking} face={shocked ? "shock" : "calm"} map={i === 3} />
      ))}
      <Ticks x={510} y={700} r={330} t={t} on={shocked ? 1 : 0} />
      {/* distance sign */}
      <g transform="translate(540 500) rotate(-3)">
        <Sh d={rr(-230, -70, 460, 120, 14)} fill={K.white} op={1} />
        <text x={0} y={24} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={78} fill={K.ink}>
          {(miles * 1.0).toFixed(1)} MILE IN
        </text>
      </g>
      <Rain t={t} op={0.45} />
      <Stamp x={540} y={1430} text="OOPS" t={t} at={stop + 0.3} rot={-8} size={120} />
    </Svg>
  );
};

/* ---------- 4. Liechtenstein's reaction: no attack helicopters, so... fine ---------- */
const Heli: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <Sh d="M -110 0 Q -110 -60 -20 -60 L 50 -60 Q 110 -50 110 0 Q 110 40 20 40 L -60 40 Q -110 40 -110 0 Z" fill={K.olive} />
    <Sh d="M 100 -10 L 230 -20 L 230 10 L 100 20 Z" fill={K.olive} />
    <Sh d={ell(-50, -14, 34, 26)} fill={K.sky2} sw={4} op={1} />
    <Ln d="M 0 -60 L 0 -86" sw={6} />
    <Ln d={`M ${-150 * Math.cos(t * 30)} -88 L ${150 * Math.cos(t * 30)} -88`} sw={7} />
    <Ln d="M -70 40 L -80 66 L 60 66 L 50 40" sw={5} />
  </g>
);
export const SceneSpokesman: React.FC<P> = ({ t }) => {
  const s0 = C[2];
  const thought = ease(ramp(t, M.attack - 0.25, M.attack + 0.05));
  const shrug = ease(ramp(t, M.said, M.said + 0.3)) * (1 - ease(ramp(t, M.attack - 0.4, M.attack - 0.1)));
  const x = t > M.helicopters + 0.6;
  const xk = ease(ramp(t, M.helicopters + 0.6, M.helicopters + 0.9));
  const sip = ease(ramp(t, s0 + 0.3, s0 + 0.7)) * (1 - ease(ramp(t, M.said - 0.2, M.said)));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <Push t={t} from={s0} to={C[3]} a={1} b={1.07} cy={800}>
        {/* backdrop: big Liechtenstein flag */}
        <g opacity={0.55}><LieFlag x={40} y={380} w={1000} wave={Math.sin(t * 1.5) * 0.6} /></g>
        <Suit x={540} y={1180} s={1.05} armL={lerp(8, 70, shrug)} armR={lerp(8, 70, shrug) + (shrug ? 0 : sip * 120)} face={x ? "smirk" : "calm"} blink={t > s0 + 1.2 && t < s0 + 1.32} />
        {/* coffee mug in right hand when sipping */}
        {sip > 0.5 && (
          <g transform="translate(610 690)">
            <Sh d={rr(-24, -34, 48, 56, 8)} fill={K.white} op={1} sw={4} />
            <Ln d="M 24 -20 q 22 8 0 26" sw={4} />
          </g>
        )}
        {/* podium */}
        <Sh d="M 330 960 L 750 960 L 710 1400 L 370 1400 Z" fill={K.wood} />
        <Sh d={rr(310, 930, 460, 50, 8)} fill={K.wood2} />
        <Ln d="M 540 930 L 600 840" sw={6} />
        <Sh d={ell(606, 832, 16, 20)} fill={K.ink} inkFill />
        <g transform="translate(540 1060)">
          <Sh d={rr(-150, -40, 300, 80, 8)} fill={K.white} op={1} sw={4} />
          <Hand x={0} y={16} size={40}>SPOKESMAN</Hand>
        </g>
        {/* thought: attack helicopters */}
        <g opacity={thought} transform={`translate(790 590) scale(${0.85 * (0.6 + 0.4 * thought)})`}>
          <Sh d={ell(-200, 150, 14, 14)} fill={K.white} op={1} sw={4} />
          <Sh d={ell(-160, 110, 22, 22)} fill={K.white} op={1} sw={4} />
          <Sh d="M -150 0 Q -170 -80 -90 -90 Q -60 -150 10 -130 Q 80 -160 120 -100 Q 190 -90 170 -10 Q 200 60 120 80 Q 60 120 -10 90 Q -90 120 -120 70 Q -180 60 -150 0 Z" fill={K.white} op={1} />
          <g transform={`translate(0 ${-6 + Math.sin(t * 8) * 6}) scale(0.8)`}><Heli t={t} /></g>
          {x && (
            <g stroke={K.red2} strokeWidth={22} strokeLinecap="round" filter="url(#ink)" opacity={xk}>
              <line x1={-120} y1={-90} x2={130} y2={80} />
              <line x1={130} y1={-90} x2={-120} y2={80} />
            </g>
          )}
        </g>
      </Push>
      <Stamp x={300} y={500} text="NO HARM" t={t} at={M.helicopters + 0.75} rot={-10} size={90} color={K.red2} />
    </Svg>
  );
};

/* ---------- 5. Not the first time: rewind 2007 -> 1985 ---------- */
export const SceneRewind: React.FC<P> = ({ t }) => {
  const s0 = C[3];
  const k = easeIO(ramp(t, M.first - 0.3, M.y1985));
  const year = Math.round(lerp(2007, 1985, k));
  const flip = (t * 18) % 1;
  const rolling = t > M.first - 0.3 && t < M.y1985;
  const wob = rolling ? Math.sin(t * 60) * 4 : 0;
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      {/* VHS-ish rewind lines */}
      {rolling && Array.from({ length: 6 }).map((_, i) => (
        <rect key={i} x={0} y={((t * 900 + i * 330) % 1920)} width={W} height={10} fill={K.ink} opacity={0.08} />
      ))}
      <g transform={`translate(${wob} 0)`}>
        <Hand x={150} y={470} size={80} anchor="start" fill={K.red2}>◀◀ REWIND</Hand>
        {/* tear-off calendar */}
        <g transform="translate(540 790) rotate(-3)">
          <Sh d={rr(-260, -230, 520, 460, 20)} fill={K.white} op={1} />
          <Sh d={rr(-260, -230, 520, 110, 20)} fill={K.red} op={0.95} />
          <Ln d="M -160 -250 L -160 -200 M 160 -250 L 160 -200" sw={10} />
          <text x={0} y={-150} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={56} fill={K.white} letterSpacing={6}>YEAR</text>
          <text x={0} y={120} textAnchor="middle" fontFamily="Anton, sans-serif" fontSize={230} fill={K.ink}>{year}</text>
          {rolling && <path d={`M -260 ${-120 + flip * 340} L 260 ${-120 + flip * 340}`} stroke={K.ink} strokeWidth={4} opacity={0.4} />}
        </g>
      </g>
      <Stamp x={540} y={1430} text="AGAIN?!" t={t} at={M.time} rot={-6} size={110} />
    </Svg>
  );
};

/* ---------- 6. 1985: missiles fired in a storm land in Liechtenstein, forest fire ---------- */
export const SceneStorm: React.FC<P> = ({ t }) => {
  const s0 = C[4];
  const flash = t > M.storm - 0.05 && t < M.storm + 0.25 ? 1 - (t - M.storm) / 0.3 : 0;
  const fly = ramp(t, M.fired, M.landed + 0.25);
  const boomAt = M.landed + 0.25;
  const burn = ramp(t, M.started - 0.1, M.fire + 0.4);
  // missile arc from the launcher (x 230) over the border (x 640) into the forest (x 880)
  const mx = lerp(250, 860, fly);
  const my = 760 - Math.sin(Math.PI * fly) * 420 + fly * 140;
  const ang = (Math.atan2(-Math.cos(Math.PI * fly) * 420 * Math.PI + 140, 610) * 180) / Math.PI;
  return (
    <Svg>
      <rect width={W} height={H} fill="#d6d8de" />
      <SkyWash y={60} h={1000} c={S.storm2} />
      <Push t={t} from={s0} to={C[5]} a={1} b={1.06} cy={800} shake={shakeAt(t, boomAt, 0.5)}>
        {/* lightning */}
        {flash > 0 && (
          <>
            <rect width={W} height={H} fill={K.white} opacity={flash * 0.6} />
            <path d="M 600 120 L 540 330 L 610 330 L 520 560" fill="none" stroke={K.yellow} strokeWidth={14} strokeLinejoin="round" filter="url(#ink)" />
          </>
        )}
        <Mountains y={900} c="#9aa1b3" />
        <Ground y={960} c={S.pine2} />
        {/* border line */}
        <path d="M 640 960 L 640 1300" stroke={K.ink} strokeWidth={6} strokeDasharray="20 18" />
        <Hand x={640} y={1340} size={40}>BORDER</Hand>
        {/* Swiss side: launcher */}
        <PoleFlag x={90} y={960} h={260} w={120} t={t} swiss />
        <g transform="translate(260 950)">
          <Sh d={rr(-110, -60, 220, 60, 10)} fill={K.olive} />
          <Sh d={ell(-70, 4, 26, 26)} fill="#3b2c20" />
          <Sh d={ell(70, 4, 26, 26)} fill="#3b2c20" />
          <g transform="translate(-10 -60) rotate(-35)">
            <Sh d={rr(0, -30, 190, 60, 8)} fill={K.khaki2} />
          </g>
        </g>
        {/* Liechtenstein side: forest + flag */}
        <PoleFlag x={1010} y={960} h={250} w={110} t={t} />
        {[700, 800, 900, 760, 870].map((x, i) => (
          <Pine key={i} x={x} y={i < 3 ? 965 : 1005} s={i < 3 ? 0.9 : 1.05} burn={clamp(burn * 1.6 - i * 0.12)} t={t + i} />
        ))}
        {/* missile */}
        {fly > 0 && fly < 1 && (
          <g transform={`translate(${mx} ${my}) rotate(${ang}) scale(1.6)`}>
            <Sh d="M -60 -12 L 40 -12 L 70 0 L 40 12 L -60 12 Z" fill={K.white} op={1} sw={4} />
            <Sh d="M -60 -12 L -80 -28 L -50 -12 Z M -60 12 L -80 28 L -50 12 Z" fill={K.red} sw={3} />
            <Flames x={-80} y={0} s={0.25} t={t} />
          </g>
        )}
        {fly > 0 && Array.from({ length: 8 }).map((_, i) => {
          const f = clamp(fly - i * 0.06);
          if (f <= 0 || fly >= 1) return null;
          return <circle key={i} cx={lerp(250, 860, f)} cy={760 - Math.sin(Math.PI * f) * 420 + f * 140} r={14 + i * 3} fill={K.smoke} opacity={0.4 - i * 0.04} />;
        })}
        <Smoke x={820} y={880} age={(t - boomAt) / 1.6} s={2.2} />
        <Smoke x={900} y={860} age={(t - boomAt - 0.15) / 1.6} s={1.6} />
      </Push>
      <Rain t={t} op={0.5} />
      <Stamp x={300} y={480} text="1985" t={t} at={s0 + 0.05} rot={-8} size={100} />
      <Stamp x={730} y={500} text="OOPS (AGAIN)" t={t} at={M.fire} rot={6} size={60} />
    </Svg>
  );
};

/* ---------- 7. Liechtenstein doesn't even have an army ---------- */
export const SceneNoArmy: React.FC<P> = ({ t }) => {
  const s0 = C[5];
  const tw = ((t - s0) * 260) % 1500;
  const note = ease(ramp(t, M.even - 0.2, M.even + 0.1));
  return (
    <Svg>
      <rect width={W} height={H} fill={K.paper} />
      <SkyWash y={80} h={900} c={K.sky2} />
      <Push t={t} from={s0} to={TM.endCardStart} a={1} b={1.06} cy={800}>
        <Mountains y={900} />
        <Ground y={980} c={K.grass} />
        {/* empty sentry box */}
        <g transform="translate(540 990) scale(0.85)">
          <Sh d="M -150 0 L -150 -420 L 150 -420 L 150 0 Z" fill={K.white} op={1} />
          {[-110, -40, 30, 100].map((x) => <rect key={x} x={x} y={-400} width={20} height={380} fill={S.lieRed} opacity={0.7} />)}
          <Sh d="M -110 0 L -110 -330 L 110 -330 L 110 0 Z" fill="#3a3530" op={0.95} />
          <Sh d="M -180 -420 L 0 -520 L 180 -420 Z" fill={S.lieBlue} />
          <g transform="translate(0 -580)">
            <Sh d={rr(-250, -50, 500, 90, 10)} fill={K.white} op={1} />
            <Hand x={0} y={20} size={50}>LIECHTENSTEIN ARMY</Hand>
          </g>
          {/* note pinned on the box */}
          <g opacity={note} transform={`translate(70 -230) rotate(${6 - 6 * note}) scale(${0.8 + 0.2 * note})`}>
            <Sh d={rr(-100, -70, 200, 140, 6)} fill="#fff6b8" op={1} sw={4} />
            <circle cx={0} cy={-58} r={8} fill={K.red} />
            <Hand x={0} y={-10} size={36}>Gone since</Hand>
            <Hand x={0} y={40} size={44} fill={K.red2}>1868</Hand>
          </g>
        </g>
        <PoleFlag x={880} y={990} h={300} w={150} t={t} />
        {/* tumbleweed */}
        <g transform={`translate(${-150 + tw} ${950 - Math.abs(Math.sin(t * 5)) * 40}) rotate(${t * 400})`}>
          <circle r={50} fill="none" stroke={K.wood2} strokeWidth={5} filter="url(#ink)" />
          {Array.from({ length: 6 }).map((_, i) => (
            <path key={i} d={`M ${-40 + rnd(`tw${i}`) * 20} ${-30 + i * 10} Q 0 ${-50 + i * 18} ${40 - rnd(`tv${i}`) * 20} ${-20 + i * 8}`} stroke={K.wood2} strokeWidth={4} fill="none" />
          ))}
        </g>
      </Push>
      <Stamp x={540} y={1430} text="0 SOLDIERS" t={t} at={M.army + 0.1} rot={-8} size={110} />
    </Svg>
  );
};
